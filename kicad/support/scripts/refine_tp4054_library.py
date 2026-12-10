from pathlib import Path
import sys,copy
sys.path.insert(0,'kicad/support/scripts');from support_sexpr import *
A=Atom;r=Path('kicad');lp=r/'libs/sailing_device_reference.kicad_sym';lib=parse(lp.read_text());defs={s[1]:s for s in children(lib,'symbol')}
meta={'TP4054_42_SOT235':('TopPower','Single-cell 4.2V linear Li-ion charger, SOT23-5','TP4054*Normal*'),'NCE40P05Y':('NCE Power','P-channel MOSFET, -40V, SOT23-3L; G1 S2 D3','NCE40P05Y?SOT?23?Normal*'),'MBR140SFT1G':('onsemi','Schottky rectifier, 1A 40V, SOD123FL; K1 A2','MBR140SF?SOD?123FL?ManufacturerLand*'),'LBZT52B5V6T1G':('LRC','5.6V Zener diode, SOD123; K1 A2','LBZT52B?SOD?123?ManufacturerLand*')}
for name,(m,d,f) in meta.items():
 s=defs[name];setprop(s,'Manufacturer',m);setprop(s,'Description',d);setprop(s,'ki_fp_filters',f)
 if name.startswith('TP4054'):
  for z in walk(s,'effects'):
   font=child(z,'font')
   if font:child(font,'size')[1:]=[A('1.27'),A('1.27')]
  for pin in walk(s,'pin'):
   a=child(pin,'at');a[1]=A('-15.24' if float(a[1])<0 else '15.24');child(pin,'length')[1]=A('5.08')
  for pr in children(s,'property'):
   if pr[1] in ('Reference','Value'):child(pr,'at')[1:]=[A('0'),A('12.7' if pr[1]=='Reference' else '10.16'),A('0')]
 fp=r/('libs/'+getprop(s,'Footprint').replace(':','.pretty/')+'.kicad_mod');ft=parse(fp.read_text());url=getprop(s,'Datasheet')
 if url not in child(ft,'descr')[1]:child(ft,'descr')[1]+=' '+url
 fp.write_text(dump(ft)+'\n')
lp.write_text(dump(lib)+'\n')
p=r/'sheets/support_charger_tp4054.kicad_sch';sch=parse(p.read_text());cache=child(sch,'lib_symbols')
for old in list(children(cache,'symbol')):
 name=old[1].split(':')[-1]
 if name in meta:
  new=copy.deepcopy(defs[name]);new[1]=old[1];cache[cache.index(old)]=new
for w in children(sch,'wire'):
 for pt in child(w,'pts')[1:]:
  x,y=map(float,pt[1:3])
  if (x,y) in [(97.79,116.84),(97.79,121.92),(97.79,127)]:pt[1]=A('96.52')
  if (x,y) in [(125.73,116.84),(125.73,127)]:pt[1]=A('127')
for z in children(sch,'symbol'):
 if getprop(z,'Reference')=='J6':
  for pr in children(z,'property'):
   if pr[1] in ('Reference','Value'):child(pr,'at')[2]=A('175.26' if pr[1]=='Reference' else '177.8')
 if getprop(z,'Reference')=='D11':
  for pr in children(z,'property'):
   if pr[1] in ('Reference','Value'):child(pr,'at')[3]=A('90')
child(child(sch,'title_block'),'rev')[1]='PWR2'
child(child(sch,'title_block'),'title')[1]='TP4054 USB / solar / battery'
p.write_text(dump(sch)+'\n')
p=r/'sheets/support_power_1s.kicad_sch';s=parse(p.read_text())
for sh in children(s,'sheet'):setprop(sh,'Sheetname','TP4054 power selection')
p.write_text(dump(s)+'\n')
