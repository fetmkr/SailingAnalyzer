"""Power/CAN review: readable source flow, 10-18V input component ratings."""
from pathlib import Path
from copy import deepcopy
import json, uuid, math, shutil, hashlib
from support_sexpr import *

K=Path(__file__).resolve().parents[2]; O=K/'support/reports/review-c11'; B=O/'before'
O.mkdir(exist_ok=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
if not (O/'manifest.json').exists():
    paths=[K/'sailing_device_main.kicad_sch',K/'sailing_device_main.kicad_pcb',K/'sailing_device_main.kicad_pro',*K.glob('sheets/*.kicad_sch'),K/'support/reports/main-netlist.xml',K/'support/reports/main-erc.json',K/'support/preview/main-circuits.pdf']
    for p in paths:
        dest=B/p.relative_to(K);dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dest)
    held=[*K.parent.glob('outputs/01a24af4-7313-7d73-ad4b-991217d8d4cc/*.xlsx'),*K.glob('support/docs/diagrams/*'),*K.glob('libs/**/*')]
    (O/'manifest.json').write_text(json.dumps({'before':{str(p.relative_to(K)):sha(p) for p in paths},'held':{str(p):sha(p) for p in held if p.is_file()}},ensure_ascii=False,indent=2)+'\n')
def uid():return str(uuid.uuid4())
def n(x):return Atom(f'{x:.5f}'.rstrip('0').rstrip('.') if x else '0')
def save(p,t):p.write_text('(\n'+'\n'.join(dump(x) for x in t)+'\n)\n')
class Page:
    def __init__(self,name):
        self.name=name;self.path=K/'sheets'/name;self.old=parse((B/'sheets'/name).read_text())
        self.parts={getprop(x,'Reference'):x for x in children(self.old,'symbol')}
        self.lib={s[1]:s for s in children(child(self.old,'lib_symbols'),'symbol')}
        self.t=[deepcopy(s) for s in self.old if not isinstance(s,list) or s[0] not in ['symbol','wire','global_label','label','junction','no_connect','text','polyline']]
        self.placed={}
    def add(self,s):self.t.append(parse(s))
    def importpart(self,source,ref):
        s=deepcopy(source.parts[ref]);path=next(walk(child(s,'instances'),'path'));path[1]=next(walk(child(next(iter(self.parts.values())),'instances'),'path'))[1];self.parts[ref]=s
        lid=child(s,'lib_id')[1]
        if lid not in self.lib:
            self.lib[lid]=deepcopy(source.lib[lid]);child(self.t,'lib_symbols').append(deepcopy(source.lib[lid]))
    def part(self,ref,x,y,angle=None,mirror=False):
        s=deepcopy(self.parts[ref]);at=child(s,'at');dx=x-float(at[1]);dy=y-float(at[2]);a=float(at[3]) if angle is None else angle
        at[1:]=[n(x),n(y),n(a)];s[:]=[v for v in s if not isinstance(v,list) or v[0]!='mirror']
        if mirror:s.append([Atom('mirror'),Atom('y')])
        for p in children(s,'property'):
            pt=child(p,'at');pt[1:]=[n(float(pt[1])+dx),n(float(pt[2])+dy),n(0)]
        self.t.append(s);self.placed[ref]=s
        if not ref.startswith('#'):
            h=ref.startswith(('C','R','D')) and self.pt(ref,1)[0]==self.pt(ref,2)[0]
            if ref.startswith(('C','R','D')):
                for key,off in [('Reference',-1.27),('Value',1.27)]:
                    self.prop(ref,key,x+3.81 if h else x,y+off if h else y-6.35+off,left=h)
        return s
    def prop(self,ref,key,x,y,left=False):
        p=next(p for p in children(self.placed[ref],'property') if p[1]==key);child(p,'at')[1:]=[n(x),n(y),n(float(child(self.placed[ref],'at')[3])%180)]
        ef=child(p,'effects');ef[:]=[Atom('effects'),[Atom('font'),[Atom('size'),n(1.016),n(1.016)]]]+([[Atom('justify'),Atom('left')]] if left else [])
    def pt(self,ref,num):
        s=self.placed[ref];pin=next(p for p in walk(self.lib[child(s,'lib_id')[1]],'pin') if child(p,'number')[1]==str(num));px,py=map(float,child(pin,'at')[1:3]);x,y,a=map(float,child(s,'at')[1:]);
        if child(s,'mirror'):px=-px
        c=round(math.cos(math.radians(a)));q=round(math.sin(math.radians(a)))
        return round(x+px*c-py*q,5),round(y-px*q-py*c,5)
    def wire(self,*pts):
        for a,b in zip(pts,pts[1:]):
            if a==b:continue
            assert a[0]==b[0] or a[1]==b[1],(self.name,a,b)
            self.add(f'(wire (pts (xy {a[0]} {a[1]}) (xy {b[0]} {b[1]})) (stroke (width 0) (type default)) (uuid "{uid()}"))')
    def label(self,name,p,global_=False):
        typ='global_label' if global_ else 'label'
        self.add(f'({typ} {json.dumps(name)} {"(shape passive)" if global_ else ""} (at {p[0]} {p[1]} 0) (effects (font (size 1.016 1.016)) (justify left {"" if global_ else "bottom"})) (uuid "{uid()}"))')
    def ground(self,p,net='GND',length=3.81):
        end=(p[0],round(p[1]+length,5));self.wire(p,end);self.label(net,end,net=='GND')
    def join(self,p):self.add(f'(junction (at {p[0]} {p[1]}) (diameter 0) (color 0 0 0 0) (uuid "{uid()}"))')
    def nc(self,r,p):
        x,y=self.pt(r,p);self.add(f'(no_connect (at {x} {y}) (uuid "{uid()}"))')
    def text(self,s,x,y,size=1.27):self.add(f'(text {json.dumps(s)} (at {x} {y} 0) (effects (font (size {size} {size})) (justify left)) (uuid "{uid()}"))')
    def line(self,a,b):self.add(f'(polyline (pts (xy {a[0]} {a[1]}) (xy {b[0]} {b[1]})) (stroke (width 0.254) (type dash)) (fill (type none)) (uuid "{uid()}"))')
    def title(self,s):
        t=child(self.t,'title_block');child(t,'title')[1]=s;child(t,'date')[1]='2026-12-09';child(t,'rev')[1]='C11'
    def save(self):save(self.path,self.t)

# Input sources -> common external rail -> system path; charging is a parallel branch.
p=Page('main_battery.kicad_sch');service=Page('main_service_options.kicad_sch');p.importpart(service,'J2')
for r,x,y,a in [('J2',25.4,35.56,180),('J6',25.4,66.04,180),('D8',76.2,40.64,180),('D9',76.2,71.12,180),('D13',76.2,101.6,180),('C23',119.38,55.88,0),('D11',137.16,55.88,270),('D10',201.93,40.64,180),('Q6',241.3,78.74,90),('R29',198.12,101.6,0),('C25',260.35,55.88,0),('U7',190.5,127,180),('R27',158.75,142.24,0),('R28',224.79,132.08,180),('D12',243.84,132.08,0),('J5',270.51,111.76,0),('C24',245.11,116.84,0),('BT1',270.51,151.13,0)]:p.part(r,x,y,a)
for r,top in [('U7',107.95),('Q6',64.77),('J2',22.86),('J6',53.34),('J5',96.52),('BT1',137.16)]:
    x=float(child(p.placed[r],'at')[1]);p.prop(r,'Reference',x,top);p.prop(r,'Value',x,top+2.54)
p.prop('BT1','Reference',247.65,147.32);p.prop('BT1','Value',247.65,149.86)
p.prop('C24','Reference',236.22,115.57);p.prop('C24','Value',236.22,118.11)
for pin,net in [(2,'USB_DM'),(3,'USB_DP')]:
    q=p.pt('J2',pin);p.wire(q,(q[0]+10.16,q[1]));p.label(net,(q[0]+10.16,q[1]),True)
for r,pin in [('J2',4),('J6',2)]:
    q=p.pt(r,pin);p.wire(q,(q[0]+5.08,q[1]));p.label('GND',(q[0]+5.08,q[1]),True)
for r,j,net in [('D8','J2','VBUS_5V'),('D9','J6','SOLAR_5V')]:
    p.wire(p.pt(j,1),p.pt(r,2));p.label(net,(58.42,p.pt(r,2)[1]),True)
p.wire((40.64,101.6),p.pt('D13',2));p.label('NMEA_ISO_5V',(40.64,101.6),True)
for r in ['D8','D9','D13']:
    q=p.pt(r,1);p.wire(q,(101.6,q[1]));p.join((101.6,q[1]))
p.wire((101.6,40.64),(101.6,121.92),p.pt('U7',4))
p.wire((101.6,40.64),p.pt('D10',2));p.label('VEXT_CHG',(153.67,40.64),True)
for r in ['C23','D11']:
    q=p.pt(r,1);p.wire((q[0],40.64),q);p.join((q[0],40.64));p.ground(p.pt(r,2))
p.wire(p.pt('D10',1),(271.78,40.64));p.label('SYS_RAW',(271.78,40.64),True)
q=p.pt('C25',1);p.wire((q[0],40.64),q);p.join((q[0],40.64));p.ground(p.pt('C25',2))
p.wire(p.pt('Q6',2),(270.51,76.2),(270.51,40.64));p.join((270.51,40.64))
p.wire(p.pt('Q6',1),(241.3,90.17),(198.12,90.17),p.pt('R29',1));p.ground(p.pt('R29',2));p.label('VEXT_CHG',(198.12,90.17),True)
p.wire(p.pt('U7',3),(228.6,121.92),(228.6,76.2),p.pt('Q6',3))
p.wire((228.6,106.68),p.pt('J5',1));p.join((228.6,106.68));p.label('VBAT_PROT',(228.6,106.68),True)
q=p.pt('J5',2);p.wire(q,(q[0]-5.08,q[1]));p.ground((q[0]-5.08,q[1]))
q=p.pt('C24',1);p.wire((q[0],106.68),q);p.join((q[0],106.68));p.ground(p.pt('C24',2),length=1.27)
q=p.pt('U7',2);p.wire(q,(q[0]+3.81,q[1]));p.label('GND',(q[0]+3.81,q[1]),True)
q=p.pt('U7',5);p.wire(q,(158.75,q[1]),p.pt('R27',1));p.ground(p.pt('R27',2))
p.wire(p.pt('U7',1),p.pt('R28',2));p.wire(p.pt('R28',1),p.pt('D12',1));q=p.pt('D12',2);p.wire(q,(255.27,q[1]));p.label('VEXT_CHG',(255.27,q[1]),True)
q=p.pt('BT1',1);p.wire((q[0],q[1]-3.81),q);p.label('VBAT_PROT',(q[0],q[1]-3.81),True);p.ground(p.pt('BT1',2),length=1.27)
for r,x,y in [('#FLG500',119.38,63.5),('#FLG502',228.6,106.68),('#FLG504',271.78,40.64),('#FLG505',101.6,40.64)]:
    p.part(r,x,y,0)
    for z in children(p.placed[r],'property'): child(z,'effects').append([Atom('hide'),Atom('yes')])
p.text('1  INPUTS / THREE-SOURCE DIODE OR',12.7,17.78,1.524)
p.text('2  SYSTEM SUPPLY / BATTERY CHANGEOVER',162.56,20.32,1.524)
p.text('3  TP4054 CHARGER / PROTECTED PACK',113.03,104.14,1.27)
p.text('USB and Qi: regulated 5V. J6 accepts ONE source only.\nNMEA input here is isolated 5V from U20 (CAN sheet).\nD8/D9/D13 block reverse feed into the other sources.\nAll external sources share the charger + system load.',12.7,121.92,1.016)
p.text('TP4054 is NOT in series with the system supply.\nD10 feeds SYS_RAW directly; Q6 selects the battery path.\nCoachboat without battery: omit TP4054/pack; retain the external system path.\nR27=2.7k: approximately 298mA nominal. Source current budget is shared.\nOPEN: input diode drop / charge headroom / peak current / temperature tests.',12.7,180.34,1.016)
p.title('Power inputs, source selection and battery charging');p.save()

# Remove only J2 and its now-obsolete isolated USB box from the service/RF page.
t=deepcopy(service.old)
t=[z for z in t if not(isinstance(z,list) and ((z[0]=='symbol' and getprop(z,'Reference')=='J2') or (z[0] in ['wire','global_label','label','junction','text','no_connect'] and ((z[0]=='wire' and all(float(v[2])>95 for v in child(z,'pts')[1:])) or (z[0]!='wire' and child(z,'at') is not None and float(child(z,'at')[2])>95)))))]
for z in children(t,'text'):
    if 'USB INPUT' in z[1]:z[1]='OPTIONAL RAK RF INTERFACES'
child(child(t,'title_block'),'title')[1]='Optional RAK RF interfaces';child(child(t,'title_block'),'date')[1]='2026-12-09';child(child(t,'title_block'),'rev')[1]='C11';save(service.path,t)

# One clear isolation boundary: NMEA/bus on the left, system/USB on the right.
p=Page('main_can.kicad_sch')
for r,x,y,a,mir in [('J8',36.83,129.54,0,True),('D5',68.58,35.56,180,False),('D6',83.82,55.88,90,False),('C53',101.6,55.88,0,False),('C67',142.24,55.88,0,False),('U20',181.61,43.18,0,False),('C68',224.79,55.88,0,False),('C69',245.11,55.88,0,False),('U17',101.6,91.44,0,False),('C54',123.19,119.38,0,False),('R63',140.97,119.38,0,False),('C52',158.75,119.38,0,False),('U16',181.61,132.08,0,True),('C51',229.87,109.22,0,False),('R61',255.27,109.22,0,False),('R62',113.03,132.08,0,False),('D7',96.52,152.4,0,False),('TP12',49.53,106.68,0,False)]:p.part(r,x,y,a,mir)
for r,x,y in [('U20',181.61,22.86),('U17',101.6,78.74),('U16',181.61,111.76),('J8',29.21,111.76),('D7',97.79,139.7),('TP12',49.53,99.06)]:
    p.prop(r,'Reference',x,y);p.prop(r,'Value',x,y+2.54)
p.prop('D6','Reference',90.17,54.61);p.prop('D6','Value',90.17,57.15)
p.wire(p.pt('J8',2),(55.88,124.46),(55.88,35.56),p.pt('D5',2));p.label('N2K_NET_S',(55.88,35.56))
p.wire(p.pt('D5',1),p.pt('U20',2));p.label('N2K_VIN',(113.03,35.56))
for r in ['D6','C53','C67']:
    pin=2 if r=='D6' else 1;q=p.pt(r,pin);p.wire((q[0],35.56),q);p.join((q[0],35.56));q=p.pt(r,1 if r=='D6' else 2);p.wire(q,(q[0],71.12));p.join((q[0],71.12))
p.wire((83.82,71.12),(158.75,71.12),(158.75,40.64),p.pt('U20',1));p.label('N2K_GND',(113.03,71.12))
p.wire((76.2,35.56),(76.2,91.44),p.pt('U17',1));p.join((76.2,35.56));p.ground(p.pt('U17',2),'N2K_GND')
p.wire(p.pt('U17',3),(116.84,91.44),(116.84,106.68),(173.99,106.68),p.pt('U16',8));p.label('N2K_5V',(116.84,106.68))
for r in ['C54','R63','C52']:
    q=p.pt(r,1);p.wire((q[0],106.68),q);p.join((q[0],106.68));q=p.pt(r,2);p.wire(q,(q[0],124.46))
p.wire((123.19,124.46),(158.75,124.46));p.label('N2K_GND',(146.05,124.46));p.join((140.97,124.46))
p.wire(p.pt('U20',6),(270.51,35.56));p.label('NMEA_ISO_5V',(270.51,35.56),True)
p.wire(p.pt('U20',7),(207.01,40.64),(207.01,71.12),(245.11,71.12));p.ground((207.01,71.12))
for r in ['C68','C69']:
    q=p.pt(r,1);p.wire((q[0],35.56),q);p.join((q[0],35.56));q=p.pt(r,2);p.wire(q,(q[0],71.12));p.join((q[0],71.12))
for pin in [3,5,8]:p.nc('U20',pin)
p.wire(p.pt('J8',1),p.pt('TP12',1));p.label('N2K_SHIELD',(49.53,118.11))
q=p.pt('J8',3);p.wire(q,(q[0]+8.89,q[1]));p.label('N2K_GND',(q[0]+8.89,q[1]))
p.wire(p.pt('J8',4),(68.58,129.54),(68.58,127),p.pt('U16',7));p.label('N2K_CANH',(116.84,127))
p.wire(p.pt('J8',5),(63.5,132.08),(63.5,137.16),p.pt('U16',6));p.label('N2K_CANL',(116.84,137.16))
p.join(p.pt('R62',1));p.join(p.pt('R62',2))
p.wire((76.2,127),(76.2,147.32),p.pt('D7',1));p.join((76.2,127))
p.wire((81.28,137.16),(81.28,157.48),p.pt('D7',2));p.join((81.28,137.16));p.ground(p.pt('D7',3),'N2K_GND')
p.ground(p.pt('U16',5),'N2K_GND');p.ground(p.pt('U16',4))
p.wire(p.pt('U16',1),(189.23,99.06),(255.27,99.06));p.label('+3V3',(189.23,99.06),True)
for r in ['C51','R61']:
    q=p.pt(r,1);p.wire((q[0],99.06),q);p.join((q[0],99.06))
p.ground(p.pt('C51',2));p.wire(p.pt('R61',2),(255.27,127));p.join((255.27,127))
for pin,net in [(2,'CAN_TX'),(3,'CAN_RX')]:
    q=p.pt('U16',pin);p.wire(q,(271.78,q[1]));p.label(net,(271.78,q[1]),True)
for r,x,y in [('#FLG1101',113.03,71.12),('#FLG1102',113.03,35.56)]:
    p.part(r,x,y,0);p.join((x,y))
    for z in children(p.placed[r],'property'):child(z,'effects').append([Atom('hide'),Atom('yes')])
for a,b in [((181.61,10.16),(181.61,25.4)),((181.61,58.42),(181.61,114.3)),((181.61,147.32),(181.61,163.83))]:p.line(a,b)
p.text('NMEA / BUS DOMAIN',15.24,17.78,1.524);p.text('SYSTEM / USB DOMAIN',201.93,17.78,1.524)
p.text('U17: CAN BUS-SIDE 5V',80.01,105.41,1.016)
p.text('U20: ISOLATED WHOLE-BOARD SUPPLY\nOutput feeds D13 on the power-input sheet.',205.74,80.01,1.016)
p.text('No DC connection between N2K_GND and system GND.\nU17 cannot be replaced by tying CAN VCC2 to the isolated system output.\nR63=470R gives 10.6mA minimum load for U17; it is not CAN termination.\nR62=120R is DNP: backbone termination is external. Shield is separate.',12.7,179.07,1.016)
p.text('J8: 12V NOMINAL / 10-18V DESIGN INPUT\nD6 / U17: legacy parts, reselection REQUIRED.\nU20: 9-36V input / isolated 5V, 1.2A module.\nShared 5V diode path: 1A; load/thermal/EMC tests pending.',196.85,151.13,1.016)
setprop(p.placed['D6'],'Design_Note','Legacy 16V standoff cannot be signed off for the 10-18V input target. Replacement pending public-board and surge review.')
setprop(p.placed['U17'],'Design_Note','CAN bus-side only; 7-28V input. Retained pending coordinated TVS/regulator selection; not a finalized 18V/surge design.')
for r in ['C53','C67']:setprop(p.placed[r],'Design_Note','50V nominal rating; verify effective capacitance at 18V with selected MPN.')
setprop(p.placed['C68'],'Design_Note','TMR isolated output bypass; verify effective capacitance at 5V.')
p.title('NMEA2000 CAN and isolated power');p.save()

# Keep the already direct regulator/ADC wiring; add the audited values explicitly.
path=K/'sheets/main_power_adc.kicad_sch';t=parse((B/'sheets'/path.name).read_text())
for z in children(t,'text'):
    if 'TPS63070:' in z[1]:z[1]='TPS63070: SYS_RAW -> 3.3V (470k/150k; nominal 3.307V).\nMCP6002 / battery measurement: athlete population only.\nVBAT = 4.3 x ADC voltage; 4.2V battery -> 0.977V ADC.\nQ1/Q2 disable the divider when 3.3V is absent.\nChannel B remains a buffered spare test point.'
child(child(t,'title_block'),'rev')[1]='C11';child(child(t,'title_block'),'date')[1]='2026-12-09';save(path,t)

# Moving J2 between existing sheets changes its instance path, never its PCB pose.
pcb=parse((B/'sailing_device_main.kicad_pcb').read_text());f=next(f for f in children(pcb,'footprint') if getprop(f,'Reference')=='J2')
source=p # use actual newly written battery sheet instance
bt=parse((K/'sheets/main_battery.kicad_sch').read_text());j=next(s for s in children(bt,'symbol') if getprop(s,'Reference')=='J2')
path=next(walk(child(j,'instances'),'path'))[1]+'/'+child(j,'uuid')[1]
child(f,'path')[1]=path
for pr in children(f,'property'):
    if pr[1]=='Sheetname':pr[2]='Battery and charging'
    if pr[1]=='Sheetfile':pr[2]='sheets/main_battery.kicad_sch'
save(K/'sailing_device_main.kicad_pcb',pcb)
(O/'scope.json').write_text(json.dumps({'revision':'C11','electrical_changes':False,'changed_sheets':['main_battery','main_can','main_service_options','main_power_adc'],'J2':'Moved to power-input sheet, same UUID/pins/footprint/pose; PCB path updated','U17':'Retained deliberately: NMEA-domain CAN VCC2 supply','holds':['12V nominal, 10-18V at J8; D5 drop included','Source and diode shared current/thermal budget','Input transient and EMI validation'],'excel_figjam':'Explicitly held; no workbook, PL or diagram synchronization'},ensure_ascii=False,indent=2)+'\n')
print('C11 schematic rebuilt from the recorded C10 snapshot; apply C11 component update and placement next.')
