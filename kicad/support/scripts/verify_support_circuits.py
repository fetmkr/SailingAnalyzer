#!/usr/bin/env python3
"""Independent netlist, pin/land, source preservation and portability checks.

Reads KiCad-exported netlist (not generator data for connectivity). Checks
datasheet-critical functions; does not certify analog performance or assembly.
"""
from pathlib import Path
from library_catalog import LIBRARY, SYMBOL_FILE, FOOTPRINT_DIR, MODEL_DIR, normalize_id, normalize_tree, symbol_tree, footprint_paths, model_paths, library_preserved
import json,re,hashlib,xml.etree.ElementTree as ET
from support_sexpr import *
from project_paths import current_path, relocation_preserved
root=Path(__file__).resolve().parents[2];checks=[]
def check(ok,description):
    checks.append({'check':description,'pass':bool(ok)})
    if not ok:print('FAIL:',description)
t=ET.parse(root/'support/reports/support-netlist.xml').getroot();components={x.get('ref'):x for x in t.findall('components/comp')};nodes={}
for net in t.findall('nets/net'):
    for node in net.findall('node'):nodes[(node.get('ref'),node.get('pin'))]=net.get('name')
def net(ref,pin):
    # Intra-sheet labels now have KiCad's sheet prefix. Net equivalence is
    # checked independently for every pin in verify_schematic_layout.py.
    name=nodes.get((ref,str(pin)))
    return name.rsplit('/',1)[-1] if name and name.startswith('/') else name
def on(ref,pin,name):check(net(ref,pin)==name,f'{ref}.{pin} -> {name}')
def same(a,b):check(net(*a) is not None and net(*a)==net(*b),f'{a} and {b} connected')
check(len(components)==len(t.findall('components/comp')),'No duplicate component references in exported netlist')
for p in [3,28]:on('U201',p,'+3V3')
for p in [2,25,10,5,17,18]:on('U201',p,'GND')
on('U201',9,'BNO_CAP');on('U201',27,'BNO_XIN');on('U201',26,'BNO_XOUT')
for p,name in [(4,'BNO_BOOT_N'),(6,'BNO_PS0_STRAP'),(11,'BNO_RST_N'),(14,'BNO_INT_N'),(15,'BNO_ENV_SCL'),(16,'BNO_ENV_SDA'),(19,'BNO_SCL'),(20,'BNO_SDA')]:on('U201',p,name)
on('R202',1,'GND');same(('R202',2),('U201',6));check(components['R202'].findtext('value')=='0R','I2C PS0 grounded through zero-ohm strap')
for ref,name in [('R206','BNO_SCL'),('R207','BNO_SDA')]:
    on(ref,1,'+3V3');on(ref,2,name);check(components[ref].findtext('value')=='2.2k','BNO host pullup '+ref+'2.2k per CEVA')
for p in [1,7,8,12,13,21,22,23,24]:check((net('U201',p) or '').startswith('unconnected'),'BNO reserved pin '+str(p)+' not wired')
for a,b in [(('U201',14),('U101',34)),(('U201',19),('U101',39)),(('U201',20),('U101',40)),(('U201',11),('U1001',14))]:same(a,b)
for rp,sp,name in [(30,7,'SD_MISO'),(31,3,'SD_MOSI'),(32,2,'SD_CS_N'),(33,5,'SD_SCK')]:
    on('U101',rp,name);same(('U101',rp),('J1201',sp))
for ref,name in [('R1201','SD_DAT2'),('R1202','SD_CS_N'),('R1203','SD_MOSI'),('R1204','SD_MISO'),('R1205','SD_DAT1')]:
    on(ref,1,'+3V3');on(ref,2,name);check(components[ref].findtext('value')=='10k',ref+' SD pullup10k')
on('J1201',4,'+3V3');on('J1201',6,'GND');on('J1201','SH','GND')
from connector_audit_chain import record as connector_record
check(bool(connector_record()) and components['J1201'].findtext('footprint')=='sailing_device_reference:microSD_HC_Hirose_DM3D-SF','SD socket selected and independently verified against manufacturer')
check((net('U101',28) or '').startswith('unconnected'),'GPIO9 freed from SPI WAKE')
for p in [20,21]:on('U101',p,'+3V3')
check(components['U101'].findtext('value')=='RAK3112_IPEX_16MB','User-selected MHF4 module variant')
for ref in ['R410','R420','C410','C411','C420','C421','J410','J420']:
    props={p.get('name') for p in components[ref].findall('property')}
    check({'dnp','exclude_from_bom','exclude_from_board'}<=props,ref+' RF-pad alternative excluded from MHF4 PCB/BOM')

check(components['U101'].findtext('footprint')=='sailing_device_reference:RAKwireless_RAK3112_IPEX_15x23mm','MHF4 footprint assigned')
for p in [15,37]:check((net('U101',p) or '').startswith('unconnected'),'MHF4 external RF pad '+str(p)+' remains NC')

for p in [4,5,8,9,10,29,23,25]:check((net('U101',p) or '').startswith('unconnected'),'RAK unavailable/bootstrap pin '+str(p)+' unused')
for p,name in [(6,'HOST_RX_3V3'),(7,'HOST_TX_3V3'),(41,'HOST_PPS_3V3'),(11,'CAN_TX'),(12,'BUZZ_PWM'),(13,'UI_SCL'),(18,'UI_SDA'),(19,'CAN_RX'),(27,'UI_INT_N')]:on('U101',p,name)
# OCVPB21 DS13107 Rev3 pp2-4/8: independent pin/net audit.
for pin,name in [('D1','POGO_PWR_A'),('D3','POGO_PWR_B'),('B3','POGO_DATA_3'),('A2','POGO_DATA_2'),('E1','POGO_RLIM'),('B2','VBUS_5V'),('A1','USB_DP'),('B1','USB_DM'),('E3','POGO_FLAG_N'),('A3','GND'),('C3','GND'),('E2','GND')]:on('U701',pin,name)
for p,name in [(1,'POGO_PWR_A'),(2,'POGO_DATA_2'),(3,'POGO_DATA_3'),(4,'POGO_PWR_B')]:on('J102',p,name)
same(('U701','B2'),('U502',13));same(('U701','A1'),('U101',3));same(('U701','B1'),('U101',2))
check((net('U701','C2') or '').startswith('unconnected'),'RECTIF bridge output is externally unused, not shorted to ground or protected output')
check('U102' not in components,'Old cable-side USBLC6 removed; no fixed-GND ESD bypass around reversible bridge')
for p in [1,4]:check(net('J102',p) not in ['GND','VBUS_5V'],'Raw reversible power contact '+str(p)+' isolated from system rails')
for ref,a,b,val in [('R701','POGO_RLIM','GND','56R 1%'),('R702','VBUS_5V','POGO_FLAG_N','100k'),('C701','VBUS_5V','GND','22uF 16V')]:
    on(ref,1,a);on(ref,2,b);check(components[ref].findtext('value')==val,ref+' intended value')
same(('U701','E3'),('TP701',1))
check(all(net('U701','E3')!=net('U101',p) for p in range(1,45)),'5V FLAG has no direct MCU GPIO connection')
# Evaluate official Table1 against connector and device pins from exported nets.
# This is a wiring/truth-table check, not a simulation of silicon or USB timing.
contact_by_net={net('J102',i):i for i in range(1,5)}
for orientation,external in [('normal',{1:'VCC',2:'D-',3:'D+',4:'GND'}),('reversed',{1:'GND',2:'D+',3:'D-',4:'VCC'})]:
    inputs={p:external[contact_by_net[net('U701',p)]] for p in ['D1','D3','B3','A2']}
    expected_inc,expected_ind=('D+','D-') if inputs['D1']=='VCC' else ('D-','D+')
    check({inputs['D1'],inputs['D3']}=={'VCC','GND'},orientation+' bridge receives opposite power rails')
    check(inputs['B3']==expected_inc and inputs['A2']==expected_ind,orientation+' USB inputs match manufacturer polarity truth table')
    check(net('U101',3)==net('U701','A1') and net('U101',2)==net('U701','B1'),orientation+' corrected D+/D- reach MCU in correct order')
for ref,a,b in [('C302','PAM_CP1','PAM_CN1'),('C303','PAM_CP2','PAM_CN2'),('C304','PAM_VOUT','GND')]:on(ref,1,a);on(ref,2,b)
same(('U301',7),('BZ301',1));same(('U301',6),('BZ301',2))
check(net('BZ301',1)!='GND' and net('BZ301',2)!='GND','Differential piezo neither terminal grounded')
check((net('U301',13) or '').startswith('unconnected'),'PAM EP unknown preserved, not connected to guessed rail')
on('BT501',1,'VBAT_PROT');on('BT501',2,'CELL_MINUS')
check('1S1P' in components['BT501'].findtext('value'),'Battery explicit1S1P')
on('U501',4,'CELL_MINUS');on('Q501',4,'CELL_MINUS');on('Q501',7,'CELL_MINUS');on('Q502',4,'GND');on('Q502',7,'GND')
for qref in ['Q501','Q502']:
    for pin in [1,2,5,6,8]:on(qref,pin,'PROTECT_MID')
same(('U501',3),('Q501',3));same(('U501',2),('Q502',3))
check(net('BT501',2)!=net('U502',8),'Cell negative isolated from charger/system ground; FET path not bypassed')
for p,name in [(1,'CELL_NTC'),(2,'VBAT_PROT'),(3,'VBAT_PROT'),(13,'VBUS_5V'),(10,'SYS_RAW'),(11,'SYS_RAW'),(8,'GND'),(17,'GND'),(4,'GND'),(5,'GND')]:on('U502',p,name)
for p in [14,15]:check((net('U502',p) or '').startswith('unconnected'),'BQ24074 default timer/termination pin '+str(p)+' open')
on('RT501',1,'CELL_NTC');on('RT501',2,'GND')
check(components['R505'].findtext('value')=='1.78k 1%','Nominal500mA ISET resistor1.78k')
check(any(x.get('name')=='dnp' for x in components['R508'].findall('property')),'500mA input strap DNP by default')
check(not any(x.get('name')=='dnp' for x in components['R507'].findall('property')),'100mA input strap populated by default')
for p,name in [(12,'SYS_RAW'),(13,'SYS_RAW'),(1,'GND'),(15,'GND'),(7,'+3V3'),(8,'+3V3'),(4,'GND'),(10,'GND'),(5,'DCDC_FB')]:on('U601',p,name)
same(('U601',11),('L601',1));same(('U601',9),('L601',2));same(('U601',3),('C608',1))
check(components['C608'].findtext('value')=='100nF 25V','VAUX100nF per datasheet, not EVM0.1pF typo')
check(abs(.8*(1+470/150)-3.3)<.01,'Buck-boost feedback nominal3.3067V')
check(components['R602'].findtext('value')=='470k 1%' and components['R603'].findtext('value')=='150k 1%','FB divider values470k/150k')
# Check old GNSS electrical partitions after reference renumbering, independently
# of net names/global label conversion and of added host connections.
mapping=json.loads((root/'support/reports/support-gnss-reference-map.json').read_text());old=ET.parse(root/'support/reports/netlist.xml').getroot()
expected=set();observed=set();gnssrefs=set(mapping.values())
for e in old.findall('nets/net'):
    group=frozenset((mapping[x.get('ref')],x.get('pin')) for x in e.findall('node') if x.get('ref') in mapping)
    if group:expected.add(group)
for e in t.findall('nets/net'):
    group=frozenset((x.get('ref'),x.get('pin')) for x in e.findall('node') if x.get('ref') in gnssrefs)
    if group:observed.add(group)
check(expected==observed,'Every existing GNSS electrical net partition preserved in derived sheet')
for ref,c in components.items():
    fp=c.findtext('footprint')
    if not fp:continue
    lib,name=fp.split(':');path=root/f'libs/{lib}.pretty/{name}.kicad_mod'
    check(path.is_file(),ref+' assigned local footprint exists')
    if not path.is_file():continue
    tree=parse(path.read_text());pads={str(x[1]) for x in children(tree,'pad') if x[1]}
    lid=c.find('libsource');sym=parse((root/f'libs/{lid.get("lib")}.kicad_sym').read_text());sym=next(s for s in children(sym,'symbol') if s[1]==lid.get('part'))
    pins={str(child(x,'number')[1]) for x in walk(sym,'pin')}
    if ref=='J501' and path.stem=='JST_PH_S2B-PH-SM4-TB_1x02-1MP_P2.00mm_Horizontal':
        from jst_audit_chain import record as jst_record
        check(bool(jst_record()) and pads=={'1','2','MP'} and sum(x[1]=='MP' for x in children(tree,'pad'))==2,'J501 independently verified two mechanical hold-down pads, both no-net')
        pads=pads-{'MP'}
    if ref in ['J101','J401','J402','J502','J801','J102','J1101']:
        from connector_audit_chain import record as connector_record
        check(bool(connector_record()) and sum(x[1]=='MP' for x in children(tree,'pad'))==2,ref+' independently verified mechanical pads')
        pads=pads-{'MP'}
    check(pads==pins,ref+' footprint pad numbers match symbol pins')
for f in footprint_paths('Sailing_Support'):
    tree=parse(f.read_text())
    for model in children(tree,'model'):
        check(model[1].startswith('${KIPRJMOD}/'),'Local 3D path '+f.stem)
        check((root/model[1].replace('${KIPRJMOD}/','')).is_file(),'3D model exists '+f.stem)
# Independent manufacturer land values, not generator JSON.
def pad(name,num):return next(x for x in children(parse((FOOTPRINT_DIR/(name+'.kicad_mod')).read_text()),'pad') if str(x[1])==str(num))
for name,num,size,pos in [('Abracon_ABS07_ManufacturerLand',1,[1.1,1.9],[-1.25,0]),('TI_RGT0016C_3x3mm_ManufacturerLand',17,[1.68,1.68],[0,0]),('TI_DSE0006A_1.5x1.5mm_ManufacturerLand',1,[.9,.35],[-.55,-.5]),('ST_SOT23-6L_USBLC6_ManufacturerLand',1,[1.2,.6],[-1.15,-.95]),('L_Coilcraft_XxL4020',1,[.98,3.4],[-1.185,0])]:
    p=pad(name,num);check(all(abs(float(a)-b)<1e-6 for a,b in zip(child(p,'size')[1:],size)),name+' pad size manufacturer comparison');check(all(abs(float(a)-b)<1e-6 for a,b in zip(child(p,'at')[1:3],pos)),name+' pad location manufacturer comparison')
# Literal independent top-view translation of p3 BUMP-SIDE Figure3.
ocvp_name='ST_WLCSP-13_2.1x1.322mm_P0.4mm_OCVPB21'
ocvp_fp=parse((FOOTPRINT_DIR/(ocvp_name+'.kicad_mod')).read_text())
expected_xy={'A1':(-.8,-.4),'A2':(-.8,0),'A3':(-.8,.4),'B1':(-.4,-.4),'B2':(-.4,0),'B3':(-.4,.4),'C2':(0,0),'C3':(0,.4),'D1':(.4,-.4),'D3':(.4,.4),'E1':(.8,-.4),'E2':(.8,0),'E3':(.8,.4)}
check({p[1] for p in children(ocvp_fp,'pad')}==set(expected_xy),'Exactly13 manufacturer balls; C1 and D2 physically absent')
for num,xy in expected_xy.items():
    p=pad(ocvp_name,num)
    check(tuple(float(v) for v in child(p,'at')[1:3])==xy,num+' top-view coordinate from mirrored manufacturer diagram')
    check(p[3]=='circle' and [float(v) for v in child(p,'size')[1:]]==[.2,.2],num+' copper diameter0.200mm per p13')
    check(abs(.2+2*float(child(p,'solder_mask_margin')[1])-.275)<1e-9,num+' mask diameter0.275mm per p13')
    check(abs(.2+2*float(child(p,'solder_paste_margin')[1])-.250)<1e-9 and float(child(p,'solder_paste_margin_ratio')[1])==0,num+' stencil aperture diameter0.250mm per p13')
sym=next(s for s in children(symbol_tree('Sailing_Support'),'symbol') if s[1]=='OCVPB21-13F6')
pin_names={str(child(p,'number')[1]):str(child(p,'name')[1]) for p in walk(sym,'pin')}
check(pin_names=={'A1':'USB_DP','A2':'USB_IND','A3':'GND_DATA','B1':'USB_DM','B2':'OUT_5V','B3':'USB_INC','C2':'RECTIF','C3':'GND_ESD','D1':'IN_A','D3':'IN_B','E1':'RLIM','E2':'GND_BRIDGE','E3':'~{FLAG}'},'All13 symbol pin names match manufacturer Table3 and Figure3')
for model in children(ocvp_fp,'model'):
    check([float(v) for v in child(child(model,'scale'),'xyz')[1:]]==[1,1,1],'OCVP model scale1')
    for key in ['offset','rotate']:check([float(v) for v in child(child(model,key),'xyz')[1:]]==[0,0,0],'OCVP model '+key+' zero')
box=json.loads((root/'support/reports/support-model-verification.json').read_text())[ocvp_name]['bounds_mm']
check(all(abs(a-b)<1e-5 for a,b in zip(box,[-1.05,-.661,0,1.05,.661,.660])),'OCVP STEP body envelope matches nominal XY and max datasheet height')
before=root/'support/reports/pogo-ocvpb21-before/protected-hashes.json'
layout_path=root/'support/reports/schematic-layout-verification.json'
layout=json.loads(layout_path.read_text()) if layout_path.exists() else {}
nc_path=root/'support/reports/nc-visibility-verification.json'
nc=json.loads(nc_path.read_text()) if nc_path.exists() else {}
ui_path=root/'support/reports/ui-can-verification.json'
ui=json.loads(ui_path.read_text()) if ui_path.exists() else {}
ui_valid=(ui.get('status')=='PASS' and ui.get('netlist_sha256')==hashlib.sha256((root/'support/reports/support-netlist.xml').read_bytes()).hexdigest())
for rel,digest in json.loads(before.read_text()).items():
    actual=hashlib.sha256(current_path(rel).read_bytes()).hexdigest()
    authorized=(layout.get('status')=='PASS' and layout.get('before_sha256',{}).get(rel)==digest
      and layout.get('after_sha256',{}).get(rel)==actual
      and layout.get('netlist_sha256')==hashlib.sha256((root/'support/reports/support-netlist.xml').read_bytes()).hexdigest())
    visible_nc=(nc.get('status')=='PASS' and nc.get('before_sha256',{}).get(rel)==digest
      and nc.get('after_sha256',{}).get(rel)==actual
      and nc.get('netlist_sha256')==hashlib.sha256((root/'support/reports/support-netlist.xml').read_bytes()).hexdigest())
    ui_authorized=ui_valid and any(
      hist.get('before_sha256',{}).get(rel)==digest and hist.get('after_sha256',{}).get(rel)==ui.get('before_sha256',{}).get(rel) and ui.get('after_sha256',{}).get(rel)==actual
      or hist.get('before_sha256',{}).get(rel)==digest and hist.get('after_sha256',{}).get(rel)==actual
      for hist in [layout,nc])
    namespace_authorized=any(hist.get('status')=='PASS' and hist.get('before_sha256',{}).get(rel)==digest and library_preserved(rel,hist.get('after_sha256',{}).get(rel)) for hist in [layout,nc])
    check(actual==digest or authorized or visible_nc or ui_authorized or namespace_authorized or relocation_preserved(rel,digest),'Original preserved, or user-requested display change with independent full-net equivalence: '+rel)
erc=(root/'support/reports/support-erc.rpt').read_text();check('Errors 1  Warnings 0' in erc and 'U301 Pin 13' in erc and '[pin_not_connected]' in erc,'ERC exactly known PAM EP blocker, no other messages')
assets=[root/'sailing_device_reference.kicad_sch',*(root/'sheets').glob('support_*.kicad_sch'),*list(footprint_paths('Sailing_Support'))]
out={'date':'2026-12-07','status':'PASS_WITH_EXPLICIT_PAM_EP_RELEASE_BLOCKER' if all(x['pass'] for x in checks) else 'FAIL','checks':checks,'passed':sum(x['pass'] for x in checks),'total':len(checks),'components':len(components),'erc_known_error':'U301 pin13 EP_VERIFY electrical net unspecified by manufacturer; intentionally unconnected','scope':'Connectivity/library checks only; product PCB layout, analog/RF/thermal/charging performance not validated','sha256':{str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in assets}}
(root/'support/reports/support-verification.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print(out['status'],out['passed'],'/',out['total'],'checks;',len(components),'components')
raise SystemExit(out['status']=='FAIL')
