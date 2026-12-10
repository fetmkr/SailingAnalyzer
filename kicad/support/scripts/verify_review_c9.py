"""Independent C9 electrical and mechanical regression checks."""
from pathlib import Path
from copy import deepcopy
import json,hashlib,xml.etree.ElementTree as E
from support_sexpr import *
from pypdf import PdfReader
K=Path(__file__).resolve().parents[2];O=K/'support/reports/review-c9';B=O/'before/kicad'
removed={'U6','Q3','Q4','R23','R24','R25','R26','C22','R50','R51','R52','R53'};checks=[]
def ck(name,value):checks.append({'check':name,'pass':bool(value)});assert value,name
def netmap(p):return {(z.get('ref'),z.get('pin')):n.get('name') for n in E.parse(p).findall('.//nets/net') for z in n.findall('node')}
old=netmap(B/'support/reports/main-netlist.xml');new=netmap(K/'support/reports/main-netlist.xml');expected={k:v for k,v in old.items() if k[0] not in removed}
expected['J5','2']='GND';expected['BT1','2']='GND'
for i in range(4):
 expected[f'D{i+1}','1']='GND';expected[f'R{44+i}','1']=f'/Buttons and LEDs/LED{i+1}_ON';expected['U15',str(4+i)]=f'/Buttons and LEDs/LED{i+1}_ON'
ck('Entire netlist equals only approved changes',new==expected)
ck('Only 12 named parts removed',set(k[0] for k in old.keys()-new.keys())==removed)
ck('No old protection nets remain',not any(x=='CELL_MINUS' or 'PROTECT_' in x for x in new.values()))
for i in range(4):
 ck(f'LED{i+1} output-resistor-anode-GND',new['U15',str(4+i)]==new[f'R{44+i}','1'] and new[f'R{44+i}','2']==new[f'D{i+1}','2'] and new[f'D{i+1}','1']=='GND')
o=parse((B/'sailing_device_main.kicad_pcb').read_text());n=parse((K/'sailing_device_main.kicad_pcb').read_text())
of={getprop(f,'Reference'):f for f in children(o,'footprint')};nf={getprop(f,'Reference'):f for f in children(n,'footprint')}
ck('180 footprints after 12 approved deletions',len(nf)==180 and set(of)-set(nf)==removed)
ck('Four copper layers, no tracks/vias',len([x for x in child(n,'layers')[1:] if x[1].endswith('.Cu')])==4 and not children(n,'segment') and not children(n,'via'))
ck('Rule areas retained',children(o,'zone')==children(n,'zone'))
edge=lambda t:[x for x in t if isinstance(x,list) and child(x,'layer')==[Atom('layer'),'Edge.Cuts']]
ck('Outline retained',edge(o)==edge(n))
for ref,f in nf.items():
 ck(ref+' placement/UUID retained',all(child(f,k)==child(of[ref],k) for k in ['uuid','at','layer']))
 for p in children(f,'pad'):
  if child(p,'net') and (ref,p[1]) in new:ck(ref+'.'+p[1]+' pad net matches',child(p,'net')[-1]==new[ref,p[1]])
 a=deepcopy(of[ref]);b=deepcopy(f)
 for t in [a,b]:
  for p in children(t,'pad'):
   if child(p,'net'):p.remove(child(p,'net'))
  if ref in ['R44','R45','R46','R47']:t[:]=[z for z in t if not isinstance(z,list) or z[0]!='property' or z[1] not in ['Value','Design_Note']]
 ck(ref+' unrelated geometry/properties retained',a==b)
for path in [K/'sailing_device_main.kicad_sch',*(K/'sheets').glob('*.kicad_sch')]:
 ck(path.name+' A4',child(parse(path.read_text()),'paper')[1]=='A4')
 if path.name not in ['main_ui.kicad_sch','main_battery.kicad_sch']:ck(path.name+' unchanged',path.read_bytes()==(B/path.relative_to(K)).read_bytes())
def erc(path):return [v for s in json.loads(path.read_text())['sheets'] for v in s['violations']]
ck('ERC same pre-existing PAM EP issue',erc(K/'support/reports/main-erc.json')==erc(B/'support/reports/main-erc.json'))
d=json.loads((O/'drc.json').read_text());previous=json.loads((K/'support/reports/j12-test-pads/drc.json').read_text())
def sig(v):return (v['type'],v['description'],tuple(sorted(i.get('uuid','') for i in v.get('items',[]))))
ck('22 DRC issues, all pre-existing',len(d['violations'])==22 and set(map(sig,d['violations']))<=set(map(sig,previous['violations'])))
pdf=PdfReader(K/'support/preview/main-circuits.pdf');ck('11 landscape A4 PDF pages',len(pdf.pages)==11 and all(abs(float(p.mediabox.width)-841.89)<1 and abs(float(p.mediabox.height)-595.28)<1 for p in pdf.pages))
pl=json.loads((K/'support/reports/parts-list/pl-data.json').read_text());ck('PL has 195 live references',len(pl['components'])==195 and not removed&{r['ref'] for r in pl['components']})
ck('PL groups equal live references',set(x for r in pl['boards']['main'] for x in r['members'])=={r['ref'] for r in pl['components']})
out={'date':'2026-12-09','revision':'C9','checks_passed':len(checks),'checks':checks,'removed':sorted(removed),'remaining':{'ERC':len(erc(K/'support/reports/main-erc.json')),'DRC':len(d['violations']),'unrouted':len(d['unconnected_items']),'parity':'Not run in this scoped DRC check; prior unrelated parity findings are not declared resolved'},'pending':['NMEA isolated main power and three-input OR','UART/I2C translator selection','FigJam web source update','firmware initialization/recovery integration']}
(O/'verification.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k!='checks'},ensure_ascii=False))
