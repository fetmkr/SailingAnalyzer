#!/usr/bin/env python3
"""Expose existing NC pins without changing their identity or electrical type.

Reads the snapshot made before this user-requested edit. Existing functional
pin positions are retained except for BNO power pins, whose wire groups move
with them. Original generators deliberately remain guarded against this edit.
"""
if __name__ == '__main__':
    raise SystemExit('Historical one-time generator: current edited project is in sheets/ and tests/. Do not regenerate. See kicad/README.md.')

from pathlib import Path
import copy,hashlib,json,math,uuid
from support_sexpr import *
ROOT=Path(__file__).resolve().parents[2]
BASE=ROOT/'support/reports/nc-visibility-before'
REPORT=ROOT/'support/reports/nc-visibility-change.json'
TARGETS={'BNO086','RAK3112_RF_16MB','RAK3112_IPEX_16MB','BQ29700DSE'}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def atom(v):return Atom(f'{float(v):.6f}'.rstrip('0').rstrip('.') if v else '0')
def hidden(p):return Atom('hide') in p or (child(p,'hide') is not None and child(p,'hide')[1:]!=['no'])
def pins(s):return {str(child(p,'number')[1]):p for p in walk(s,'pin')}
def transform(s):
    name=s[1].split(':')[-1]
    if name not in TARGETS:return
    nc=sorted((p for p in walk(s,'pin') if p[1]=='no_connect'),key=lambda p:int(child(p,'number')[1]))
    for i,p in enumerate(nc):
        if Atom('hide') in p:p.remove(Atom('hide'))
        if child(p,'hide'):p.remove(child(p,'hide'))
        if name=='BNO086':
            x,y,a=(-20.32,-12.7-2.54*i,0) if i<4 else (20.32,-10.16-2.54*(i-4),180)
        elif name.startswith('RAK'):x,y,a=-20.32,20.32-2.54*i,0
        else:x,y,a=-15.24,-2.54,0
        child(p,'at')[1:]=[atom(x),atom(y),atom(a)]
    if name=='BNO086':
        rect=next(walk(s,'rectangle'));child(rect,'start')[2]=atom(25.4);child(rect,'end')[2]=atom(-25.4)
        for num in ['3','28']:child(pins(s)[num],'at')[2]=atom(27.94)
        for num in ['2','25']:child(pins(s)[num],'at')[2]=atom(-27.94)
        for prop in children(s,'property'):
            if prop[1] in ['Reference','Value']:child(prop,'at')[2]=atom(float(child(prop,'at')[2])+12.7)
def coord(inst,pin):
    at=child(inst,'at');px,py=map(float,child(pin,'at')[1:3]);x,y=map(float,at[1:3]);a=math.radians(float(at[3]))
    assert child(inst,'mirror') is None
    return (round(x+px*math.cos(a)-py*math.sin(a),6),round(y-px*math.sin(a)-py*math.cos(a),6))
def xy(at):return tuple(round(float(v),6) for v in at[1:3])
def shift_item(item,dy):
    at=child(item,'at')
    if at:at[2]=atom(float(at[2])+dy)
    if item[0]=='symbol':
        for p in children(item,'property'):
            a=child(p,'at');a[2]=atom(float(a[2])+dy)
    if item[0]=='wire':
        for a in children(child(item,'pts'),'xy'):a[2]=atom(float(a[2])+dy)
prior=json.loads(REPORT.read_text()) if REPORT.exists() else {}
changes={}
def save(rel,t):
    src=BASE/rel;dest=ROOT/rel;data=dump(t)+'\n'
    if data==src.read_text():return
    assert dest.read_bytes()==src.read_bytes() or sha(dest)==prior.get('after_sha256',{}).get(rel),f'Preserve later manual edits: {rel}'
    dest.write_text(data);changes[rel]=sha(dest)
for lib in ['Sailing_Device','Sailing_Support']:
    rel=f'libs/symbols/{lib}.kicad_sym';tree=parse((BASE/rel).read_text())
    for s in children(tree,'symbol'):transform(s)
    save(rel,tree)
for path in BASE.glob('*.kicad_sch'):
    t=parse(path.read_text());lib=child(t,'lib_symbols')
    if lib is None:continue
    old={s[1]:copy.deepcopy(s) for s in children(lib,'symbol')}
    if not any(k.split(':')[-1] in TARGETS for k in old):continue
    for s in children(lib,'symbol'):transform(s)
    new={s[1]:s for s in children(lib,'symbol')}
    for inst in children(t,'symbol'):
        lid=child(inst,'lib_id')[1]
        if lid.split(':')[-1] not in TARGETS:continue
        oldpins=pins(old[lid]);newpins=pins(new[lid]);ref=getprop(inst,'Reference')
        for num,pin in oldpins.items():
            oldpos=coord(inst,pin);newpos=coord(inst,newpins[num])
            if oldpos==newpos:continue
            markers=[n for n in children(t,'no_connect') if xy(child(n,'at'))==oldpos]
            for marker in markers:child(marker,'at')[1:3]=[atom(v) for v in newpos]
            if pin[1]=='no_connect' and not markers:
                t.append(parse(f'(no_connect (at {newpos[0]} {newpos[1]}) (uuid "{uuid.uuid5(uuid.NAMESPACE_URL,path.name+ref+num+"visible-nc")}"))'))
        if lid.endswith(':BNO086'):
            for prop in children(inst,'property'):
                if prop[1] in ['Reference','Value']:shift_item(prop,-12.7)
    if path.name=='support_bno086.kicad_sch':
        # The two isolated power stubs move with the expanded symbol.
        for item in t:
            if not isinstance(item,list):continue
            points=[]
            if item[0]=='wire':points=[xy(p) for p in children(child(item,'pts'),'xy')]
            elif item[0] in ['global_label','junction','symbol'] and child(item,'at'):points=[xy(child(item,'at'))]
            if points and all(152.4<=x<=154.94 and 88.9<=y<=92.71 for x,y in points):shift_item(item,-12.7)
            elif points and all(152.4<=x<=154.94 and 123.19<=y<=130.81 for x,y in points):shift_item(item,12.7)
    if path.name=='support_rak3112.kicad_sch':
        # Keep the reset wire outside the newly exposed left-side NC pins.
        for wire in children(t,'wire'):
            ps=children(child(wire,'pts'),'xy');ends=[xy(p) for p in ps]
            if (88.9,91.44) in ends or (88.9,152.4) in ends:
                for p in ps:
                    if float(p[1])==88.9:p[1]=atom(82.55)
    save(path.name,t)
out={'status':'AWAITING_VERIFICATION','purpose':'Show existing NC pins and explicit no-connect markers; preserve electrical connectivity',
     'before_sha256':{rel:sha(BASE/rel) for rel in changes},'after_sha256':changes,
     'active_hidden_nc_pins_exposed':19,'library_symbols_updated':sorted(TARGETS)}
REPORT.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print('Updated',len(changes),'files; 19 active NC pins exposed, plus the RAK IPEX library option')
