"""Independent C7 net preservation and eight-pin CAD/output verification."""
from pathlib import Path
import json, xml.etree.ElementTree as E, hashlib
from support_sexpr import *
from pypdf import PdfReader
K=Path(__file__).resolve().parents[2];O=K/'support/reports/eink-8pin';B=O/'before/kicad';checks=[]
def check(name,value):
    checks.append({'check':name,'pass':bool(value)});assert value,name
def pins(path):
    t=E.parse(path).getroot()
    return {(n.get('ref'),n.get('pin')):net.get('name') for net in t.findall('nets/net') for n in net.findall('node')}
before=pins(B/'support/reports/main-netlist.xml');after=pins(K/'support/reports/main-netlist.xml')
expected={p:n.replace('DISP_EN','UI_SPARE_P15') for p,n in before.items() if p not in {('J12',str(i)) for i in range(9,13)}}
check('Only J12 pins 9-12 removed; former EN renamed; all other connections preserved',expected==after and len(before)==641 and len(after)==637)
pinout=['DISP_3V3','GND','DISP_SCK','DISP_MOSI','DISP_CS','DISP_DC','DISP_RST_N','DISP_BUSY']
check('J12 eight-pin driver pin order',all(after['J12',str(i)]==net for i,net in enumerate(pinout,1)))
for ref,pin,net in [('U15','15','DISP_DC'),('U15','16','DISP_RST_N'),('U15','17','DISP_BUSY'),('U15','18','UI_SPARE_P15')]:
    check(f'{ref}.{pin} -> {net}',after[ref,pin]==net)
old=parse((B/'sailing_device_main.kicad_pcb').read_text());new=parse((K/'sailing_device_main.kicad_pcb').read_text())
oldfps={getprop(f,'Reference'):f for f in children(old,'footprint')};newfps={getprop(f,'Reference'):f for f in children(new,'footprint')}
check('192 footprints, same references',set(oldfps)==set(newfps) and len(newfps)==192)
check('Four copper layers',len([v for v in child(new,'layers')[1:] if v[1].endswith('.Cu')])==4)
check('No tracks or vias',not children(new,'segment') and not children(new,'via'))
check('No copper fills',not any(child(z,'filled_polygon') for z in children(new,'zone')))
edge=lambda t:[v for v in t if isinstance(v,list) and child(v,'layer')==[Atom('layer'),'Edge.Cuts']]
check('100x50 outline unchanged',edge(old)==edge(new))
check('CAN rule areas unchanged',children(old,'zone')==children(new,'zone'))
for ref,f in newfps.items():
    prev=oldfps[ref]
    check(ref+' UUID and placement preserved',all(child(prev,k)==child(f,k) for k in ['uuid','at','layer']))
    if ref!='J12':check(ref+' footprint preserved except EN net rename',dump(prev).replace('DISP_EN','UI_SPARE_P15')==dump(f))
    for pad in children(f,'pad'):
        net=child(pad,'net')
        if net and net[-1] and (ref,pad[1]) in after:
            check(ref+'.'+pad[1]+' schematic/PCB net match',net[-1]==after[ref,pad[1]])
f=newfps['J12'];check('J12 8 electrical and 2 mechanical pads',len(children(f,'pad'))==10 and {p[1] for p in children(f,'pad')}=={*map(str,range(1,9)),'MP'})
name='JST_GH_SM08B-GHS-TB_1x08-1MP_P1.25mm_Horizontal';lib='sailing_device_reference'
fp=parse((K/f'libs/{lib}.pretty/{name}.kicad_mod').read_text())
official=parse((Path('/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints/Connector_JST.pretty')/(name+'.kicad_mod')).read_text())
check('Official KiCad normal pad geometry preserved',children(fp,'pad')==children(official,'pad'))
check('Signal pads 0.6 x 1.7 mm',all([float(v) for v in child(p,'size')[1:]]==[0.6,1.7] for p in children(fp,'pad') if p[1].isdigit()))
model=child(fp,'model')[1];check('Project-local STEP exists',model.startswith('${KIPRJMOD}/') and (K/model.replace('${KIPRJMOD}/','')).is_file())
sid='JST_SM08B-GHS-TB_EINK'
sheet=parse((K/'sheets/main_expansion.kicad_sch').read_text())
symbol=next(s for s in children(child(sheet,'lib_symbols'),'symbol') if s[1]==lib+':'+sid)
library=next(s for s in children(parse((K/f'libs/{lib}.kicad_sym').read_text()),'symbol') if s[1]==sid)
check('Cached symbol matches project library',symbol[2:]==library[2:])
check('Symbol has physical pin numbers 1-8, visible',sorted(child(p,'number')[1] for p in walk(symbol,'pin'))==list(map(str,range(1,9))) and all('hide' not in p for p in walk(symbol,'pin')))
check('Correct connector MPN and mate',getprop(f,'MPN')=='SM08B-GHS-TB(LF)(SN)' and getprop(f,'Mating_Part')=='GHR-08V-S / SSHL-002T-P0.2')
for p in [K/'sailing_device_main.kicad_sch',*(K/'sheets').glob('*.kicad_sch')]:check(p.name+' A4',child(parse(p.read_text()),'paper')[1]=='A4')
def violations(p):
    d=json.loads(p.read_text());v=d['violations'] if 'violations' in d else [v for s in d['sheets'] for v in s['violations']]
    return sorted((x['type'],x['description'],sorted(i.get('uuid','') for i in x.get('items',[]))) for x in v)
check('ERC existing PAM EP13 only',violations(K/'support/reports/main-erc.json')==violations(B/'support/reports/main-erc.json'))
d=json.loads((O/'drc.json').read_text())
check('DRC existing 24 clearances only',len(d['violations'])==24 and violations(O/'drc.json')==violations(B/'support/reports/j1-service-pads/drc.json'))
check('448 unrouted connections',len(d['unconnected_items'])==448)
pdf=PdfReader(K/'support/preview/main-circuits.pdf')
check('11 landscape A4 PDF pages',len(pdf.pages)==11 and all(abs(float(p.mediabox.width)-841.89)<1 and abs(float(p.mediabox.height)-595.28)<1 for p in pdf.pages))
(O/'verification.json').write_text(json.dumps({'revision':'C7','date':'2026-12-09','checks_passed':len(checks),'board_sha256':hashlib.sha256((K/'sailing_device_main.kicad_pcb').read_bytes()).hexdigest(),'checks':checks},ensure_ascii=False,indent=2)+'\n')
print(len(checks),'checks PASS; existing ERC 1 / DRC 24, unrouted 448')
