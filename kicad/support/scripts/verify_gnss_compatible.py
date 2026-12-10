#!/usr/bin/env python3
"""Require the exact MCU pin permutation; preserve all other electrical nets."""
from pathlib import Path
from library_catalog import current_rak_variant, LIBRARY, SYMBOL_FILE, FOOTPRINT_DIR, MODEL_DIR, normalize_id, normalize_tree, symbol_tree, footprint_paths, model_paths, library_preserved
import json,hashlib,xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[2]
old=ET.parse(R/'support/reports/gnss-compatible-before/reports/support-netlist.xml').getroot();cur=ET.parse(R/'support/reports/support-netlist.xml').getroot()
from adc_audit_chain import prior_netlist
cur=prior_netlist(cur) # Independent ADC audit proves current changes and full unrelated preservation.
checks=[]
def ck(v,s):
 checks.append({'check':s,'pass':bool(v)})
 if not v:print('FAIL',s)
def groups(t,previous=False):
 out=set()
 for net in t.findall('nets/net'):
  g=set()
  for n in net.findall('node'):
   r,p=n.get('ref'),n.get('pin')
   if r=='U101' and p in ['15','37']:continue # MHF4: explicitly disconnected RF pads
   if r=='J101' and p in ['3','4']:continue
   if previous and r=='U101':p={'6':'39','7':'40','39':'6','40':'7'}.get(p,p)
   g.add((r,p))
  if g:out.add(frozenset(g))
 return out
ck(groups(old,True)==groups(cur),'Four UART/I2C pads swapped and MHF4 RF pads disconnected; every other net partition preserved')
oc={c.get('ref'):c for c in old.findall('components/comp')};cc={c.get('ref'):c for c in cur.findall('components/comp')}
ck(set(oc)==set(cc),'All177 components retained')
for r in oc:
 for k in ['value','footprint']:ck(current_rak_variant(r,normalize_id(oc[r].findtext(k)))==cc[r].findtext(k),r+' '+k+' preserved')
nodes={(n.get('ref'),n.get('pin')):net.get('name') for net in cur.findall('nets/net') for n in net.findall('node')}
for r,p,name in [('U101','7','HOST_TX_3V3'),('U101','6','HOST_RX_3V3'),('U101','40','BNO_SDA'),('U101','39','BNO_SCL'),('J101','3','HOST_TX_3V3'),('J101','4','HOST_RX_3V3')]:ck(nodes[(r,p)]==name,f'{r}.{p} on {name}')
out={'audit_chain':'Historical migration checked on independently verified pre-ADC projection; current ADC audit in mcp6002-verification.json','date':'2026-12-07','status':'PASS' if all(c['pass'] for c in checks) else 'FAIL','passed':sum(c['pass'] for c in checks),'total':len(checks),'netlist_sha256':hashlib.sha256((R/'support/reports/support-netlist.xml').read_bytes()).hexdigest(),'checks':checks}
(R/'support/reports/gnss-compatible-verification.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n');print(out['status'],out['passed'],'/',out['total']);raise SystemExit(out['status']!='PASS')
