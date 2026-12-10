"""C9 approved edits only: readable buttons, active-high LEDs, protected pack.

Preserve references/UUIDs and all unrelated design. Run from the saved C8 snapshot.
"""
from pathlib import Path
from copy import deepcopy
import math, json, shutil, uuid, xml.etree.ElementTree as ET
from support_sexpr import *

K=Path(__file__).resolve().parents[2]; ROOT=K.parent
O=K/'support/reports/review-c9'; B=O/'before'
REMOVED={'U6','Q3','Q4','R23','R24','R25','R26','C22','R50','R51','R52','R53'}
if not B.exists():
    files=[K/'sailing_device_main.kicad_pcb',K/'sailing_device_main.kicad_sch',
           *sorted((K/'sheets').glob('*.kicad_sch')),
           K/'support/reports/main-netlist.xml',K/'support/reports/main-erc.json',
           K/'support/reports/parts-list/pl-data.json',K/'support/reports/module-pinmap.json',
           K/'support/reports/connector-pinmap.json',
           *sorted((ROOT/'outputs/01a24af4-7313-7d73-ad4b-991217d8d4cc').glob('*.xlsx'))]
    for p in files:
        dst=B/p.relative_to(ROOT);dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dst)

def uid(): return str(uuid.uuid4())
def n(v): return Atom(f'{v:.5f}'.rstrip('0').rstrip('.') if v else '0')
def save(p,t): p.write_text('(\n'+'\n'.join(dump(x) for x in t)+'\n)\n')
def endpoints(p):
    t=ET.parse(p)
    return {(a.get('ref'),a.get('pin')):net.get('name') for net in t.findall('.//nets/net') for a in net.findall('node')}
oldnets=endpoints(B/'kicad/support/reports/main-netlist.xml')

class Page:
    def __init__(self,name):
        self.path=K/'sheets'/name
        self.old=parse((B/'kicad/sheets'/name).read_text())
        self.parts={getprop(s,'Reference'):deepcopy(s) for s in children(self.old,'symbol')}
        self.lib={s[1]:s for s in children(child(self.old,'lib_symbols'),'symbol')}
        self.t=[deepcopy(s) for s in self.old if not isinstance(s,list) or s[0] not in ['symbol','wire','global_label','label','junction','no_connect','text','polyline']]
        self.placed={};self.used=set()
    def add(self,s):self.t.append(parse(s))
    def part(self,ref,x,y,angle=None):
        s=deepcopy(self.parts[ref]);at=child(s,'at');dx=x-float(at[1]);dy=y-float(at[2]);a=int(at[3]) if angle is None else angle
        at[1:]=[n(x),n(y),n(a)]
        for p in children(s,'property'):
            z=child(p,'at');z[1]=n(float(z[1])+dx);z[2]=n(float(z[2])+dy)
        if ref.startswith(('R','C','D')):
            vertical=ref.startswith(('R','C')) and a in [0,180]
            for key,offset in [('Reference',-1.27),('Value',1.27)]:
                p=next(p for p in children(s,'property') if p[1]==key)
                child(p,'at')[1:]=[n(x+3.81 if vertical else x),n(y+offset if vertical else y-3.81+offset),n(a if ref.startswith(('R','C')) else 0)]
                ef=child(p,'effects');ef[:]=[Atom('effects'),[Atom('font'),[Atom('size'),n(1.016),n(1.016)]]]+([[Atom('justify'),Atom('left')]] if vertical else [])
        self.t.append(s);self.placed[ref]=s
        return s
    def pt(self,ref,pin):
        s=self.placed[ref];lib=self.lib[child(s,'lib_id')[1]]
        p=next(p for p in walk(lib,'pin') if child(p,'number')[1]==str(pin));x,y,a=map(float,child(s,'at')[1:]);px,py,pa=map(float,child(p,'at')[1:]);c=round(math.cos(math.radians(a)));ss=round(math.sin(math.radians(a)))
        return (round(x+px*c-py*ss,5),round(y-px*ss-py*c,5))
    def wire(self,*points):
        for a,b in zip(points,points[1:]):
            if a==b:continue
            assert a[0]==b[0] or a[1]==b[1],(a,b)
            self.add(f'(wire (pts (xy {a[0]} {a[1]}) (xy {b[0]} {b[1]})) (stroke (width 0) (type default)) (uuid "{uid()}"))')
    def label(self,name,p,global_=False,angle=0):
        if name.startswith('/'):name=name.rsplit('/',1)[-1]
        typ='global_label' if global_ else 'label'
        self.add(f'({typ} {json.dumps(name)} {"(shape passive)" if global_ else ""} (at {p[0]} {p[1]} {angle}) (effects (font (size 1.016 1.016)) (justify {"right" if angle==180 else "left"}{"" if global_ else " bottom"})) (uuid "{uid()}"))')
    def stub(self,ref,pin,name=None,global_=True,direction=None,length=5.08):
        p=self.pt(ref,pin)
        s=self.placed[ref];lib=self.lib[child(s,'lib_id')[1]];lp=next(q for q in walk(lib,'pin') if child(q,'number')[1]==str(pin))
        a=(float(child(lp,'at')[3])+float(child(s,'at')[3]))%360
        if direction is not None:a=direction
        q=(round(p[0]-length*math.cos(math.radians(a)),5),round(p[1]+length*math.sin(math.radians(a)),5))
        self.wire(p,q);self.label(name or oldnets[ref,str(pin)],q,global_,180 if a==0 else 0)
    def join(self,p):self.add(f'(junction (at {p[0]} {p[1]}) (diameter 0) (color 0 0 0 0) (uuid "{uid()}"))')
    def text(self,s,x,y,size=1.27):self.add(f'(text {json.dumps(s)} (at {x} {y} 0) (effects (font (size {size} {size})) (justify left)) (uuid "{uid()}"))')
    def save(self):
        title=child(self.t,'title_block');child(title,'date')[1]='2026-12-09';child(title,'rev')[1]='C9'
        save(self.path,self.t)

p=Page('main_ui.kicad_sch')
p.text('BUTTONS AND LEDS - DIRECT CONNECTIONS',12.7,13.97,1.524)
p.part('U15',63.5,76.2)
# Four active-high LED paths: output -> one series resistor -> anode; cathode -> GND.
for i,y in enumerate([25.4,34.29,43.18,52.07]):
    r=f'R{44+i}';d=f'D{i+1}';pin=4+i
    s=p.part(r,127,y,90);setprop(s,'Value','1k');setprop(s,'Design_Note','Active-high LED series resistor; final current/brightness follows LED MPN selection.')
    ds=p.part(d,147.32,y,180)
    dp=next(z for z in children(ds,'property') if z[1]=='Value');child(dp,'effects').append([Atom('hide'),Atom('yes')])
    a=p.pt('U15',pin);x=93.98+i*2.54
    p.wire(a,(x,a[1]),(x,y),p.pt(r,1));p.label(f'LED{i+1}_ON',(x,y),False)
    p.wire(p.pt(r,2),p.pt(d,2));p.stub(d,1,'GND',True)
# Buttons are adjacent and wired through the shared ESD package and two RC filters.
p.part('U4',209.55,86.36)
for key,y in [('Reference',64.77),('Value',67.31)]:
    z=next(z for z in children(p.placed['U4'],'property') if z[1]==key);child(z,'at')[1:]=[n(209.55),n(y),n(0)]
p.stub('U4',5,'+3V3',True);p.stub('U4',2,'GND',True)
for i,y in enumerate([81.28,127]):
    j=f'J{3+i}';r=f'R{14+4*i}';pu=f'R{13+4*i}';c=f'C{16+2*i}'
    p.part(j,270.51,y+5.08,0)
    # Hide long part number beside the connector; it remains in properties/BOM.
    sv=p.placed[j];vp=next(z for z in children(sv,'property') if z[1]=='Value');child(vp,'effects').append([Atom('hide'),Atom('yes')])
    rp=next(z for z in children(sv,'property') if z[1]=='Reference');child(rp,'at')[1:]=[n(262.89),n(y-6.35),n(0)]
    p.text('BUTTON '+str(i+1)+' / NO',254,y+18,1.016)
    p.part(r,177.8,y,270);p.part(pu,154.94,y-12.7,0);p.part(c,154.94,y+10.16,0)
    pinin=6 if i==0 else 4;pinout=1 if i==0 else 3
    if i==0:
        p.wire(p.pt(j,1),p.pt('U4',pinin));p.wire(p.pt('U4',pinout),p.pt(r,1))
    else:
        a=p.pt('U4',pinin);p.wire(a,(232.41,a[1]),(232.41,y),p.pt(j,1))
        a=p.pt('U4',pinout);p.wire(a,(187.96,a[1]),(187.96,y),p.pt(r,1))
    # Connector ground branches stop above the second button trace.
    a=p.pt(j,2);p.wire(a,(247.65,a[1]),(247.65,a[1]+5.08));p.label('GND',(247.65,a[1]+5.08),True)
    node=(154.94,y);p.wire(p.pt(r,2),node);p.wire(p.pt(pu,2),node,p.pt(c,1));p.join(node)
    p.stub(pu,1,'+3V3',True);p.stub(c,2,'GND',True)
    a=p.pt('U15',8+i);x=110.49-i*2.54;p.wire(a,(x,a[1]),(x,y),node)
    p.wire((118.11,y),(118.11,y-3.81));p.join((118.11,y))
    p.label('PANEL_BUTTON_N' if i==0 else 'PANEL_BUTTON2_N',(118.11,y-3.81),True)
    p.label('BUTTON_CABLE' if i==0 else 'BUTTON2_CABLE',(235,y),False)
    p.label('BUTTON_CABLE' if i==0 else 'BUTTON2_CABLE',(183.5,y),False)
    child(child(p.t[-1],'effects'),'font')[1]=[Atom('size'),n(.762),n(.762)]
# Power, bus, interrupt and the other expander outputs retain their original nets.
for pin in [1,2,3,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24]:p.stub('U15',pin)
p.part('C50',74.93,31.75,0);p.stub('C50',1);p.stub('C50',2)
for r,x in [('R48',20.32),('R49',35.56)]:
    p.part(r,x,29.21,0);p.stub(r,1);p.stub(r,2)
p.part('R60',20.32,80.01,0);p.stub('R60',1);p.stub('R60',2)
p.text('CONTROL DEFAULTS',12.7,139.7,1.27)
for i in range(6):
    r=f'R{54+i}';p.part(r,30.48+i*35.56,153.67,0);p.stub(r,1);p.stub(r,2)
p.text('LED: HIGH = ON, LOW = OFF. Write output latch LOW before enabling P00-P03 outputs.\nButtons: P04/P05 active LOW -> INT -> ESP32 GPIO2. Keep U15 powered for sleep wake.',12.7,177.8,1.016)
p.save()

# Remove only the former bare-cell protection block, retaining the charger/power path.
path=K/'sheets/main_battery.kicad_sch';t=parse((B/'kicad/sheets/main_battery.kicad_sch').read_text())
def obsolete(z):
    if not isinstance(z,list):return False
    if z[0]=='symbol':return getprop(z,'Reference') in REMOVED|{'#FLG503','#FLG501','#PWR0701','#PWR0702','#PWR0703'}
    if z[0] not in ['wire','junction','global_label','label','no_connect']:return False
    pts=child(z,'pts')[1:] if z[0]=='wire' else [child(z,'at')]
    xy=[tuple(map(float,q[1:3])) for q in pts]
    if all(x==92.71 and 70<=y<=76 for x,y in xy):return True
    if not all(x<161 and y>=80 for x,y in xy):return False
    # Preserve two independent charger/output capacitor branches and charge-input label.
    if all(x in [133.35,149.86] and 104<=y<=125 for x,y in xy):return False
    if xy==[(154.94,106.68)]:return False
    return True
t=[z for z in t if not obsolete(z)]
for z in children(t,'global_label'):
    if z[1]=='CELL_MINUS':z[1]='GND'
for z in children(t,'symbol'):
    if getprop(z,'Reference')=='BT1':
        setprop(z,'Value','18650 1S1P PROTECTED');setprop(z,'Design_Note','User requires KC-certified protected 18650; pack PCM is off board. J5 pin2 is system GND. Cell model/capacity not selected.')
for z in children(t,'text'):
    if 'BATTERY PROTECTION AND CHARGING' in z[1]:z[1]='PROTECTED BATTERY AND TP4054 CHARGING'
    if 'CELL_MINUS is isolated' in z[1]:z[1]='18650 1S1P WITH BUILT-IN PCM, OFF BOARD. J5: 1=PACK+, 2=GND.\nNo on-board BQ29700 or cell-protection FETs. TP4054 charger retained.\nUSB + regulated Qi/solar input as before. NMEA isolated-5V OR-ing is pending design.'
title=child(t,'title_block');child(title,'date')[1]='2026-12-09';child(title,'rev')[1]='C9';child(title,'title')[1]='Protected battery and charging'
note_text='Protected pack connects directly to J5.\nBattery ADC switch/buffer is unchanged.\nDeleted: U6, Q3/Q4, R23-R26, C22.'
note=f'(text {json.dumps(note_text)} (at 20.32 101.6 0) (effects (font (size 1.27 1.27)) (justify left)) (uuid "{uid()}"))'
t.append(parse(note));save(path,t)

# PCB has no routing. Remove the same 12 footprints, retain every other placement.
path=K/'sailing_device_main.kicad_pcb';t=parse((B/'kicad/sailing_device_main.kicad_pcb').read_text())
t=[z for z in t if not (isinstance(z,list) and z[0]=='footprint' and getprop(z,'Reference') in REMOVED)]
child(child(t,'title_block'),'rev')[1]='C9'
for f in children(t,'footprint'):
    if getprop(f,'Reference') in {f'R{i}' for i in range(44,48)}:
        setprop(f,'Value','1k');setprop(f,'Design_Note','Active-high LED series resistor; final current/brightness follows LED MPN selection.')
save(path,t)
(O/'change.json').write_text(json.dumps({'date':'2026-12-09','revision':'C9','removed':sorted(REMOVED),'implemented':['button schematic direct wiring','four active-high LEDs, one resistor each','off-board protected battery; no duplicate board PCM'],'pending_review_only':['NMEA isolated main supply and 3-source diode OR','I2C recovery simplification','UART/I2C-capable translator'],'unchanged':['ADC buffer and FETs','GNSS TPS7A2018','AXC translators','Qwiic recovery','existing GPIO assignment','PCB outline, stackup, placement of remaining parts; no routing']},ensure_ascii=False,indent=2)+'\n')
print('C9 edits applied. Export netlist next, then synchronize PCB pad nets.')
