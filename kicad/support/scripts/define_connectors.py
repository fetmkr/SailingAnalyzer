#!/usr/bin/env python3
"""One-shot connector selection; preserves existing pin endpoints and electrical nets."""
from pathlib import Path
import copy,hashlib,json,shutil,uuid
from support_sexpr import *
R=Path(__file__).resolve().parents[2];B=R/'support/reports/connectors-before/kicad'
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
libpath=R/'libs/sailing_device_reference.kicad_sym'
assert sha(libpath)==sha(B/'libs/sailing_device_reference.kicad_sym'),'Applied already or library edited'
U=Path('/Applications/KiCad/KiCad.app/Contents/SharedSupport')
S=R/'support/sources/connectors-2026-12-08';L=R/'libs/sailing_device_reference.pretty';M=R/'libs/3dmodels/sailing_device_reference.3dshapes'
lib=parse(libpath.read_text()); originals={s[1]:s for s in children(lib,'symbol')}
configs={
'J401':(2,'F',3.5,25,270,'Button 1','left'),
'J402':(2,'F',3.5,34,270,'Button 2','left'),
'J502':(3,'B',18,65.8,180,'Cell NTC','bottom'),
'J102':(4,'F',42,66,0,'Reversible USB pogo harness','bottom'),
'J1101':(5,'B',65.8,56.5,270,'NMEA 2000 isolated harness','right'),
'J101':(6,'B',3.6,24,90,'MCU service / shared GNSS UART','left'),
'J801':(6,'B',38,4,0,'GNSS service','top'),
'J1201':(0,'F',59,11,180,'microSD SPI','top')}
notes={
'J401':'Internal harness for external IP68 normally-open panel button 1. Internal GH is not waterproof.',
'J402':'Internal harness for external IP68 normally-open panel button 2. Internal GH is not waterproof.',
'J502':'Athlete only. Pin1=CELL_NTC, pin2=system GND, pin3=NC. Three positions distinguish from PH2 battery and GH2 buttons.',
'J102':'Internal cable to external four-contact pogo head; pin1=PWR_A,2=DATA_2,3=DATA_3,4=PWR_B before OCVPB21 bridge. Neither power input is hard-wired to system GND. External USB-C head/body MPN unresolved.',
'J1101':'Coach only. 1=shield,2=NET_S,3=N2K_GND,4=CANH,5=CANL. Isolated bus domain. GH rating 1A with AWG26; main coach supply/current budget pending. External M12 panel interface separate.',
'J101':'1=3V3,2=GND,3=MCU_TX43,4=MCU_RX44,5=BOOT_N,6=RESET_N. UART shared with GNSS, not a second console. Not interchangeable with J801.',
'J801':'1=3V3,2=GND,3=MCU_TX43,4=MCU_RX44,5=PPS,6=GNSS_RESET_HIGH. Not interchangeable with J101. No USB or battery voltage input.',
'J1201':'Hirose push-pull socket. 1..8=standard microSD, SH=GND; footprint contacts9/10 are physical switch A/B, intentionally NC. Two manufacturer top-copper keepouts retained. SD power-off/backfeed circuit pending.'}
assets=[]; symbols={}
for ref,(n,side,x,y,a,role,direction) in configs.items():
 if n:
  fp=f'JST_GH_SM{n:02}B-GHS-TB_1x{n:02}-1MP_P1.25mm_Horizontal'; family='Connector_JST'
  base='Conn_01x02' if n==3 else f'Conn_01x{n:02}'
  name=f'JST_SM{n:02}B-GHS-TB'+('_GNSS' if ref=='J801' else '')
  if ref=='J801':base='Host_3V3_1x06'
  mpn=f'SM{n:02}B-GHS-TB(LF)(SN)';value=f'SM{n:02}B-GHS-TB';url='https://www.jst.com/wp-content/uploads/2025/06/eGH.pdf';maker='JST';mate=f'GHR-{n:02}V-S';desc=f'JST GH {n}-position 1.25mm locking side-entry SMT header; mates {mate}.'
 else:
  fp='microSD_HC_Hirose_DM3D-SF';family='Connector_Card';base='Micro_SD_Card';name='Hirose_DM3D-SF';mpn=value='DM3D-SF';url='https://media.digikey.com/PDF/Data%20Sheets/Hirose%20PDFs/DM3D-SF.pdf';maker='Hirose';mate='microSD card';desc='Hirose DM3D-SF top-mount microSD push-pull socket, 1.55mm high, card detect switch A/B.'
 fid='sailing_device_reference:'+fp
 if not (L/(fp+'.kicad_mod')).exists():
  src=U/'footprints'/(family+'.pretty')/(fp+'.kicad_mod');shutil.copy2(src,S/src.name)
  (L/src.name).write_text(src.read_text().replace('${KICAD10_3DMODEL_DIR}/'+family+'.3dshapes/','${KIPRJMOD}/libs/3dmodels/sailing_device_reference.3dshapes/'))
  step=U/'3dmodels'/(family+'.3dshapes')/(fp+'.step');shutil.copy2(step,M/step.name);shutil.copy2(step,S/step.name)
  assets.append({'name':fp,'upstream':str(src),'sha256':sha(src),'step_sha256':sha(step),'changes':'Only project-relative STEP reference. All pads, courtyard and manufacturer keepouts unchanged.'})
 props={'Value':value,'Footprint':fid,'Datasheet':url,'Description':desc,'Manufacturer':maker,'MPN':mpn,'Selection_Status':'Engineering selection 2026-12-08; not purchase confirmation','Design_Note':notes[ref],'Mating_Part':mate}
 if name not in symbols:
  s=copy.deepcopy(originals[base]);s[1]=name
  for u in children(s,'symbol'):u[1]=u[1].replace(base,name)
  for k,v in props.items():setprop(s,k,v)
  setprop(s,'Value',name);setprop(s,'ki_keywords','connector '+maker+' '+value);setprop(s,'ki_fp_filters',fp.replace('_','?')+'*')
  if n==3:
   u=next(u for u in children(s,'symbol') if children(u,'pin'))
   pin=copy.deepcopy(children(u,'pin')[-1]);child(pin,'number')[1]='3';child(pin,'name')[1]='Pin_3';child(pin,'at')[2]=Atom('0');u.append(pin)
  if n==0:
   u=next(u for u in children(s,'symbol') if children(u,'pin'))
   for number,ypos,label in [('9',7.62,'CD_A'),('10',2.54,'CD_B')]:
    u.append(parse(f'(pin passive line (at 24.13 {ypos} 180) (length 3.81) (name "{label}" (effects (font (size 1.27 1.27)))) (number "{number}" (effects (font (size 1.27 1.27)))))'))
  lib.append(s);symbols[name]=s
 configs[ref]={'pins':n,'side':side,'x_mm':x,'y_mm':y,'rotation_deg':a,'role':role,'cable_exit':direction,'symbol':name,'footprint':fp,**props}
for path in (R/'sheets').glob('*.kicad_sch'):
 sheet=parse(path.read_text());changed=False
 for j in children(sheet,'symbol'):
  ref=getprop(j,'Reference')
  if ref not in configs:continue
  assert sha(path)==sha(B/'sheets'/path.name),'Sheet manually changed since backup'
  c=configs[ref];cached=copy.deepcopy(symbols[c['symbol']]);cached[1]='sailing_device_reference:'+c['symbol']
  caches=child(sheet,'lib_symbols')
  if not any(s[1]==cached[1] for s in children(caches,'symbol')):caches.append(cached)
  child(j,'lib_id')[1]=cached[1]
  for key in ['Value','Footprint','Datasheet','Description','Manufacturer','MPN','Selection_Status','Design_Note','Mating_Part']:setprop(j,key,c[key])
  if ref in ['J502','J1201']:
   additions=[('3',-15.24,0)] if ref=='J502' else [('9',24.13,7.62),('10',24.13,2.54)]
   x,y=map(float,child(j,'at')[1:3]);assert child(j,'at')[3]=='0'
   for num,dx,dy in additions:
    j.append(parse(f'(pin "{num}" (uuid "{uuid.uuid4()}"))'))
    sheet.append(parse(f'(no_connect (at {x+dx:g} {y-dy:g}) (uuid "{uuid.uuid4()}"))'))
  c['sheet']='sheets/'+path.name;c['uuid']=child(j,'uuid')[1]
  pathnode=next(walk(child(j,'instances'),'path'));c['path']=pathnode[1]+'/'+c['uuid']
  changed=True
 if changed:path.write_text(dump(sheet)+'\n')
libpath.write_text(dump(lib)+'\n')
(R/'support/reports/connectors-definition.json').write_text(json.dumps({'date':'2026-12-08','connectors':configs,'assets':assets},ensure_ascii=False,indent=2)+'\n')
print('Selected 7 harness connectors and microSD; 7 new symbols, 6 footprints/STEP. Existing pin endpoints preserved.')
