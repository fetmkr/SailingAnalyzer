"""C13 board migration; start only from captured C12, no routing."""
from pathlib import Path
import sys
if (Path(__file__).resolve().parents[2]/"support/reports/review-c13/verification.json").exists():
    raise SystemExit("C13 migration already applied; do not overwrite subsequent manual edits.")
import uuid,xml.etree.ElementTree as E
from support_sexpr import *
import pcbnew as p
K=Path(__file__).resolve().parents[2];O=K/'support/reports/review-c13';B=O/'before'
def save(path,t):path.write_text('(\n'+'\n'.join(dump(x) for x in t)+'\n)\n')
r=parse((B/'sailing_device_main.kicad_pcb').read_text());old={getprop(f,'Reference'):f for f in children(r,'footprint')}
x=E.parse(O/'netlist.xml');cs={c.get('ref'):c for c in x.findall('.//components/comp')};nets={(v.get('ref'),v.get('pin')):n.get('name') for n in x.findall('.//nets/net') for v in n.findall('node')}
replaced={'U17','C53','C54','C67'}
r=[z for z in r if not(isinstance(z,list) and z[0]=='footprint' and getprop(z,'Reference') in replaced|{'L2'})]
for ref in sorted(replaced):
 c=cs[ref];lid=c.findtext('footprint');f=parse((K/'libs/sailing_device_reference.pretty'/(lid.split(':')[-1]+'.kicad_mod')).read_text());f[1]=lid
 setprop(f,'Reference',ref)
 for u in walk(f,'uuid'):u[1]=str(uuid.uuid4())
 if child(f,'uuid') is None:f.append([Atom('uuid'),child(old[ref],'uuid')[1]])
 else:child(f,'uuid')[1]=child(old[ref],'uuid')[1]
 f.append([Atom('at'),Atom('0'),Atom('0')]);r.append(f)
root=child(parse((K/'sailing_device_main.kicad_sch').read_text()),'uuid')[1]
for f in children(r,'footprint'):
 ref=getprop(f,'Reference');c=cs[ref];setprop(f,'Value',c.findtext('value'))
 path='/'+root+c.find('sheetpath').get('tstamps','/')+c.findtext('tstamps').split()[0]
 if child(f,'path'):child(f,'path')[1]=path
 else:f.append([Atom('path'),path])
 if ref in replaced:
  for key in ['MPN','Manufacturer','Datasheet','Selection_Status','Design_Note']:
   a=c.find(f"fields/field[@name='{key}']");val=a.text if a is not None else c.findtext(key.lower(),'')
   if val:setprop(f,key,val)
 for pad in children(f,'pad'):
  pad[:]=[z for z in pad if not(isinstance(z,list) and z[0]=='net')]
  net=nets.get((ref,str(pad[1])))
  if net:pad.append([Atom('net'),net])
child(child(r,'title_block'),'rev')[1]='C13'
for z in children(r,'gr_text'):z[1]=z[1].replace('C12','C13')
r.append(parse(r'(gr_text "C13 CAN LDO: tab4 + pin2 -> N2K_GND heat-spreading copper ONLY.\nLayout requirement: thetaJA <=79C/W at local Ta<=60C; unrouted thermal design still pending." (at 150 174) (layer "Dwgs.User") (effects (font (size 1 1) (thickness .15))))'))
path=K/'sailing_device_main.kicad_pcb';save(path,r)
b=p.LoadBoard(str(path));fps={f.GetReference():f for f in b.GetFootprints()}
for ref,x,y,a,side in [('U17',106,145.4,0,'B'),('C53',113,143.5,0,'B'),('C54',114,139.5,0,'B'),('C67',103.5,152.2,0,'F')]:
 f=fps[ref]
 if (f.GetLayer()==p.F_Cu)!=(side=='F'):f.Flip(f.GetPosition(),p.FLIP_DIRECTION_TOP_BOTTOM)
 f.SetPosition(p.VECTOR2I(p.FromMM(x),p.FromMM(y)));f.SetOrientationDegrees(a)
 for field in [f.Reference(),f.Value()]:field.SetTextSize(p.VECTOR2I(p.FromMM(.8),p.FromMM(.8)));field.SetTextThickness(p.FromMM(.12))
 f.Value().SetVisible(False)
 ry={'U17':150.1,'C53':141.6,'C54':137.9,'C67':154.5}[ref]
 f.Reference().SetPosition(p.VECTOR2I(p.FromMM(x),p.FromMM(ry)));f.Reference().SetTextAngle(p.EDA_ANGLE(0,p.DEGREES_T))
p.SaveBoard(str(path),b)
print('C13 PCB:',len(fps),'footprints;',len(list(b.GetTracks())),'tracks/vias')
