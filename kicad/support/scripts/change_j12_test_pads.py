"""C8: preserve eight connections and replace J12 by exposed copper pads only."""
from pathlib import Path
from copy import deepcopy
import json, shutil, hashlib, uuid
from support_sexpr import *
K=Path(__file__).resolve().parents[2]; ROOT=K.parent
O=K/'support/reports/j12-test-pads'; B=O/'before'
LIB='sailing_device_reference'; SID='TestPads_8'; NAME='TestPads_2x04_P2.54mm_D1.5mm'
assert not B.exists(),'Already started; do not overwrite snapshots or repeat migration'
files=[ROOT/'AGENTS.md',ROOT/'specs/README.md',K/'AGENTS.md',K/'README.md',K/'sailing_device_main.kicad_sch',K/'sailing_device_main.kicad_pcb',K/f'libs/{LIB}.kicad_sym',*sorted((K/'sheets').glob('*.kicad_sch')),*sorted((K/'support/docs').glob('*.md')),*sorted((K/'support/docs/diagrams').glob('*')),K/'support/reports/main-netlist.xml',K/'support/reports/main-erc.json',K/'support/reports/eink-8pin/drc.json',K/'support/reports/module-pinmap.json',K/'support/reports/connector-pinmap.json',K/'support/reports/parts-list/pl-data.json']
files+=list((ROOT/'outputs/01a24af4-7313-7d73-ad4b-991217d8d4cc').glob('*.xlsx'))
for p in files:
    if p.is_file():
        target=B/p.relative_to(ROOT);target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,target)
def replace_node(text,old,new):
    depth=0;start=None;quoted=False;escape=False
    for i,c in enumerate(text):
        if quoted:
            if escape:escape=False
            elif c=='\\':escape=True
            elif c=='"':quoted=False
            continue
        if c=='"':quoted=True;continue
        if c=='(':
            if depth==1:start=i
            depth+=1
        elif c==')':
            depth-=1
            if depth==1 and start is not None and parse(text[start:i+1])==old:return text[:start]+dump(new)+text[i+1:]
    raise AssertionError('Top-level object not found')
desc='Eight exposed PCB test pads, 2x4 at 2.54mm pitch. No holes, paste, fitted connector or mating part.'
note='1=3V3 via R76;2=GND;3=GPIO41 via R75;4=GPIO38 via R73;5=GPIO42 via R74;6=EXP P12;7=EXP P13;8=EXP P14. Existing CAN/test selection links retained. No fitted part.'
fields={'Value':'TEST_PADS_8','Footprint':LIB+':'+NAME,'Datasheet':'','Description':desc,'MPN':'','Manufacturer':'','Mating_Part':'','Design_Note':note,'Selection_Status':'PCB copper only; excluded from BOM and assembly positions'}
sch=K/'sheets/main_expansion.kicad_sch';text=sch.read_text();tree=parse(text)
inst=next(s for s in children(tree,'symbol') if getprop(s,'Reference')=='J12');old=deepcopy(inst)
oldid=child(inst,'lib_id')[1];child(inst,'lib_id')[1]=LIB+':'+SID;child(inst,'in_bom')[1]=Atom('no')
for key,value in fields.items():setprop(inst,key,value)
cache=child(tree,'lib_symbols');oldcache=deepcopy(cache);src=next(s for s in children(cache,'symbol') if s[1]==oldid);sym=deepcopy(src);sym[1]=LIB+':'+SID
for sub in children(sym,'symbol'):sub[1]=sub[1].replace(oldid.split(':')[-1],SID)
child(sym,'in_bom')[1]=Atom('no')
for key,value in fields.items():setprop(sym,key,value)
setprop(sym,'Value',SID);setprop(sym,'ki_keywords','test pads solder probe PCB copper');setprop(sym,'ki_fp_filters',NAME)
names=['3V3','GND','IO41','IO38','IO42','P12','P13','P14']
for pin in walk(sym,'pin'):child(pin,'name')[1]=names[int(child(pin,'number')[1])-1]
cache[cache.index(src)]=sym;text=replace_node(text,old,inst);text=replace_node(text,oldcache,cache)
text=text.replace('E-paper driver and Qwiic sensor expansion','Test pads and Qwiic sensor expansion').replace('E-PAPER DRIVER AND QWIIC SENSOR EXPANSION','TEST PADS AND QWIIC SENSOR EXPANSION')
text=text.replace('E-PAPER: 8-pin driver board, 3.3V only. Fit R73/R74/R75/R76 for SPI.','J12: eight surface pads, 2.54mm pitch. No holes or fitted connector.\\n3V3 via R76; GPIO41/38/42 via R75/R73/R74; EXP P12/P13/P14.')
text=text.replace('CAN R71/R72 and SPI R73/R74 are mutually exclusive. No bare FPC connection.','CAN R71/R72 and test R73/R74 are mutually exclusive. Selection links default DNP.')
sch.write_text(text)
lib=K/f'libs/{LIB}.kicad_sym';standalone=deepcopy(sym);standalone[1]=SID
lib.write_text(lib.read_text().rstrip()[:-1]+'\n'+dump(standalone)+'\n)\n')
fp=f'''(footprint "{NAME}" (version 20260206) (generator "pcbnew") (layer "F.Cu")
 (descr "{desc}") (tags "test pads solder probe PCB copper")
 (property "Reference" "REF**" (at -6.2 0) (layer "F.SilkS") (effects (font (size 0.8 0.8) (thickness 0.12))))
 (property "Value" "{NAME}" (at 0 4) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))
 (attr exclude_from_pos_files exclude_from_bom)
 (fp_rect (start -4.8 -2.3) (end 4.8 2.3) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd"))
 (fp_text user "${{REFERENCE}}" (at 0 0) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))
 (fp_line (start -4.8 -1.27) (end -4.8 -2.3) (stroke (width 0.12) (type solid)) (layer "F.SilkS"))
 (fp_line (start -4.8 -2.3) (end -3.81 -2.3) (stroke (width 0.12) (type solid)) (layer "F.SilkS"))
'''
for i in range(1,9):
    x=-3.81+((i-1)//2)*2.54;y=-1.27 if i%2 else 1.27
    fp+=f' (pad "{i}" smd {"rect" if i==1 else "circle"} (at {x:g} {y:g}) (size 1.5 1.5) (layers "F.Cu" "F.Mask"))\n'
fp+=')\n';(K/f'libs/{LIB}.pretty/{NAME}.kicad_mod').write_text(fp)
pcb=K/'sailing_device_main.kicad_pcb';text=pcb.read_text();board=parse(text)
old=next(f for f in children(board,'footprint') if getprop(f,'Reference')=='J12')
fresh=parse(fp);new=[Atom('footprint'),LIB+':'+NAME]+[deepcopy(v) for v in old[2:] if isinstance(v,list) and v[0] in ['layer','uuid','at','property','path']]
for key,value in fields.items():
    if key!='Footprint':setprop(new,key,value)
ref=next(p for p in children(new,'property') if p[1]=='Reference');child(ref,'at')[1:]=[Atom('-6.2'),Atom('0'),Atom('0')]
child(child(ref,'effects'),'font')[:]=[Atom('font'),[Atom('size'),Atom('0.8'),Atom('0.8')],[Atom('thickness'),Atom('0.12')]]
for part in fresh[2:]:
    if not isinstance(part,list) or part[0] not in ['descr','tags','attr','fp_rect','fp_text','fp_line','pad']:continue
    part=deepcopy(part)
    if part[0]=='pad':
        prev=next(p for p in children(old,'pad') if p[1]==part[1]);part.extend([deepcopy(child(prev,'net')),deepcopy(child(prev,'uuid'))])
    else:
        if part[0].startswith('fp_'):part.append([Atom('uuid'),str(uuid.uuid4())])
    new.append(part)
# Signal labels belong to this board instance, not the generic reusable pad library.
for i,label in enumerate(names,1):
    x=-3.81+((i-1)//2)*2.54;y=-3.0 if i%2 else 3.0
    new.append(parse(f'(fp_text user "{label}" (at {x:g} {y:g}) (layer "F.SilkS") (effects (font (size 0.8 0.8) (thickness 0.12))) (uuid "{uuid.uuid4()}"))'))
text=replace_node(text,old,new);pcb.write_text(text)
(O/'change.json').write_text(json.dumps({'date':'2026-12-09','revision':'C8','reference':'J12','position_mm':[34.5,46],'side':'F','pitch_mm':2.54,'pad_mm':1.5,'courtyard_mm':[9.6,4.6],'holes':0,'paste':False,'fitted_connector':False,'pins':dict(enumerate(names,1)),'board_sha256':hashlib.sha256(pcb.read_bytes()).hexdigest()},ensure_ascii=False,indent=2)+'\n')
print('J12 surface pads applied. All eight nets and all other board objects retained.')
