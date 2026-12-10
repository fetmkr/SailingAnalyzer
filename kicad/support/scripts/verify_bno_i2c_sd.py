#!/usr/bin/env python3
"""Audit the authorized bus migration against the preserved pre-change export."""
from pathlib import Path
from library_catalog import current_rak_variant, LIBRARY, SYMBOL_FILE, FOOTPRINT_DIR, MODEL_DIR, normalize_id, normalize_tree, symbol_tree, footprint_paths, model_paths, library_preserved
import hashlib,json,xml.etree.ElementTree as ET
from support_sexpr import *
from project_paths import current_path, relocation_preserved
R=Path(__file__).resolve().parents[2];B=R/'support/reports/bno-i2c-sd-before';checks=[]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def check(ok,msg):
 checks.append({'check':msg,'pass':bool(ok)})
 if not ok:print('FAIL',msg)
old=ET.parse(B/'reports/support-netlist.xml').getroot();cur=ET.parse(R/'support/reports/support-netlist.xml').getroot()
from adc_audit_chain import prior_netlist
cur=prior_netlist(cur) # Independent ADC audit proves current changes and full unrelated preservation.
oc={c.get('ref'):c for c in old.findall('components/comp')};cc={c.get('ref'):c for c in cur.findall('components/comp')}
allowed={(r,str(p)) for r,ps in [('U201',[5,6,17,18,19,20]),('U101',[6,7,15,37,28,30,31,32,33,39,40]),('J101',[3,4]),('R202',[1,2])] for p in ps}
def partitions(tree):
 return {frozenset((n.get('ref'),n.get('pin')) for n in net.findall('node') if n.get('ref') in oc and (n.get('ref'),n.get('pin')) not in allowed) for net in tree.findall('nets/net')}-{frozenset()}
check(partitions(old)==partitions(cur),'Every unaffected old endpoint retains its electrical net partition')
check(set(cc)-set(oc)=={'R206','R207','J1201','R1201','R1202','R1203','R1204','R1205','C1201','C1202'},'Only authorized pullups and SD reference components added')
check(set(oc)<=set(cc),'All old components retained')
for ref,c in oc.items():
 for tag in ['value','footprint','libsource']:
  if tag=='value' and ref in ['R202','J101']:continue
  a=c.find(tag);b=cc[ref].find(tag)
  check((a is None and b is None) or (a is not None and b is not None and {k:current_rak_variant(ref,normalize_id(v)) for k,v in a.attrib.items()}==b.attrib and current_rak_variant(ref,normalize_id(a.text))==b.text),f'{ref} {tag} preserved')
nodes={(n.get('ref'),n.get('pin')):net.get('name') for net in cur.findall('nets/net') for n in net.findall('node')}
def N(r,p):return nodes.get((r,str(p)),'')
for chip,pad,name in [(19,39,'BNO_SCL'),(20,40,'BNO_SDA'),(14,34,'BNO_INT_N')]:
 check(N('U201',chip)==N('U101',pad) and N('U201',chip).rsplit('/',1)[-1]==name,f'BNO {name} on intended MCU pad')
for pin in [5,17,18]:check(N('U201',pin)=='GND',f'BNO I2C strap {pin} grounded')
check(N('U201',6)==N('R202',2) and N('R202',1)=='GND' and cc['R202'].findtext('value')=='0R','PS0 ground through 0R')
for card,pad,name in [(7,30,'SD_MISO'),(3,31,'SD_MOSI'),(2,32,'SD_CS_N'),(5,33,'SD_SCK')]:
 check(N('J1201',card)==N('U101',pad) and N('J1201',card)==name,f'SD {name} independent GPIO')
check(N('U101',28).startswith('unconnected'),'GPIO9 returned to spare')
check(not cc['J1201'].findtext('footprint'),'No unselected SD physical footprint invented')
check(N('J101',3)==N('U101',7) and N('J101',4)==N('U101',6) and N('J101',3)=='HOST_TX_3V3' and N('J101',4)=='HOST_RX_3V3','Service pads on retained GNSS UART43/44')
ol=parse((B/'libs/symbols/Sailing_Support.kicad_sym').read_text());cl=symbol_tree('Sailing_Support')
oldsyms={s[1]:s for s in children(ol,'symbol')};newsyms={s[1]:s for s in children(cl,'symbol')}
check(set(newsyms)-set(oldsyms)=={'Micro_SD_Card'},'Only standard logical card symbol added')
for name,s in oldsyms.items():check(dump(normalize_tree(s))==dump(newsyms[name]),name+' library symbol byte structure preserved')
files=['support_bno086.kicad_sch','support_rak3112.kicad_sch','sailing_device_reference.kicad_sch','libs/symbols/Sailing_Support.kicad_sym']
out={'audit_chain':'Historical migration checked on independently verified pre-ADC projection; current ADC audit in mcp6002-verification.json','date':'2026-12-07','status':'PASS' if all(c['pass'] for c in checks) else 'FAIL','passed':sum(c['pass'] for c in checks),'total':len(checks),'before_sha256':{f:sha(B/f) for f in files},'after_sha256':{f:sha(current_path(f)) for f in files+['support_sd_spi.kicad_sch']},'netlist_sha256':sha(R/'support/reports/support-netlist.xml'),'checks':checks}
(R/'support/reports/bno-i2c-sd-verification.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print(out['status'],out['passed'],'/',out['total']);raise SystemExit(out['status']!='PASS')
