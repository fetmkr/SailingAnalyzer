"""Verify stable physical identities, electrical partitions and all CAD geometry.

Historical electrical audits retain their original references. This audit binds
that saved state to the current reference-only migration without rerunning old
one-time generators or weakening their hash guards.
"""
from pathlib import Path
import hashlib,json,re,collections,xml.etree.ElementTree as E,csv
from support_sexpr import parse,children,child,getprop,Atom
ROOT=Path(__file__).resolve().parents[3];K=ROOT/'kicad';B=K/'support/reports/sequential-before'
manifest=json.loads((K/'support/reports/reference-renumber-map.json').read_text());M=manifest['mapping'];inv={v:k for k,v in M.items()}
hashes=json.loads((B/'hashes.json').read_text());checks=[]
def ck(ok,msg):
 checks.append({'check':msg,'pass':bool(ok)})
 if not ok:print('FAIL',msg)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
pat=re.compile(r'(?<![A-Za-z0-9])('+ '|'.join(sorted(M,key=len,reverse=True))+r')(?=[A-Z]?(?![A-Za-z0-9]))')
def tr(s):return pat.sub(lambda m:M[m[0]],s)
changes=[]
def compare(a,b,path):
 if isinstance(a,list):
  if not isinstance(b,list) or len(a)!=len(b):ck(False,'Structure '+path);return
  if a and a[0]=='lib_symbols':ck(a==b,'Library cache unchanged '+path);return
  for i,(x,y) in enumerate(zip(a,b)):compare(x,y,path+'/'+str(i))
 else:
  if a!=b:
   valid=type(a)==type(b)==str and tr(a)==b and tr(a)!=a
   ck(valid,'Only reference-bearing text changed '+path)
   changes.append([path,a,b])
files=[K/'sailing_device_reference.kicad_sch',K/'sailing_device_reference.kicad_pcb',*sorted((K/'sheets').glob('*.kicad_sch'))]
for p in files:
 rel=str(p.relative_to(ROOT));ck(sha(B/rel)==hashes[rel],'Authentic backup '+rel)
 compare(parse((B/rel).read_text()),parse(p.read_text()),rel)
for rel,digest in hashes.items():
 if rel.startswith('kicad/libs/'):ck(sha(ROOT/rel)==digest,'Library asset unchanged '+rel)
old=E.parse(B/'kicad/support/reports/support-netlist.xml').getroot();new=E.parse(K/'support/reports/support-netlist.xml').getroot()
oc={x.get('ref'):x for x in old.findall('components/comp')};nc={x.get('ref'):x for x in new.findall('components/comp')}
ck(set(nc)==set(M.values()) and len(nc)==188,'188 unique sequential component references')
for prefix,count in manifest['counts'].items():ck({x for x in nc if re.match('[A-Z]+',x)[0]==prefix}=={prefix+str(i) for i in range(1,count+1)},prefix+' continuous 1..'+str(count))
for ref,c in oc.items():
 n=nc[M[ref]]
 ck(c.findtext('tstamps')==n.findtext('tstamps'),'Stable component UUID '+M[ref])
 for field in ['value','footprint','libsource','sheetpath']:
  def shape(q):return None if q is None else (q.tag,dict(q.attrib),q.text,list(map(shape,q)))
  ck(shape(c.find(field))==shape(n.find(field)),M[ref]+' unchanged '+field)
def partitions(t,mapping):
 return {frozenset((mapping.get(q.get('ref'),q.get('ref')),q.get('pin'),q.get('pinfunction'),q.get('pintype')) for q in n.findall('node')):n.get('name') for n in t.findall('nets/net')}
op=partitions(old,M);np=partitions(new,{})
ck(set(op)==set(np),'All net endpoint partitions / pin functions / pin types preserved')
for ends,name in op.items():ck(ends in np and tr(name)==np[ends],'Net name/reference consistency '+tr(name))
board=parse((K/'sailing_device_reference.kicad_pcb').read_text());fps=children(board,'footprint')
ck(len(fps)==174,'174 footprints retained')
ck(collections.Counter(str(child(f,'layer')[1]) for f in fps)=={'F.Cu':67,'B.Cu':107},'67 front / 107 back')
ck(len([x for x in child(board,'layers')[1:] if isinstance(x,list) and str(x[1]).endswith('.Cu')])==4,'Four copper layers retained')
ck(not children(board,'segment') and not children(board,'via') and not any(child(z,'filled_polygon') for z in children(board,'zone')),'No tracks / vias / filled copper')
nodes={(q.get('ref'),q.get('pin')):n.get('name') for n in new.findall('nets/net') for q in n.findall('node')}
for f in fps:
 ref=getprop(f,'Reference');c=nc.get(ref)
 ck(c is not None and str(child(f,'path')[1]).split('/')[-1] in c.findtext('tstamps').split(),ref+' PCB identity matches schematic UUID')
 for pad in children(f,'pad'):
  num=str(pad[1]);net=child(pad,'net')
  if not num:continue
  # KiCad10 stores names directly; legacy syntax may include a numeric code.
  actual=str(net[-1]).replace('{slash}','/') if net else ''
  expected=nodes.get((ref,num),'')
  ck(actual==expected,ref+'.'+num+' board net equals schematic')
prev=json.loads((B/'kicad/support/reports/placement-drc.json').read_text());cur=json.loads((K/'support/reports/placement-drc.json').read_text())
def translated(o):
 if isinstance(o,str):return tr(o)
 if isinstance(o,list):return [translated(v) for v in o]
 if isinstance(o,dict):return {k:translated(v) for k,v in o.items()}
 return o
for category in ['violations','schematic_parity']:
 canon=lambda xs:sorted(json.dumps(x,sort_keys=True) for x in xs)
 ck(canon(translated(prev[category]))==canon(cur[category]),'DRC '+category+' unchanged except references')
ck(len(cur['unconnected_items'])==len(prev['unconnected_items'])==421,'421 unrouted connections retained')
erc=(K/'support/reports/support-erc.rpt').read_text();ck('ERC messages: 1  Errors 1  Warnings 0' in erc and 'Symbol U3 Pin 13' in erc,'Only existing PAM EP13 ERC remains')
with (K/'support/reports/support-bom-review.csv').open(encoding='utf-8-sig') as f: bom=list(csv.DictReader(f))
with (B/'kicad/support/reports/support-bom-review.csv').open(encoding='utf-8-sig') as f: ob=list(csv.DictReader(f))
ck({r['Reference'] for r in bom}=={M[r['Reference']] for r in ob} and len(bom)==169,'169 BOM entries synchronized')
result={'date':'2026-12-08','status':'PASS_REFERENCE_ONLY' if all(x['pass'] for x in checks) else 'FAIL','passed':sum(x['pass'] for x in checks),'total':len(checks),'references':188,'footprints':174,'changed_text_fields':len(changes),'checks':checks,'current_hashes':{str(p.relative_to(ROOT)):sha(p) for p in files},'preserved':{'outline_mm':[70,70],'copper_layers':4,'front':67,'back':107,'tracks':0,'vias':0,'copper_fills':0,'electrical_connections':'all','library_assets':'all'},'remaining':{'internal_land_DRC':24,'unrouted':421,'LED_footprints_missing':4,'PAM_EP13_ERC':1,'coach_main_supply_and_USB_selection':'not implemented'},'historical_evidence':'sequential-before contains pre-renumber CAD and hash-bound audit results; old audit reports keep old references.'}
(K/'support/reports/reference-renumber-verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(result['status'],result['passed'],'/',result['total'])
if result['status']=='FAIL':raise SystemExit(1)
