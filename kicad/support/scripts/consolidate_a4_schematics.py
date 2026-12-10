#!/usr/bin/env python3
"""Presentation-only migration from the immutable 2026-12-08 snapshot.
Run to a staging directory; installation is a separate, verified step.
"""
from pathlib import Path
import sys,copy,json,uuid,math,collections,xml.etree.ElementTree as ET
from schematic_groups import *
from gnss_sheet_ports import labelize
K=Path(__file__).resolve().parents[2]
B=K/'support/reports/a4-consolidation-before'
OUT=K/'support/reports/a4-staging'
OUT.mkdir(exist_ok=True);(OUT/'sheets').mkdir(exist_ok=True)
S={p.stem:parse(p.read_text()) for p in (B/'sheets').glob('*.kicad_sch')}
S['support_gnss']=labelize(S['support_gnss'],ET.parse(B/'support/reports/gnss-netlist.xml').getroot(),{'GNSS_TX_1V8','GNSS_RX_1V8','GNSS_PPS_1V8','GNSS_CTS_1V8','GNSS_RTS_1V8'})
G={n:[compact(g,t,3.81) for g in analyze(t)] for n,t in S.items()}
NS=uuid.UUID('b0245e41-8c06-42a7-a764-51ddfa922a86')
def uid(s):return str(uuid.uuid5(NS,s))
def num(x):return Atom(f'{x:.5f}'.rstrip('0').rstrip('.'))
def move(z,dx,dy):
 for typ in ['at','xy']:
  for p in walk(z,typ):p[1]=num(float(p[1])+dx);p[2]=num(float(p[2])+dy)
roots={b:child(parse((B/f'sailing_device_{b}.kicad_sch').read_text()),'uuid')[1] for b in ('main','gnss')}
used=set();pages={};mapping={};placements=[]
class Page:
 def __init__(self,board,slug,title,page):
  self.board=board;self.slug=slug;self.title=title;self.page=page;self.root=page==1
  self.file=f'sailing_device_{board}.kicad_sch' if self.root else f'sheets/{board}_{slug}.kicad_sch'
  self.id=roots[board] if self.root else uid(self.file)
  self.path='/'+roots[board]+('' if self.root else '/'+self.id)
  self.t=parse(f'(kicad_sch (version 20250114) (generator "eeschema") (uuid "{self.id}") (paper "A4") (title_block (title {json.dumps(title)}) (date "2026-12-08") (rev "B2") (company "Sailing analyzer")) (lib_symbols) (embedded_fonts no))')
  if self.root:self.t.append(parse('(sheet_instances (path "/" (page "1")))'))
  self.text(title.upper(),12.7,13.97,1.524)
  pages[(board,page)]=self
 def text(self,text,x,y,size=1.016):
  self.t.append(parse(f'(text {json.dumps(text)} (at {x} {y} 0) (effects (font (size {size} {size})) (justify left)) (uuid "{uid(self.file+text)}"))'))
 def put(self,source,index,x,y):
  assert (source,index) not in used,(source,index);used.add((source,index))
  g=copy.deepcopy(G[source][index]);bb=g['bb'];dx=round((x-bb[0])/1.27)*1.27;dy=round((y-bb[1])/1.27)*1.27
  for z in g['objects']:
   move(z,dx,dy)
   if z[0]=='symbol':
    lid=child(z,'lib_id')[1];cache=child(self.t,'lib_symbols')
    if not any(q[1]==lid for q in children(cache,'symbol')):cache.append(copy.deepcopy(next(q for q in children(child(S[source],'lib_symbols'),'symbol') if q[1]==lid)))
    for pr in walk(z,'project'):
     pr[1]='sailing_device_'+self.board
     for path in children(pr,'path'):path[1]=self.path
    mapping[child(z,'uuid')[1]]={'file':self.file,'path':self.path,'ref':getprop(z,'Reference')}
   self.t.append(z)
  placements.append({'page':self.file,'source':source,'group':index,'refs':g['refs'],'bbox':[bb[0]+dx,bb[1]+dy,bb[2]+dx,bb[3]+dy]})
 def box(self,p,x,y,w=38.1,h=5.08,short=None):
  title=short or p.title
  self.t.append(parse(f'(sheet (at {x} {y}) (size {w} {h}) (stroke (width .254) (type default)) (fill (color 0 0 0 0)) (uuid "{p.id}") (property "Sheetname" {json.dumps(title)} (at {x} {y-1.905} 0) (effects (font (size 1.016 1.016)) (justify left))) (property "Sheetfile" "{p.file}" (at {x} {y+h+1.27} 0) (effects (font (size 1.016 1.016)) hide)) (instances (project "sailing_device_{self.board}" (path "/{self.id}" (page "{p.page}")))))'))
 def save(self):(OUT/self.file).write_text(dump(self.t)+'\n')

p=Page('main','core','MCU, microSD and GNSS link',1)
p.put('support_rak3112',0,12.7,54.61);p.put('support_rak3112',1,45.72,22.86)
p.put('support_sd_spi',0,161.29,25.4);p.put('support_sd_spi',1,201.93,87.63)
p.put('support_gnss_link',0,171.45,118.11)
p.text('SD: SPI2 GPIO10-13 | GNSS: UART43/44, PPS21\nJ15 <-> J7: equal pin numbers 1-1 ... 6-6.\nInternal 3.3V harness; not USB or J1 service.',213.36,129.54,.889)
p.text('USB19/20; LoRa SPI is internal. Existing GPIO assignments preserved.',12.7,173.99,.889)

p=Page('main','imu','BNO086 IMU and crystal',2)
p.put('support_bno086',0,43.18,54.61);p.put('support_bno086',1,119.38,23.0)
p.text('Dedicated I2C0: SDA17 / SCL18, 400kHz, address 0x4A. INT14 / reset from expander.\nPS1=0, PS0=0, SA0=0. Keep crystal and bypass parts near U2 on PCB.',12.7,185.42,.889)

p=Page('main','ui','Buttons, LEDs and GPIO expander',3)
p.put('support_ui',0,12.7,27.94);p.put('support_ui',1,98,87)
p.put('support_ui',12,110,28)
for i in range(2,8):p.put('support_ui',i,110+(i-2)*15.24,90)
for i in range(8,12):p.put('support_ui',i,216,27.94+(i-8)*27.94)
p.put('support_interfaces',0,12.7,117)
p.put('support_interfaces',3,135,28)
p.put('support_interfaces',4,161,111)
p.text('INT -> RTC GPIO2: button wake from sleep. Keep expander 3.3V powered.\nTwo external active-low buttons; four independent monochrome LEDs.',12.7,191.77,.889)
p.text('J4: second button\nR17/R18/C18 input filter',137.16,68.58,.889)

p=Page('main','audio','Piezo audio driver',4)
p.put('support_buzzer',0,54.61,71.12);p.put('support_buzzer',1,135.89,35.56)
p.text('PAM8904E / PT-2040PQ - external frequency control; 4kHz is resonance.\nEN1/EN2 select gain or shutdown. Do not connect either piezo terminal to GND.\nU3 EP13 remains unconnected pending manufacturer confirmation.',12.7,177.8,1.016)

p=Page('main','battery','Battery protection and charging',5)
p.put('support_power_1s',0,16.81,28);p.put('support_power_1s',1,65,28)
p.put('support_power_1s',2,12.7,76.2)
p.put('support_power_1s',3,75,60);p.put('support_power_1s',4,90,60);p.put('support_power_1s',5,105,60)
p.put('support_charger_tp4054',0,126,23)
p.put('support_charger_tp4054',1,154,98)
p.put('support_charger_tp4054',2,129,103);p.put('support_charger_tp4054',3,145,103);p.put('support_charger_tp4054',4,177,135)
p.text('ATHLETE ONLY: 18650 1S1P. CELL_MINUS is isolated by low-side protection.\nTP4054 / RAK19007 topology: USB + regulated solar input, no NTC cutoff.\nR27=2.7k (~298mA). Solar open-circuit voltage must remain <=5.5V.',12.7,193.04,.889)

p=Page('main','power_adc','3.3V regulator and battery measurement',6)
p.put('support_buckboost',0,12.7,60.96);p.put('support_buckboost',1,12.7,24.13);p.put('support_buckboost',2,12.7,168.91)
p.put('support_interfaces',5,123.19,25.4);p.put('support_interfaces',6,130.81,132.08);p.put('support_interfaces',7,213.36,132.08)
p.text('TPS63070: SYS_RAW -> 3.3V\nMCP6002 / battery ADC: athlete population only.\nVBAT = 4.3 x GPIO1 ADC voltage.\nChannel B spare; GPIO9 remains UI I2C.',127,176.53,.889)

p=Page('main','expansion','Display options and Grove sensor expansion',7)
for i in range(6):p.put('support_expansion_select',i,17.78+(i%2)*45.72,27.94+(i//2)*22.86)
p.put('support_expansion_select',6,17.78,107.95);p.put('support_expansion_select',7,60.96,110.49);p.put('support_expansion_select',8,83.82,110.49)
p.put('support_grove',0,137.16,27.94);p.put('support_grove',1,113.03,27.94);p.put('support_grove',2,224.79,27.94)
p.put('support_grove',8,244.0,62.23);p.put('support_grove',9,263,94)
p.put('support_grove',3,137.16,104.14);p.put('support_grove',4,206.0,104.14)
for i in range(5,8):p.put('support_grove',i,231,104.14+(i-5)*19.05)
p.put('support_grove',10,195,136)
p.text('DISPLAY: DNP links select CAN38/42 or software SPI38/42/41. Never fit both.\nGROVE: 3.3V I2C only. TPS22919 power cycle + TCA4307 bus isolation.\nNo 5V sensor or long external cable qualification.',12.7,178,.889)

p=Page('main','can','NMEA 2000 isolated CAN interface',8)
for i,g in enumerate(G['support_can']):
 # Original functional placement; compressed lower supply chain.
 b=g['bb'];p.put('support_can',i,b[0]-1.27,b[1]+2.54)
p.text('COACH ONLY. Keep ISO_GND separate from system GND. No extra bus termination.\nThis circuit powers the CAN bus side only; coach main power / USB selection is pending.',12.7,185.42,.889)

p=Page('main','service_options','USB input and optional RAK RF interfaces',9)
p.put('support_interfaces',1,12.7,27.94);p.put('support_interfaces',2,158.75,27.94)
p.put('support_pogo_usb',0,12.7,107.95);p.put('support_pogo_usb',1,200.66,116.84)
p.text('RAK: use module MHF4 connectors. RF pad options remain DNP; no RF pad modification selected.',12.7,88.9,.889)
p.text('LEGACY OCVPB21 CIRCUIT RETAINED: user selected a waterproof USB-C panel connector.\nUSB-C front-end replacement remains pending; this page does not complete that change.',12.7,190.5,.889)

root=pages['main',1]
for i,short in enumerate(['IMU','Buttons and LEDs','Audio','Battery and charging','3V3 and battery ADC','Display and Grove','NMEA2000 CAN','USB and RF options']):
 root.box(pages['main',i+2],12.7+(i%4)*40.64,179.07+(i//4)*11.43,38.1,5.08,short)

p=Page('gnss','receiver','GNSS receiver, RF and local power',1)
p.put('support_gnss',3,12.7,24.13);p.put('support_gnss',10,199.39,24.13)
p.put('support_gnss',0,222,65);p.put('support_gnss',1,197,80);p.put('support_gnss',2,259,96)
p.put('support_gnss',17,197,52);p.put('support_gnss',18,209,52)
p.put('support_gnss_rf',0,196,116);p.put('support_gnss_rf',1,225,140);p.put('support_gnss_rf',2,197,150);p.put('support_gnss_rf',3,211,150)
p.text('R43 onboard patch OR R81 external J14: fit one path only.\nExternal RF has DC block; active antenna bias is separate.\nKeep the GNSS assembly separated from main BNO086.',12.7,182.88,.889)
p=Page('gnss','host','GNSS host interface and test points',2)
p.put('support_gnss',7,22.86,27.94)
for group,x,y in [(4,77,67),(5,149,67),(6,226,67),(8,77,135),(9,106,135),(11,77,27),(12,106,27),(13,149,27),(14,179,27),(15,234,27),(16,264,27),(19,91,116),(20,166,130),(21,242,116),(22,140,145),(23,165,145)]:p.put('support_gnss',group,x,y)
p.text('J7 <-> main J15: 1=3V3, 2=GND, 3=MCU TX43, 4=MCU RX44, 5=PPS21, 6=RESET_HIGH.\nStraight pin-number harness; no UART wire crossing. UART/PPS translate 1.8V <-> 3.3V.\nSN74AXC1T45 DIR is fixed per channel. CTS/RTS are test points, not extra host links.',12.7,185.42,.889)
pages['gnss',1].box(p,12.7,190.5,148.59,5.08,'Host interface')

missing=set((n,i) for n,gs in G.items() for i in range(len(gs)))-used
assert not missing,missing
assert len(mapping)==sum(len(children(t,'symbol')) for t in S.values())
for z in children(pages['main',3].t,'symbol'):
 if getprop(z,'Reference')=='R48':
  at=child(z,'at');x,y=float(at[1]),float(at[2])
  for field,offset in [('Reference',-5.08),('Value',-2.54)]:
   q=next(q for q in children(z,'property') if q[1]==field)
   child(q,'at')[1:]=[num(x+3.81),num(y+offset),Atom('0')]
   e=child(q,'effects');j=child(e,'justify')
   if j:e.remove(j)
   e.append([Atom('justify'),Atom('left')])
for p in pages.values():p.save()
(OUT/'layout.json').write_text(json.dumps({'pages':[{ 'board':p.board,'page':p.page,'file':p.file,'title':p.title,'symbol_instances':len(children(p.t,'symbol'))} for p in pages.values()],'symbol_mapping':mapping,'placements':placements},indent=2))
print('Staged',len(pages),'A4 pages;',len(mapping),'preserved symbol instances')
