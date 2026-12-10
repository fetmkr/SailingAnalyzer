#!/usr/bin/env python3
"""One scoped migration of the edited reference, with a pre-change backup.

Preserves existing layout and parts. SD socket contacts are logical only;
no unselected physical socket footprint or power-switch MPN is invented.
"""
if __name__ == '__main__':
    raise SystemExit('Historical one-time generator: current edited project is in sheets/ and tests/. Do not regenerate. See kicad/README.md.')

from pathlib import Path
import copy, hashlib, json, math, shutil, uuid
from support_sexpr import *

R=Path(__file__).resolve().parents[2]
B=R/'support/reports/bno-i2c-sd-before'
MAN=R/'support/reports/bno-i2c-sd-migration.json'
NS=uuid.UUID('5472185e-d4eb-46db-a7c2-19ed38afff33')
def uid(x): return str(uuid.uuid5(NS,x))
def q(x): return json.dumps(str(x))
def n(x): return f'{float(x):.5f}'.rstrip('0').rstrip('.') if x else '0'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
files=['support_bno086.kicad_sch','support_rak3112.kicad_sch','sailing_device_reference.kicad_sch','libs/symbols/Sailing_Support.kicad_sym']
if MAN.exists(): raise SystemExit('Migration already applied; edit current files explicitly instead of replaying.')
B.mkdir(parents=True,exist_ok=True)
for f in files+['reports/support-netlist.xml','reports/support-erc.rpt','preview/support-circuits.pdf']:
 p=R/f; dest=B/f
 if dest.exists(): assert sha(dest)==sha(p),f'Backup differs: {f}'
 else: dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dest)

def E(size=1.016): return f'(effects (font (size {size} {size})))'
def prop(k,v,x,y,hide=True):
 return f'(property {q(k)} {q(v)} (at {n(x)} {n(y)} 0) (effects (font (size 1.016 1.016))'+(' (hide yes)' if hide else '')+'))'
def label(t,name,x,y,angle=0,glob=True):
 typ='global_label' if glob else 'label'
 t.append(parse(f'({typ} {q(name)}'+(' (shape passive)' if glob else '')+f' (at {n(x)} {n(y)} {angle}) (effects (font (size 1.016 1.016)) (justify {"right" if angle==180 else "left"})) (uuid {q(uid(name+str(x)+str(y)))})'+(prop('Intersheetrefs','${INTERSHEET_REFS}',x,y) if glob else '')+')'))
def wire(t,a,b):
 t.append(parse(f'(wire (pts (xy {n(a[0])} {n(a[1])}) (xy {n(b[0])} {n(b[1])})) (stroke (width 0) (type default)) (uuid {q(uid(str(a)+str(b)))}))'))
def text(t,msg,x,y,size=1.016):
 t.append(parse(f'(text {q(msg)} (at {n(x)} {n(y)} 0) (effects (font (size {size} {size})) (justify left)) (uuid {q(uid(msg))}))'))
def write(name,t): (R/name).write_text(dump(t)+'\n')

# Preserve the edited BNO layout. Figure1-11 uses ground on PS1, PS0 and CS.
t=parse((R/files[0]).read_text())
for l in children(t,'global_label'):
 xy=[float(v) for v in child(l,'at')[1:3]]
 if l[1]=='+3V3' and xy in [[127.,100.33],[114.3,60.96]]:l[1]='GND'
 elif l[1] in ['BNO_MOSI','BNO_CS_N']:l[1]='GND'
 elif l[1]=='BNO_WAKE':l[0]=Atom('label');l[1]='BNO_PS0_STRAP';l[:]=[z for z in l if not (isinstance(z,list) and z[0] in ['shape','property'])]
 elif l[1]=='BNO_SCK':l[1]='BNO_SCL'
 elif l[1]=='BNO_MISO':l[1]='BNO_SDA'
for s in children(t,'symbol'):
 if getprop(s,'Reference')=='R202':
  setprop(s,'Value','0R');setprop(s,'Design_Note','I2C PS0 strap to GND through 0 ohm; replaces old SPI WAKE pullup.')
for tx in children(t,'text'):
 if str(tx[1]).startswith('BNO086 -'):
  tx[1]='BNO086 - dedicated I2C / 400kHz / address0x4A\nPS1=0, PS0=0 via R202; SA0=0; H_CSN=0. INT -> RTC GPIO14.\nSDA43 / SCL44; external host pullups2.2k. Keep crystal and bypass loops short.'
rootid=child(parse((R/'sailing_device_reference.kicad_sch').read_text()),'uuid')[1]
sheetid=child(t,'uuid')[1]
res=next(s for s in children(t,'symbol') if getprop(s,'Reference')=='R204')
for ref,x,net,yend in [('R206',205.74,'BNO_SCL',105.41),('R207',231.14,'BNO_SDA',107.95)]:
 s=copy.deepcopy(res);old=child(s,'at');dx=x-float(old[1]);dy=83.82-float(old[2]);old[1:3]=[Atom(n(x)),Atom('83.82')]
 for p in children(s,'property'):
  a=child(p,'at');a[1]=Atom(n(float(a[1])+dx));a[2]=Atom(n(float(a[2])+dy))
 setprop(s,'Reference',ref);setprop(s,'Design_Note','CEVA v1.17 I2C host pullup; 2.2k within recommended2-4k range.')
 for z in walk(s,'uuid'):z[1]=uid(ref+z[1])
 for z in walk(s,'reference'):z[1]=ref
 t.append(s);wire(t,(x,78.74),(x,73.66));label(t,'+3V3',x,73.66)
 wire(t,(x,88.9),(x,yend));wire(t,(179.07,yend),(x,yend))
write(files[0],t)

# UART0 pins become dedicated I2C. USB19/20 remains the console.
t=parse((R/files[1]).read_text())
mapping={'BNO_CS_N':'SD_MISO','BNO_MOSI':'SD_MOSI','BNO_SCK':'SD_CS_N','BNO_MISO':'SD_SCK','UART0_TX':'BNO_SDA','UART0_RX':'BNO_SCL'}
for l in children(t,'global_label')+children(t,'label'):
 if l[1] in mapping:
  waslocal=l[0]=='label';l[1]=mapping[l[1]]
  if waslocal and l[1] in ['BNO_SDA','BNO_SCL']:
   l[0]=Atom('global_label');l.insert(2,[Atom('shape'),Atom('passive')]);l.append(parse(prop('Intersheetrefs','${INTERSHEET_REFS}',float(child(l,'at')[1]),float(child(l,'at')[2]))))
 elif l[1]=='BNO_WAKE':t.remove(l)
for w in list(children(t,'wire')):
 pts=[[float(z[1]),float(z[2])] for z in children(child(w,'pts'),'xy')]
 if pts==[[128.27,123.19],[132.08,123.19]]:t.remove(w)
t.append(parse(f'(no_connect (at 128.27 123.19) (uuid {q(uid("GPIO9-unused"))}))'))
for s in children(t,'symbol'):
 if getprop(s,'Reference')=='J101':
  setprop(s,'Value','SERVICE_WIRE_PADS');setprop(s,'Design_Note','1=3V3,2=GND,3=BNO_SDA43,4=BNO_SCL44,5=BOOT0,6=RESET. USB19/20 console. Not UART0.')
for tx in children(t,'text'):
 if str(tx[1]).startswith('RAK3112 RF'):
  tx[1]='RAK3112 RF / 16MB Flash / 8MB PSRAM\nBNO I2C SDA43/SCL44, INT14; SD SPI2 MISO10/MOSI11/CS12/SCK13.\nUI I2C SCL40/SDA41; CAN38/42; button wake2; GPIO9 spare. USB console19/20.'
write(files[1],t)

# Import the standard logical card-contact symbol, without a guessed footprint.
libfile=R/files[3];lib=parse(libfile.read_text())
source=Path('/Applications/KiCad/KiCad.app/Contents/SharedSupport/symbols/Connector.kicad_sym')
card=copy.deepcopy(next(s for s in children(parse(source.read_text()),'symbol') if s[1]=='Micro_SD_Card'))
setprop(card,'Footprint','');setprop(card,'Datasheet','https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/peripherals/sd_pullup_requirements.html')
lib.append(card);write(files[3],lib)
symbols={}
for f in (R/'libs/symbols').glob('*.kicad_sym'):
 for s in children(parse(f.read_text()),'symbol'):symbols[f.stem+':'+s[1]]=s
slug='support_sd_spi.kicad_sch';sid=uid(slug)
t=parse(f'(kicad_sch (version 20250114) (generator "eeschema") (uuid {q(sid)}) (paper "A4") (title_block (title "microSD dedicated SPI2 interface") (date "2026-12-07") (rev "A3-reference") (company "Sailing analyzer")) (lib_symbols))')
pts={}
def part(lid,ref,x,y,value,foot=None,note=''):
 libsym=symbols[lid];cache=child(t,'lib_symbols')
 if not any(s[1]==lid for s in children(cache,'symbol')):
  c=copy.deepcopy(libsym);c[1]=lid;cache.append(c)
 s=parse(f'(symbol (lib_id {q(lid)}) (at {n(x)} {n(y)} 0) (unit 1) (in_bom yes) (on_board yes) (dnp no) (uuid {q(uid(ref))})'+prop('Reference',ref,x+5.08,y-1.27,False)+prop('Value',value,x+5.08,y+1.27,False)+prop('Footprint',getprop(libsym,'Footprint') if foot is None else foot,x,y)+prop('Datasheet',getprop(libsym,'Datasheet'),x,y)+prop('Design_Note',note,x,y)+f'(instances (project "sailing_device_reference" (path "/{rootid}/{sid}" (reference {q(ref)}) (unit 1)))))')
 for p in walk(libsym,'pin'):
  num=child(p,'number')[1];a=child(p,'at');pts[(ref,num)]=(x+float(a[1]),y-float(a[2]),float(a[3]));s.append(parse(f'(pin {q(num)} (uuid {q(uid(ref+num))}))'))
 t.append(s)
def net(ref,p,name):
 x,y,a=pts[(ref,str(p))];ex=x-5.08 if a==0 else x+5.08 if a==180 else x;ey=y-5.08 if a==270 else y+5.08 if a==90 else y
 wire(t,(x,y),(ex,ey));label(t,name,ex,ey,180 if a==0 else 0)
text(t,'microSD / SPI2 dedicated / existing firmware bus and GPIO retained',15.24,15.24,1.27)
text(t,'20MHz initial clock. MISO10 / MOSI11 / CS12 / SCK13.\nLogical card contacts only: physical socket MPN and land pattern remain unselected.',15.24,25.4)
part('Sailing_Support:Micro_SD_Card','J1201',215.9,81.28,'microSD_SOCKET_MPN_TBD','', 'Logical microSD contacts1-8 and symbol SH shield; do not infer a physical socket footprint. 3.3V powered reference; load switch and card detect pending.')
for p,name in [(1,'SD_DAT2'),(2,'SD_CS_N'),(3,'SD_MOSI'),(4,'+3V3'),(5,'SD_SCK'),(6,'GND'),(7,'SD_MISO'),(8,'SD_DAT1'),('SH','GND')]:net('J1201',p,name)
for i,(netname,x) in enumerate([('SD_DAT2',30.48),('SD_CS_N',63.5),('SD_MOSI',96.52),('SD_MISO',129.54),('SD_DAT1',162.56)],1):
 ref='R'+str(1200+i);part('Sailing_GNSS:R_V',ref,x,58.42,'10k','Sailing_Support:R_0603_1608Metric','Espressif:10k pullups on CMD and DAT0-DAT3, including unused DAT1/DAT2 in SPI mode.');net(ref,1,'+3V3');net(ref,2,netname)
for ref,x,value in [('C1201',63.5,'100nF'),('C1202',101.6,'10uF')]:
 part('Sailing_GNSS:C_V',ref,x,124.46,value,'Sailing_GNSS:C_0603_1608Metric','3.3V card bypass; verify effective capacitance and peak write current on final PCB.');net(ref,1,'+3V3');net(ref,2,'GND')
text(t,'CMD and DAT0..DAT3 each have10k pullups, including unused DAT1/2. No SDMMC conversion.\nExisting software: core1 sensor capture -> PSRAM ring buffer(up to1MiB) -> core0 SD writer.\nBefore production: choose socket/footprint, design power-off/backfeed protection and card detect.\nThis reference keeps the card on3.3V; power-gating hardware has NOT been implemented.',15.24,160.02)
write(slug,t)
root=parse((R/'sailing_device_reference.kicad_sch').read_text());x,y=215,258
root.append(parse(f'(sheet (at {x} {y}) (size 165 24) (stroke (width 0.254) (type default)) (fill (color 0 0 0 0)) (uuid {q(sid)})'+prop('Sheetname','microSD dedicated SPI2',x+82.5,y-2,False)+prop('Sheetfile',slug,x+82.5,y+26,False)+f'(instances (project "sailing_device_reference" (path "/{rootid}" (page "12")))))'))
write('sailing_device_reference.kicad_sch',root)
MAN.write_text(json.dumps({'date':'2026-12-07','changed_files':files+[slug],'backup':str(B.relative_to(R)),'after_sha256':{f:sha(R/f) for f in files+[slug]},'source':{'BNO':'CEVA BNO08X v1.17 Figure1-11 pp13-15','SD_pullups':'ESP-IDF SD Pull-up Requirements, SPI mode CMD/DAT0-DAT3 each10k','sd_symbol':str(source),'sd_symbol_library_sha256':sha(source)},'limits':['SD physical socket MPN/footprint unselected','SD power gating/card detect not implemented','Firmware pins/drivers not deployed','PAM EP13 remains unresolved']},ensure_ascii=False,indent=2)+'\n')
print('Migrated BNO to I2C43/44, SD to SPI2 GPIO10-13; GPIO9 unused. Backup retained.')
