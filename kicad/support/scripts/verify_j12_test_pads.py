"""Independent C8 preservation, pad geometry and output checks."""
from pathlib import Path
import json, hashlib, xml.etree.ElementTree as E
from support_sexpr import *
from pypdf import PdfReader
K=Path(__file__).resolve().parents[2]; O=K/'support/reports/j12-test-pads'; B=O/'before/kicad'; checks=[]
def check(name,value):
    checks.append({'check':name,'pass':bool(value)}); assert value,name
def endpoints(p):
    x=E.parse(p).getroot()
    return {(n.get('ref'),n.get('pin')):net.get('name') for net in x.findall('nets/net') for n in net.findall('node')}
oldnet=endpoints(B/'support/reports/main-netlist.xml'); newnet=endpoints(K/'support/reports/main-netlist.xml')
check('All 637 schematic pin connections exactly preserved',oldnet==newnet and len(newnet)==637)
old=parse((B/'sailing_device_main.kicad_pcb').read_text());new=parse((K/'sailing_device_main.kicad_pcb').read_text())
of={getprop(f,'Reference'):f for f in children(old,'footprint')};nf={getprop(f,'Reference'):f for f in children(new,'footprint')}
check('Same 192 footprint references',set(of)==set(nf) and len(nf)==192)
check('Four copper layers',len([v for v in child(new,'layers')[1:] if v[1].endswith('.Cu')])==4)
check('No tracks or vias',not children(new,'segment') and not children(new,'via'))
check('No copper fill',not any(child(z,'filled_polygon') for z in children(new,'zone')))
edge=lambda t:[v for v in t if isinstance(v,list) and child(v,'layer')==[Atom('layer'),'Edge.Cuts']]
check('100x50 outline unchanged',edge(old)==edge(new))
check('CAN rule areas unchanged',children(old,'zone')==children(new,'zone'))
for ref,fp in nf.items():
    check(ref+' UUID and position unchanged',all(child(of[ref],key)==child(fp,key) for key in ['at','layer','uuid']))
    if ref!='J12':check(ref+' entire footprint unchanged',of[ref]==fp)
    for pad in children(fp,'pad'):
        net=child(pad,'net')
        if net and (ref,pad[1]) in newnet:check(ref+'.'+pad[1]+' board/schematic net match',net[-1]==newnet[ref,pad[1]])
fp=nf['J12'];pads=children(fp,'pad')
check('Exactly eight pads; no mechanical pads',len(pads)==8 and {p[1] for p in pads}==set(map(str,range(1,9))))
check('No model or purchased/mating part',not children(fp,'model') and all(getprop(fp,k)=='' for k in ['MPN','Manufacturer','Mating_Part']))
check('BOM/CPL excluded',set(child(fp,'attr')[1:])=={'exclude_from_pos_files','exclude_from_bom'})
for pad in pads:
    i=int(pad[1]); expected=[-3.81+((i-1)//2)*2.54,-1.27 if i%2 else 1.27]
    check('J12.'+str(i)+' geometry/layers',pad[2]=='smd' and not child(pad,'drill') and child(pad,'layers')[1:]==['F.Cu','F.Mask'] and list(map(float,child(pad,'size')[1:]))==[1.5,1.5] and all(abs(a-b)<1e-6 for a,b in zip(map(float,child(pad,'at')[1:3]),expected)))
    prev=next(p for p in children(of['J12'],'pad') if p[1]==pad[1]);check('J12.'+str(i)+' net and UUID retained',all(child(prev,k)==child(pad,k) for k in ['net','uuid']))
LIB='sailing_device_reference';NAME='TestPads_2x04_P2.54mm_D1.5mm';SID='TestPads_8'
libfp=parse((K/f'libs/{LIB}.pretty/{NAME}.kicad_mod').read_text())
check('Project footprint pads match installed geometry',all([v for v in a if not isinstance(v,list) or v[0] not in ['net','uuid']]==b for a,b in zip(pads,children(libfp,'pad'))))
sch=parse((K/'sheets/main_expansion.kicad_sch').read_text());cache=next(s for s in children(child(sch,'lib_symbols'),'symbol') if s[1]==LIB+':'+SID)
libsym=next(s for s in children(parse((K/f'libs/{LIB}.kicad_sym').read_text()),'symbol') if s[1]==SID)
check('Cached symbol matches project library',cache[2:]==libsym[2:])
check('Symbol numbered 1-8 and visible',sorted(child(p,'number')[1] for p in walk(cache,'pin'))==list(map(str,range(1,9))) and all('hide' not in p for p in walk(cache,'pin')))
inst=next(s for s in children(sch,'symbol') if getprop(s,'Reference')=='J12');check('Schematic BOM exclusion',child(inst,'in_bom')[1]=='no')
for ref in ['R73','R74','R75','R76']:
    s=next(s for s in children(sch,'symbol') if getprop(s,'Reference')==ref); oldsch=parse((B/'sheets/main_expansion.kicad_sch').read_text());prev=next(s for s in children(oldsch,'symbol') if getprop(s,'Reference')==ref);check(ref+' unchanged including DNP',s==prev and child(s,'dnp')[1]=='yes')
for p in [K/'sailing_device_main.kicad_sch',*(K/'sheets').glob('*.kicad_sch')]:check(p.name+' A4',child(parse(p.read_text()),'paper')[1]=='A4')
def violations(p):
    d=json.loads(p.read_text()); v=d['violations'] if 'violations' in d else [v for s in d['sheets'] for v in s['violations']]
    return sorted((x['type'],x['description'],sorted(i.get('uuid','') for i in x.get('items',[]))) for x in v)
check('ERC same pre-existing issue',violations(K/'support/reports/main-erc.json')==violations(B/'support/reports/main-erc.json'))
d=json.loads((O/'drc.json').read_text())
check('DRC same 24 pre-existing clearance issues',len(d['violations'])==24 and violations(O/'drc.json')==violations(B/'support/reports/eink-8pin/drc.json'))
check('448 unrouted connections',len(d['unconnected_items'])==448)
pdf=PdfReader(K/'support/preview/main-circuits.pdf');check('11 landscape A4 PDF pages',len(pdf.pages)==11 and all(abs(float(p.mediabox.width)-841.89)<1 and abs(float(p.mediabox.height)-595.28)<1 for p in pdf.pages))
data=json.loads((K/'support/reports/parts-list/pl-data.json').read_text()); r=next(r for r in data['boards']['main'] if r['ref']=='J12');check('PL excludes purchase and JLC stock item',r['exclude'] and r['base']==0 and r['nobuy']==1 and r['buy_url']=='' and not r.get('jlc'))
report={'revision':'C8','date':'2026-12-09','checks_passed':len(checks),'board_sha256':hashlib.sha256((K/'sailing_device_main.kicad_pcb').read_bytes()).hexdigest(),'checks':checks,'remaining':{'ERC':1,'DRC_clearance':24,'unrouted':448,'schematic_parity':d.get('schematic_parity',[]),'note':'Parity check additionally exposes existing U1 slash-name escaping, six missing footprints, and J2/J6/J13 field mismatches; no J12 parity issue.'}}
(O/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
c=json.loads((O/'change.json').read_text());c['board_sha256']=report['board_sha256'];(O/'change.json').write_text(json.dumps(c,ensure_ascii=False,indent=2)+'\n')
print(len(checks),'checks PASS; existing ERC 1 / DRC 24 / unrouted 448 remain')
