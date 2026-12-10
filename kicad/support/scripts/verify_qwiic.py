"""Independent C5 before/after schematic, board, library and output checks."""
from pathlib import Path
import json,xml.etree.ElementTree as E,hashlib
from support_sexpr import *
K=Path(__file__).resolve().parents[2];O=K/'support/reports/qwiic';B=O/'before';checks=[]
def check(name,value):
 checks.append({'check':name,'pass':bool(value)});assert value,name
def pins(path):
 t=E.parse(path).getroot();return {(n.get('ref'),n.get('pin')):net.get('name').replace('GROVE','QWIIC').replace('Grove','Qwiic') for net in t.findall('nets/net') for n in net.findall('node')}
a=pins(B/'support/reports/main-netlist.xml');a={(r,str(5-int(p)) if r=='J13' else p):n for (r,p),n in a.items()};n=pins(K/'support/reports/main-netlist.xml');check('All 641 pin connections preserved after Qwiic pin permutation',a==n and len(n)==641)
old=parse((B/'sailing_device_main.kicad_pcb').read_text());new=parse((K/'sailing_device_main.kicad_pcb').read_text());oldfps={getprop(f,'Reference'):f for f in children(old,'footprint')};newfps={getprop(f,'Reference'):f for f in children(new,'footprint')}
check('192 footprints, same references',set(oldfps)==set(newfps) and len(newfps)==192)
check('Four copper layers',len([v for v in child(new,'layers')[1:] if v[1].endswith('.Cu')])==4)
check('No tracks or vias',not children(new,'segment') and not children(new,'via'))
check('No copper fills',not any(child(z,'filled_polygon') for z in children(new,'zone')))
check('Edge cuts identical',[v for v in old if isinstance(v,list) and child(v,'layer')==[Atom('layer'),'Edge.Cuts']]==[v for v in new if isinstance(v,list) and child(v,'layer')==[Atom('layer'),'Edge.Cuts']])
check('CAN rule areas unchanged',children(old,'zone')==children(new,'zone'))
for ref,f in newfps.items():
 prev=oldfps[ref];check(ref+' UUID preserved',child(prev,'uuid')==child(f,'uuid'))
 if ref not in ['J13','R80']:check(ref+' placement preserved',child(prev,'at')==child(f,'at') and child(prev,'layer')==child(f,'layer'))
 if ref!='J13':
  norm=lambda v:dump(v).replace('GROVE','QWIIC').replace('Grove','Qwiic')
  check(ref+' pad geometry and nets preserved',norm(children(prev,'pad'))==norm(children(f,'pad')))
 for pad in children(f,'pad'):
  net=child(pad,'net')
  if net and net[-1] and (ref,pad[1]) in n:check(ref+'.'+pad[1]+' schematic/PCB net match',net[-1]==n[ref,pad[1]])
f=newfps['J13'];check('J13 backside (70,46)mm /180 degrees',[float(x) for x in child(f,'at')[1:]]==[170,146,180] and child(f,'layer')[1]=='B.Cu');check('J13 SMT attribute',child(f,'attr')[1]=='smd')
check('J13 Qwiic physical pin sequence',{p[1]:child(p,'net')[-1] for p in children(f,'pad') if child(p,'net')}=={'1':'GND','2':'QWIIC_3V3','3':'QWIIC_SDA','4':'QWIIC_SCL'})
for f in [K/'sailing_device_main.kicad_sch',*(K/'sheets').glob('*.kicad_sch')]:check(f.name+' A4',child(parse(f.read_text()),'paper')[1]=='A4')
name='JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal'
src=Path('/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints/Connector_JST.pretty')/(name+'.kicad_mod');dst=K/'libs/sailing_device_reference.pretty'/(name+'.kicad_mod')
check('Official normal footprint: only model path changed',src.read_text().replace('${KICAD10_3DMODEL_DIR}/Connector_JST.3dshapes/','${KIPRJMOD}/libs/3dmodels/sailing_device_reference.3dshapes/')==dst.read_text())
def violations(p):
 d=json.loads(p.read_text());v=d.get('violations',[]) if 'violations' in d else [v for s in d['sheets'] for v in s['violations']];return sorted((x['type'],x['description'],sorted(i.get('uuid','') for i in x.get('items',[]))) for x in v)
check('ERC existing PAM EP13 only',violations(K/'support/reports/main-erc.json')==violations(B/'support/reports/main-erc.json'))
d=json.loads((O/'drc.json').read_text());check('DRC 24 clearance violations',len(d['violations'])==24 and set(v['type'] for v in d['violations'])=={'clearance'});check('452 unrouted connections',len(d['unconnected_items'])==452)
check('DRC exact baseline violations preserved',violations(O/'drc.json')==violations(K/'support/reports/bottom-connectors/installed-drc.json'))
from pypdf import PdfReader
pdf=PdfReader(K/'support/preview/main-circuits.pdf');check('11 landscape A4 PDF pages',len(pdf.pages)==11 and all(abs(float(p.mediabox.width)-841.89)<1 and abs(float(p.mediabox.height)-595.28)<1 for p in pdf.pages))
(O/'verification.json').write_text(json.dumps({'revision':'C5','checks_passed':len(checks),'board_sha256':hashlib.sha256((K/'sailing_device_main.kicad_pcb').read_bytes()).hexdigest(),'checks':checks},ensure_ascii=False,indent=2)+'\n');print(len(checks),'checks PASS')
