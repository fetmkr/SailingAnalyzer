"""One-time C5 -> C6 migration. Retain all nets and all other board objects."""
from pathlib import Path
from copy import deepcopy
import shutil, json, hashlib
from support_sexpr import *

K=Path(__file__).resolve().parents[2]
O=K/'support/reports/j1-service-pads'; B=O/'before'
name='ServicePads_2x03_P2.54mm_D1.5mm'; sid='ServicePads_6'
lid='sailing_device_reference:'+sid; fid='sailing_device_reference:'+name
sch=K/'sailing_device_main.kicad_sch'; pcb=K/'sailing_device_main.kicad_pcb'
lib=K/'libs/sailing_device_reference.kicad_sym'
assert not B.exists(), 'Migration already started; do not overwrite backups'
for p in [sch,pcb,lib,K/'support/reports/main-netlist.xml',K/'support/reports/main-erc.json',K/'support/reports/qwiic/drc.json']:
 q=B/p.relative_to(K);q.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,q)
description='Six exposed PCB service pads, 2x3 at 2.54mm pitch; no fitted connector or mating part.'
note='1=3V3,2=GND,3=MCU_TX43,4=MCU_RX44,5=BOOT_N,6=RESET_N. UART shared with GNSS. Internal probe/solder access only; no fitted part.'
fields={'Value':'SERVICE_PADS_6','Footprint':fid,'Datasheet':'','Description':description,'MPN':'','Manufacturer':'','Mating_Part':'','Design_Note':note,'Selection_Status':'PCB copper only; excluded from BOM and assembly positions'}
t=parse(sch.read_text()); s=next(s for s in children(t,'symbol') if getprop(s,'Reference')=='J1'); old=deepcopy(s)
oldid=child(s,'lib_id')[1]; child(s,'lib_id')[1]=lid;child(s,'in_bom')[1]=Atom('no')
for k,v in fields.items():setprop(s,k,v)
cache=child(t,'lib_symbols'); orig=next(s for s in children(cache,'symbol') if s[1]==oldid); symbol=deepcopy(orig);symbol[1]=lid
for sub in children(symbol,'symbol'):sub[1]=sub[1].replace(oldid.split(':')[-1],sid)
child(symbol,'in_bom')[1]=Atom('no')
for k,v in fields.items():setprop(symbol,k,v)
setprop(symbol,'Value',sid);setprop(symbol,'ki_keywords','service test pad PCB copper no connector');setprop(symbol,'ki_fp_filters','ServicePads_2x03_P2.54mm_D1.5mm')
names=['3V3','GND','TX43','RX44','BOOT_N','RESET_N']
for p in walk(symbol,'pin'):child(p,'name')[1]=names[int(child(p,'number')[1])-1]
# Replace only J1 and its cache in the original serialization; retain wires and unrelated objects exactly.
def replace_node(text,old,new):
 # Token-aware scan locates exact equivalent subexpressions without changing unrelated formatting.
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
   if depth==1 and start is not None:
    if parse(text[start:i+1])==old:return text[:start]+dump(new)+text[i+1:]
 raise AssertionError('Node not found')
txt=sch.read_text();txt=replace_node(txt,old,s)
oldcache=parse(sch.read_text()); oldcache=child(oldcache,'lib_symbols');cache[cache.index(orig)]=symbol
txt=replace_node(txt,oldcache,cache);sch.write_text(txt)
library=parse(lib.read_text());standalone=deepcopy(symbol);standalone[1]=sid;library.append(standalone)
lib.write_text(lib.read_text().rstrip()[:-1]+'\n'+dump(standalone)+'\n)\n')

footprint=f'''(footprint "{name}" (version 20260206) (generator "pcbnew") (layer "F.Cu")
 (descr "{description}") (tags "service test pads PCB no connector")
 (property "Reference" "REF**" (at 0 -3.25) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))
 (property "Value" "{name}" (at 0 3.5) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))
 (attr exclude_from_pos_files exclude_from_bom)
 (fp_rect (start -3.55 -2.3) (end 3.55 2.3) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd"))
 (fp_text user "${{REFERENCE}}" (at 0 0) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))
 (fp_line (start -3.55 -1.27) (end -3.55 -2.3) (stroke (width 0.12) (type solid)) (layer "F.SilkS"))
 (fp_line (start -3.55 -2.3) (end -2.54 -2.3) (stroke (width 0.12) (type solid)) (layer "F.SilkS"))
'''
for i in range(1,7):
 x=-2.54+((i-1)//2)*2.54;y=-1.27 if i%2 else 1.27
 footprint+=f' (pad "{i}" smd {"rect" if i==1 else "circle"} (at {x} {y}) (size 1.5 1.5) (layers "F.Cu" "F.Mask"))\n'
footprint+=')\n';(K/'libs/sailing_device_reference.pretty'/f'{name}.kicad_mod').write_text(footprint)
# Backside array, same origin and rotation as old J1. Flip Y as KiCad does for F->B.
board=parse(pcb.read_text());f=next(f for f in children(board,'footprint') if getprop(f,'Reference')=='J1');prev=deepcopy(f);fresh=parse(footprint)
f[:]=[Atom('footprint'),fid]+[deepcopy(v) for v in prev[2:] if isinstance(v,list) and v[0] in ['layer','uuid','at','property','path']]
for k,v in fields.items():
 if k!='Footprint':setprop(f,k,v)
ref=next(p for p in children(f,'property') if p[1]=='Reference');child(ref,'at')[1:]=[Atom('0'),Atom('3.25'),Atom('0')];child(ref,'layer')[1]='B.SilkS'
child(child(ref,'effects'),'font')[1]=[Atom('size'),Atom('0.8'),Atom('0.8')]
for q in fresh[2:]:
 if not isinstance(q,list) or q[0] not in ['attr','fp_rect','fp_text','fp_line','pad']:continue
 q=deepcopy(q)
 for sub in [q,*list(walk(q,'layer')),*list(walk(q,'layers'))]:
  if sub[0] in ['layer','layers']:
   for i in range(1,len(sub)):sub[i]=str(sub[i]).replace('F.','B.')
 for sub in [*walk(q,'at'),*walk(q,'start'),*walk(q,'end')]:sub[2]=Atom(str(-float(sub[2])))
 if q[0]=='fp_text':child(q,'effects').append([Atom('justify'),Atom('mirror')])
 if q[0]=='pad':
  child(q,'at').append(Atom('180'));op=next(p for p in children(prev,'pad') if p[1]==q[1]);q.extend([deepcopy(child(op,'net')),deepcopy(child(op,'uuid'))])
 f.append(q)
pcb.write_text(replace_node(pcb.read_text(),prev,f))
(O/'change.json').write_text(json.dumps({'revision':'C6','physical_connectors_before':11,'physical_connectors_after':10,'service_pad_group':'J1','courtyard_mm':[7.1,4.6],'position_mm':[37,46],'side':'B','pins':dict(enumerate(names,1)),'board_sha256':hashlib.sha256(pcb.read_bytes()).hexdigest()},indent=2)+'\n')
print('C6 J1 service pads applied; all other board objects untouched.')
