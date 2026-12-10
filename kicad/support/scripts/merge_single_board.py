"""2026-12-08 authorized single PCB migration. Reads immutable before snapshot only."""
from pathlib import Path
import sys,copy,json,uuid,subprocess,os,xml.etree.ElementTree as ET
from schematic_groups import *
K=Path(__file__).resolve().parents[2]; B=K/'support/reports/unified-before/kicad'; O=K/'support/reports/unified-staging';O.mkdir(exist_ok=True);(O/'sheets').mkdir(exist_ok=True)
A=Atom
def uid(s):return str(uuid.uuid5(uuid.NAMESPACE_URL,'sailing-unified-20261208:'+s))
def save(path,t):path.write_text(dump(t)+'\n')
def dropgroup(t,ref):
 g=next(g for g in analyze(t) if ref in g['refs']);ids={id(z) for z in g['objects']};t[:]=[z for z in t if id(z) not in ids]
def text(t,s,x,y):t.append(parse(f'(text {json.dumps(s)} (at {x} {y} 0) (effects (font (size 1.016 1.016)) (justify left)) (uuid "{uid(s)}"))'))
def label(t,s,x,y):t.append(parse(f'(global_label {json.dumps(s)} (shape passive) (at {x} {y} 0) (effects (font (size 1.016 1.016)) (justify left)) (uuid "{uid(s+str(x)+str(y))}"))'))
def wire(t,x,y,X,Y):t.append(parse(f'(wire (pts (xy {x} {y}) (xy {X} {Y})) (stroke (width 0) (type default)) (uuid "{uid(str((x,y,X,Y)))}"))'))
S={p.name:parse(p.read_text()) for p in (B/'sheets').glob('*.kicad_sch')}; main=parse((B/'sailing_device_main.kicad_sch').read_text()); rid=child(main,'uuid')[1]
gnss=parse((B/'sailing_device_gnss.kicad_sch').read_text());gid=child(gnss,'uuid')[1]
dropgroup(main,'J15');dropgroup(S['gnss_host.kicad_sch'],'J7')
for t in [main,S['gnss_host.kicad_sch']]:
 for z in children(t,'text'):
  if 'J15' in z[1]:z[1]='GNSS is on this PCB: UART43/44, PPS21, reset from GPIO expander.\nNo inter-board connector. GNSS IO remains 1.8V with fixed-direction translation.'
serv=S['main_service_options.kicad_sch']; j2=copy.deepcopy(next(z for z in children(serv,'symbol') if getprop(z,'Reference')=='J2'));dropgroup(serv,'J2');dropgroup(serv,'C34')
# Fixed-polarity internal USB service connector. Existing real JST GH4 retained, pogo frontend removed.
setprop(j2,'Value','GH4 USB SERVICE');setprop(j2,'Design_Note','Internal service USB cable only. 1=VBUS_5V,2=USB_D-,3=USB_D+,4=GND. Fixed polarity; no pogo, no reversal correction. ESD/OVP/OCP frontend was removed; no product external port claimed.')
serv.append(j2)
cache={z[1]:z for z in children(child(serv,'lib_symbols'),'symbol')};lib=cache[child(j2,'lib_id')[1]]
at=child(j2,'at');x,y=map(float,at[1:3]);angle=math.radians(float(at[3]))
for u in children(lib,'symbol'):
 for p in children(u,'pin'):
  num=child(p,'number')[1];a=child(p,'at');px=round(x+float(a[1])*math.cos(angle)+float(a[2])*math.sin(angle),5);py=round(y-float(a[1])*math.sin(angle)-float(a[2])*math.cos(angle),5);net={'1':'VBUS_5V','2':'USB_DM','3':'USB_DP','4':'GND'}[num];wire(serv,px,py,px+7.62,py);label(serv,net,px+7.62,py)
for z in children(serv,'text'):
 if 'LEGACY' in z[1]:z[1]='INTERNAL USB SERVICE: J2 pin1=5V, pin2=D-, pin3=D+, pin4=GND.\nOCVPB21 and its R37/R38/C34/TP3 support parts removed. No reversible pogo.\nUSB input joins the existing D8 / RAK19007 supply path; not an external protected port.';child(z,'at')[2]=A('160.02')
text(serv,'Qi receiver and coil are OFF BOARD.\nRegulated 5V enters J6; USB service power enters J2.\nKeep D8/D9 input isolation. Qi and solar share J6, one source at a time.',95.25,120.65)
# GNSS root becomes a normal page. Flatten host page as direct child of main.
gnss[:]=[z for z in gnss if not (isinstance(z,list) and z[0] in ['sheet','sheet_instances'])]
ae=next(z for z in children(gnss,'symbol') if getprop(z,'Reference')=='AE1');oldlid=child(ae,'lib_id')[1];newlid='sailing_device_reference:GNSS_Chip_Antenna_TBD'
oldlib=next(z for z in children(child(gnss,'lib_symbols'),'symbol') if z[1]==oldlid);newlib=copy.deepcopy(oldlib);newlib[1]=newlid
for z in children(newlib,'symbol'):z[1]=z[1].replace(oldlid.split(':')[1],'GNSS_Chip_Antenna_TBD')
for t in [newlib,ae]:
 for key,val in [('Value','L1/L5 CHIP - TBD'),('Footprint',''),('Datasheet',''),('MPN',''),('Manufacturer',''),('LCSC',''),('DesignNote','Generic RF port placeholder. Chip antenna model, matching and keepout pending manufacturer selection. No physical footprint assigned.'),('Description','Generic single-feed GNSS chip antenna placeholder; no package or procurement selection'),('ki_fp_filters',''),('ki_keywords','GNSS chip antenna placeholder')]:setprop(t,key,val)
child(ae,'lib_id')[1]=newlid;child(gnss,'lib_symbols').append(newlib)
liball=parse((K/'libs/sailing_device_reference.kicad_sym').read_text());stand=copy.deepcopy(newlib);stand[1]=newlid.split(':')[1];liball.append(stand);save(O/'sailing_device_reference.kicad_sym',liball)
for z in children(gnss,'text'):
 if 'R43 onboard' in z[1]:z[1]='R43 onboard CHIP antenna OR R81 external J14: fit one path only.\nChip MPN / keepout / matching are TBD; legacy patch footprint removed.\nExternal RF has DC block; active antenna bias remains pending.'
for z in children(S['main_battery.kicad_sch'],'symbol'):
 if getprop(z,'Reference')=='BT1':child(z,'on_board')[1]=A('no');setprop(z,'DesignNote','Off-PCB 18650 in lower enclosure; connect via J5. CELL_MINUS is not system GND.')
 if getprop(z,'Reference')=='J6':setprop(z,'Value','GH2 QI / SOLAR');setprop(z,'Design_Note','Off-board regulated Qi 5V or solar input; one source at a time. 1=SOLAR_5V,2=GND. D9 isolates J6 from USB J2. Qi receiver/coil are not on this PCB.')
for z in children(S['main_battery.kicad_sch'],'text'):
 if 'ATHLETE ONLY' in z[1]:z[1]='ATHLETE ONLY: 18650 1S1P OFF BOARD. CELL_MINUS is isolated by protection.\nTP4054 / RAK19007: internal USB + J6 regulated Qi or solar (one source).\nR27=2.7k (~298mA); J6 input including solar Voc must remain <=5.5V.'
for ref in ['#FLG901','#FLG902']:
 dropgroup(gnss,ref)
for z in children(gnss,'label'):
 if z[1]=='RF_PATCH':z[1]='RF_CHIP'
S['main_gnss.kicad_sch']=gnss
for name,t in S.items():
 sid=child(t,'uuid')[1]
 for pr in walk(t,'project'):
  pr[1]='sailing_device_main'
  for path in children(pr,'path'):path[1]='/'+rid+'/'+sid
 child(t,'paper')[1]=A('A4') if isinstance(child(t,'paper')[1],A) else 'A4'
 title=child(t,'title_block');child(title,'rev')[1]='C1 - unified';save(O/'sheets'/name,t)
# Add two peer sheets in unused lower-right index space, keep existing eight sheet pages.
for n,(name,page,x) in enumerate([('main_gnss.kicad_sch','10',184.15),('gnss_host.kicad_sch','11',234.95)]):
 t=S[name];sid=child(t,'uuid')[1];title='GNSS receiver' if n==0 else 'GNSS IO 1.8V'
 main.append(parse(f'(sheet (at {x} 190.5) (size 45.72 5.08) (stroke (width .254) (type default)) (fill (color 0 0 0 0)) (uuid "{sid}") (property "Sheetname" "{title}" (at {x} 188.595 0) (effects (font (size 1.016 1.016)) (justify left))) (property "Sheetfile" "sheets/{name}" (at {x} 196.85 0) (effects (font (size 1.016 1.016)) hide)) (instances (project "sailing_device_main" (path "/{rid}" (page "{page}")))))'))
child(child(main,'title_block'),'title')[1]='Sailing device - MCU and microSD';child(child(main,'title_block'),'rev')[1]='C1 - unified'
for z in children(main,'text'):
 if z[1]=='MCU, MICROSD AND GNSS LINK':z[1]='SAILING DEVICE - MCU AND MICROSD'
# Place the flat sheet index in the right-hand free area, above the A4 title block.
for i,z in enumerate(children(main,'sheet')):
 a=child(z,'at');dx=171.45+(i%3)*38.1-float(a[1]);dy=121.92+(i//3)*11.43-float(a[2])
 for at in walk(z,'at'):at[1]=A(f'{float(at[1])+dx:g}');at[2]=A(f'{float(at[2])+dy:g}')
 child(z,'size')[1]=A('35.56')
for z in children(main,'text'):
 if 'GNSS is on this PCB' in z[1]:child(z,'at')[1:3]=[A('12.7'),A('185.42')]
save(O/'sailing_device_main.kicad_sch',main)
# Stage retains relative libs through symlink for CLI.
import shutil
if (O/'libs').is_symlink():(O/'libs').unlink()
if not (O/'libs').exists():shutil.copytree(B/'libs',O/'libs')
shutil.copy2(O/'sailing_device_reference.kicad_sym',O/'libs/sailing_device_reference.kicad_sym')
for f in ['sym-lib-table','fp-lib-table','sailing_device_main.kicad_pro']:(O/f).write_bytes((K/f).read_bytes())
cli='/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli';env=os.environ.copy();env['FONTCONFIG_FILE']='/private/tmp/sailing-support-fontconfig.xml'
for args in [('sch','export','netlist','--format','kicadxml','-o',str(O/'netlist.xml')),('sch','erc','--format','json','-o',str(O/'erc.json')),('sch','export','pdf','-o',str(O/'schematic.pdf'))]:
 r=subprocess.run([cli,*args,str(O/'sailing_device_main.kicad_sch')],env=env,capture_output=True,text=True);print(r.stdout,r.stderr);assert r.returncode==0
print('Staged unified schematic with 11 A4 pages')
