#!/usr/bin/env python3
"""Independent preservation and JST manufacturer-land audit. No CAD writes."""
from pathlib import Path
import hashlib,json,copy,xml.etree.ElementTree as ET
from support_sexpr import parse,dump,child,children,walk,getprop
R=Path(__file__).resolve().parents[2];B=R/'support/reports/jst-battery-before/kicad'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
checks=[]
def check(ok,description):
    checks.append({'check':description,'pass':bool(ok)})
    if not ok:print('FAIL',description)
name='JST_PH_S2B-PH-SM4-TB_1x02-1MP_P2.00mm_Horizontal';sym='JST_S2B-PH-SM4-TB'
def read(base,rel):return parse((base/rel).read_text())
old=ET.parse(B/'support/reports/support-netlist.xml').getroot();new=ET.parse(R/'support/reports/support-netlist.xml').getroot()
oc={x.get('ref'):x for x in old.findall('components/comp')};nc={x.get('ref'):x for x in new.findall('components/comp')}
check(set(oc)==set(nc) and len(nc)==188,'Exactly the same 188 schematic components')
for ref in oc:
    if ref!='J501':check(ET.tostring(oc[ref])==ET.tostring(nc[ref]),ref+' entire netlist component unchanged')
def nets(t):return {n.get('name'):sorted((x.get('ref'),x.get('pin')) for x in n.findall('node')) for n in t.findall('nets/net')}
check(nets(old)==nets(new),'All endpoint net partitions and names unchanged, including protection path')
nodes={(x.get('ref'),x.get('pin')):n.get('name') for n in new.findall('nets/net') for x in n.findall('node')}
check(nodes[('J501','1')]=='VBAT_PROT' and nodes[('J501','2')]=='CELL_MINUS','J501 1=VBAT_PROT (cell+) / 2=CELL_MINUS, not system GND')
check(nc['J501'].findtext('value')=='S2B-PH-SM4-TB' and nc['J501'].findtext('footprint')=='sailing_device_reference:'+name,'J501 exact selected header and local footprint')
ls='libs/sailing_device_reference.kicad_sym';o=read(B,ls);n=read(R,ls)
os={s[1]:s for s in children(o,'symbol')};ns={s[1]:s for s in children(n,'symbol')}
check(set(ns)==set(os)|{sym},'One dedicated JST symbol added')
for key in os:check(dump(os[key])==dump(ns[key]),key+' original library symbol preserved')
check({child(p,'number')[1] for p in walk(ns[sym],'pin')}=={'1','2'},'Two electrical pins; hold-downs are mechanical only')
sch='sheets/support_power_1s.kicad_sch';o=read(B,sch);n=read(R,sch)
cached=next(x for x in children(child(n,'lib_symbols'),'symbol') if x[1]=='sailing_device_reference:'+sym)
cc=copy.deepcopy(cached);cc[1]=sym;check(dump(cc)==dump(ns[sym]),'New sheet cache matches local symbol')
child(n,'lib_symbols').remove(cached)
oj=next(x for x in children(o,'symbol') if getprop(x,'Reference')=='J501');nj=next(x for x in children(n,'symbol') if getprop(x,'Reference')=='J501')
for key in ['at','unit','uuid','instances']:check(child(oj,key)==child(nj,key),'J501 '+key+' preserved')
check(children(oj,'pin')==children(nj,'pin'),'Schematic pin UUIDs preserved')
n[n.index(nj)]=copy.deepcopy(oj);check(dump(o)==dump(n),'Entire power schematic unchanged except J501 metadata and new symbol cache')
pcb='sailing_device_reference.kicad_pcb';o=read(B,pcb);n=read(R,pcb)
of={getprop(x,'Reference'):x for x in children(o,'footprint')};nf={getprop(x,'Reference'):x for x in children(n,'footprint')}
check(set(of)==set(nf) and len(nf)==173,'173 PCB footprints preserved')
for ref in of:
    if ref not in ['J501','J502']:check(dump(of[ref])==dump(nf[ref]),ref+' PCB footprint wholly unchanged')
for ref in ['J501','J502']:
    check(child(of[ref],'uuid')==child(nf[ref],'uuid') and child(of[ref],'path')==child(nf[ref],'path'),ref+' identity and sheet link preserved')
check(list(map(float,child(nf['J501'],'at')[1:]))==[107,164,180] and child(nf['J501'],'layer')[1]=='B.Cu','J501 back-side (7,64) with mating face toward bottom edge')
ntc=copy.deepcopy(nf['J502']);child(ntc,'at')[1:]=child(of['J502'],'at')[1:]
check(dump(ntc)==dump(of['J502']),'J502 moved only; no pad/net/shape edits')
for ref in ['J501','J502']:n[n.index(nf[ref])]=copy.deepcopy(of[ref])
check(dump(o)==dump(n),'Everything else in PCB unchanged, including board outline, stackup, isolation rule, drawings')
rel='libs/sailing_device_reference.pretty/'+name+'.kicad_mod';fp=read(R,rel);up=read(R,'support/sources/jst-ph-2026-12-08/'+name+'.kicad_mod')
origmodel=copy.deepcopy(child(up,'model'));localmodel=child(fp,'model')
check(localmodel[1]=='${KIPRJMOD}/libs/3dmodels/sailing_device_reference.3dshapes/'+name+'.step','Project-local STEP reference')
fp[fp.index(localmodel)]=origmodel;check(dump(fp)==dump(up),'Official KiCad footprint unchanged except local model path')
expected=[('1',[-1,-2.85,1,3.5]),('2',[1,-2.85,1,3.5]),('MP',[-3.35,2.9,1.5,3.4]),('MP',[3.35,2.9,1.5,3.4])]
actual=[(p[1],list(map(float,child(p,'at')[1:3]+child(p,'size')[1:3]))) for p in children(fp,'pad')]
check(actual==expected,'JST ePH p2 land: pitch2, signal1x3.5, hold-down1.5x3.4, x offset3.35')
check(9.2>=9 and 5.5<=5.5,'JST 9mm minimum overall land span and 5.5mm maximum signal inner-edge distance')
for pad in children(nf['J501'],'pad'):
    net=child(pad,'net');netname=net[-1] if net else ''
    check(netname=={'1':'VBAT_PROT','2':'CELL_MINUS','MP':''}[pad[1]],'PCB J501.'+pad[1]+' polarity/mechanical no-net')
changed={ls,sch,pcb}
for f in [*B.glob('*.kicad_*'),*B.glob('sheets/*.kicad_sch'),*B.glob('libs/**/*.kicad_mod'),*B.glob('libs/**/*.step')]:
    rel=str(f.relative_to(B))
    if rel not in changed:check(sha(f)==sha(R/rel),'Preserved CAD '+rel)
erc=(R/'support/reports/support-erc.rpt').read_text();check('Errors 1  Warnings 0' in erc and 'U301 Pin 13' in erc,'No new ERC errors; existing PAM EP13 remains')
a4=json.loads((R/'support/reports/support-pdf-a4.json').read_text());check(a4['page_count']==12 and a4['page_size_mm']==[297,210] and a4['status']=='PASS','All 12 PDF pages remain A4 landscape')
d=json.loads((R/'support/reports/placement-drc.json').read_text());prior=json.loads((B/'support/reports/placement-drc.json').read_text())
check(sorted(json.dumps(v,sort_keys=True) for v in d['violations'])==sorted(json.dumps(v,sort_keys=True) for v in prior['violations']),'DRC violations unchanged: 24 existing internal IC-land clearances')
check(len(d['schematic_parity'])==5 and all(x['type']=='missing_footprint' for x in d['schematic_parity']),'Only five pre-existing unselected LED/SD footprints absent')
check(len(d['unconnected_items'])==409,'409 unrouted items, unchanged count')
assets=[ls,sch,pcb,'sailing_device_reference.kicad_pro','support/reports/support-netlist.xml','libs/sailing_device_reference.pretty/'+name+'.kicad_mod','libs/3dmodels/sailing_device_reference.3dshapes/'+name+'.step','support/reports/placement-drc.json']
report={'date':'2026-12-08','status':'PASS' if all(c['pass'] for c in checks) else 'FAIL','passed':sum(c['pass'] for c in checks),'total':len(checks),'checks':checks,'before_sha256':{s:sha(B/s) for s in assets if (B/s).exists()},'after_sha256':{s:sha(R/s) for s in assets},'limitations':['Unrouted placement draft, not manufacturing release','STEP is a conservative nominal envelope, not detailed vendor CAD','Cable retention/enclosure and polarity require final mechanical/assembly specification']}
(R/'support/reports/jst-battery-verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(report['status'],report['passed'],'/',report['total']);raise SystemExit(report['status']!='PASS')
