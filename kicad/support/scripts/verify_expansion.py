#!/usr/bin/env python3
"""Independent netlist/assembly/land and preservation checks for expansion revision."""
from pathlib import Path
import hashlib,json,sys,xml.etree.ElementTree as E
from support_sexpr import parse,child,children,walk,getprop
R=Path(__file__).resolve().parents[2];B=R/'support/reports/expansion-before/kicad'
def read(p):
 t=E.parse(p).getroot();nets={n.get('name'):{(x.get('ref'),x.get('pin')) for x in n.findall('node')} for n in t.findall('nets/net')}
 return t,nets,{x:n for n,ns in nets.items() for x in ns}
t,nets,by=read(R/'support/reports/support-netlist.xml');old,on,ob=read(B/'support/reports/support-netlist.xml')
checks=[]
def check(ok,name):
 if not ok:raise AssertionError(name)
 checks.append(name)
comp={x.get('ref'):x for x in t.findall('components/comp')};oldrefs={x.get('ref') for x in old.findall('components/comp')}
check(len(comp)==211 and len(oldrefs)==188,'23 new components; no original reference removed')
check(oldrefs<=set(comp),'All original references retained')
changed={('U1','11'),('U1','18'),('U1','19'),('U1','28')}
for oldnet,points in on.items():
 stable=points-changed
 if not stable:continue
 actual={by[x] for x in stable};check(len(actual)==1,'Preserved old net group '+oldnet)
 # No unrelated old nodes merged into this preserved group.
 now=next(iter(actual));check((nets[now]&set(ob))-changed==stable,'No new short among original pins '+oldnet)
expected={
 'UI_SDA':[('U1','28'),('U15','23'),('U19','6'),('J12','12')],
 'UI_SCL':[('U1','13'),('U15','22'),('U19','3'),('J12','11')],
 'MCU_GPIO38':[('U1','11'),('R71','1'),('R73','1')],
 'MCU_GPIO42':[('U1','19'),('R72','1'),('R74','1')],
 'DISP_SCK_HOST':[('U1','18'),('R75','1')],
 'GROVE_SCL':[('U19','2'),('R77','2'),('J13','1')],
 'GROVE_SDA':[('U19','7'),('R78','2'),('J13','2')],
 'GROVE_3V3':[('U18','6'),('R77','1'),('R78','1'),('R80','2'),('J13','3'),('C64','1'),('C66','1')],
 'GROVE_READY':[('U19','5'),('R79','2'),('TP13','1')],
 'GROVE_PWR_EN':[('U15','19'),('R58','1'),('U18','3')],
 'GROVE_BUS_EN':[('U15','20'),('R59','1'),('U19','1')],
 'GNSS_RF_SELECTED':[('R43','2'),('C48','1'),('C49','1'),('R81','1')],
 'GNSS_RF_EXTERNAL':[('R81','2'),('J14','1')],
 '+3V3':[('U18','1'),('U19','8')],
 'GND':[('U18','2'),('U19','4'),('J13','4'),('J14','2')],
}
for name,points in expected.items():
 for p in points:check(by[p]==name,f'{p} -> {name}')
check(by[('U18','5')]==by[('R80','1')],'QOD direct resistor connection')
for num,net in enumerate(['DISP_3V3','GND','DISP_SCK','DISP_MOSI','DISP_CS','DISP_DC','DISP_RST_N','DISP_BUSY','DISP_EN','GND','UI_SCL','UI_SDA'],1):check(by[('J12',str(num))]==net,f'J12 pin{num} contract')
for pin,net in [(15,'DISP_DC'),(16,'DISP_RST_N'),(17,'DISP_BUSY'),(18,'DISP_EN')]:check(by[('U15',str(pin))]==net,f'Expander pin{pin}')
for ref in ['R71','R72','R73','R74','R75','R76','R81','J14']:
 check('dnp' in {x.get('name') for x in comp[ref].findall('property')},ref+' default DNP')
variants={'base':[], 'i2c_oled':['R76'], 'spi_display':['R73','R74','R75','R76'], 'coach_can':['R71','R72'], 'coach_can_oled':['R71','R72','R76']}
for name,fit in variants.items():
 parent={n:n for n in nets}
 def find(n):
  while parent[n]!=n:n=parent[n]
  return n
 for ref in fit:parent[find(by[(ref,'1')])]=find(by[(ref,'2')])
 check(find('CAN_TX')!=find('DISP_MOSI'),name+' prevents TX/MOSI bridging')
 check(find('CAN_RX')!=find('DISP_CS'),name+' prevents RX/CS bridging')
 if 'R71' in fit:check(find('MCU_GPIO38')==find('CAN_TX') and find('MCU_GPIO42')==find('CAN_RX'),name+' CAN connected')
 if 'R73' in fit:check(find('MCU_GPIO38')==find('DISP_MOSI') and find('MCU_GPIO42')==find('DISP_CS') and find('DISP_SCK_HOST')==find('DISP_SCK'),name+' display connected')
lib=parse((R/'libs/sailing_device_reference.kicad_sym').read_text());syms={s[1]:s for s in children(lib,'symbol')}
for name in ['TPS22919DCK','TCA4307DGK','JST_SM12B-GHS-TB_DISPLAY','Grove_I2C_3V3','U.FL_GNSS_OPTION']:
 s=syms[name];f=parse((R/'libs/sailing_device_reference.pretty'/(getprop(s,'Footprint').split(':')[1]+'.kicad_mod')).read_text())
 check({child(p,'number')[1] for p in walk(s,'pin')}=={p[1] for p in children(f,'pad') if p[1] and p[1]!='MP'},name+' physical pin/pad match')
 for m in children(f,'model'):
  check(m[1].startswith('${KIPRJMOD}/libs/'),name+' relative model')
  check((R/m[1].replace('${KIPRJMOD}/','')).exists(),name+' STEP exists')
 if name=='TCA4307DGK':
  for p in children(f,'pad'):check(tuple(map(float,child(p,'size')[1:]))==(1.4,.45),'TI DGK copper '+p[1])
 if name=='Grove_I2C_3V3':
  for p in children(f,'pad'):check(float(child(p,'drill')[1])==.8,'Grove manufacturer drill '+p[1])
check((R/'sailing_device_reference.kicad_pcb').read_bytes()==(B/'sailing_device_reference.kicad_pcb').read_bytes(),'PCB preserved; expansion placement intentionally pending')
erc=(R/'support/reports/support-erc.rpt').read_text();check('Errors 1  Warnings 0' in erc and 'U3 Pin 13' in erc,'ERC only known PAM EP13 issue')
report={'status':'PASS','date':'2026-12-08','checks':len(checks),'components':len(comp),'added_components':23,'assembly_cases':variants,'erc_errors':1,'erc_warnings':0,'known_erc':'U3 PAM8904E EP13 unresolved','pcb':'Unchanged; new circuitry not yet placed/routed','netlist_sha256':hashlib.sha256((R/'support/reports/support-netlist.xml').read_bytes()).hexdigest(),'checks_passed':checks,'limits':['Hardware timing, power-reset recovery, RF performance and panel adapter untested','Complete KLC lint not claimed; manufacturer pins/lands checked','Full assembly power variants not yet implemented']}
(R/'support/reports/expansion-verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(f'PASS {len(checks)} checks; {len(comp)} components; ERC remains one known error.')
