"""Place the complete NMEA power/bus island at the left edge; no routing."""
from pathlib import Path
import json,shutil,sys
import pcbnew as p
from support_sexpr import *
K=Path(__file__).resolve().parents[2];O=K/'support/reports/review-c11';path=K/'sailing_device_main.kicad_pcb'
base=O/'before-left-layout.kicad_pcb'
if not base.exists():shutil.copy2(path,base)
t=parse(base.read_text())
for z in children(t,'zone'):
 nm=child(z,'name')
 if nm and 'TMR functional' in nm[1]:
  points=[(118,145.5),(121.05,145.5),(121.05,162),(118,162)]
 else:
  points=[(100,130),(118,130),(118,137.5),(126,137.5),(126,145.5),(118,145.5),(118,138),(100,138)]
 child(child(z,'polygon'),'pts')[1:]=[parse(f'(xy {x} {y})') for x,y in points]
path.write_text('(\n'+'\n'.join(dump(x) for x in t)+'\n)\n')
b=p.LoadBoard(str(path));fp={f.GetReference():f for f in b.GetFootprints()}
def at(r,x,y,a=None,side=None):
 f=fp[r]
 if side and (f.GetLayer()==p.F_Cu)!=(side=='F'):f.Flip(f.GetPosition(),p.FLIP_DIRECTION_TOP_BOTTOM)
 f.SetPosition(p.VECTOR2I(p.FromMM(x),p.FromMM(y)))
 if a is not None:f.SetOrientationDegrees(a)
def move(rs,dx,dy):
 for r in rs:
  f=fp[r];at(r,p.ToMM(f.GetPosition().x)+dx,p.ToMM(f.GetPosition().y)+dy)
def seq(s,a,z):return [s+str(i) for i in range(a,z+1)]
# Host remains below BLE, shifted to provide a continuous left-hand bus isolation island.
move(['U1']+seq('C',1,4),10,0)
at('R1',139,128);at('R2',139,130)
# Move charger and 3.3 V support as functional clusters, keeping IC-relative passives.
move(['U8','L1']+seq('C',26,33)+seq('R',33,36),28,0)
move(['U7','C23','C24','C25','D8','D9','D10','D11','Q6','R27','R28','R29','D13'],28,0)
move(['U5','Q1','Q2','TP2','C17','C19','C20','C21','R15','R16','R19','R20','R21','R22'],28,0)
at('R22',162,123.5);at('TP2',155,143);at('Q6',151,145);at('R29',150,141);at('R21',156.75,140.5);at('Q2',161,136);at('C56',165.5,136)
# Bus side is left of the barrier; ISO1042 and TMR straddle it with host pins on the right.
for row in [
 ('U16',122,141,180,'F'),('C51',131,139,0,'F'),('R61',131,142,0,'F'),
 ('U20',112,154,0,'F'),('C67',105,151,90,'F'),('C68',132.5,148,0,'F'),('C69',132.5,146,0,'F'),
 ('U17',105,144,0,'B'),('D5',104,139,0,'B'),('D6',106,140,0,'F'),('D7',114,147,0,'F'),
 ('C53',115.8,150,90,'B'),('C54',114,139,0,'B'),('C52',113.5,139,0,'F'),('R63',114,140.5,0,'B'),('R62',115.8,146.6,0,'B'),('TP12',104,153,0,'B'),
 ('J8',107,158,180,'B'),('J2',138,158,0,'F'),('J6',148,158,0,'F'),('J5',142,156.5,180,'B'),
 ('J1',151,158,180,'B'),('J12',157,158,0,'F'),
 ('R71',129,124,0,'B'),('R72',129,126,0,'B'),('R73',129,128,0,'B'),('R74',129,130,0,'B'),('R75',129,132,0,'B'),('R76',129,134,0,'B'),('C61',132,145,0,'B'),('C62',132,147.5,0,'B')]:at(*row)
for d in b.GetDrawings():
 if isinstance(d,p.PCB_TEXT):
  s=d.GetText()
  if '| 100 x 62 mm' in s:d.SetText('C11 | 100 x 62 mm | 4 LAYERS | PLACEMENT ONLY')
  if s.startswith('BOTTOM:'):d.SetText('BOTTOM: NMEA / USB / QI / BATTERY / SD / QWIIC / BUTTONS');d.SetPosition(p.VECTOR2I(p.FromMM(150),p.FromMM(165)))
  if s.startswith('Antenna footprints'):d.SetPosition(p.VECTOR2I(p.FromMM(150),p.FromMM(168)))
p.SaveBoard(str(path),b)
pl={r:{'x':round(p.ToMM(f.GetPosition().x)-100,3),'y':round(p.ToMM(f.GetPosition().y)-100,3),'angle':f.GetOrientationDegrees(),'side':'F' if f.GetLayer()==p.F_Cu else 'B'} for r,f in fp.items()}
(O/'placement.json').write_text(json.dumps(pl,indent=2)+'\n')
print('NMEA left placement written; no routing')
