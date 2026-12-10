#!/usr/bin/env python3
"""Incremental UI/CAN addition from preserved edited baseline. No old generator imports.

Reruns accept only the baseline or this script's last exact output; manual edits stop
the script. New component proposals and manufacturer evidence are in ui-can.md.
"""
if __name__ == '__main__':
    raise SystemExit('Historical one-time generator: current edited project is in sheets/ and tests/. Do not regenerate. See kicad/README.md.')

from pathlib import Path
import copy, json, hashlib, math, uuid, shutil
from support_sexpr import *
R=Path(__file__).resolve().parents[2]; B=R/'support/reports/ui-can-before'
SH=Path('/Applications/KiCad/KiCad.app/Contents/SharedSupport')
LIB='Sailing_UI_CAN'; PROJECT='sailing_device_reference'
NS=uuid.UUID('3bd10efe-f784-4f5c-a8ec-aa86fbc24e09')
def uid(s):return str(uuid.uuid5(NS,s))
def q(s):return json.dumps(str(s),ensure_ascii=False)
def n(v):return f'{float(v):.6f}'.rstrip('0').rstrip('.') if float(v) else '0'
def E(size=1.27,hide=False,just=''):return f'(effects (font (size {n(size)} {n(size)})){" (justify "+just+")" if just else ""}{" hide" if hide else ""})'
def prop(k,v,x=0,y=0,hide=True,just=''):return f'(property {q(k)} {q(v)} (at {n(x)} {n(y)} 0) {E(hide=hide,just=just)})'
baseline=json.loads((B/'manifest.json').read_text())
mp=R/'support/scripts/ui-can-generated-files.json';previous=json.loads(mp.read_text()) if mp.exists() else {}; outputs={}
def write(rel,data):
 p=R/rel;data=data.encode() if isinstance(data,str) else data
 if p.exists() and p.read_bytes()!=data:
  h=hashlib.sha256(p.read_bytes()).hexdigest()
  assert h in [previous.get(rel),baseline.get(rel)],f'Preserving subsequent manual edit: {rel}'
 p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data);outputs[rel]=hashlib.sha256(data).hexdigest()
def base(rel):return parse((B/rel).read_text())
root=base(PROJECT+'.kicad_sch');ROOTID=child(root,'uuid')[1]
symbols={};imports=[];fdata={}
for lib in ['Sailing_GNSS','Sailing_Support','Sailing_Device']:
 for s in children(parse((R/f'libs/symbols/{lib}.kicad_sym').read_text()),'symbol'):symbols[lib+':'+s[1]]=s
def imported(lib,name,new=None,fp='',url=None):
 p=SH/f'symbols/{lib}.kicad_sym';s=copy.deepcopy(next(x for x in children(parse(p.read_text()),'symbol') if x[1]==name));assert not child(s,'extends')
 new=new or name;s[1]=new
 for x in children(s,'symbol'):x[1]=x[1].replace(name+'_',new+'_',1)
 setprop(s,'Value',new);setprop(s,'Footprint',LIB+':'+fp if fp else '')
 if url:setprop(s,'Datasheet',url)
 if fp:setprop(s,'ki_fp_filters',fp.replace('_','?').replace('-','?')+'*')
 if child(s,'pin_names'):child(child(s,'pin_names'),'offset')[1]=Atom('0.508')
 if name=='LED':setprop(s,'ki_fp_filters','LED?SMD:* LED?THT:*')
 symbols[LIB+':'+new]=s
 imports.append({'type':'symbol','source':str(p.relative_to(SH)),'name':name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
 return s
TCAFP='TI_PW0024A_TSSOP24_ManufacturerLand';ISOFP='TI_DWV0008A_SOIC8_ManufacturerLand';RECFP='RECOM_R-78E-0.5_THT'
imported('Interface_Expansion','TCA9535PWR',fp=TCAFP,url='https://www.ti.com/lit/ds/symlink/tca9535.pdf')
imported('Converter_DCDC','R-78E5.0-0.5',fp=RECFP,url='https://recom-power.com/pdf/Innoline/R-78E-0.5.pdf')
imported('Device','LED')
imported('Device','D_Schottky','SS14',fp='Vishay_SMA_SS14_ManufacturerLand',url='https://www.vishay.com/docs/88746/ss12.pdf')
imported('Device','D_TVS','SMBJ16CA',fp='Vishay_SMB_SMBJ_ManufacturerLand',url='https://www.vishay.com/docs/88392/smbj.pdf')
def ic(name,ref,pins,fp,url,desc,box):
 w,h=box
 s=f'(symbol {q(name)} (pin_names (offset 0.508)) (in_bom yes) (on_board yes)'
 for k,v,x,y,hide in [('Reference',ref,0,h+6.35,False),('Value',name,0,h+3.81,False),('Footprint',LIB+':'+fp,0,0,True),('Datasheet',url,0,0,True),('Description',desc,0,0,True),('ki_keywords',name,0,0,True),('ki_fp_filters',fp.replace('_','?').replace('-','?')+'*',0,0,True)]:s+=prop(k,v,x,y,hide)
 s+=f'(symbol "{name}_0_1" (rectangle (start {-w} {h}) (end {w} {-h}) (stroke (width 0.254) (type default)) (fill (type background))))'
 s+=f'(symbol "{name}_1_1"'
 for num,pn,typ,x,y,a in pins:s+=f'(pin {typ} line (at {n(x)} {n(y)} {a}) (length 2.54) (name {q(pn)} {E()}) (number {q(num)} {E()}))'
 s+='))';symbols[LIB+':'+name]=parse(s)
ic('R-78E5.0-0.5','U',[(1,'IN','power_in',-7.62,0,0),(2,'GND','power_in',0,-7.62,90),(3,'OUT','power_out',7.62,0,180)],RECFP,'https://recom-power.com/pdf/Innoline/R-78E-0.5.pdf','Nonisolated5V0.5A switching module, RECOM Rev9/2025.',(5.08,5.08))
ic('ISO1042DWV','U',[(1,'VCC1','power_in',-7.62,12.7,270),(2,'TXD','input',-15.24,5.08,0),(3,'RXD','output',-15.24,-5.08,0),(4,'GND1','power_in',-7.62,-12.7,90),(5,'GND2','power_in',7.62,-12.7,90),(6,'CANL','bidirectional',15.24,-5.08,180),(7,'CANH','bidirectional',15.24,5.08,180),(8,'VCC2','power_in',7.62,12.7,270)],ISOFP,'https://www.ti.com/lit/ds/symlink/iso1042.pdf','Isolated CAN transceiver, DWV eight-pin package; TI SLLSF09F p4.',(12.7,10.16))
ic('PESD1CAN','D',[(1,'K1','passive',-10.16,5.08,0),(2,'K2','passive',-10.16,-5.08,0),(3,'KCOM','passive',0,-10.16,90)],'Nexperia_SOT23_PESD1CAN_Reflow','https://assets.nexperia.com/documents/data-sheet/PESD1CAN.pdf','Dual bidirectional CAN ESD suppressor; common cathode pin3 to bus ground, manufacturer Fig8.',(7.62,7.62))
ic('Conn_01x05','J',[(i,'Pin_'+str(i),'passive',-12.7,7.62-2.54*(i-1),0) for i in range(1,6)],'WirePads_1x05_P2.54mm','','Project-defined numbered wire pads, not a physical M12 connector pinout.',(10.16,10.16))
write(f'libs/symbols/{LIB}.kicad_sym','(kicad_symbol_lib (version 20241209) (generator "sailing_ui_can")\n'+'\n'.join(dump(s) for lid,s in symbols.items() if lid.startswith(LIB+':'))+'\n)\n')

def fp(name,body,pads,height,url,mask=.05,radius=.05):
 w,h=body;cx=math.ceil((max([w/2]+[abs(x)+sx/2 for _,x,y,sx,sy in pads])+.25)*20)/20;cy=math.ceil((max([h/2]+[abs(y)+sy/2 for _,x,y,sx,sy in pads])+.25)*20)/20
 s=f'(footprint {q(name)} (version 20241229) (generator "sailing_ui_can") (layer "F.Cu") (descr {q("Manufacturer land: "+url)}) (tags {q(name.replace("_"," "))}) (attr smd)'
 s+=f'(property "Reference" "REF**" (at 0 {n(-cy-1)} 0) (layer "F.SilkS") {E(1)}) (property "Value" {q(name)} (at 0 {n(cy+1)} 0) (layer "F.Fab") {E(1)})'
 pts=[(-w/2+.3,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2),(-w/2,-h/2+.3),(-w/2+.3,-h/2)]
 for (x,y),(a,b) in zip(pts,pts[1:]):s+=f'(fp_line (start {n(x)} {n(y)}) (end {n(a)} {n(b)}) (stroke (width 0.1) (type solid)) (layer "F.Fab"))'
 s+=f'(fp_text user "${{REFERENCE}}" (at 0 0 0) (layer "F.Fab") {E(min(1,w/3))})'
 s+=f'(fp_rect (start {-cx} {-cy}) (end {cx} {cy}) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd"))'
 for a,b,c,d in [(-cx,-cy,-cx+.5,-cy),(-cx,-cy,-cx,-cy+.5),(-w/2,-cy+.05,w/2,-cy+.05),(-w/2,cy-.05,w/2,cy-.05)]:s+=f'(fp_line (start {n(a)} {n(b)}) (end {n(c)} {n(d)}) (stroke (width 0.12) (type solid)) (layer "F.SilkS"))'
 for num,x,y,sx,sy in pads:s+=f'(pad {q(num)} smd {"roundrect" if radius else "rect"} (at {n(x)} {n(y)}) (size {n(sx)} {n(sy)}) (layers "F.Cu" "F.Paste" "F.Mask")'+(f' (roundrect_rratio {n(radius/min(sx,sy))})' if radius else '')+f' (solder_mask_margin {n(mask)}))'
 s+=f'(model "${{KIPRJMOD}}/libs/3dmodels/{LIB}.3dshapes/{name}.step" (offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0))))'
 # Footprint text stroke, distinct from symbol text.
 import re
 s=re.sub(r'(\(font \(size [^()]+\))\)',r'\1 (thickness 0.15))',s)
 write(f'libs/{LIB}.pretty/{name}.kicad_mod',s+'\n');fdata[name]={'body':body,'height':height,'pads':pads,'source':url,'origin':[0,0]}
fp(TCAFP,[4.4,7.8],[(i+1,-2.9,-3.575+.65*i,1.5,.45) for i in range(12)]+[(24-i,2.9,-3.575+.65*i,1.5,.45) for i in range(12)],1.2,'https://www.ti.com/lit/ds/symlink/tca9535.pdf#page=43')
fp(ISOFP,[7.5,5.85],[(i+1,-5.45,-1.905+1.27*i,1.8,.6) for i in range(4)]+[(8-i,5.45,-1.905+1.27*i,1.8,.6) for i in range(4)],2.8,'https://www.ti.com/lit/ds/symlink/iso1042.pdf#page=42',mask=.07,radius=0)
fp('Vishay_SMA_SS14_ManufacturerLand',[4.245,2.665],[(1,-1.79,0,1.7,1.68),(2,1.79,0,1.7,1.68)],2.29,'https://www.vishay.com/docs/88746/ss12.pdf#page=4',radius=0)
fp('Vishay_SMB_SMBJ_ManufacturerLand',[4.315,3.62],[(1,-1.935,0,1.72,2.18),(2,1.935,0,1.72,2.18)],2.44,'https://www.vishay.com/docs/88392/smbj.pdf#page=5',radius=0)
# Same Nexperia SOT23 manufacturer reflow geometry already audited for 2N7002.
p=R/'libs/Sailing_GNSS.pretty/Nexperia_SOT23_2N7002_Reflow.kicad_mod';t=parse(p.read_text());old=t[1];new='Nexperia_SOT23_PESD1CAN_Reflow';t[1]=new
for pr in children(t,'property'):
 if pr[1]=='Value':pr[2]=new
t[:]=[x for x in t if not(isinstance(x,list) and x[0]=='model')]
t.append(parse(f'(model "${{KIPRJMOD}}/libs/3dmodels/{LIB}.3dshapes/{new}.step" (offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))'))
write(f'libs/{LIB}.pretty/{new}.kicad_mod',dump(t)+'\n');fdata[new]={'body':[1.3,2.9],'height':1.1,'origin':[0,0],'source':'Nexperia SOT23 reflow geometry; project manufacturer audit; PESD1CAN p8'}
# Manufacturer SIP3 pitch and body bounds; retain upstream verified THT copper.
p=SH/'footprints/Converter_DCDC.pretty/Converter_DCDC_RECOM_R-78E-0.5_THT.kicad_mod';t=parse(p.read_text());t[1]=RECFP
# RECOM Rev9/2025 bottom drawing places pin1 3.21mm from the body edge.
# Upstream body uses3.31mm; translate only body/silk, never the pin grid.
for elem in children(t,'fp_line'):
 for key in ['start','end']:child(elem,key)[1]=Atom(n(float(child(elem,key)[1])+.1))
for elem in children(t,'fp_rect'):
 if child(elem,'layer')[1]=='F.CrtYd':child(elem,'start')[1]=Atom('-3.5');child(elem,'end')[1]=Atom('8.65')
for pr in children(t,'property'):
 if pr[1]=='Value':pr[2]=RECFP
t[:]=[x for x in t if not(isinstance(x,list) and x[0]=='model')]
t.append(parse(f'(model "${{KIPRJMOD}}/libs/3dmodels/{LIB}.3dshapes/{RECFP}.step" (offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))'))
write(f'libs/{LIB}.pretty/{RECFP}.kicad_mod',dump(t)+'\n')
fdata[RECFP]={'body':[11.6,8.5],'height':10.9,'origin':[2.59,2.25],'source':'RECOM Rev9/2025 p3; upstream KiCad origin at pin1; body center x2.59,y-2.25 in footprint'}
imports.append({'type':'footprint','source':str(p.relative_to(SH)),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
# Manual wire pads: five explicit positions, no unselected connector body.
t=parse((R/'libs/Sailing_Support.pretty/WirePads_1x06_P2.54mm.kicad_mod').read_text());t[1]='WirePads_1x05_P2.54mm'
for pad in children(t,'pad'):
 if pad[1]=='6':t.remove(pad)
for pr in children(t,'property'):
 if pr[1]=='Value':pr[2]=t[1]
write(f'libs/{LIB}.pretty/{t[1]}.kicad_mod',dump(t)+'\n')
write('scripts/ui-can-footprint-data.json',json.dumps(fdata,indent=2)+'\n')
write('libs/ui-can-import-provenance.json',json.dumps({'date':'2026-12-06','license':'KiCad library CC-BY-SA-4.0 with exception; see KiCad-library-LICENSE.md','imports':imports},indent=2)+'\n')
for table,uri in [('sym-lib-table',f'libs/symbols/{LIB}.kicad_sym'),('fp-lib-table',f'libs/{LIB}.pretty')]:
 t=base(table);t.append(parse(f'(lib (name "{LIB}") (type "KiCad") (uri "${{KIPRJMOD}}/{uri}") (options "") (descr "UI and isolated CAN interface"))'));write(table,dump(t)+'\n')

class Sheet:
 def __init__(self,slug,title,page,tree=None):
  self.slug=slug;self.title=title;self.page=page;self.id=child(tree,'uuid')[1] if tree else uid(slug);self.tree=tree;self.items=[];self.used={};self.parts={};self.i=0
 def add(self,s):self.items.append(parse(s))
 def ID(self):self.i+=1;return q(uid(self.slug+str(self.i)))
 def text(self,s,x,y,size=1.27):self.add(f'(text {q(s)} (at {n(x)} {n(y)} 0) {E(size,just="left")} (uuid {self.ID()}))')
 def wire(self,a,b):
  if a==b:return
  self.add(f'(wire (pts (xy {n(a[0])} {n(a[1])}) (xy {n(b[0])} {n(b[1])})) (stroke (width 0) (type default)) (uuid {self.ID()}))')
 def join(self,p):self.add(f'(junction (at {n(p[0])} {n(p[1])}) (diameter 0) (color 0 0 0 0) (uuid {self.ID()}))')
 def label(self,name,p,global_=False,angle=0):
  typ='global_label' if global_ else 'label';other=' (shape passive)' if global_ else '';extra=prop('Intersheetrefs','${INTERSHEET_REFS}',*p) if global_ else ''
  self.add(f'({typ} {q(name)}{other} (at {n(p[0])} {n(p[1])} {angle}) {E(1.016,just="right" if angle==180 else "left")} (uuid {self.ID()}) {extra})')
 def net(self,ref,pin,name,global_=False,length=5.08):
  x,y,a=self.parts[ref][str(pin)];end=(round(x-length*math.cos(math.radians(a)),6),round(y+length*math.sin(math.radians(a)),6));self.wire((x,y),end);self.label(name,end,global_,180 if a==0 else 0)
 def nc(self,ref,pin):
  x,y,_=self.parts[ref][str(pin)];self.add(f'(no_connect (at {n(x)} {n(y)}) (uuid {self.ID()}))')
 def pt(self,ref,pin):return self.parts[ref][str(pin)][:2]
 def part(self,lid,ref,x,y,value=None,fp_=None,mpn='',note='',angle=0,dnp=False):
  s=symbols[lid];self.used[lid]=s;value=value or getprop(s,'Value');foot=getprop(s,'Footprint') if fp_ is None else fp_
  z=f'(symbol (lib_id {q(lid)}) (at {n(x)} {n(y)} {angle}) (unit 1) (in_bom {"no" if ref.startswith(("#","TP")) else "yes"}) (on_board {"no" if ref.startswith("#") else "yes"}) (dnp {"yes" if dnp else "no"}) (uuid {q(uid(ref))})'
  small=ref.startswith(('R','C','D'));px=x+5.08 if small and angle==0 else x;py=y-1.27 if small and angle==0 else y-5.08 if small else y-40.64 if ref=='U1001' else y-30.48 if ref=='U1101' else y-20.32
  fields=prop('Reference',ref,px,py,False,'left' if small and angle==0 else '')+prop('Value',value,px,py+2.54,False,'left' if small and angle==0 else '')
  if angle in [90,270]:
   for a in [py,py+2.54]:fields=fields.replace(f'(at {n(px)} {n(a)} 0)',f'(at {n(px)} {n(a)} {angle})')
  z+=fields
  if ref.startswith('#'):
   z=z.replace(E(hide=False,just=''),E(hide=True,just=''))
  for k,v in [('Footprint',foot),('Datasheet',getprop(s,'Datasheet')),('MPN',mpn),('Design_Note',note),('Selection_Status','Design proposal; not user-selected MPN')]:z+=prop(k,v,x,y)
  coords={};ca=round(math.cos(math.radians(angle)));sa=round(math.sin(math.radians(angle)))
  for pin in walk(s,'pin'):
   num=child(pin,'number')[1];a=child(pin,'at');xx=float(a[1]);yy=float(a[2]);coords[num]=(round(x+xx*ca-yy*sa,6),round(y-xx*sa-yy*ca,6),(float(a[3])+angle)%360);z+=f'(pin {q(num)} (uuid {q(uid(ref+num))}))'
  z+=f'(instances (project "{PROJECT}" (path "/{ROOTID}/{self.id}" (reference {q(ref)}) (unit 1)))))';self.add(z);self.parts[ref]=coords
 def passive(self,kind,ref,x,y,value,angle=0,fp_=None,note='',dnp=False):self.part('Sailing_GNSS:'+kind+'_V',ref,x,y,value,fp_ or ('Sailing_Support:R_0603_1608Metric' if kind=='R' else 'Sailing_GNSS:C_0603_1608Metric'),note=note,angle=angle,dnp=dnp)
 def save(self):
  t=self.tree or parse(f'(kicad_sch (version 20250114) (generator "eeschema") (uuid {q(self.id)}) (paper "A4") (title_block (title {q(self.title)}) (date "2026-12-06") (rev "A2-reference") (company "Sailing analyzer")) (lib_symbols))')
  cache=child(t,'lib_symbols');existing={s[1] for s in children(cache,'symbol')}
  for lid,s in self.used.items():
   if lid not in existing:c=copy.deepcopy(s);c[1]=lid;cache.append(c)
  t.extend(self.items);write('support_'+self.slug+'.kicad_sch',dump(t)+'\n')

# Remap only four MCU labels; SPI, ADC, USB, PWM, UART0, GNSS UART/PPS unchanged.
t=base('support_rak3112.kicad_sch');mapping={'HOST_RESET_HIGH':'CAN_TX','BUZZ_EN1':'UI_SCL','BUZZ_EN2':'UI_SDA','PANEL_BUTTON_N':'UI_INT_N','BNO_RST_N':'CAN_RX'}
for l in children(t,'global_label'):
 if l[1] in mapping:l[1]=mapping[l[1]]
for tx in children(t,'text'):
 if str(tx[1]).startswith('RAK3112 RF'):tx[1]='RAK3112 RF / 16MB Flash / 8MB PSRAM\nGPIO38/42: CAN TX/RX; GPIO40/41: UI SCL/SDA; RTC GPIO2: button wake INT.'
write('support_rak3112.kicad_sch',dump(t)+'\n')

# Second IP68 button uses spare IO2 ESD channel; direct RC nearby.
t=base('support_interfaces.kicad_sch');s=Sheet('interfaces','Panel buttons, ADC and RF',4,t)
for tx in children(t,'text'):
 if str(tx[1]).startswith('External button'):tx[1]='Two external IP68 button inputs / battery ADC / RF matching\nButton MPN unselected; both inputs now go to TCA9535. RF shunt capacitors remain DNP.'
u=next(x for x in children(t,'symbol') if getprop(x,'Reference')=='U401');setprop(u,'Design_Note','Both channels used: IO1 button1, IO2 button2; each cable ESD-clamped before its 1k resistor.')
for nc in list(children(t,'no_connect')):
 if [float(v) for v in child(nc,'at')[1:]] in [[99.06,90.17],[129.54,90.17]]:t.remove(nc)
s.wire((99.06,90.17),(93.98,90.17));s.label('BUTTON2_CABLE',(93.98,90.17),angle=180)
s.wire((129.54,90.17),(134.62,90.17));s.label('BUTTON2_CABLE',(134.62,90.17))
button2_start=len(s.items)
s.part('Sailing_Support:Conn_01x02','J402',63.5,160.02,'IP68_BUTTON2_WIRES',note='External SPST-NO button to GND; detailed button MPN pending.',angle=180)
s.passive('R','R405',190.5,144.78,'10k');s.passive('R','R406',158.75,158.75,'1k',90);s.passive('C','C403',190.5,171.45,'100nF')
s.net('J402',1,'BUTTON2_CABLE');s.net('J402',2,'GND',True);s.net('R405',1,'+3V3',True)
s.net('R406',1,'BUTTON2_CABLE');s.wire(s.pt('R406',2),(190.5,158.75));s.wire(s.pt('R405',2),(190.5,158.75));s.wire((190.5,158.75),s.pt('C403',1));s.join((190.5,158.75));s.label('PANEL_BUTTON2_N',(190.5,158.75),True);s.net('C403',2,'GND',True)
for item in s.items[button2_start:]:
 for key in ['at','xy']:
  for point in walk(item,key):point[1]=Atom(n(float(point[1])+101.6))
s.save()

# UI expander, LEDs and default states.
s=Sheet('ui','Two buttons / four LEDs / low-speed GPIO expander',10)
s.text('TCA9535 @ 0x20 / 3.3V / four independent active-low LEDs\nINT -> RTC GPIO2: either button wakes Light/Deep-sleep; keep expander3.3V on.',15.24,15.24)
s.part(LIB+':TCA9535PWR','U1001',86.36,91.44,mpn='TCA9535PWR',note='A2:A0=000 -> 7-bit0x20. TI RevF. POR inputs; unused ports require bias resistors.')
for p in [2,3,21]:
 x,y,_=s.parts['U1001'][str(p)];s.wire((x,y),(60.96,y))
s.wire((60.96,106.68),(60.96,111.76));s.join((60.96,109.22));s.label('GND',(60.96,111.76),True,180)
s.net('U1001',24,'+3V3',True);s.net('U1001',12,'GND',True)
s.net('U1001',1,'UI_INT_N',True)
s.passive('R','R1018',30.48,99.06,'10k',note='TI INT pullup; RTC GPIO2 active-low wake. Keep expander powered in sleep.');s.net('R1018',1,'+3V3',True);s.net('R1018',2,'UI_INT_N',True)
for pin,net,x,r in [(23,'UI_SDA',40.64,'R1005'),(22,'UI_SCL',50.8,'R1006')]:
 y=s.pt('U1001',pin)[1];s.wire(s.pt('U1001',pin),(x,y));s.label(net,(x,y),True,180);s.passive('R',r,x,y-12.7,'4.7k');s.wire(s.pt(r,2),(x,y));s.join((x,y));s.net(r,1,'+3V3',True)
for p,net,g in [(4,'LED1_N',False),(5,'LED2_N',False),(6,'LED3_N',False),(7,'LED4_N',False),(8,'PANEL_BUTTON_N',True),(9,'PANEL_BUTTON2_N',True),(10,'BUZZ_EN1',True),(11,'BUZZ_EN2',True),(13,'HOST_RESET_HIGH',True),(14,'BNO_RST_N',True)]:s.net('U1001',p,net,g)
for i,p in enumerate(range(15,21),1):
 net=f'UI_UNUSED_{p}';s.net('U1001',p,net);x=35.56+30.48*i;s.passive('R',f'R{1011+i}',x,147.32,'10k');s.net(f'R{1011+i}',1,net);s.net(f'R{1011+i}',2,'GND',True)
for i,y in enumerate([45.72,68.58,91.44,114.3],1):
 r='R'+str(1000+i);d='D'+str(1000+i);s.passive('R',r,198.12,y,'1k provisional',90,note='Initial low-current limit; verify LED Vf/daylight brightness after colour/MPN selection.')
 s.part(LIB+':LED',d,226.06,y,'LED'+str(i)+' / MPN TBD',fp_='',note='User: single-colour independent on/off. Colour, package and MPN unselected.',angle=180)
 s.net(r,1,'+3V3',True);s.wire(s.pt(r,2),s.pt(d,2));s.wire(s.pt(d,1),(254,y));s.label('LED'+str(i)+'_N',(254,y))
 pull='R'+str(1006+i);s.passive('R',pull,241.3,y-10.16,'100k',note='Defines valid high input and LED-off during POR input state.');s.wire(s.pt(pull,2),(241.3,y));s.join((241.3,y));s.net(pull,1,'+3V3',True)
s.passive('C','C1001',157.48,45.72,'100nF');s.net('C1001',1,'+3V3',True);s.net('C1001',2,'GND',True)
s.text('P00..03: LED1..4; P04/05: button1/2; P06/07: buzzer enables; P10/P11: GNSS/BNO reset.\nP12..17: 10k to GND. Read both input ports and check INT high before sleep.\nLED resistor values and footprints remain provisional until LED selection.',15.24,184.15,1.016);s.save();uisheet=s

# Isolated CAN, network-powered side and protection.
s=Sheet('can','NMEA 2000 physical interface / isolated CAN',11)
s.text('ESP32-S3 TWAI / Classical CAN 250 kbit/s / ISO1042DWVR\nBus side powered by fused NMEA 2000 NET_S (9-16V). GND and N2K_GND stay separate.',15.24,15.24)
s.part(LIB+':ISO1042DWV','U1101',129.54,71.12,mpn='ISO1042DWVR',note='TI SLLSF09F p4 DWV8. 3.3V logic; isolated5V bus side. Not an NMEA certification claim.')
for pin,net,g in [(1,'+3V3',True),(2,'CAN_TX',True),(3,'CAN_RX',True),(4,'GND',True),(5,'N2K_GND',False),(6,'N2K_CANL',False),(7,'N2K_CANH',False),(8,'N2K_5V',False)]:s.net('U1101',pin,net,g)
s.passive('R','R1101',81.28,50.8,'10k');s.net('R1101',1,'+3V3',True);s.net('R1101',2,'CAN_TX',True)
for ref,x,net,g in [('C1101',45.72,'+3V3',True),('C1102',175.26,'N2K_5V',False)]:
 s.passive('C',ref,x,71.12,'100nF');s.net(ref,1,net,g);s.net(ref,2,'GND' if g else 'N2K_GND',g)
s.part(LIB+':Conn_01x05','J1101',254,83.82,'N2K_5_WIRES',note='Logical wire-pad numbering only:1 shield,2 NET_S,3 NET_C,4 CANH,5 CANL. Physical connector MPN/pinout must be verified.')
for p,net in [(1,'N2K_SHIELD'),(2,'N2K_NET_S'),(3,'N2K_GND'),(4,'N2K_CANH'),(5,'N2K_CANL')]:s.net('J1101',p,net)
s.part(LIB+':PESD1CAN','D1103',218.44,50.8,'PESD1CAN',mpn='PESD1CAN,215',note='Nexperia Rev4 Fig8; pin3 common cathode to bus ground. Place next to connector.')
s.net('D1103',1,'N2K_CANH');s.net('D1103',2,'N2K_CANL');s.net('D1103',3,'N2K_GND')
s.passive('R','R1102',177.8,104.14,'120R / DNP',dnp=True,note='Bench/end-of-backbone option ONLY; normal drop node leaves unpopulated.');s.net('R1102',1,'N2K_CANH');s.net('R1102',2,'N2K_CANL')
s.part('Sailing_GNSS:TestPoint','TP1101',261.62,43.18,'SHIELD',note='Shield kept separate from both circuit grounds. Cable/chassis termination needs mechanical design.');s.net('TP1101',1,'N2K_SHIELD')
s.part(LIB+':R-78E5.0-0.5','U1102',137.16,139.7,mpn='R-78E5.0-0.5',note='RECOM Rev9/2025:7-28V input;5V0.5A; 2% min recommended load; optional10uF in/out.')
s.part(LIB+':SS14','D1101',55.88,139.7,'SS14',mpn='SS14-E3/5AT',angle=180,note='Series reverse-polarity block;40V rating. Vishay88746.')
s.net('D1101',2,'N2K_NET_S');s.wire(s.pt('D1101',1),s.pt('U1102',1));s.label('N2K_VIN',(88.9,139.7));s.net('U1102',2,'N2K_GND')
s.part(LIB+':SMBJ16CA','D1102',76.2,152.4,'SMBJ16CA',mpn='SMBJ16CA-E3/52',angle=90,note='16V standoff,26V rated clamp below converter28V limit; verify surge with PCB inductance.')
# D_TVS pin2 is upward after90deg rotation.
s.wire(s.pt('D1102',2),(76.2,139.7));s.join((76.2,139.7));s.net('D1102',1,'N2K_GND')
s.passive('C','C1103',106.68,152.4,'10uF 50V',fp_='Sailing_Support:C_0805_2012Metric',note='Verify effective capacitance at16V after exact MPN selection.');s.wire(s.pt('C1103',1),(106.68,139.7));s.join((106.68,139.7));s.net('C1103',2,'N2K_GND')
s.wire(s.pt('U1102',3),(241.3,139.7));s.label('N2K_5V',(241.3,139.7))
for ref,x,value,kind in [('C1104',177.8,'10uF 16V','C'),('R1103',218.44,'470R','R')]:
 s.passive(kind,ref,x,152.4,value,note='R1103 ensures >10mA converter minimum load; dissipation53mW nominal.' if kind=='R' else 'RECOM optional output bypass; total <220uF.')
 s.wire(s.pt(ref,1),(x,139.7));s.join((x,139.7));s.net(ref,2,'N2K_GND')
for ref,x,net in [('#FLG1101',20.32,'N2K_VIN'),('#FLG1102',45.72,'N2K_GND')]:
 s.part('Sailing_GNSS:PWR_FLAG',ref,x,116.84,note='Externally supplied through fused NMEA2000 network and series diode.');s.net(ref,1,net)
s.text('No termination fitted on a drop node. Shield is not bonded to battery GND.\nN2K protocol/address claim/PGNs, input LEN, EMC and cable/connector testing remain required.\nRECOM conducted-emissions filter is not fitted; evaluate manufacturer filter after bench measurements.',15.24,184.15,1.016);s.save();cansheet=s

# Add two sheets and fit root index to five rows without changing existing UUIDs/pages.
for s in [uisheet,cansheet]:root.append(parse(f'(sheet (at 0 0) (size 165 24) (stroke (width 0.254) (type default)) (fill (color 0 0 0 0)) (uuid {q(s.id)}) {prop("Sheetname",s.title,0,0,False)} {prop("Sheetfile","support_"+s.slug+".kicad_sch",0,0,False)} (instances (project "{PROJECT}" (path "/{ROOTID}" (page "{s.page}")))))'))
for i,sh in enumerate(children(root,'sheet')):
 x=25+190*(i%2);y=53+41*(i//2);child(sh,'at')[1:]=[Atom(str(x)),Atom(str(y))];child(sh,'size')[1:]=[Atom('165'),Atom('24')]
 for p in children(sh,'property'):child(p,'at')[1:]=[Atom(str(x+82.5)),Atom(str(y-2 if p[1]=='Sheetname' else y+26)),Atom('0')]
for sh in children(root,'sheet'):
 if getprop(sh,'Sheetfile')=='support_interfaces.kicad_sch':setprop(sh,'Sheetname','Two panel buttons, battery ADC and RF interfaces')
write(PROJECT+'.kicad_sch',dump(root)+'\n')
mp.write_text(json.dumps(outputs,indent=2)+'\n')
print('Wrote',len(outputs),'guarded files; UI and isolated CAN sheets added.')
