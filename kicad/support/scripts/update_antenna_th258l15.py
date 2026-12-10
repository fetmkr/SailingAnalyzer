#!/usr/bin/env python3
"""Scoped AE1 migration; Taoglas assets and all other circuit objects preserved."""
from pathlib import Path
from copy import deepcopy
import json, uuid
from support_sexpr import *
K=Path(__file__).resolve().parents[2]
NAME='ANT-GNCP-TH258L15'
FP='TE_Linx_ANT-GNCP-TH258L15_25.1x25.1mm'
DS='https://www.te.com/commerce/DocumentDelivery/DDEController?Action=srchrtrv&DocNm=ant-gncp-th258l15-ds&DocType=Data%20Sheet&DocLang=English&DocFormat=pdf&PartCntxt=ANT-GNCP-TH258L15'
NOTE='User selected 2026-12-08. Passive L1/L5; adhesive + RF pin. DS nominal 25.1x25.1x8.0mm; adhesive 0.12mm. 70x70mm reference ground, not absolute minimum. Drawing RevA differs; fit/RF validation pending.'
def prop(v,key):return next(x for x in children(v,'property') if x[1]==key)
libpath=K/'libs/sailing_device_reference.kicad_sym'
libraw=libpath.read_text();lib=parse(libraw)
old=next(x for x in children(lib,'symbol') if x[1]=='GVLB256.A')
new=deepcopy(old);new[1]=NAME
child(child(new,'pin_names'),'offset')[1]=Atom('0.508')
for s in children(new,'symbol'):s[1]=s[1].replace('GVLB256.A',NAME)
for k,v in {'Value':NAME,'Footprint':'sailing_device_reference:'+FP,'Datasheet':DS,'Description':'Passive single-feed L1/L5 ceramic patch, adhesive mounting, through-hole RF pin; 25.1x25.1x8mm nominal','Manufacturer':'TE Connectivity / Linx','MPN':NAME,'LCSC':'C3284990','ki_keywords':'GNSS GPS L1 L5 RHCP patch antenna','ki_fp_filters':FP}.items():setprop(new,k,v)
for pin in walk(new,'pin'):
 for k in ['name','number']:
  child(child(child(pin,k),'effects'),'font')[1]=parse('(size 1.27 1.27)')
# Single-pin origin and library metadata follow the reviewed KLC result.
new[:]=[x for x in new if not(isinstance(x,list) and x[0]=='property' and x[1] in ('Manufacturer','MPN','LCSC'))]
setprop(new,'ki_fp_filters','TE?Linx?ANT?GNCP?TH258L15*')
setprop(new,'Description','TE/Linx passive single-feed L1/L5 ceramic patch, adhesive mounting, through-hole RF pin; 25.1x25.1x8mm nominal')
for sub in children(new,'symbol'):
 for xy in walk(sub,'xy'):xy[2]=Atom(f'{float(xy[2])+5.08:.2f}')
 for pin in children(sub,'pin'):child(pin,'at')[2]=Atom('0')
for p in children(new,'property'):
 e=child(p,'effects')
 if Atom('hide') in e:e.remove(Atom('hide'));p.append(parse('(hide yes)'))
 if p[1] in ('Reference','Value'):
  child(p,'at')[1:3]=[Atom('5.08'),Atom('10.16' if p[1]=='Reference' else '7.62')];e.append(parse('(justify left)'))
# New library entry only: retain every byte of all existing entries.
assert not any(x[1]==NAME for x in children(lib,'symbol')),'Already migrated; do not overwrite edits.'
idx=libraw.rfind(')');libpath.write_text(libraw[:idx]+'\n'+dump(new)+'\n'+libraw[idx:])
fptext=f'''(footprint "{FP}" (version 20241229) (generator "pcbnew") (layer "F.Cu")
 (descr "TE/Linx ANT-GNCP-TH258L15 DS pp2,10-11. Adhesive + one RF feed. Pin1 origin; body center (0,-2.5). Manufacturer drill0.95; project land1.50, mask+0.05, clearance0.25; RF validation pending. No optional solder fixation pads. https://www.te.com/en/product-ANT-GNCP-TH258L15.html")
 (tags "GNSS GPS L1 L5 RHCP adhesive patch") (attr through_hole)
 (property "Reference" "REF**" (at 0 -16.55) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))
 (property "Value" "{FP}" (at 0 11.55) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))
 (fp_text user "${{REFERENCE}}" (at 0 -2.5) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))
 (fp_rect (start -12.55 -15.05) (end 12.55 10.05) (stroke (width 0.1) (type solid)) (fill none) (layer "F.Fab"))
 (fp_rect (start -9 -11.5) (end 9 6.5) (stroke (width 0.1) (type solid)) (fill none) (layer "F.Fab"))
 (fp_rect (start -12.8 -15.3) (end 12.8 10.3) (stroke (width 0.12) (type solid)) (fill none) (layer "F.SilkS"))
 (fp_rect (start -13.05 -15.55) (end 13.05 10.55) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd"))
 (fp_circle (center 0 -2.5) (end 11.5 -2.5) (stroke (width 0.05) (type solid)) (fill none) (layer "Dwgs.User"))
 (fp_circle (center 0 -2.5) (end 5.5 -2.5) (stroke (width 0.05) (type solid)) (fill none) (layer "Dwgs.User"))
 (pad "1" thru_hole circle (at 0 0) (size 1.5 1.5) (drill 0.95) (layers "*.Cu" "*.Mask") (solder_mask_margin 0.05) (clearance 0.25))
 (model "${{KIPRJMOD}}/libs/3dmodels/sailing_device_reference.3dshapes/{FP}.step" (offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))
)\n'''
(K/'libs/sailing_device_reference.pretty'/f'{FP}.kicad_mod').write_text(fptext)
schpath=K/'sailing_device_gnss.kicad_sch';sch=parse(schpath.read_text())
cache=deepcopy(new);cache[1]='sailing_device_reference:'+NAME;child(sch,'lib_symbols').append(cache)
ae=next(x for x in children(sch,'symbol') if getprop(x,'Reference')=='AE1')
child(ae,'lib_id')[1]='sailing_device_reference:'+NAME
child(ae,'at')[2]=Atom(f"{float(child(ae,'at')[2])+5.08:.2f}")
for k,v in {'Value':NAME,'Footprint':'sailing_device_reference:'+FP,'Datasheet':DS,'Manufacturer':'TE Connectivity / Linx','MPN':NAME,'LCSC':'C3284990','DesignNote':NOTE}.items():setprop(ae,k,v)
# Long orderable MPN remains readable inside the A4 frame.
vp=prop(ae,'Value');child(vp,'at')[1:3]=[Atom('12.7'),Atom('97.79')];child(vp,'effects').append(parse('(justify left)'))
for t in children(sch,'text'):
 if t[1].startswith('R43 onboard patch OR'):
  t[1]='AE1: TE/Linx ANT-GNCP-TH258L15, adhesive + RF pin.\nR43 onboard patch OR R81 external J14: fit one path only.\n70x70mm reference ground; tune in enclosure. External bias separate.\nKeep the GNSS assembly separated from main BNO086.'
schpath.write_text(dump(sch)+'\n')
pcbpath=K/'sailing_device_gnss.kicad_pcb';pcb=parse(pcbpath.read_text())
prev=next(x for x in children(pcb,'footprint') if getprop(x,'Reference')=='AE1')
fp=parse(fptext);fp[1]='sailing_device_reference:'+FP
fp[:]=[x for x in fp if not (isinstance(x,list) and x[0] in ('version','generator'))]
for k in ['uuid','path']:fp.append(deepcopy(child(prev,k)))
assert child(prev,'at')[1:]==['122','131'],'Unexpected manual placement; review transform.'
fp.append(parse('(at 122 133.5)')) # body center stays (122,131); pin stays (122,133.5)
for p in children(prev,'property'):
 k=p[1]
 if k not in ('Reference','Value'):fp.append(deepcopy(p))
for k,v in {'Reference':'AE1','Value':NAME,'Datasheet':DS,'Manufacturer':'TE Connectivity / Linx','MPN':NAME,'LCSC':'C3284990','DesignNote':NOTE}.items():setprop(fp,k,v)
prop(fp,'Value').append(parse('(hide yes)'))
for obj in fp:
 if isinstance(obj,list) and obj[0] in ['property','fp_rect','fp_circle','fp_text','pad'] and not child(obj,'uuid'):obj.append([Atom('uuid'),str(uuid.uuid4())])
pad=child(fp,'pad');pad.append(deepcopy(child(child(prev,'pad'),'net')))
pcb[pcb.index(prev)]=fp;pcbpath.write_text(dump(pcb)+'\n')
print('AE1 migrated; pin/body board positions and reference UUID retained. Taoglas entries untouched.')
