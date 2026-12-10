#!/usr/bin/env python3
"""One-shot, backed-up incremental expansion; never replay over edited CAD."""
from pathlib import Path
import copy, hashlib, json, shutil, uuid
from support_sexpr import Atom as A, parse, dump, child, children, walk, getprop, setprop
from build_manufacturer_lands import build as land
R=Path(__file__).resolve().parents[2]; P=R.parent
K=Path('/Applications/KiCad/KiCad.app/Contents/SharedSupport')
L='sailing_device_reference'; B=R/'support/reports/expansion-before'; OUT=R/'support/reports/expansion-migration.json'
assert not OUT.exists(), 'Already applied; preserve subsequent edits.'
assert not B.exists(), 'Backup exists; inspect interrupted run before continuing.'
B.mkdir()
backup=[*R.glob('*.kicad_*'),*R.glob('sheets/*.kicad_sch'),R/f'libs/{L}.kicad_sym',
 R/'support/reports/support-netlist.xml',R/'support/reports/module-pinmap.json',
 R/'support/scripts/export_module_pinmap.py',R/'support/scripts/export_connector_table.py',
 *R.glob('support/docs/*.md'),P/'specs/README.md',P/'AGENTS.md',
 P/'outputs/01a24af4-7313-7d73-ad4b-991217d8d4cc/경기정_부품목록_ESP32_전체핀맵.xlsx']
for p in backup:
 if p.is_file():
  dest=B/p.relative_to(P);dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dest)
def uid(s):return str(uuid.uuid5(uuid.NAMESPACE_URL,'sailing:expansion:20261208:'+s))
def n(v):return A(f'{v:g}')
def pos(x,y,a=0):return [A('at'),n(x),n(y),n(a)]
def eff(size=1.016):return [A('effects'),[A('font'),[A('size'),n(size),n(size)]]]
def prop(k,v,x=0,y=0,hide=False):
 z=[A('property'),k,v,pos(x,y),eff()]
 if hide:z[-1].append(A('hide'))
 return z
libpath=R/f'libs/{L}.kicad_sym';lib=parse(libpath.read_text());symbols={x[1]:x for x in children(lib,'symbol')}
fpdir=R/f'libs/{L}.pretty';models=R/f'libs/3dmodels/{L}.3dshapes';sources=R/'libs/3dmodels/source/expansion-20261208';sources.mkdir()
assets=[]
def model(name):return parse(f'(model "${{KIPRJMOD}}/libs/3dmodels/{L}.3dshapes/{name}.step" (offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))')
def copyfp(family,name,new=None):
 new=new or name;src=K/f'footprints/{family}.pretty/{name}.kicad_mod';f=parse(src.read_text());f[1]=new
 f[:]=[x for x in f if not(isinstance(x,list) and x[0]=='model')]
 for p in children(f,'property'):
  if p[1]=='Value':p[2]=new
 f.append(model(new));shutil.copy2(src,sources/src.name)
 step=K/f'3dmodels/{family}.3dshapes/{name}.step'
 if step.exists():shutil.copy2(step,models/(new+'.step'));shutil.copy2(step,sources/(name+'.step'))
 assets.append({'name':new,'source':str(src),'step_available':step.exists()})
 return f
gh='JST_GH_SM12B-GHS-TB_1x12-1MP_P1.25mm_Horizontal'
(fpdir/(gh+'.kicad_mod')).write_text(dump(copyfp('Connector_JST',gh))+'\n')
grove='Grove_1x04_P2mm_ManufacturerDrill'
f=copyfp('Connector','NS-Tech_Grove_1x04_P2mm_Vertical',grove)
for p in children(f,'pad'):child(p,'drill')[1]=n(.8)
child(f,'descr')[1]='Seeed 3470130P1 / SHENZHEN NS-TECH 1125S-4P: 2.00mm pitch, finished drill0.80mm. Official KiCad pad diameter1.524mm retained; project annulus0.362mm. Nominal body envelope STEP.'
(fpdir/(grove+'.kicad_mod')).write_text(dump(f)+'\n')
ufl='U.FL_Hirose_U.FL-R-SMT-1_ManufacturerPaste'
f=copyfp('Connector_Coaxial','U.FL_Hirose_U.FL-R-SMT-1_Vertical',ufl)
for p in list(children(f,'pad')):
 layers=child(p,'layers');layers[:]=[x for x in layers if x!='F.Paste']
 paste=copy.deepcopy(p);paste[1]='';child(paste,'layers')[:]=[A('layers'),'F.Paste']
 child(paste,'size')[1:]=[n(.85),n(.8)] if p[1]=='1' else [n(2),n(.9)]
 f.append(paste)
child(f,'descr')[1]='Hirose U.FL catalog Aug2025 p12; official KiCad copper retained; manufacturer separate paste apertures SIG0.85x0.80, GND2.00x0.90mm (90deg rotated). 0.10/0.12mm stencil. Verify cable retention and RF clearance.'
(fpdir/(ufl+'.kicad_mod')).write_text(dump(f)+'\n')
dgk='TI_DGK0008A_VSSOP-8_ManufacturerLand'
f=parse(land(dgk,dict(body=(3,3),court=(3.2,1.8),size=(1.4,.45),radius=.05,pads=[(i,-2.2,-.975+(i-1)*.65) for i in range(1,5)]+[(i,2.2,.975-(i-5)*.65) for i in range(5,9)],url='https://www.ti.com/lit/ds/symlink/tca4307.pdf',source='TCA4307 RevB p23 DGK0008A 4214862/A; manufacturer land',paste=0)))
f.append(model(dgk));(fpdir/(dgk+'.kicad_mod')).write_text(dump(f)+'\n')
for family,src,dst in [('Package_SO','MSOP-8_3x3mm_P0.65mm',dgk),('Package_TO_SOT_SMD','SOT-363_SC-70-6','TI_DCK0006A_SC-70-6_ManufacturerLand')]:
 path=K/f'3dmodels/{family}.3dshapes/{src}.step';shutil.copy2(path,models/(dst+'.step'));shutil.copy2(path,sources/path.name)
# Add model to existing verified DCK land only if missing; do not change its pads.
dck=fpdir/'TI_DCK0006A_SC-70-6_ManufacturerLand.kicad_mod';f=parse(dck.read_text())
if not children(f,'model'):f.append(model(dck.stem));dck.write_text(dump(f)+'\n')
def block(name,ref,fp,mpn,url,pins,w=10.16,h=10.16):
 s=[A('symbol'),name,[A('pin_names'),[A('offset'),n(.508)]],[A('exclude_from_sim'),A('no')],[A('in_bom'),A('yes')],[A('on_board'),A('yes')]]
 for k,v in [('Reference',ref),('Value',name),('Footprint',L+':'+fp),('Datasheet',url),('MPN',mpn),('Description',name+'; all physical electrical pins visible'),('ki_keywords',name),('ki_fp_filters',fp.replace('_','?')+'*')]:s.append(prop(k,v,hide=k not in ('Reference','Value')))
 s.append(parse(f'(symbol "{name}_0_1" (rectangle (start {-w} {h}) (end {w} {-h}) (stroke (width 0.254) (type default)) (fill (type background))))'))
 unit=[A('symbol'),name+'_1_1']
 for num,pname,typ,x,y,a in pins:
  unit.append([A('pin'),A(typ),A('line'),pos(x,y,a),[A('length'),n(3.81)],[A('name'),pname,eff()],[A('number'),str(num),eff()]])
 s.append(unit);lib.append(s);symbols[name]=s
block('TPS22919DCK','U','TI_DCK0006A_SC-70-6_ManufacturerLand','TPS22919DCKR','https://www.ti.com/lit/ds/symlink/tps22919.pdf',[(1,'IN','power_in',-13.97,5.08,0),(2,'GND','power_in',-13.97,0,0),(3,'ON','input',-13.97,-5.08,0),(6,'OUT','power_out',13.97,5.08,180),(5,'QOD','passive',13.97,0,180),(4,'NC','no_connect',13.97,-5.08,180)],h=7.62)
block('TCA4307DGK','U',dgk,'TCA4307DGKR','https://www.ti.com/lit/ds/symlink/tca4307.pdf',[(1,'EN','input',-16.51,7.62,0),(2,'SCLOUT','bidirectional',-16.51,2.54,0),(3,'SCLIN','bidirectional',-16.51,-2.54,0),(4,'GND','power_in',-16.51,-7.62,0),(8,'VCC','power_in',16.51,7.62,180),(7,'SDAOUT','bidirectional',16.51,2.54,180),(6,'SDAIN','bidirectional',16.51,-2.54,180),(5,'READY','open_collector',16.51,-7.62,180)],w=12.7)
display_pins=['3V3','GND','SCK','MOSI','CS','DC','RESET_N','BUSY','DISP_EN','GND','SCL','SDA']
block('JST_SM12B-GHS-TB_DISPLAY','J',gh,'SM12B-GHS-TB(LF)(SN)','https://www.jst.com/wp-content/uploads/2025/06/eGH.pdf',[(i,name,'passive',-13.97,13.97-(i-1)*2.54,0) for i,name in enumerate(display_pins,1)],h=16.51)
block('Grove_I2C_3V3','J',grove,'Seeed 110990030 / NS-TECH 1125S-4P','https://statics3.seeedstudio.com/images/opl/datasheet/3470130P1.pdf',[(i,name,'passive',-13.97,3.81-(i-1)*2.54,0) for i,name in enumerate(['SCL','SDA','VCC','GND'],1)],h=6.35)
block('U.FL_GNSS_OPTION','J',ufl,'U.FL-R-SMT-1(80)','https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/8850/PdfFile_828479.pdf',[(1,'RF','passive',-13.97,2.54,0),(2,'GND','passive',-13.97,-2.54,0)],h=5.08)
libpath.write_text(dump(lib)+'\n')
rootpath=R/(L+'.kicad_sch');root=parse(rootpath.read_text());rootid=child(root,'uuid')[1]
def new_sheet(filename,title):
 sid=uid(filename)
 return parse(f'(kicad_sch (version 20250114) (generator "eeschema") (uuid "{sid}") (paper "A4") (title_block (title "{title}") (date "2026-12-08") (rev "Expansion review")) (lib_symbols) (embedded_fonts no))')
sch=None;path=None;instances={}
def cache(name):
 c=child(sch,'lib_symbols')
 if not any(x[1]==L+':'+name for x in children(c,'symbol')):
  z=copy.deepcopy(symbols[name]);z[1]=L+':'+name;c.append(z)
def inst(name,ref,x,y,value=None,dnp=False,note=''):
 cache(name);s=symbols[name]
 z=[A('symbol'),[A('lib_id'),L+':'+name],pos(x,y),[A('unit'),n(1)],[A('in_bom'),A('yes')],[A('on_board'),A('yes')],[A('dnp'),A('yes' if dnp else 'no')],[A('uuid'),uid(ref)]]
 top=max([float(child(p,'at')[2]) for p in walk(s,'pin')]+[5.08])+5.08
 for k,v in [('Reference',ref),('Value',value or name),('Footprint',getprop(s,'Footprint')),('Datasheet',getprop(s,'Datasheet')),('MPN',getprop(s,'MPN')),('Design_Note',note),('Selection_Status','Engineering implementation; not purchase or manufacturing approval')]:
  px,py=x,y
  if k=='Reference':py=y-top
  if k=='Value':py=y-top+2.54
  z.append(prop(k,v,px,py,k not in ('Reference','Value')))
 for p in walk(s,'pin'):z.append([A('pin'),child(p,'number')[1],[A('uuid'),uid(ref+':'+child(p,'number')[1])]])
 z.append(parse(f'(instances (project "{L}" (path "{path}" (reference "{ref}") (unit 1))))'))
 sch.append(z);instances[ref]=z;return z
def point(ref,num):
 z=instances[ref];s=symbols[child(z,'lib_id')[1].split(':')[1]];pin=next(p for p in walk(s,'pin') if child(p,'number')[1]==str(num));at=child(z,'at');pa=child(pin,'at');return (float(at[1])+float(pa[1]),float(at[2])-float(pa[2]))
def wire(a,b):
 if a==b:return
 assert a[0]==b[0] or a[1]==b[1],(a,b)
 sch.append(parse(f'(wire (pts (xy {a[0]:g} {a[1]:g}) (xy {b[0]:g} {b[1]:g})) (stroke (width 0) (type default)) (uuid "{uid(str(path)+str(a)+str(b))}"))'))
def label(net,p,a=0):
 z=[A('global_label'),net,[A('shape'),A('passive')],pos(*p,a),eff(),[A('uuid'),uid(str(path)+net+str(p))],prop('Intersheetrefs','${INTERSHEET_REFS}',*p,True)]
 z[4].append([A('justify'),A('left' if a==0 else 'right')]);sch.append(z)
def conn(ref,num,net,length=5.08):
 p=point(ref,num);s=symbols[child(instances[ref],'lib_id')[1].split(':')[1]];pin=next(p for p in walk(s,'pin') if child(p,'number')[1]==str(num));a=int(child(pin,'at')[3]);q=(p[0]-length,p[1]) if a==0 else (p[0]+length,p[1]) if a==180 else (p[0],p[1]-length) if a==270 else (p[0],p[1]+length)
 wire(p,q);label(net,q,180 if a==0 else 0)
def nc(ref,num):
 p=point(ref,num);sch.append(parse(f'(no_connect (at {p[0]:g} {p[1]:g}) (uuid "{uid(ref+"nc"+str(num))}"))'))
def text(txt,x,y,size=1.27):
 z=[A('text'),txt,pos(x,y),eff(size),[A('uuid'),uid(str(path)+txt)]];z[3].append([A('justify'),A('left')]);sch.append(z)
def resistor(ref,val,x,y,left,right,dnp=False,note=''):
 z=inst('R_H',ref,x,y,val,dnp,note);setprop(z,'Footprint',L+':R_0603_1608Metric');conn(ref,1,left);conn(ref,2,right)
def cap(ref,val,x,y,net):
 z=inst('C_V',ref,x,y,val);setprop(z,'Footprint',L+':C_0603_1608Metric');
 for i,p in enumerate(children(z,'property')[:2]):child(p,'at')[1:3]=[n(x+8.89),n(y-1.27+i*2.54)]
 conn(ref,1,net);conn(ref,2,'GND')
def sheetbox(parent,name,file,x,y,w,h,subid,page,parentpath):
 z=parse(f'(sheet (at {x} {y}) (size {w} {h}) (stroke (width 0.1524) (type solid)) (fill (color 0 0 0 0)) (uuid "{subid}"))')
 z.extend([prop('Sheetname',name,x,y-2.54),prop('Sheetfile',file,x,y+h+2.54)])
 z.append(parse(f'(instances (project "{L}" (path "{parentpath}" (page "{page}"))))'));parent.append(z)
# Main module GPIO reassignment, leaving every other connection and UUID intact.
p=R/'sheets/support_rak3112.kicad_sch';sch=parse(p.read_text());path='rak'
for z in children(sch,'global_label'):
 if z[1] in ('CAN_TX','CAN_RX','UI_SDA'):z[1]={'CAN_TX':'MCU_GPIO38','CAN_RX':'MCU_GPIO42','UI_SDA':'DISP_SCK_HOST'}[z[1]]
sch[:]=[z for z in sch if not(isinstance(z,list) and z[0]=='no_connect' and tuple(map(float,child(z,'at')[1:3]))==(128.27,123.19))]
wire((128.27,123.19),(132.08,123.19));label('UI_SDA',(132.08,123.19))
for z in children(sch,'text'):
 z[1]=z[1].replace('UI40/41','UI40/9').replace('GPIO9 spare','GPIO9 UI SDA').replace('CAN38/42','CAN or display38/42').replace('UI 40/41','UI 40/9')
text('UI SDA restored to GPIO9. GPIO41 = display SCK.\nGPIO38/42 -> assembly selector sheet; never fit CAN and SPI display together.',171.45,165.1,1.016)
p.write_text(dump(sch)+'\n')
# Reuse existing expander pulldowns; convert the six local nets to global control ports.
p=R/'sheets/support_ui.kicad_sch';sch=parse(p.read_text());path='ui'
roles={15:'DISP_DC',16:'DISP_RST_N',17:'DISP_BUSY',18:'DISP_EN',19:'GROVE_PWR_EN',20:'GROVE_BUS_EN'}
for z in list(children(sch,'label')):
 if z[1].startswith('UI_UNUSED_'):
  net=roles[int(z[1].rsplit('_',1)[1])];pnt=tuple(map(float,child(z,'at')[1:3]));sch.remove(z);label(net,pnt)
for z in children(sch,'text'):
 if 'P12' in z[1]:z[1]='P12 DC / P13 RESET_N / P14 BUSY input / P15 DISP_EN\nP16 Grove power / P17 Grove bus enable. Existing10k pulldowns = safe OFF.\nWrite output latches LOW before configuring outputs; read both input ports to clear INT.'
p.write_text(dump(sch)+'\n')
# Add a global RF match node, preserving the complete existing matching/DC block network.
p=R/'sheets/support_gnss.kicad_sch';sch=parse(p.read_text());path='gnss'
rf=next(z for z in children(sch,'label') if z[1]=='RF_MATCH');rfp=tuple(map(float,child(rf,'at')[1:3]));sch.remove(rf);label('GNSS_RF_SELECTED',rfp)
for z in children(sch,'symbol'):
 if getprop(z,'Reference')=='R43':setprop(z,'Design_Note','Onboard patch selector/matching series element; fitted by default. Remove when fitting external RF selector R81. Never fit both.')
text('RF option: R43 = onboard patch (default), R81 = external J14 (DNP).\nFit one RF path only. C49 remains DC block; external active antenna needs separate bias.',40.64,208.28,1.016)
p.write_text(dump(sch)+'\n')
# Extension top sheet: selection, adapter interface and RF option.
name='support_expansion_select.kicad_sch';sch=new_sheet(name,'Display / CAN and GNSS assembly options');sid=child(sch,'uuid')[1];path='/'+rootid+'/'+sid
sheetbox(root,'Selectable display / Grove / GNSS expansion','sheets/'+name,215,258,165,24,sid,13,'/'+rootid)
text('ASSEMBLY OPTIONS - OPEN LINKS BY DEFAULT',20.32,17.78,1.524)
text('R71/R72 = CAN; R73/R74/R75 = software-SPI display. Mutually exclusive.\nI2C OLED remains available on GPIO9/40 in either build. SD and LoRa SPI buses unchanged.',20.32,25.4,1.016)
for args in [('R71','0R',58.42,45.72,'MCU_GPIO38','CAN_TX'),('R72','0R',58.42,63.5,'MCU_GPIO42','CAN_RX'),('R73','0R',58.42,81.28,'MCU_GPIO38','DISP_MOSI'),('R74','0R',58.42,99.06,'MCU_GPIO42','DISP_CS'),('R75','33R',58.42,116.84,'DISP_SCK_HOST','DISP_SCK'),('R76','0R',58.42,134.62,'+3V3','DISP_3V3')]:resistor(*args,dnp=True,note='Assembly selector; see expansion-selection.md. R75 series damping initial value, not measured timing.')
inst('JST_SM12B-GHS-TB_DISPLAY','J12',223.52,76.2,value='GH12 DISPLAY')
for i,net in enumerate(['DISP_3V3','GND','DISP_SCK','DISP_MOSI','DISP_CS','DISP_DC','DISP_RST_N','DISP_BUSY','DISP_EN','GND','UI_SCL','UI_SDA'],1):conn('J12',i,net)
cap('C61','1uF',256.54,59.69,'DISP_3V3');cap('C62','100nF',256.54,88.9,'DISP_3V3')
text('3.3V host interface, not a raw-panel FPC.\nPanel adapter provides required rails and Sharp COM inversion.\nNo MISO. CS polarity is panel-specific.\nFit R76 only when using display; internal harness, not waterproof.',172.72,111.76,1.016)
resistor('R81','0R',187.96,153.67,'GNSS_RF_SELECTED','GNSS_RF_EXTERNAL',True,'External RF selector. R43 must be removed. Keep short 50ohm path with no long branch stub.')
inst('U.FL_GNSS_OPTION','J14',256.54,153.67,value='U.FL GNSS',dnp=True)
conn('J14',1,'GNSS_RF_EXTERNAL');conn('J14',2,'GND')
text('RF port has NO antenna DC power.\nPassive antenna or externally biased adapter only.\nJ14 is GNSS option; RAK MHF4 remains unchanged.',165.1,177.8,1.016)
grovesid=uid('support_grove.kicad_sch');sheetbox(sch,'3.3V Grove - power reset and bus isolation','support_grove.kicad_sch',20.32,157.48,111.76,15.24,grovesid,14,path)
(R/'sheets'/name).write_text(dump(sch)+'\n')
# Grove sheet, physically numbered ICs and explicit pullups/power paths.
sch=new_sheet('support_grove.kicad_sch','Grove 3.3V power reset and I2C isolation');path='/'+rootid+'/'+sid+'/'+grovesid
text('GROVE 3.3V ONLY - INTERNAL SENSOR HARNESS',20.32,17.78,1.524)
inst('TPS22919DCK','U18',81.28,48.26)
conn('U18',1,'+3V3');conn('U18',2,'GND');conn('U18',3,'GROVE_PWR_EN');conn('U18',6,'GROVE_3V3');nc('U18',4)
# QOD resistor connects directly to the device, not merely through distant labels.
z=inst('R_H','R80',114.3,48.26,'1k');setprop(z,'Footprint',L+':R_0603_1608Metric');wire(point('U18',5),point('R80',1));conn('R80',2,'GROVE_3V3')
cap('C63','1uF',27.94,43.18,'+3V3');cap('C64','1uF',162.56,43.18,'GROVE_3V3')
inst('TCA4307DGK','U19',96.52,109.22)
for num,net in {1:'GROVE_BUS_EN',2:'GROVE_SCL',3:'UI_SCL',4:'GND',5:'GROVE_READY',6:'UI_SDA',7:'GROVE_SDA',8:'+3V3'}.items():conn('U19',num,net)
cap('C65','100nF',144.78,88.9,'+3V3')
for args in [('R77','4.7k',193.04,78.74,'GROVE_3V3','GROVE_SCL'),('R78','4.7k',193.04,99.06,'GROVE_3V3','GROVE_SDA'),('R79','10k',193.04,119.38,'+3V3','GROVE_READY')]:resistor(*args)
inst('Grove_I2C_3V3','J13',251.46,48.26,value='GROVE 3V3')
for num,net in enumerate(['GROVE_SCL','GROVE_SDA','GROVE_3V3','GND'],1):conn('J13',num,net)
cap('C66','100nF',256.54,109.22,'GROVE_3V3')
inst('TestPoint','TP13',193.04,139.7,value='READY');conn('TP13',1,'GROVE_READY')
text('Reset sequence: BUS_EN=0 -> PWR_EN=0 -> discharge/settle -> PWR_EN=1 -> sensor startup -> BUS_EN=1.\nR58/R59 (UI sheet) hold enables LOW at reset. Keep the expander powered for button wake.\nTCA4307 VCC stays3.3V; EN=0 isolates SDA/SCL and disables precharge. Never leave BUS_EN high with sensor power OFF.\nTCA4307:400kHz maximum, stuck-low recovery ~40ms / up to16 clocks. Actual bus loading requires measurement.\nNo5V or externally powered Grove device. TPS22919 is not a reverse-current blocker or a100mA current limiter.\n3.3V sensor budget:100mA initial allocation, to be checked against system supply and selected sensor.',20.32,165.1,1.016)
(R/'sheets/support_grove.kicad_sch').write_text(dump(sch)+'\n');rootpath.write_text(dump(root)+'\n')
(sources/'sources.json').write_text(json.dumps({'date':'2026-12-08','license':'Official KiCad libraries: CC-BY-SA4.0 with exception; see libs/KiCad-library-LICENSE.md','assets':assets,'limits':'Grove STEP is a generated nominal envelope, not manufacturer fit CAD. Other STEP sources are official KiCad nominal models. No final cable retention validation.'},indent=2)+'\n')
changed=[rootpath,libpath,*[R/'sheets'/x for x in ['support_rak3112.kicad_sch','support_ui.kicad_sch','support_gnss.kicad_sch','support_expansion_select.kicad_sch','support_grove.kicad_sch']]]
OUT.write_text(json.dumps({'date':'2026-12-08','before':str(B.relative_to(R)),'after_sha256':{str(p.relative_to(R)):hashlib.sha256(p.read_bytes()).hexdigest() for p in changed},'scope':'Schematic and libraries only; PCB placement/routing not updated by this script.'},indent=2)+'\n')
print('Added selectable display/CAN, Grove power+buffer, external GNSS RF option; existing unrelated UUIDs preserved.')
