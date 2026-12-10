from pathlib import Path
import copy,json,sys,xml.etree.ElementTree as ET,math
from support_sexpr import *
import pcbnew as p
K=Path(__file__).resolve().parents[2];B=K/'support/reports/unified-before/kicad';O=K/'support/reports/unified-staging';A=Atom
s=parse((B/'sailing_device_main.kicad_pcb').read_text());old={getprop(f,'Reference'):f for b in ['main','gnss'] for f in children(parse((B/f'sailing_device_{b}.kicad_pcb').read_text()),'footprint')}
s[:]=[z for z in s if not(isinstance(z,list) and (z[0] in ['footprint','zone','segment','via'] or z[0].startswith('gr_')))]
x=ET.parse(O/'netlist.xml').getroot();cs={c.get('ref'):c for c in x.findall('components/comp')};nets={(q.get('ref'),q.get('pin')):n.get('name') for n in x.findall('nets/net') for q in n.findall('node')}
rid=child(parse((O/'sailing_device_main.kicad_sch').read_text()),'uuid')[1]
for ref,c in cs.items():
 if ref not in old or ref=='AE1':continue
 f=copy.deepcopy(old[ref]);setprop(f,'Value',c.findtext('value',''))
 child(f,'path')[1]='/'+rid+c.find('sheetpath').get('tstamps','/')+c.findtext('tstamps')
 for pad in children(f,'pad'):
  pad[:]=[z for z in pad if not(isinstance(z,list) and z[0]=='net')]
  if (ref,str(pad[1])) in nets:pad.append([A('net'),nets[ref,str(pad[1])]])
 s.append(f)
(O/'sailing_device_main.kicad_pcb').write_text(dump(s)+'\n')
b=p.LoadBoard(str(O/'sailing_device_main.kicad_pcb'));fps={f.GetReference():f for f in b.GetFootprints()};mm=p.FromMM
def pt(x,y):return p.VECTOR2I(mm(x),mm(y))
def pos(f):return p.ToMM(f.GetPosition().x)-100,p.ToMM(f.GetPosition().y)-100
touched=set();groups={}
def setpos(r,x,y,angle=None,side=None,group=None):
 f=fps[r]
 if side and (f.GetLayer()==p.F_Cu)!=(side=='F'):f.Flip(f.GetPosition(),p.FLIP_DIRECTION_TOP_BOTTOM)
 f.SetPosition(pt(100+x,100+y))
 if angle is not None:f.SetOrientationDegrees(angle)
 touched.add(r)
 if group:groups[r]=group

def group(rs,oldc,newc,name,side=None):
 for r in rs:
  if r not in fps:continue
  assert r not in touched,r
  x,y=pos(fps[r]);setpos(r,newc[0]+x-oldc[0],newc[1]+y-oldc[1],side=side,group=name)
def seq(pre,a,z):return [pre+str(i) for i in range(a,z+1)]
group(['U1']+seq('C',1,4)+seq('R',1,2),(44,30),(22,39),'MCU / LoRa')
group(['U2','Y1','TP1']+seq('C',5,11)+seq('R',3,9),(12,10),(50,42.5),'IMU center')
group(['U3','BZ1']+seq('C',12,15)+seq('R',10,12),(16,48),(20,65),'Audio')
setpos('BZ1',16,70,group='Audio')
group(['U4','C16','C18','R13','R14','R17','R18'],(5,36),(82,26),'Buttons',side='B')
group(['U5','Q1','Q2','TP2','C17','C19','C20','C21','R15','R16','R19','R20','R21','R22'],(59,25),(47,70),'Battery ADC')
group(['U6','Q3','Q4','C22']+seq('R',23,26),(29,62),(25,77),'Cell protection',side='B')
group(['U8','L1']+seq('C',26,33)+seq('R',33,36),(35,58),(40,65),'3V3 converter',side='F')
group(['U15','C50','R48','R49','R60']+seq('R',54,59),(12,19),(76,43),'UI expander',side='B')
for i in range(4):
 setpos('R'+str(44+i),72+i*6,51,0,'F','UI LEDs');setpos('R'+str(50+i),72+i*6,53.5,0,'F','UI LEDs')
# Connector positions at edges, cable mouths face outward.
for r,x,y,a,sd,g in [('J1',4,43,90,'B','MCU service'),('J2',4,54,-90,'F','Internal USB'),('J3',96,14,90,'F','Buttons'),('J4',96,23,90,'F','Buttons'),('J5',7,79,180,'B','Battery input'),('J6',39,81,0,'F','Qi / solar input'),('J9',10,16,270,'F','SD'),('J12',96,42,90,'F','Display'),('J13',94,28,90,'B','Grove')]:setpos(r,x,y,a,sd,g)
# SD supply and pullups immediately inward of socket.
for r,x,y in [('C55',20,15),('C56',20,18),('R64',19,21),('R65',22,21),('R66',25,21),('R67',28,21),('R68',28,18)]:setpos(r,x,y,0,'F','SD')
# Charger and RAK19007 power selection are on the lower reverse side.
for r,x,y,a in [('U7',16,65,0),('C23',21,62,0),('C24',12,65,90),('C25',26,61,90),('D8',9,57,0),('D9',17,58,0),('D10',25,65,0),('D11',23,55,0),('Q6',31,66,0),('R27',16,68,0),('R28',12,68,0),('R29',31,62,0)]:setpos(r,x,y,a,'B','Charging / power selection')
# GNSS along top edge; physical antenna is deliberately unassigned.
for r,x,y,a in [('U10',48,20,180),('U11',66,18,0),('C35',62,18,0),('C36',70,18,0),('C37',54,29,0),('C38',50,29,90),('C39',47,29,90),('C40',44,29,90),('TP4',62,22,0),('TP5',66,22,0),('Q5',59,26,0),('R42',60,24,0),('TP6',56,28,0),('C47',49,9.2,90),('R43',52.7,8.8,90),('C48',56,11.4,90),('C49',52.7,11.4,90),('J14',62,8,0),('R81',59,11.4,0)]:setpos(r,x,y,a,'F','GNSS receiver / RF')
for i in range(3):
 y=11+i*7;setpos('U'+str(12+i),77,y,0,'F','GNSS IO');setpos('C'+str(41+2*i),73,y,90,'F','GNSS IO');setpos('C'+str(42+2*i),81,y,90,'F','GNSS IO');setpos('R'+str(39+i),77,y+3,0,'F','GNSS IO')
for r,x,y in [('TP7',84,11),('TP8',84,18),('TP9',84,25),('TP10',59,12),('TP11',59,15)]:setpos(r,x,y,group='GNSS IO',side='F')
# CAN: system side left of x=79; isolated domain right of x=87.
for r,x,y,a,sd in [('U16',83,66,0,'F'),('C51',75,64,180,'F'),('R61',75,68,0,'F'),('C52',91,65,0,'F'),('J8',96,64,-90,'B'),('D5',91,72,0,'B'),('D6',94,59,0,'F'),('D7',91,66,0,'B'),('R62',91,69,0,'B'),('U17',91,79,0,'F'),('C53',90,77,0,'B'),('C54',95,77,0,'B'),('R63',96,82,0,'B'),('TP12',96,70,0,'B')]:setpos(r,x,y,a,sd,'NMEA isolated CAN')
# Display options and recoverable Grove I2C close to their connector.
for i,r in enumerate(seq('R',71,76)):setpos(r,85+(i%2)*4,38+(i//2)*3,0,'F','Display options')
for r,x,y,a,sd in [('C61',90,48,0,'F'),('C62',94,48,0,'F'),('U18',78,28,0,'B'),('U19',80,34,0,'F'),('C63',81,29,0,'B'),('C64',88,29,0,'B'),('C65',76,34,90,'F'),('C66',91,35,0,'B'),('R77',84,30,0,'F'),('R78',87,30,0,'F'),('R79',85,34,0,'F'),('R80',84,35,0,'B'),('TP13',73,34,0,'F')]:setpos(r,x,y,a,sd,'Grove reset')
assert touched==set(fps),set(fps)-touched
# Local collision resolution never relocates a passive to another function zone.
def bounds(f):
 boxes=[g.GetBoundingBox() for g in f.GraphicalItems() if g.GetLayer() in [p.F_CrtYd,p.B_CrtYd]]
 if not boxes:boxes=[f.GetBoundingBox(False,False)]
 return tuple(p.ToMM(v)-100 for v in (min(x.GetLeft() for x in boxes),min(x.GetTop() for x in boxes),max(x.GetRight() for x in boxes),max(x.GetBottom() for x in boxes)))
def overlap(a,b,gap=.08):return a[0]<b[2]+gap and b[0]<a[2]+gap and a[1]<b[3]+gap and b[1]<a[3]+gap
fixed=[r for r in fps if not r.startswith(('R','C','TP'))];placed={r:bounds(fps[r]) for r in fixed}
for r in fixed:
 q=placed[r]
 if q[0]<0 or q[1]<0 or q[2]>100 or q[3]>85:print('FIXED OUTSIDE',r,q)
 for t in fixed:
  if r<t and fps[r].GetLayer()==fps[t].GetLayer() and overlap(q,placed[t]):print('FIXED COLLISION',r,t)
# PTH clearance on opposite side includes holes and lands.
pth=[]
for r,f in fps.items():
 for pad in f.Pads():
  if pad.GetAttribute() in [p.PAD_ATTRIB_PTH,p.PAD_ATTRIB_NPTH]:
   q=pad.GetBoundingBox();pth.append((r,tuple(p.ToMM(v)-100 for v in [q.GetLeft(),q.GetTop(),q.GetRight(),q.GetBottom()])))
offsets=sorted([(i*.25,j*.25) for i in range(-24,25) for j in range(-24,25)],key=lambda v:v[0]*v[0]+v[1]*v[1]);adjust=[]
for r in sorted(set(fps)-set(fixed),key=lambda r:(0 if r.startswith('C') else 1 if r.startswith('R') else 2,int(''.join(c for c in r if c.isdigit())))):
 f=fps[r];x,y=pos(f);bb=bounds(f)
 for dx,dy in offsets:
  q=[bb[0]+dx,bb[1]+dy,bb[2]+dx,bb[3]+dy]
  if q[0]<.25 or q[1]<.25 or q[2]>99.75 or q[3]>84.75:continue
  if any(fps[t].GetLayer()==f.GetLayer() and overlap(q,v) for t,v in placed.items()):continue
  if any(t!=r and overlap(q,v,.15) for t,v in pth):continue
  if overlap(q,[30,0,60,8]):continue
  if groups[r]!='IMU center' and overlap(q,[40,32.5,60,52.5]):continue
  if q[3]>55 and overlap(q,[79,55,87,85]):continue
  setpos(r,x+dx,y+dy);placed[r]=q
  if dx or dy:adjust.append([r,dx,dy])
  break
 else:raise RuntimeError(('No local position',r))
# Small references on fab layer prevent clutter; major refs are still visible in PCB editor.
for r,f in fps.items():
 t=f.Reference();t.SetTextSize(pt(.8,.8));t.SetTextThickness(mm(.12));t.SetTextAngle(p.EDA_ANGLE(0,p.DEGREES_T));t.SetLayer(p.F_Fab if f.GetLayer()==p.F_Cu else p.B_Fab);t.SetPosition(f.GetPosition())
 f.Value().SetVisible(False)
def line(a,c,layer,width=.1):
 d=p.PCB_SHAPE(b);d.SetShape(p.SHAPE_T_SEGMENT);d.SetStart(pt(100+a[0],100+a[1]));d.SetEnd(pt(100+c[0],100+c[1]));d.SetLayer(layer);d.SetWidth(mm(width));b.Add(d)
def box(x,y,X,Y,ly=p.Dwgs_User):
 for a,c in [((x,y),(X,y)),((X,y),(X,Y)),((X,Y),(x,Y)),((x,Y),(x,y))]:line(a,c,ly,.05 if ly==p.Edge_Cuts else .1)
def text(s,x,y,size=.8):
 t=p.PCB_TEXT(b);t.SetText(s);t.SetPosition(pt(100+x,100+y));t.SetLayer(p.Dwgs_User);t.SetTextSize(pt(size,size));t.SetTextThickness(mm(.12));b.Add(t)
box(0,0,100,85,p.Edge_Cuts);box(30,.4,60,8);text('CHIP ANTENNA / MATCHING RESERVE - MPN TBD',45,4,.6)
box(40,32.5,60,52.5);text('IMU CENTER / no noisy parts on reverse',50,54,.65)
for i in range(4):box(70.5+i*6,46.5,73.5+i*6,49.5);text('D'+str(i+1),72+i*6,48,.65)
z=p.ZONE(b);z.SetIsRuleArea(True);ls=p.LSET()
for ly in [p.F_Cu,p.In1_Cu,p.In2_Cu,p.B_Cu]:ls.AddLayer(ly)
z.SetLayerSet(ls);z.SetDoNotAllowTracks(True);z.SetDoNotAllowVias(True);z.SetDoNotAllowZoneFills(True);z.SetDoNotAllowPads(True);z.SetDoNotAllowFootprints(False)
poly=z.Outline();poly.NewOutline()
for x,y in [(79,55),(100,55),(100,56),(87,56),(87,85),(79,85)]:poly.Append(mm(100+x),mm(100+y))
b.Add(z)
text('C1 | SINGLE PCB | 100 x 85 mm TEMPORARY | 4 LAYERS | UNROUTED',50,-4,1)
text('L1 signals / L2 continuous GND / L3 power + RF GND / L4 signals',50,89,.8)
text('Qi coil + receiver + 18650 OFF BOARD below enclosure. Do not stack below IMU without testing.',50,92,.65)
text('Antenna MPN/keepout, active bias, coach main power, enclosure and EMC remain pending.',50,95,.65)
b.GetTitleBlock().SetTitle('Sailing device - unified placement, unrouted');b.GetTitleBlock().SetRevision('C1');b.GetTitleBlock().SetDate('2026-12-08');b.GetTitleBlock().SetComment(0,'100 x 85 mm temporary / GNSS integrated / no pogo')
b.GetDesignSettings().SetAuxOrigin(pt(100,185));b.GetDesignSettings().SetGridOrigin(pt(100,100));p.SaveBoard(str(O/'sailing_device_main.kicad_pcb'),b)
coll=[]
for r in fps:
 for t in fps:
  if r<t and fps[r].GetLayer()==fps[t].GetLayer() and overlap(bounds(fps[r]),bounds(fps[t]),0):coll.append([r,t])
report={'outline_mm':[100,85],'layers':4,'footprints':len(fps),'tracks':len(list(b.GetTracks())),'filled_copper_zones':sum(not z.GetIsRuleArea() for z in b.Zones()),'courtyard_collisions':coll,'adjustments':adjust,'placements':[{'ref':r,'value':f.GetValue(),'x':round(pos(f)[0],3),'y':round(pos(f)[1],3),'rotation':f.GetOrientationDegrees(),'side':'F' if f.GetLayer()==p.F_Cu else 'B','group':groups[r],'bounds':bounds(f)} for r,f in sorted(fps.items())]}
(O/'placement.json').write_text(json.dumps(report,indent=2));print({k:v for k,v in report.items() if k not in ['placements','adjustments']})
