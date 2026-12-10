from review_c12_helpers import *

p=Page('main_can.kicad_sch')
library=parse((K/'libs/sailing_device_reference.kicad_sym').read_text())
by={s[1]:s for s in children(library,'symbol')}
def use(ref,name,value=None,new=False):
    if new:
        s=deepcopy(p.parts['R63']);child(s,'uuid')[1]=uid()
        for q in children(s,'pin'):child(q,'uuid')[1]=uid()
        for q in walk(child(s,'instances'),'reference'):q[1]=ref
        setprop(s,'Reference',ref);p.parts[ref]=s
    s=p.parts[ref];lid='sailing_device_reference:'+name;child(s,'lib_id')[1]=lid
    lib=deepcopy(by[name]);lib[1]=lid;p.lib[lid]=lib;child(p.t,'lib_symbols').append(deepcopy(lib))
    for k in ['Footprint','Datasheet','Manufacturer','MPN','Description']:
        setprop(s,k,getprop(by[name],k))
    setprop(s,'Value',value or name)
    setprop(s,'Design_Note','C12 selected from manufacturer data; see support/docs/review-c12.md.')
    setprop(s,'Selection_Status','C12 implemented under user replacement authorization; not purchased or bench-qualified.')
use('U17','R-78HE5.0-0.3');use('D6','SMBJ26CA');use('D5','STPS2H100A')
use('F1','UMT250_T1.6A','T1.6A / 125V',True);use('L2','RLS-126-R','12uH RLS-126',True)

for r,x,y,a,mir in [
 ('J8',36.83,129.54,0,True),('F1',68.58,35.56,0,False),('D5',106.68,35.56,180,False),('D6',83.82,55.88,90,False),
 ('C53',66.04,96.52,0,False),('C67',142.24,55.88,0,False),('U20',181.61,43.18,0,False),('C68',224.79,55.88,0,False),('C69',245.11,55.88,0,False),
 ('L2',83.82,83.82,90,False),('U17',101.6,83.82,0,False),('C54',123.19,119.38,0,False),('C52',158.75,119.38,0,False),('U16',181.61,132.08,0,True),
 ('C51',229.87,109.22,0,False),('R61',255.27,109.22,0,False),('R62',113.03,132.08,0,False),('D7',96.52,152.4,0,False),('TP12',49.53,106.68,0,False)]:p.part(r,x,y,a,mir)
for r,x,y in [('U20',181.61,22.86),('U17',101.6,73.66),('U16',181.61,111.76),('J8',29.21,111.76),('D7',97.79,139.7),('TP12',49.53,99.06),('F1',68.58,22.86),('L2',78.74,73.66)]:
    p.prop(r,'Reference',x,y);p.prop(r,'Value',x,y+2.54)
p.prop('D6','Reference',90.17,54.61);p.prop('D6','Value',90.17,57.15)

# Fuse -> bidirectional TVS shunt -> reverse-polarity diode -> converter inputs.
# TVS surge current returns directly to bus ground, not through the Schottky.
p.wire(p.pt('J8',2),(55.88,124.46),(55.88,35.56),p.pt('F1',1));p.label('N2K_NET_S',(55.88,35.56))
p.wire(p.pt('F1',2),p.pt('D5',2));p.label('N2K_FUSED',(83.82,35.56));p.join((83.82,35.56))
p.wire((83.82,35.56),p.pt('D6',2));p.wire(p.pt('D6',1),(83.82,71.12));p.join((83.82,71.12))
p.wire(p.pt('D5',1),p.pt('U20',2));p.label('N2K_VIN',(123.19,35.56))
q=p.pt('C67',1);p.wire((q[0],35.56),q);p.join((q[0],35.56));p.wire(p.pt('C67',2),(142.24,71.12));p.join((142.24,71.12))
p.wire((83.82,71.12),(158.75,71.12),(158.75,40.64),p.pt('U20',1));p.label('N2K_GND',(113.03,71.12))

# Dedicated CAN converter branch. Retain the existing 10uF input bypass;
# the manufacturer Class-A topology uses 12uH/2.2uF nominal, not a certification here.
p.wire((60.96,83.82),p.pt('L2',1));p.label('N2K_VIN',(60.96,83.82));p.wire((66.04,83.82),p.pt('C53',1));p.join((66.04,83.82));p.ground(p.pt('C53',2),'N2K_GND')
p.wire(p.pt('L2',2),p.pt('U17',1));p.ground(p.pt('U17',2),'N2K_GND')
p.wire(p.pt('U17',3),(116.84,83.82),(116.84,106.68),(173.99,106.68),p.pt('U16',8));p.label('N2K_5V',(116.84,106.68))
for r in ['C54','C52']:
    q=p.pt(r,1);p.wire((q[0],106.68),q);p.join((q[0],106.68));q=p.pt(r,2);p.wire(q,(q[0],124.46))
p.wire((123.19,124.46),(158.75,124.46));p.label('N2K_GND',(146.05,124.46))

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
for r,x,y in [('#FLG1101',113.03,71.12),('#FLG1102',123.19,35.56)]:
    p.part(r,x,y,0);p.join((x,y))
    for z in children(p.placed[r],'property'):child(z,'effects').append([Atom('hide'),Atom('yes')])
# Series filter is passive: declare the powered node for ERC without a crowded label at U17.
s=deepcopy(p.parts['#FLG1102']);child(s,'uuid')[1]=uid();setprop(s,'Reference','#FLG1103')
for q in walk(child(s,'instances'),'reference'):q[1]='#FLG1103'
for q in children(s,'pin'):child(q,'uuid')[1]=uid()
p.parts['#FLG1103']=s;p.part('#FLG1103',91.44,83.82,0);p.join((91.44,83.82))
for z in children(p.placed['#FLG1103'],'property'):child(z,'effects').append([Atom('hide'),Atom('yes')])
for a,b in [((181.61,10.16),(181.61,25.4)),((181.61,58.42),(181.61,114.3)),((181.61,147.32),(181.61,163.83))]:p.line(a,b)
p.text('NMEA / BUS DOMAIN',15.24,17.78,1.524);p.text('SYSTEM / USB DOMAIN',201.93,17.78,1.524)
p.text('U17: CAN 5V / 300mA\n6.5-72V input; zero minimum load.',78.74,105.41,1.016)
p.text('U20: ISOLATED WHOLE-BOARD SUPPLY\nOutput feeds D13 on the power-input sheet.',205.74,80.01,1.016)
p.text('J8: 12V NOMINAL / 10-18V DESIGN INPUT\nD6:26V standoff; 42.1V max clamp at rated pulse.\nU20:9-36V normal / 50V surge <=1s.\nShared 5V diode path:1A; surge/EMC tests pending.',196.85,151.13,1.016)
p.text('F1:1.6A time-lag; D6 shunts to N2K_GND before D5. D5:2A/100V reverse protection.\nL2:RLS-126 12uH input-filter reference; C53 retains10uF/50V. R63 minimum load removed.\nNo DC connection between N2K_GND and system GND. R62=120R is DNP.\nLayout must keep the F1-D6-return loop short. Bench surge/low-line/cold-start/EMC validation required.',12.7,179.07,1.016)
p.title('NMEA2000 - protected input and isolated power');p.save()
root=K/'sailing_device_main.kicad_sch';t=parse(root.read_text());child(child(t,'title_block'),'rev')[1]='C12';save(root,t)
print('C12: D5/D6/U17 replaced, F1/L2 added, R63 removed; other circuits unchanged')
