from review_c10_helpers import *
import pcbnew as p
base=O/'before-sketch.kicad_pcb';t=parse(base.read_text())
# Move the bus-side isolation reservation with CAN to the lower-left/centre.
for z in children(t,'zone'):
 name=child(z,'name');nm=name[1] if name else ''
 if 'TMR functional' in nm:
  child(child(z,'polygon'),'pts')[1:]=[parse(f'(xy {x} {y})') for x,y in [(142.45,145),(145.5,145),(145.5,154),(142,154),(142,162),(139,162),(139,154),(142.45,154)]]
 elif not nm or 'NMEA' in nm or 'CAN' in nm:
  child(child(z,'polygon'),'pts')[1:]=[parse(f'(xy {x} {y})') for x,y in [(136,122),(158,122),(158,130),(144,130),(144,145),(136,145)]]
path=K/'sailing_device_main.kicad_pcb';save(path,t);board=p.LoadBoard(str(path));fps={f.GetReference():f for f in board.GetFootprints()}
def pos(f):return p.ToMM(f.GetPosition().x),p.ToMM(f.GetPosition().y)
def setpos(ref,x,y,deg=None,side=None):
 f=fps[ref]
 if side and (f.GetLayer()==p.F_Cu)!=(side=='F'):f.Flip(f.GetPosition(),p.FLIP_DIRECTION_TOP_BOTTOM)
 f.SetPosition(p.VECTOR2I(p.FromMM(x),p.FromMM(y)))
 if deg is not None:f.SetOrientationDegrees(deg)
def move(refs,dx,dy):
 for ref in refs:
  x,y=pos(fps[ref]);setpos(ref,x+dx,y+dy)
def seq(p,a,b):return [p+str(i) for i in range(a,b+1)]
move(['U8','L1']+seq('C',26,33)+seq('R',33,36),-20,19)
move(['U5','Q1','Q2','TP2','C17','C19','C20','C21','R15','R16','R19','R20','R21','R22'],-5,0)
move(['U3']+seq('C',12,15)+seq('R',10,12),37,10)
setpos('BZ1',180,148,0,'F')
move(['J9','C55','C56']+seq('R',64,68),40,15)
for row in [
 ('U7',112,142,0,'B'),('C23',108,138,0,'B'),('C24',116,142,90,'B'),('C25',119,138,90,'B'),('D8',105,134,0,'B'),('D9',111,134,0,'B'),('D10',117,134,0,'B'),('D11',112,130,0,'B'),('Q6',123,141,0,'B'),('R27',109,146,0,'B'),('R28',112,146,0,'B'),('R29',123,137,0,'B'),('D13',118,148,0,'B'),
 ('U16',140,135,0,'F'),('C51',132,130.75,180,'F'),('R61',132,139.25,0,'F'),('C52',149,137,0,'F'),('U17',151,142,180,'B'),('U20',151.5,153,180,'F'),('D5',159,134,90,'B'),('D6',150,132,0,'F'),('D7',155,139.5,0,'F'),('C53',158.8,140,0,'B'),('C54',151,131,0,'B'),('R63',155,133,0,'B'),('R62',148,132,0,'B'),('TP12',155,132,0,'F'),('C67',156,153,90,'F'),('C68',127,152.7,0,'F'),('C69',127,150.5,0,'F'),
 ('J2',106,158,0,'F'),('J6',116,158,0,'F'),('J5',110,156.5,180,'B'),('J8',148,158,180,'B'),('J1',128,158,180,'B'),('J12',126,158,0,'F'),('J3',182.5,158,180,'B'),('J4',192.5,158,180,'B'),('J13',174.5,158,180,'B')]:setpos(*row)
for row in [('J9',163,151.5,180,'B'),('C14',191,143,90,'B'),('TP2',132,142.5,0,'B'),('R71',124,148,0,'B'),('R72',128,148,0,'B'),('R73',132,148,0,'B'),('R74',124,151,0,'B'),('R75',128,151,0,'B'),('R76',132,151,0,'B'),('C61',130,145,0,'B'),('C62',133,145,0,'B')]:setpos(*row)
move(['U4','R13','R14','R17','R18','C16','C18'],36,1)
for row in [('C30',114,152,0,'F'),('C55',163,139,0,'B'),('C56',163,136,0,'B'),('R64',160,142,0,'B'),('R65',164,142,0,'B'),('R66',167,132,0,'B'),('R67',168,134,0,'B'),('R68',163,132,0,'B')]:setpos(*row)
for row in [('U4',190,127,0,'B'),('R14',186,127,0,'B'),('R18',186,130,0,'B'),('C16',182,127.5,0,'B'),('C18',182,130,0,'B'),('R13',179,127.5,0,'B'),('R17',179,130,0,'B')]:setpos(*row)
# Keep Qwiic switch in its original lower right region; it is now next to the relocated connector.
for item in board.GetDrawings():
 if isinstance(item,p.PCB_TEXT):
  text=item.GetText()
  if 'NMEA' in text and item.GetPosition().x>p.FromMM(170):item.SetPosition(p.VECTOR2I(p.FromMM(146),p.FromMM(127)))
p.SaveBoard(str(path),board)
placement={r:{'x':round(pos(f)[0]-100,3),'y':round(pos(f)[1]-100,3),'angle':f.GetOrientationDegrees(),'side':'F' if f.GetLayer()==p.F_Cu else 'B'} for r,f in fps.items()}
(O/'placement.json').write_text(json.dumps(placement,indent=2)+'\n')
print('User sketch: power/CAN/SD/buzzer lower row; top BNO/GNSS/MCU maintained')
