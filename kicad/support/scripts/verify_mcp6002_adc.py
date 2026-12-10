#!/usr/bin/env python3
"""Independent ADC connectivity, manufacturer geometry and preservation audit."""
from pathlib import Path
import hashlib,json,xml.etree.ElementTree as ET
from support_sexpr import parse,dump,child,children,walk,getprop
from connector_audit_chain import added_symbols,prior_netlist
from jst_audit_chain import record as jst_record,preserved_file,original_component
R=Path(__file__).resolve().parents[2];B=R/'support/reports/mcp6002-before/kicad'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
checks=[]
def check(ok,text):
    checks.append({'check':text,'pass':bool(ok)})
    if not ok:print('FAIL',text)
old=ET.parse(B/'support/reports/support-netlist.xml').getroot();cur=ET.parse(R/'support/reports/support-netlist.xml').getroot()
oc={c.get('ref'):c for c in old.findall('components/comp')};cc={c.get('ref'):c for c in cur.findall('components/comp')}
added={'U402','Q401','Q402','R407','R408','R409','R411','C404','C405','C406','TP401'}
check(set(cc)==set(oc)|added,'Only eleven intended ADC components added; no old components removed')
for ref in oc:
    for field in ['value','footprint','libsource']:
        # R403/404 change value/package; C402 adopts0603. All changes checked below.
        if (ref in ['R403','R404'] and field in ['value','footprint']) or (ref=='C402' and field=='footprint'):continue
        a=oc[ref].find(field);b=original_component(ref,cc[ref]).find(field)
        check((a is None and b is None) or (a is not None and b is not None and a.attrib==b.attrib and a.text==b.text),ref+' original '+field)
allowed={('R403','1'),('R403','2'),('R404','1')}
def groups(t):
    return {frozenset((n.get('ref'),n.get('pin')) for n in net.findall('node') if n.get('ref') in oc and (n.get('ref'),n.get('pin')) not in allowed) for net in t.findall('nets/net')}-{frozenset()}
check(groups(old)==groups(prior_netlist(cur)),'All original endpoint net partitions preserved except three explicit divider endpoints')
nodes={(n.get('ref'),n.get('pin')):net.get('name') for net in cur.findall('nets/net') for n in net.findall('node')}
def N(r,p):return nodes.get((r,str(p)))
def on(r,p,name):check((N(r,p) or '').rsplit('/',1)[-1]==name,f'{r}.{p} on {name}')
def same(*endpoints):check(None not in [N(*e) for e in endpoints] and len({N(*e) for e in endpoints})==1,'Connected '+str(endpoints))
def diff(a,b):check(N(*a)!=N(*b),'Separated '+str(a)+' / '+str(b))
for r,p,n in [('U402',8,'+3V3'),('U402',4,'GND'),('Q401',2,'VBAT_PROT'),('Q402',1,'+3V3'),('Q402',2,'GND'),('R407',1,'VBAT_PROT'),('R408',1,'+3V3'),('R408',2,'GND'),('R404',2,'GND'),('C404',2,'GND'),('C402',2,'GND'),('C405',1,'+3V3'),('C405',2,'GND'),('C406',1,'+3V3'),('C406',2,'GND'),('U101',26,'VBAT_ADC')]:on(r,p,n)
same(('Q401',1),('Q402',3),('R407',2));same(('Q401',3),('R403',1))
same(('R403',2),('R404',1),('C404',1),('U402',3),('R411',1))
same(('U402',1),('U402',2),('R409',1));same(('R409',2),('C402',1),('U101',26))
same(('R411',2),('U402',5));same(('U402',6),('U402',7),('TP401',1))
diff(('U402',1),('C402',1));diff(('Q401',2),('Q401',3));diff(('U402',4),('Q501',1))
check(N('U101',28).startswith('unconnected'),'GPIO9/RAK28 remains unconnected')
check(N('U402',3) not in ['VBAT_PROT','+3V3','GND'],'Nonzero divided input for both op amps')
for ref,val in {'U402':'MCP6002T-I/SN','R403':'330k 0.1%','R404':'100k 0.1%','C404':'10nF','R409':'1k','C402':'100nF','C405':'100nF','C406':'1uF','R407':'1M','R408':'1M','R411':'0R'}.items():check(cc[ref].findtext('value')==val,ref+' value '+val)
for ref in ['R403','R404','R407','R408','R409','R411']:check(cc[ref].findtext('footprint')=='sailing_device_reference:R_0603_1608Metric',ref+'0603 footprint')
for ref in ['C402','C404','C405','C406']:check(cc[ref].findtext('footprint')=='sailing_device_reference:C_0603_1608Metric',ref+'0603 footprint')
sympath=Path('libs/sailing_device_reference.kicad_sym')
ol=parse((B/sympath).read_text());cl=parse((R/sympath).read_text())
os={s[1]:s for s in children(ol,'symbol')};cs={s[1]:s for s in children(cl,'symbol')}
check(set(cs)-set(os)==(added_symbols()|{'MCP6002-I_SN','BSS84'}|({'JST_S2B-PH-SM4-TB'} if jst_record() else set())),'Two ADC symbols plus independently verified JST connector')
for name,s in os.items():check(dump(s)==dump(cs[name]),name+' original symbol preserved')
pins={child(p,'number')[1]:child(p,'name')[1] for p in walk(cs['MCP6002-I_SN'],'pin')}
check(pins=={'1':'OUTA','2':'-','3':'+','4':'V-','5':'+','6':'-','7':'OUTB','8':'V+'},'Microchip DS20001733L SOIC8 pin table and A/B identities')
check({child(p,'number')[1]:child(p,'name')[1] for p in walk(cs['BSS84'],'pin')}=={'1':'G','2':'S','3':'D'},'Nexperia BSS84 G1 S2 D3')
sheet=parse((R/'sheets/support_interfaces.kicad_sch').read_text())
for s in children(child(sheet,'lib_symbols'),'symbol'):
    name=s[1].split(':')[-1];s[1]=name
    check(dump(s)==dump(cs[name]),name+' sheet cache equals local library')
units=[int(child(s,'unit')[1]) for s in children(sheet,'symbol') if getprop(s,'Reference')=='U402']
check(sorted(units)==[1,2,3],'A/B/power units all shown')
fpdir=R/'libs/sailing_device_reference.pretty'
for name,expected in {
 'Microchip_SOIC-8_SN_ManufacturerLand':{'1':[-2.7,-1.905,1.55,.60],'2':[-2.7,-.635,1.55,.60],'3':[-2.7,.635,1.55,.60],'4':[-2.7,1.905,1.55,.60],'5':[2.7,1.905,1.55,.60],'6':[2.7,.635,1.55,.60],'7':[2.7,-.635,1.55,.60],'8':[2.7,-1.905,1.55,.60]},
 'Nexperia_SOT23_ADC_Reflow':{'1':[-1,-.95,.7,.6],'2':[-1,.95,.7,.6],'3':[1,0,.7,.6]}
}.items():
    f=parse((fpdir/(name+'.kicad_mod')).read_text());pads={p[1]:p for p in children(f,'pad') if p[1]}
    check(set(pads)==set(expected),name+' exact numbered copper pad set')
    for p,vals in expected.items():
        actual=list(map(float,child(pads[p],'at')[1:3]+child(pads[p],'size')[1:3]))
        check(all(abs(a-b)<1e-5 for a,b in zip(actual,vals)),name+' manufacturer pad '+p)
    for model in children(f,'model'):
        check(model[1].startswith('${KIPRJMOD}/libs/') and (R/model[1].replace('${KIPRJMOD}/','')).is_file(),name+' local STEP')
        for attr,expectedxyz in [('scale',[1,1,1]),('offset',[0,0,0]),('rotate',[0,0,0])]:check(list(map(float,child(child(model,attr),'xyz')[1:]))==expectedxyz,name+' model '+attr)
for p in B.rglob('*'):
    rel=p.relative_to(B)
    if p.is_file() and (p.suffix in ['.kicad_mod','.step','.kicad_pcb','.kicad_pro','.kicad_sch']) and str(rel)!='sheets/support_interfaces.kicad_sch':
        authorized_placement=False
        audit=R/'support/reports/placement-verification.json'
        if str(rel)=='sailing_device_reference.kicad_pcb' and audit.exists():
            a=json.loads(audit.read_text());prior=R/'support/reports/placement-before'/rel
            authorized_placement=(a.get('status')=='PASS_PLACEMENT_ONLY' and prior.exists() and sha(p)==sha(prior) and a.get('board_sha256')==sha(R/rel) and a.get('netlist_sha256')==sha(R/'support/reports/support-netlist.xml') and a.get('drc_sha256')==sha(R/'support/reports/placement-drc.json'))
        check(sha(p)==sha(R/rel) or authorized_placement or preserved_file(str(rel),sha(p)),'Unrelated CAD preserved or independently verified user-authorized update: '+str(rel))
erc=(R/'support/reports/support-erc.rpt').read_text();check('Errors 1  Warnings 0' in erc and 'U301 Pin 13' in erc,'Only existing PAM EP13 ERC blocker')
a4=json.loads((R/'support/reports/support-pdf-a4.json').read_text());check(a4['page_count']==12 and a4['page_size_mm']==[297,210] and a4['status']=='PASS','Twelve landscape A4 PDF pages')
ratio=100/(330+100);worst=4.3*100.1/(329.67+100.1)+.0045
check(worst<1.1 and worst<1.4,'Divider tolerance plus offset fits 1.1V ADC range and startup low band at4.3V battery; transients still require bench verification')
assets=[R/sympath,R/'sheets/support_interfaces.kicad_sch',R/'support/reports/support-netlist.xml',*fpdir.glob('*ADC*'),fpdir/'Microchip_SOIC-8_SN_ManufacturerLand.kicad_mod']
out={'date':'2026-12-07','status':'PASS' if all(c['pass'] for c in checks) else 'FAIL','checks':checks,'passed':sum(c['pass'] for c in checks),'total':len(checks),'components':len(cc),'before_netlist_sha256':sha(B/'support/reports/support-netlist.xml'),'netlist_sha256':sha(R/'support/reports/support-netlist.xml'),'after_sha256':{str(p.relative_to(R)):sha(p) for p in assets},'before_sha256':{str(p.relative_to(R)):sha(B/p.relative_to(R)) for p in assets if (B/p.relative_to(R)).is_file()},'calculation':{'ratio':ratio,'full_charge_adc_V':4.2*ratio,'worst_static_adc_V_at4_3V':worst,'divider_RC_ms':330e3*100e3/(430e3)*10e-9*1000,'output_RC_ms':1e3*100e-9*1000},'limitations':['ERC existing PAM EP13 unresolved','Power transients/leakage, op amp stability and ADC accuracy require hardware tests','Prototype firmware unchanged; new-board divider and ADC attenuation must be configured','Product PCB placement tracked separately in placement-verification.json; no routing/manufacturing release','Coach power path and assembly variants still pending']}
(R/'support/reports/mcp6002-verification.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print(out['status'],out['passed'],'/',out['total'],'components',len(cc));raise SystemExit(out['status']!='PASS')
