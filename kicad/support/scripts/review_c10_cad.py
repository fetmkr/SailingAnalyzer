from review_c10_helpers import *
LIB='sailing_device_reference'
REMOVED={'U19','C65','R77','R78','R79','TP13','R59'}
libpath=K/'libs/sailing_device_reference.kicad_sym';library=parse((B/'kicad/libs/sailing_device_reference.kicad_sym').read_text())
def symbol(name,value,fp,url,pins,body=(10.16,10.16),manufacturer='Texas Instruments'):
 w,h=body
 t=parse(f'(symbol "{name}" (pin_names (offset 0.508)) (in_bom yes) (on_board yes))')
 for key,val in [('Reference','U'),('Value',value),('Footprint',LIB+':'+fp),('Datasheet',url),('Manufacturer',manufacturer),('MPN',value)]:
  t.append(parse(f'(property {json.dumps(key)} {json.dumps(val)} (at 0 {h+7.62 if key=="Reference" else h+5.08 if key=="Value" else 0} 0) (effects (font (size 1.016 1.016)){" hide" if key not in ["Reference","Value"] else ""}))'))
 t.append(parse(f'(symbol "{name}_0_1" (rectangle (start {-w} {h}) (end {w} {-h}) (stroke (width 0.254) (type default)) (fill (type background))))'))
 pp=[Atom('symbol'),name+'_1_1']
 for num,nm,typ,x,y,a in pins:pp.append(parse(f'(pin {typ} line (at {x} {y} {a}) (length 5.08) (name "{nm}" (effects (font (size 1.016 1.016)))) (number "{num}" (effects (font (size 1.016 1.016)))))'))
 t.append(pp);library.append(t);return t
TXS=symbol('TXS0102DCTR','TXS0102DCTR','TI_DCT0008A_SSOP-8_ManufacturerLand','https://www.ti.com/lit/ds/symlink/txs0102.pdf',[(3,'VCCA','power_in',-5.08,15.24,270),(7,'VCCB','power_in',5.08,15.24,270),(5,'A1','bidirectional',-15.24,5.08,0),(4,'A2','bidirectional',-15.24,0,0),(8,'B1','bidirectional',15.24,5.08,180),(1,'B2','bidirectional',15.24,0,180),(6,'OE','input',-15.24,-5.08,0),(2,'GND','power_in',0,-15.24,90)])
TMR=symbol('TMR_6-2411WI','TMR 6-2411WI','TRACO_TMR6WI_SIP8_Normal','https://www.tracopower.com/products/tmr6wi.pdf',[(2,'+VIN','power_in',-17.78,7.62,0),(1,'-VIN','power_in',-17.78,2.54,0),(3,'REMOTE','input',-17.78,-5.08,0),(6,'+VOUT','power_out',17.78,7.62,180),(7,'-VOUT','passive',17.78,2.54,180),(5,'NC','no_connect',17.78,-5.08,180),(8,'NC','no_connect',17.78,-10.16,180)],(12.7,12.7),'TRACO Power')
save(libpath,library)
def install(p,lib):
 c=deepcopy(lib);c[1]=LIB+':'+lib[1];child(p.t,'lib_symbols').append(c);p.lib[c[1]]=c

def newpart(p,ref,template,lib=None):
 s=deepcopy(template);child(s,'uuid')[1]=uid();setprop(s,'Reference',ref)
 for q in walk(child(s,'instances'),'reference'):q[1]=ref
 path=next(walk(child(s,'instances'),'path'));path[1]=next(walk(child(next(iter(p.parts.values())),'instances'),'path'))[1]
 if lib:
  child(s,'lib_id')[1]=LIB+':'+lib[1]
  for key in ['Value','Footprint','Datasheet','MPN','Manufacturer']:setprop(s,key,getprop(lib,key))
  s[:]=[z for z in s if not isinstance(z,list) or z[0]!='pin']
  for pin in walk(lib,'pin'):s.append(parse(f'(pin "{child(pin,"number")[1]}" (uuid "{uid()}"))'))
 else:
  for q in children(s,'pin'):child(q,'uuid')[1]=uid()
 p.parts[ref]=s
 return s

def nc(p,ref,pin):
 x,y=p.pt(ref,pin);p.add(f'(no_connect (at {x} {y}) (uuid "{uid()}"))')

def place_auto(p,ref,x,y):
 s=p.part(ref,x,y);lib=p.lib[child(s,'lib_id')[1]]
 for pin in walk(lib,'pin'):
  num=child(pin,'number')[1];net=oldnets.get((ref,num))
  if net and not net.startswith('unconnected-'):p.stub(ref,num,net,not net.startswith('/'))
  else:nc(p,ref,num)
 return s

def branch_nodes(t,starts):
 pts=set(starts);wires=children(t,'wire');changed=True
 while changed:
  changed=False
  for w in wires:
   ends=[tuple(map(float,v[1:3])) for v in child(w,'pts')[1:]]
   if any(x in pts for x in ends) and not all(x in pts for x in ends):pts.update(ends);changed=True
 return pts

def cut_branch(t,starts):
 pts=branch_nodes(t,starts)
 def hit(z):
  if not isinstance(z,list):return False
  if z[0]=='wire':return any(tuple(map(float,v[1:3])) in pts for v in child(z,'pts')[1:])
  return z[0] in ['label','global_label','junction','no_connect'] and tuple(map(float,child(z,'at')[1:3])) in pts
 return [z for z in t if not hit(z)],pts

# Root: use formerly NC module pad 23 = GPIO45, preserve all other pins.
root=K/'sailing_device_main.kicad_sch';t=parse((B/'kicad/sailing_device_main.kicad_sch').read_text());point=(77.47,107.95)
assert any(tuple(map(float,child(z,'at')[1:3]))==point for z in children(t,'no_connect'))
t=[z for z in t if not(isinstance(z,list) and z[0]=='no_connect' and tuple(map(float,child(z,'at')[1:3]))==point)]
t.append(parse(f'(wire (pts (xy 77.47 107.95) (xy 87.63 107.95)) (stroke (width 0) (type default)) (uuid "{uid()}"))'))
t.append(parse(f'(global_label "QWIIC_PWR_EN" (shape output) (at 87.63 107.95 0) (effects (font (size 1.016 1.016)) (justify left)) (uuid "{uid()}"))'))
for z in children(t,'text'):
 if 'GPIO45' in z[1]:z[1]=z[1].replace('GPIO45/46','GPIO46').replace('GPIO45, GPIO46','GPIO46')
child(child(t,'title_block'),'rev')[1]='C10';save(root,t)

# UI: GPIO45 replaces expander control. Switch both bus pullups with the Qwiic rail.
p=Page('main_ui.kicad_sch');p.t=deepcopy(p.old)
for ref in ['R58','R59','U15','R48','R49']:p.placed[ref]=p.parts[ref]
for ref in ['R48','R49']:
 pts=branch_nodes(p.t,[p.pt(ref,1)])
 for z in children(p.t,'global_label'):
  if tuple(map(float,child(z,'at')[1:3])) in pts:z[1]='QWIIC_3V3'
for ref in ['R58','R59']:
 p.t,_=cut_branch(p.t,[p.pt(ref,1),p.pt(ref,2)])
 p.t=[z for z in p.t if not(isinstance(z,list) and z[0]=='symbol' and getprop(z,'Reference')==ref)]
for pin in [19,20]:
 p.t,_=cut_branch(p.t,[p.pt('U15',pin)]);nc(p,'U15',pin)
p.text('UI pull-ups follow QWIIC_3V3. P16/P17 are spare (NC).\nQwiic power is controlled directly by ESP32 GPIO45, not through U15.',12.7,170.18,1.016)
p.save()

# Expansion: preserve all left-hand test-pad circuitry, replace only the right branch.
p=Page('main_expansion.kicad_sch')
for z in p.old:
 if not isinstance(z,list) or z[0] not in ['symbol','wire','global_label','label','junction','no_connect','text','polyline']:continue
 pts=child(z,'pts')[1:] if z[0] in ['wire','polyline'] else [child(z,'at')]
 if pts and all(v is not None and float(v[1])<100 for v in pts):p.t.append(deepcopy(z))
uip=Page('main_ui.kicad_sch');p.parts['R58']=deepcopy(uip.parts['R58']);next(walk(child(p.parts['R58'],'instances'),'path'))[1]=next(walk(child(p.parts['U18'],'instances'),'path'))[1]
for libid in [child(p.parts['R58'],'lib_id')[1]]:
 if libid not in p.lib:
  ll=deepcopy(uip.lib[libid]);p.lib[libid]=ll;child(p.t,'lib_symbols').append(ll)
p.part('U18',172.72,48.26);p.part('R80',210.82,48.26);p.part('R58',137.16,76.2);p.part('C63',121.92,45.72);p.part('C64',236.22,45.72)
for pin,net in [(1,'+3V3'),(2,'GND'),(3,'QWIIC_PWR_EN'),(6,'QWIIC_3V3')]:p.stub('U18',pin,net)
nc(p,'U18',4)
p.wire(p.pt('U18',5),(195.58,p.pt('U18',5)[1]),(195.58,p.pt('R80',1)[1]),p.pt('R80',1));p.stub('R80',2,'QWIIC_3V3')
for ref,nets in [('C63',('+3V3','GND')),('C64',('QWIIC_3V3','GND')),('R58',('QWIIC_PWR_EN','GND'))]:
 for i,net in enumerate(nets,1):p.stub(ref,i,net)
p.part('J13',254,111.76);p.part('C66',218.44,137.16)
for pin,net in [(1,'GND'),(2,'QWIIC_3V3'),(3,'UI_SDA'),(4,'UI_SCL')]:p.stub('J13',pin,net,length=12.7)
for i,net in enumerate(['QWIIC_3V3','GND'],1):p.stub('C66',i,net)
for z in children(p.t,'text'):
 if 'TCA4307' in z[1]:z[1]=z[1].replace('TPS22919 power cycle + TCA4307 bus isolation.','TPS22919 direct GPIO45 power cycle; no bus buffer.')
p.text('QWIIC: DIRECT GPIO POWER RECOVERY',111.76,20.32)
p.text('GPIO45 / RAK pad23: LOW = OFF, HIGH = ON. R58 holds LOW during boot.\nUI bus: SDA GPIO9, SCL GPIO40. BNO remains on its separate 17/18 bus.\nTCA4307 removed. U15 P16/P17 are not used for recovery.\nR48/R49 pull up to switched QWIIC_3V3 (UI sheet).\nBefore OFF: stop I2C, disable MCU pull-ups and release/hold bus LOW.\nAllow rail discharge, switch ON, wait for sensors, then reinitialize I2C.\nAll external modules must use this switched supply; avoid auxiliary power.',111.76,162.56,1.016)
p.save()

# TXS0102 swap deferred during user review. Preserve established AXC UART/PPS circuit.
p=Page('gnss_host.kicad_sch');p.t=deepcopy(p.old);p.save()

# Isolated CAN + whole-board power. Existing bus side regulator remains isolated from system ground.
p=Page('main_can.kicad_sch');install(p,TMR)
for ref,s in p.parts.items():
 if ref.startswith('#'):continue
 x,y=map(float,child(s,'at')[1:3]);place_auto(p,ref,x,y)
newpart(p,'U20',p.parts['U17'],TMR);p.part('U20',220.98,146.05)
for key,y in [('Reference',124.46),('Value',127)]:child(next(z for z in children(p.placed['U20'],'property') if z[1]==key),'at')[1:]=[n(220.98),n(y),n(0)]
for pin,net,g in [(2,'N2K_VIN',False),(1,'N2K_GND',False),(6,'NMEA_ISO_5V',True),(7,'GND',True)]:p.stub('U20',pin,net,g)
for pin in [3,5,8]:nc(p,'U20',pin)
for ref,template,x,y,nets in [('C67','C53',180.34,154.94,('N2K_VIN','N2K_GND')),('C68','C54',255.27,154.94,('NMEA_ISO_5V','GND')),('C69','C52',271.78,154.94,('NMEA_ISO_5V','GND'))]:
 newpart(p,ref,p.parts[template]);p.part(ref,x,y)
 for pin,net in enumerate(nets,1):p.stub(ref,pin,net,not net.startswith('N2K_'))
# Input and reference grounds supplied by NMEA connector.
for ref in ['#FLG1101','#FLG1102']:
 s=p.parts[ref];x,y=map(float,child(s,'at')[1:3]);p.part(ref,x,y);p.stub(ref,1,'N2K_GND' if ref=='#FLG1101' else 'N2K_VIN',False)
p.text('NMEA 2000: ISOLATED CAN AND ISOLATED SYSTEM SUPPLY',12.7,15.24)
p.text('U17 powers CAN bus side only. U20 crosses the isolation barrier: -VIN=N2K_GND, -VOUT=system GND.\nNMEA_ISO_5V -> D13 -> USB/Qi common charge input + system power path (battery sheet).\nTMR 6-2411WI: 9-36V at module; connector minimum includes D5 drop. Nominal 12V design; 9V endpoint unqualified.\n6W / 5V 1.2A module; existing diode/system path limited to 1A total, including ~300mA charging.\nExternal branch fuse required; 1.6A slow-blow is Traco recommendation. EMC/thermal/load-step validation pending.',12.7,179.07,1.016)
p.save()

# Three independent source diodes into existing charge input and system power path.
p=Page('main_battery.kicad_sch');p.t=deepcopy(p.old)
newpart(p,'D13',p.parts['D8']);p.part('D13',143.51,73.66,180);p.stub('D13',2,'NMEA_ISO_5V',True,length=7.62)
p.wire(p.pt('D13',1),(153.67,73.66),(153.67,50.8));p.join((153.67,50.8))
for z in children(p.t,'text'):
 z[1]=z[1].replace('USB + regulated Qi/solar input as before. NMEA isolated-5V OR-ing is pending design.','USB / regulated Qi / isolated NMEA 5V each feed VEXT_CHG through a Schottky diode.').replace('Deleted: U6, Q3/Q4, R23-R26, C22.','D8 USB + D9 Qi + D13 isolated NMEA -> VEXT_CHG.\nVEXT_CHG feeds TP4054 IN and D10 system path.\nDiode OR has no fixed priority or load sharing guarantee.')
p.save()
(O/'change.json').write_text(json.dumps({'revision':'C10','date':'2026-12-09','removed':sorted(REMOVED),'new':['U20','D13','C67','C68','C69'],'replaced':[],'txs0102':'review only; existing AXC UART/PPS retained','gpio':{'GPIO45':'QWIIC_PWR_EN; LOW during boot; module pad23'},'existing_bno_bus':'SDA17/SCL18 unchanged','firmware':'not modified'},indent=2)+'\n')
print('C10 schematic/library changes written')
