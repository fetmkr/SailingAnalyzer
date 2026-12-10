"""Independent C6 before/after schematic, board, library and output checks."""
from pathlib import Path
import json,xml.etree.ElementTree as E,hashlib
from support_sexpr import *
K=Path(__file__).resolve().parents[2];O=K/'support/reports/j1-service-pads';B=O/'before';checks=[]
def check(name,value):
 checks.append({'check':name,'pass':bool(value)});assert value,name
def pins(path):
 t=E.parse(path).getroot();return {(n.get('ref'),n.get('pin')):net.get('name').replace('GROVE','QWIIC').replace('Grove','Qwiic') for net in t.findall('nets/net') for n in net.findall('node')}
a=pins(B/'support/reports/main-netlist.xml');n=pins(K/'support/reports/main-netlist.xml');check('All 641 pin connections preserved unchanged',a==n and len(n)==641)
old=parse((B/'sailing_device_main.kicad_pcb').read_text());new=parse((K/'sailing_device_main.kicad_pcb').read_text());oldfps={getprop(f,'Reference'):f for f in children(old,'footprint')};newfps={getprop(f,'Reference'):f for f in children(new,'footprint')}
check('192 footprints, same references',set(oldfps)==set(newfps) and len(newfps)==192)
check('Four copper layers',len([v for v in child(new,'layers')[1:] if v[1].endswith('.Cu')])==4)
check('No tracks or vias',not children(new,'segment') and not children(new,'via'))
check('No copper fills',not any(child(z,'filled_polygon') for z in children(new,'zone')))
check('Edge cuts identical',[v for v in old if isinstance(v,list) and child(v,'layer')==[Atom('layer'),'Edge.Cuts']]==[v for v in new if isinstance(v,list) and child(v,'layer')==[Atom('layer'),'Edge.Cuts']])
check('CAN rule areas unchanged',children(old,'zone')==children(new,'zone'))
for ref,f in newfps.items():
 prev=oldfps[ref];check(ref+' UUID preserved',child(prev,'uuid')==child(f,'uuid'))
 if ref!='J1':check(ref+' placement preserved',child(prev,'at')==child(f,'at') and child(prev,'layer')==child(f,'layer'))
 if ref!='J1':
  norm=lambda v:dump(v).replace('GROVE','QWIIC').replace('Grove','Qwiic')
  check(ref+' pad geometry and nets preserved',norm(children(prev,'pad'))==norm(children(f,'pad')))
 for pad in children(f,'pad'):
  net=child(pad,'net')
  if net and net[-1] and (ref,pad[1]) in n:check(ref+'.'+pad[1]+' schematic/PCB net match',net[-1]==n[ref,pad[1]])
f=newfps['J1']
check('J1 same back location',child(f,'at')==child(oldfps['J1'],'at') and child(f,'layer')==child(oldfps['J1'],'layer'))
check('J1 six exposed 1.5mm pads, no paste',len(children(f,'pad'))==6 and all([float(v) for v in child(p,'size')[1:]]==[1.5,1.5] and child(p,'layers')[1:]==['B.Cu','B.Mask'] for p in children(f,'pad')))
check('J1 no physical assembly model',not children(f,'model'))
check('J1 excluded from BOM and pick-place',set(child(f,'attr')[1:])=={'exclude_from_pos_files','exclude_from_bom'})
check('J1 all six pad connections preserved',{p[1]:child(p,'net')[-1] for p in children(f,'pad')}=={p[1]:child(p,'net')[-1] for p in children(oldfps['J1'],'pad') if child(p,'net')})
check('J1 MPN and mating part cleared',getprop(f,'MPN')==getprop(f,'Mating_Part')=='')
root=parse((K/'sailing_device_main.kicad_sch').read_text());j=next(s for s in children(root,'symbol') if getprop(s,'Reference')=='J1')
check('J1 schematic BOM exclusion',child(j,'in_bom')[1]=='no')
check('PCB other 191 objects preserved exactly',all(newfps[r]==oldfps[r] for r in oldfps if r!='J1'))
for f in [K/'sailing_device_main.kicad_sch',*(K/'sheets').glob('*.kicad_sch')]:check(f.name+' A4',child(parse(f.read_text()),'paper')[1]=='A4')
def violations(p):
 d=json.loads(p.read_text());v=d.get('violations',[]) if 'violations' in d else [v for s in d['sheets'] for v in s['violations']];return sorted((x['type'],x['description'],sorted(i.get('uuid','') for i in x.get('items',[]))) for x in v)
check('ERC existing PAM EP13 only',violations(K/'support/reports/main-erc.json')==violations(B/'support/reports/main-erc.json'))
d=json.loads((O/'drc.json').read_text());check('DRC 24 clearance violations',len(d['violations'])==24 and set(v['type'] for v in d['violations'])=={'clearance'});check('452 unrouted connections',len(d['unconnected_items'])==452)
check('DRC exact baseline violations preserved',violations(O/'drc.json')==violations(B/'support/reports/qwiic/drc.json'))
from pypdf import PdfReader
pdf=PdfReader(K/'support/preview/main-circuits.pdf');check('11 landscape A4 PDF pages',len(pdf.pages)==11 and all(abs(float(p.mediabox.width)-841.89)<1 and abs(float(p.mediabox.height)-595.28)<1 for p in pdf.pages))
(O/'verification.json').write_text(json.dumps({'revision':'C6','checks_passed':len(checks),'board_sha256':hashlib.sha256((K/'sailing_device_main.kicad_pcb').read_bytes()).hexdigest(),'checks':checks},ensure_ascii=False,indent=2)+'\n');print(len(checks),'checks PASS')
