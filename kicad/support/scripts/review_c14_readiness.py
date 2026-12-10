"""One-time C14 USB ESD addition and scoped manufacturer-land DRC rules.

Read current CAD, back it up, preserve existing symbols, nets and placement.
Do not rerun after the C14 backup has been created.
"""
from pathlib import Path
from copy import deepcopy
import hashlib, json, shutil, subprocess, uuid, os
from support_sexpr import *

K = Path(__file__).resolve().parents[2]
O = K / 'support/reports/review-c14'
B = O / 'before'
files = [K/'sailing_device_main.kicad_sch', K/'sailing_device_main.kicad_pcb', K/'sailing_device_main.kicad_pro', *sorted((K/'sheets').glob('*.kicad_sch'))]
if B.exists():
    # Resume only the failed pre-save pass, never a later CAD revision.
    assert not (K/'sailing_device_main.kicad_dru').exists(), 'C14 already applied'
    assert all((B/p.relative_to(K)).read_bytes()==p.read_bytes() for p in files), 'CAD changed since backup'
    assert (B/'netlist.xml').read_bytes()==(K/'support/reports/main-netlist.xml').read_bytes()
else:
    B.mkdir(parents=True)
    for p in files:
        dst = B / p.relative_to(K); dst.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(p, dst)
    shutil.copy2(K/'support/reports/main-netlist.xml', B/'netlist.xml')
held = json.loads((K/'support/reports/review-c13/held-hashes.json').read_text())
(O/'held-hashes.json').write_text(json.dumps({p:hashlib.sha256((K.parent/p).read_bytes()).hexdigest() for p in held}, indent=2)+'\n')
(O/'library-hashes.json').write_text(json.dumps({str(p.relative_to(K)):hashlib.sha256(p.read_bytes()).hexdigest() for p in (K/'libs').rglob('*') if p.is_file()}, indent=2)+'\n')

def uid(): return str(uuid.uuid4())
def num(x): return Atom(str(round(float(x), 6)))
def save(p,t): p.write_text('(\n'+'\n'.join(dump(x) for x in t)+'\n)\n')
def at(v): return tuple(map(float, child(v,'at')[1:3]))

root = parse((K/'sailing_device_main.kicad_sch').read_text())
t = parse((K/'sheets/main_battery.kicad_sch').read_text())
ui = parse((K/'sheets/main_ui.kicad_sch').read_text())
lib = parse((K/'libs/sailing_device_reference.kicad_sym').read_text())
instpath = '/'+child(root,'uuid')[1]+'/'+child(t,'uuid')[1]

def clone_part(template, ref, x, y):
    s=deepcopy(template); ox,oy=at(s)
    for a in walk(s,'at'):
        a[1]=num(float(a[1])+x-ox); a[2]=num(float(a[2])+y-oy)
    for u in walk(s,'uuid'): u[1]=uid()
    setprop(s,'Reference',ref)
    ins=child(s,'instances')
    for p in walk(ins,'path'): p[1]=instpath
    for r in walk(ins,'reference'): r[1]=ref
    return s

u=clone_part(next(s for s in children(ui,'symbol') if getprop(s,'Reference')=='U4'),'U21',48.26,154.94)
setprop(u,'Manufacturer','STMicroelectronics')
setprop(u,'Selection_Status','C14 selected: USB service port ESD; manufacturer DS4260 Rev7.')
setprop(u,'Design_Note','IO1 pins1/6=USB_DM; IO2 pins3/4=USB_DP; pin5=VBUS_5V before D8; pin2=system GND. Place at J2, flow-through routing and short ground return.')
setprop(u,'Assembly_Variant','Common: athlete and coachboat')
c=clone_part(next(s for s in children(t,'symbol') if getprop(s,'Reference')=='C25'),'C70',86.36,154.94)
for key,val in {'Value':'100nF 50V X7R','Footprint':'sailing_device_reference:C_0603_1608Metric','MPN':'GRM188R71H104KA93D','Manufacturer':'Murata','Datasheet':'https://www.murata.com/en-us/products/productdetail?partno=GRM188R71H104KA93D','Design_Note':'C14 local VBUS decoupling next to U21. Project choice; 0603 Normal land.','Selection_Status':'C14 design selection; not purchased','Assembly_Variant':'Common: athlete and coachboat'}.items(): setprop(c,key,val)
t.extend([u,c])
cached=deepcopy(next(s for s in children(lib,'symbol') if s[1]=='USBLC6-2SC6'))
cached[1]='sailing_device_reference:USBLC6-2SC6'
child(t,'lib_symbols').append(cached)

def wire(a,b):
    if a==b:return
    t.append(parse(f'(wire (pts (xy {a[0]} {a[1]}) (xy {b[0]} {b[1]})) (stroke (width 0) (type default)) (uuid "{uid()}"))'))
def label(name,x,y,angle=0):
    t.append(parse(f'(global_label "{name}" (shape bidirectional) (at {x} {y} {angle}) (effects (font (size 1.016 1.016)) (justify {"left" if angle==0 else "right"})) (uuid "{uid()}"))'))
def junction(x,y):t.append(parse(f'(junction (at {x} {y}) (diameter 0) (color 0 0 0 0) (uuid "{uid()}"))'))
def pinxy(s,pin):
    name=child(s,'lib_id')[1].split(':')[-1]
    sym=next(z for z in children(lib,'symbol') if z[1]==name)
    p=next(z for z in walk(sym,'pin') if child(z,'number')[1]==str(pin))
    x,y=at(s);px,py=at(p);return (round(x+px,6),round(y-py,6))
for pin,name,x in [(1,'USB_DM',22.86),(3,'USB_DP',22.86),(6,'USB_DM',68.58),(4,'USB_DP',68.58)]:
    p=pinxy(u,pin); wire(p,(x,p[1]));label(name,x,p[1],180 if x<p[0] else 0)
uv=pinxy(u,5);ug=pinxy(u,2);ct=pinxy(c,1);cb=pinxy(c,2)
wire(uv,(uv[0],142.24));wire((uv[0],142.24),(ct[0],142.24));wire((ct[0],142.24),ct)
label('VBUS_5V',uv[0],142.24,180)
wire(ug,(ug[0],170.18));wire((ug[0],170.18),(cb[0],170.18));wire((cb[0],170.18),cb)
label('GND',ug[0],170.18,180)
note=json.dumps('USB ESD: U21 pin5 uses USB VBUS before D8.\nRoute D+/D- through U21 beside J2; short GND return.')
t.append(parse(f'(text {note} (at 12.7 174.625 0) (effects (font (size 1.016 1.016)) (justify left)) (uuid "{uid()}"))'))
child(child(t,'title_block'),'rev')[1]='C14'
child(child(root,'title_block'),'rev')[1]='C14'
save(K/'sheets/main_battery.kicad_sch',t);save(K/'sailing_device_main.kicad_sch',root)

rules='''(version 1)
# C14: manufacturer lands, unchanged copper geometry. Default remains 0.20mm.
# PAM8904EGPR DS41667 Rev4-2 p9: 0.4mm pitch, 0.25mm pad width.
(rule "PAM8904E internal pads 0.15mm"
  (condition "A.Type == 'Pad' && B.Type == 'Pad' && A.memberOfFootprint('U3') && B.memberOfFootprint('U3')")
  (constraint clearance (min 0.15mm)))
# TPS63070 RNM0015A manufacturer lands: adjacent power pads have 0.15mm gap.
(rule "TPS63070 internal pads 0.15mm"
  (condition "A.Type == 'Pad' && B.Type == 'Pad' && A.memberOfFootprint('U8') && B.memberOfFootprint('U8')")
  (constraint clearance (min 0.15mm)))
'''
assert not (K/'sailing_device_main.kicad_dru').exists()
(K/'sailing_device_main.kicad_dru').write_text(rules)

cli='/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli'
env=os.environ.copy();env['FONTCONFIG_FILE']='/private/tmp/sailing-support-fontconfig.xml'
subprocess.run([cli,'sch','export','netlist','--format','kicadxml','-o',str(O/'netlist.xml'),str(K/'sailing_device_main.kicad_sch')],env=env,check=True)
print('C14 schematic: U21 USBLC6-2SC6 + C70; existing library and pin assignments preserved.')
