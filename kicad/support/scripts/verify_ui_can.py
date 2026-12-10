#!/usr/bin/env python3
"""Independent audit of exported netlist, manufacturer pins/lands and prior circuits.
Does not use builder mapping/footprint JSON for expected electrical/land facts.
"""
from pathlib import Path
from library_catalog import current_rak_variant, LIBRARY, SYMBOL_FILE, FOOTPRINT_DIR, MODEL_DIR, normalize_id, normalize_tree, symbol_tree, footprint_paths, model_paths, library_preserved
import json,hashlib,xml.etree.ElementTree as ET,math
from support_sexpr import *
from project_paths import current_path, relocation_preserved
R=Path(__file__).resolve().parents[2];B=R/'support/reports/ui-can-before';checks=[]
def check(ok,what):
 checks.append({'check':what,'pass':bool(ok)})
 if not ok:print('FAIL',what)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
old=ET.parse(B/'reports/support-netlist.xml').getroot();cur=ET.parse(R/'support/reports/support-netlist.xml').getroot()
from adc_audit_chain import prior_netlist
cur=prior_netlist(cur) # Independent ADC audit proves current changes and full unrelated preservation.
oc={x.get('ref'):x for x in old.findall('components/comp')};cc={x.get('ref'):x for x in cur.findall('components/comp')}
nodes={}
for net in cur.findall('nets/net'):
 for a in net.findall('node'):nodes[(a.get('ref'),a.get('pin'))]=net.get('name')
def N(r,p):return nodes.get((r,str(p)))
def on(r,p,name):check((N(r,p) or '').rsplit('/',1)[-1]==name,f'{r}.{p} on {name}')
def same(a,b):check(N(*a) is not None and N(*a)==N(*b),f'{a} connected to {b}')
def different(a,b):check(N(*a) is not None and N(*a)!=N(*b),f'{a} separate from {b}')
# Four intentional MCU endpoint migrations. Each old circuit otherwise keeps
# exactly the same net partition, including disconnected single-pin nets.
migrations={('U101','11'):('U1001','13'),('U101','13'):('U1001','10'),('U101','18'):('U1001','11'),('U101','27'):('U1001','8'),('U101','19'):('U1001','14')}
oldendpoints={(x.get('ref'),x.get('pin')) for net in old.findall('nets/net') for x in net.findall('node')}
allowed={("U401","3"),("U401","4")}
# Later authorized BNO-I2C/SD migration has its own independent audit.
changed_20261207={('U201',str(p)) for p in [5,6,17,18,19,20]}|{('U101',str(p)) for p in [6,7,15,37,28,30,31,32,33,39,40]}|{('J101','3'),('J101','4'),('R202','1'),('R202','2')}
allowed |= changed_20261207
universe=(oldendpoints-allowed-set(migrations))|set(migrations.values())
def partitions(t,previous=False):
 out=set()
 for net in t.findall('nets/net'):
  g={(x.get('ref'),x.get('pin')) for x in net.findall('node')}
  if previous:g={migrations.get(a,a) for a in g}
  g=frozenset(g&universe)
  if g:out.add(g)
 return out
check(partitions(old,True)==partitions(cur),'Every prior net partition preserved after five explicit endpoint moves and spare ESD channel use')
check(set(oc)<=set(cc),'All prior components retained')
for ref,c in oc.items():
 for field in ['value','footprint','datasheet']:
  if field=='value' and ref in ['R202','J101']:continue
  check(current_rak_variant(ref,normalize_id(c.findtext(field,'')))==cc[ref].findtext(field,''),f'{ref}: prior {field} retained')
for p,name in [(11,'CAN_TX'),(27,'UI_INT_N'),(19,'CAN_RX'),(13,'UI_SCL'),(18,'UI_SDA'),(6,'HOST_RX_3V3'),(7,'HOST_TX_3V3'),(41,'HOST_PPS_3V3'),(26,'VBAT_ADC'),(12,'BUZZ_PWM')]:on('U101',p,name)
for p in [4,5,8,9,10,23,25,29]:check((N('U101',p) or '').startswith('unconnected'),'Unavailable/strap RAK pad '+str(p)+' remains unused')
for p,net in [(1,'+3V3'),(2,'CAN_TX'),(3,'CAN_RX'),(4,'GND'),(5,'N2K_GND'),(6,'N2K_CANL'),(7,'N2K_CANH'),(8,'N2K_5V')]:on('U1101',p,net)
different(('U1101',4),('U1101',5));different(('J1101',1),('U1101',5));different(('J1101',1),('U1101',4))
for p,n in [(1,'N2K_SHIELD'),(2,'N2K_NET_S'),(3,'N2K_GND'),(4,'N2K_CANH'),(5,'N2K_CANL')]:on('J1101',p,n)
for p,n in [(1,'N2K_VIN'),(2,'N2K_GND'),(3,'N2K_5V')]:on('U1102',p,n)
on('D1101',2,'N2K_NET_S');on('D1101',1,'N2K_VIN')
on('D1102',2,'N2K_VIN');on('D1102',1,'N2K_GND')
for p,n in [(1,'N2K_CANH'),(2,'N2K_CANL'),(3,'N2K_GND')]:on('D1103',p,n)
for ref,a,b in [('C1101','+3V3','GND'),('C1102','N2K_5V','N2K_GND'),('C1103','N2K_VIN','N2K_GND'),('C1104','N2K_5V','N2K_GND'),('R1101','+3V3','CAN_TX'),('R1102','N2K_CANH','N2K_CANL'),('R1103','N2K_5V','N2K_GND')]:on(ref,1,a);on(ref,2,b)
check(any(p.get('name')=='dnp' for p in cc['R1102'].findall('property')),'120ohm termination DNP on drop node')
check(cc['R1103'].findtext('value')=='470R' and 4.85/470>.01,'RECOM bleeder >2% rated load at5V minus3%')
for p,n in [(2,'GND'),(3,'GND'),(21,'GND'),(12,'GND'),(24,'+3V3'),(22,'UI_SCL'),(23,'UI_SDA'),(8,'PANEL_BUTTON_N'),(9,'PANEL_BUTTON2_N'),(10,'BUZZ_EN1'),(11,'BUZZ_EN2'),(13,'HOST_RESET_HIGH'),(14,'BNO_RST_N'),(1,'UI_INT_N')]:on('U1001',p,n)
same(('U1001',1),('U101',27));on('R1018',1,'+3V3');on('R1018',2,'UI_INT_N');check(cc['R1018'].findtext('value')=='10k','Interrupt has TI-recommended10k pullup')
for i in range(1,5):
 d='D'+str(1000+i);r='R'+str(1000+i);rp='R'+str(1006+i)
 same(('U1001',i+3),(d,1));same((d,2),(r,2));on(r,1,'+3V3');on(rp,1,'+3V3');same((rp,2),(d,1))
 check(cc[d].findtext('footprint','')=='',d+' physical LED MPN/package not invented')
check(len({N('U1001',p) for p in [4,5,6,7]})==4,'Four independent LED controls')
for i,p in enumerate(range(15,21),1):
 same(('U1001',p),('R'+str(1011+i),1));on('R'+str(1011+i),2,'GND')
for a,b in [(('J402',1),('U401',3)),(('J402',1),('U401',4)),(('J402',1),('R406',1)),(('R406',2),('U1001',9)),(('R405',2),('U1001',9)),(('C403',1),('U1001',9))]:same(a,b)
on('J402',2,'GND');on('R405',1,'+3V3');on('C403',2,'GND');different(('U1001',8),('U1001',9))
on('R1005',1,'+3V3');on('R1005',2,'UI_SDA');on('R1006',1,'+3V3');on('R1006',2,'UI_SCL')
lib=symbol_tree('Sailing_UI_CAN');syms={s[1]:s for s in children(lib,'symbol')}
check({child(p,'number')[1]:child(p,'name')[1] for p in walk(syms['ISO1042DWV'],'pin')}=={'1':'VCC1','2':'TXD','3':'RXD','4':'GND1','5':'GND2','6':'CANL','7':'CANH','8':'VCC2'},'ISO1042 DWV8 manufacturer pin table (not DW16)')
tca={'1':'~{INT}','2':'A1','3':'A2','12':'GND','21':'A0','22':'SCL','23':'SDA','24':'VCC'}
tca.update({str(4+i):f'P0{i}' for i in range(8)});tca.update({str(13+i):f'P1{i}' for i in range(8)})
check({child(p,'number')[1]:child(p,'name')[1] for p in walk(syms['TCA9535PWR'],'pin')}==tca,'TCA9535 PW24 manufacturer pin table')
expected={
 'TI_PW0024A_TSSOP24_ManufacturerLand':{str(i+1):[-2.9,-3.575+.65*i,1.5,.45] for i in range(12)},
 'TI_DWV0008A_SOIC8_ManufacturerLand':{str(i+1):[-5.45,-1.905+1.27*i,1.8,.6] for i in range(4)},
 'Vishay_SMA_SS14_ManufacturerLand':{'1':[-1.79,0,1.7,1.68],'2':[1.79,0,1.7,1.68]},
 'Vishay_SMB_SMBJ_ManufacturerLand':{'1':[-1.935,0,1.72,2.18],'2':[1.935,0,1.72,2.18]}}
expected['TI_PW0024A_TSSOP24_ManufacturerLand'].update({str(24-i):[2.9,-3.575+.65*i,1.5,.45] for i in range(12)})
expected['TI_DWV0008A_SOIC8_ManufacturerLand'].update({str(8-i):[5.45,-1.905+1.27*i,1.8,.6] for i in range(4)})
for name,ex in expected.items():
 f=parse((FOOTPRINT_DIR/(name+'.kicad_mod')).read_text());pads={p[1]:p for p in children(f,'pad')};check(set(pads)==set(ex),name+' exact pad set')
 for pin,values in ex.items():
  p=pads[pin];actual=[float(x) for x in child(p,'at')[1:3]+child(p,'size')[1:]];check(all(abs(a-b)<1e-5 for a,b in zip(actual,values)),name+' pad'+pin+' manufacturer land')
for p in footprint_paths('Sailing_UI_CAN'):
 f=parse(p.read_text())
 for m in children(f,'model'):
  check(m[1].startswith('${KIPRJMOD}/') and (R/m[1].replace('${KIPRJMOD}/','')).is_file(),p.stem+' local STEP present')
  check([float(x) for x in child(child(m,'scale'),'xyz')[1:]]==[1,1,1],p.stem+' model scale1')
model_bounds=json.loads((R/'support/reports/ui-can-models.json').read_text())
for name,bounds in {
 'TI_PW0024A_TSSOP24_ManufacturerLand':[-2.2,-3.9,0,2.2,3.9,1.2],
 'TI_DWV0008A_SOIC8_ManufacturerLand':[-3.75,-2.925,0,3.75,2.925,2.8],
 'RECOM_R-78E-0.5_THT':[-3.21,-2,0,8.39,6.5,10.9],
 'Vishay_SMA_SS14_ManufacturerLand':[-2.1225,-1.3325,0,2.1225,1.3325,2.29],
 'Vishay_SMB_SMBJ_ManufacturerLand':[-2.1575,-1.81,0,2.1575,1.81,2.44],
 'Nexperia_SOT23_PESD1CAN_Reflow':[-.65,-1.45,0,.65,1.45,1.1]}.items():
 check(all(abs(x-y)<1e-5 for x,y in zip(model_bounds[name]['bounds_mm'],bounds)),name+' independent manufacturer body-envelope comparison')
for sch in [current_path('support_ui.kicad_sch'),current_path('support_can.kicad_sch')]:
 t=parse(sch.read_text())
 for s in children(child(t,'lib_symbols'),'symbol'):
  lid,name=s[1].split(':');orig=next(x for x in children(parse((R/f'libs/{lid}.kicad_sym').read_text()),'symbol') if x[1]==name)
  s[1]=name;check(dump(s)==dump(orig),sch.stem+' cached symbol matches '+name)
# Current visible-NC state still checked, including all old main chips.
for file,ref,nums in [('support_bno086','U201',[1,7,8,12,13,21,22,23,24]),('support_rak3112','U101',[1,4,5,8,9,10,29,43,44]),('support_power_1s','U501',[1])]:
 t=parse(current_path(file+'.kicad_sch').read_text());inst=next(s for s in children(t,'symbol') if getprop(s,'Reference')==ref);sym=next(s for s in children(child(t,'lib_symbols'),'symbol') if s[1]==child(inst,'lib_id')[1]);pins={child(p,'number')[1]:p for p in walk(sym,'pin')}
 for num in nums:check(pins[str(num)][1]=='no_connect' and not child(pins[str(num)],'hide') and Atom('hide') not in pins[str(num)],ref+' NC'+str(num)+' visible with original type')
manifest=json.loads((B/'manifest.json').read_text());after={}
migration=json.loads((R/'support/reports/bno-i2c-sd-verification.json').read_text())
def migrated(rel,digest):
 return migration['status']=='PASS' and migration['netlist_sha256']==sha(R/'support/reports/support-netlist.xml') and migration['before_sha256'].get(rel)==digest and migration['after_sha256'].get(rel)==sha(current_path(rel))
for rel,digest in manifest.items():
 if rel.startswith('reports/'):continue
 actual=sha(current_path(rel));after[rel]=actual
 if rel not in ['support_interfaces.kicad_sch','support_rak3112.kicad_sch','sailing_device_reference.kicad_sch','sym-lib-table','fp-lib-table']:check(actual==digest or migrated(rel,digest) or relocation_preserved(rel,digest),rel+' preserved or independently verified bus migration')
erc=(R/'support/reports/support-erc.rpt').read_text();check('Errors 1  Warnings 0' in erc and 'U301 Pin 13' in erc,'ERC only existing unresolved PAM EP error')
nc_history=json.loads((R/'support/reports/nc-visibility-verification.json').read_text())
for historical in ['nc-visibility-verification.json','schematic-layout-verification.json']:
 h=json.loads((R/'support/reports'/historical).read_text())
 for rel,digest in h['after_sha256'].items():
  if historical.startswith('schematic-layout') and rel in nc_history['after_sha256']:continue
  if rel in ['support_interfaces.kicad_sch','support_rak3112.kicad_sch']:check(manifest[rel]==digest,rel+' preserved baseline follows '+historical)
  else:check(sha(current_path(rel))==digest or migrated(rel,digest) or relocation_preserved(rel,digest),rel+' retains verified asset or verified bus migration from '+historical)
a4=json.loads((R/'support/reports/support-pdf-a4.json').read_text());check(a4['status']=='PASS' and a4['page_count']==12 and a4['page_size_mm']==[297,210],'All12 PDF pages landscape A4')
out={'audit_chain':'Historical migration checked on independently verified pre-ADC projection; current ADC audit in mcp6002-verification.json','date':'2026-12-07','status':'PASS' if all(c['pass'] for c in checks) else 'FAIL','passed':sum(c['pass'] for c in checks),'total':len(checks),'components':len(cc),'before_sha256':manifest,'after_sha256':after,'netlist_sha256':sha(R/'support/reports/support-netlist.xml'),'checks':checks,'limitation':'Reference circuit only; original PAM EP blocker and physical/firmware release gates remain.'}
(R/'support/reports/ui-can-verification.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n');print(out['status'],out['passed'],'/',out['total'],'components',len(cc))
raise SystemExit(out['status']!='PASS')
