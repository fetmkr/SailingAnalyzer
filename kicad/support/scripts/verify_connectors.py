#!/usr/bin/env python3
"""Independent connector migration audit, not a manufacturing sign-off."""
from pathlib import Path
from collections import Counter
import copy,hashlib,json,xml.etree.ElementTree as ET
from support_sexpr import *
R=Path(__file__).resolve().parents[2];B=R/'support/reports/connectors-before/kicad'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
checks=[]
def ck(ok,msg):
 checks.append({'check':msg,'pass':bool(ok)})
 if not ok:print('FAIL',msg)
def read(root,path):return parse((root/path).read_text())
d=json.loads((R/'support/reports/connectors-definition.json').read_text());cfg=d['connectors'];changed=set(cfg);moved=set(d['nearby_adjustments']);new_symbols={c['symbol'] for c in cfg.values()}
on=ET.parse(B/'support/reports/support-netlist.xml').getroot();nn=ET.parse(R/'support/reports/support-netlist.xml').getroot()
oc={c.get('ref'):c for c in on.findall('components/comp')};nc={c.get('ref'):c for c in nn.findall('components/comp')}
ck(set(oc)==set(nc) and len(nc)==188,'Same 188 schematic components')
for ref in oc:
 if ref not in changed:ck(ET.tostring(oc[ref])==ET.tostring(nc[ref]),ref+' full component metadata preserved')
 else:
  c=cfg[ref];ck(nc[ref].findtext('value')==c['Value'] and nc[ref].findtext('footprint')==c['Footprint'],ref+' selected value and footprint')
def nodes(t):return {(q.get('ref'),q.get('pin')):net.get('name') for net in t.findall('nets/net') for q in net.findall('node')}
a,b=nodes(on),nodes(nn)
ck(set(b)-set(a)=={('J502','3'),('J1201','9'),('J1201','10')},'Only NTC key position and two card-detect contacts added')
ck(set(a)<=set(b),'Every old electrical endpoint retained')
ck(all(a[e]==b[e] for e in a),'All original endpoint net names unchanged; MCU GPIO assignments preserved')
ck(all(b[e].startswith('unconnected-') for e in set(b)-set(a)),'All three additional contacts explicitly NC')
for ref in changed:
 c=cfg[ref];path=c['sheet'];before=read(B,path);after=read(R,path)
 # Normalize ONLY authorized instances and caches, with explicit endpoint checks below.
 for oldj in children(before,'symbol'):
  r=getprop(oldj,'Reference')
  if r not in changed:continue
  newj=next(q for q in children(after,'symbol') if getprop(q,'Reference')==r)
  for key in ['at','unit','uuid','instances','in_bom','on_board','dnp']:ck(child(oldj,key)==child(newj,key),r+' '+key+' preserved')
  after[after.index(newj)]=copy.deepcopy(oldj)
 caches=child(after,'lib_symbols');caches[:]=[q for q in caches if not isinstance(q,list) or q[0]!='symbol' or q[1].split(':')[-1] not in new_symbols]
 old_nc={dump(q) for q in children(before,'no_connect')}
 after[:]=[q for q in after if not isinstance(q,list) or q[0]!='no_connect' or dump(q) in old_nc]
 for text in children(after,'text'):
  for update in d.get('schematic_note_updates',[]):
   if update['sheet']==path and text[1]==update['new']:text[1]=update['old']
 ck(dump(before)==dump(after),path+' only connector metadata/cache, NC markers and declared status notes changed')
oldlib=read(B,'libs/sailing_device_reference.kicad_sym');newlib=read(R,'libs/sailing_device_reference.kicad_sym');ls={s[1]:s for s in children(newlib,'symbol')}
ck(set(ls)-{s[1] for s in children(oldlib,'symbol')}==new_symbols,'Exactly seven selected connector symbols added')
for s in children(oldlib,'symbol'):ck(dump(s)==dump(ls[s[1]]),s[1]+' original library symbol unchanged')
for ref,c in cfg.items():
 tree=read(R,c['sheet']);j=next(q for q in children(tree,'symbol') if getprop(q,'Reference')==ref)
 cache=copy.deepcopy(next(q for q in children(child(tree,'lib_symbols'),'symbol') if q[1]=='sailing_device_reference:'+c['symbol']));cache[1]=c['symbol']
 ck(dump(cache)==dump(ls[c['symbol']]),ref+' cache equals selected local symbol')
 sympins={child(q,'number')[1] for q in walk(cache,'pin')}
 fp=read(R,'libs/sailing_device_reference.pretty/'+c['footprint']+'.kicad_mod');pads=children(fp,'pad')
 ck(sympins=={p[1] for p in pads if p[1]!='MP'},ref+' exact electrical symbol/pad set')
 if c['pins']:
  n=c['pins'];sig=[q for q in pads if q[1]!='MP'];mp=[q for q in pads if q[1]=='MP']
  ck(len(mp)==2,ref+' two non-electrical hold-down pads')
  for q in sig:
   ck(list(map(float,child(q,'size')[1:]))==[.6,1.7] and abs(float(child(q,'at')[1])-(-(n-1)*1.25/2+(int(q[1])-1)*1.25))<1e-6 and float(child(q,'at')[2])==-1.85,ref+' manufacturer 1.25mm pitch/0.6x1.7 land '+q[1])
  ck(all(list(map(float,child(q,'size')[1:]))==[1,2.7] for q in mp),ref+' manufacturer retention 1x2.7 lands')
for asset in d['assets']:
 name=asset['name'];src=read(R,'support/sources/connectors-2026-12-08/'+name+'.kicad_mod');cur=read(R,'libs/sailing_device_reference.pretty/'+name+'.kicad_mod')
 child(src,'model')[1]=child(cur,'model')[1]
 ck(dump(src)==dump(cur),name+' official geometry unchanged including keepouts')
 model=child(cur,'model');ck(model[1]=='${KIPRJMOD}/libs/3dmodels/sailing_device_reference.3dshapes/'+name+'.step',name+' local model path')
 ck(sha(R/'libs/3dmodels/sailing_device_reference.3dshapes'/ (name+'.step'))==asset['step_sha256'],name+' unmodified upstream STEP')
 for key,expected in [('scale',[1,1,1]),('rotate',[0,0,0]),('offset',[0,0,0])]:ck(list(map(float,child(child(model,key),'xyz')[1:]))==expected,name+' model '+key)
ob=read(B,'sailing_device_reference.kicad_pcb');nb=read(R,'sailing_device_reference.kicad_pcb')
of={getprop(f,'Reference'):f for f in children(ob,'footprint')};nf={getprop(f,'Reference'):f for f in children(nb,'footprint')}
ck(set(nf)==set(of)|{'J1201'} and len(nf)==174,'174 footprints: only selected microSD socket added')
for ref in of:
 if ref not in changed|moved:ck(dump(of[ref])==dump(nf[ref]),ref+' PCB footprint entirely unchanged')
 else:
  for key in ['uuid','path']:ck(child(of[ref],key)==child(nf[ref],key),ref+' PCB '+key+' preserved')
for ref,f in nf.items():
 for q in children(f,'pad'):
  net=child(q,'net');actual=str(net[-1]).replace('{slash}','/') if net else ''
  ck(actual==b.get((ref,q[1]),''),ref+'.'+q[1]+' PCB net matches schematic')
for ref,c in {**cfg,**d['nearby_adjustments']}.items():
 at=child(nf[ref],'at');actual=list(map(float,at[1:]));expected=[100+c['x_mm'],100+c['y_mm'],c['rotation_deg']%360]
 ck(actual[:2]==expected[:2] and (actual[2] if len(actual)>2 else 0)%360==expected[2],ref+' recorded location/rotation')
ck(len(children(nf['J1201'],'zone'))==2,'Both manufacturer microSD top-copper keepouts retained on PCB')
ck(children(ob,'zone')==children(nb,'zone'),'Original all-layer CAN isolation rule area unchanged')
ck(not children(nb,'segment') and not children(nb,'via'),'No routing or vias added')
ck(child(ob,'layers')==child(nb,'layers'),'Four-layer stack remains unchanged')
ck(sha(B/'sailing_device_reference.kicad_pro')==sha(R/'sailing_device_reference.kicad_pro'),'Project configuration unchanged')
for f in (B/'sheets').glob('*.kicad_sch'):
 if 'sheets/'+f.name not in {c['sheet'] for c in cfg.values()}:ck(sha(f)==sha(R/'sheets'/f.name),f.name+' unaffected schematic unchanged')
for f in (B/'libs').rglob('*'):
 if f.is_file() and f.suffix in ['.kicad_mod','.step']:ck(sha(f)==sha(R/'libs'/f.relative_to(B/'libs')),str(f.relative_to(B))+' existing library asset unchanged')
drc=json.loads((R/'support/reports/placement-drc.json').read_text());odrc=json.loads((B/'support/reports/placement-drc.json').read_text())
def sig(v):return json.dumps(v,sort_keys=True)
ck(Counter(sig(v) for v in drc['violations'])==Counter(sig(v) for v in odrc['violations']) and len(drc['violations'])==24,'Exactly same 24 unwaived manufacturer-land DRC errors; no new collision or short')
ck(len(drc['schematic_parity'])==4 and all(v['type']=='missing_footprint' and any(r in v['description'] for r in ['D1001','D1002','D1003','D1004']) for v in drc['schematic_parity']),'Only four unselected LED footprints missing; no net/field/link parity errors')
erc=(R/'support/reports/support-erc.rpt').read_text();ck('Errors 1  Warnings 0' in erc and 'U301 Pin 13' in erc,'Only existing PAM EP13 ERC blocker')
a4=json.loads((R/'support/reports/support-pdf-a4.json').read_text());ck(a4['status']=='PASS' and a4['page_count']==12 and a4['page_size_mm']==[297,210],'12 landscape A4 pages')
assets=['libs/sailing_device_reference.kicad_sym','sailing_device_reference.kicad_pcb','sailing_device_reference.kicad_pro','support/reports/support-netlist.xml','support/reports/placement-drc.json','support/reports/support-erc.rpt','support/reports/support-pdf-a4.json','support/reports/connectors-definition.json']+sorted({c['sheet'] for c in cfg.values()})
assets+=['libs/sailing_device_reference.pretty/'+a['name']+'.kicad_mod' for a in d['assets']]+['libs/3dmodels/sailing_device_reference.3dshapes/'+a['name']+'.step' for a in d['assets']]
result={'date':'2026-12-08','status':'PASS' if all(c['pass'] for c in checks) else 'FAIL','passed':sum(c['pass'] for c in checks),'total':len(checks),'checks':checks,'before_sha256':{a:sha(B/a) for a in assets if (B/a).exists()},'after_sha256':{a:sha(R/a) for a in assets},'changed_references':sorted(changed),'added_symbols':sorted(new_symbols),'nearby_adjustments':d['nearby_adjustments'],'unconnected_items':len(drc['unconnected_items']),'limitations':['Unrouted 70x70mm placement; not manufacturing release','External IP68 button/pogo body and final case geometry unresolved','Coach main power and USB power selection remain absent','PAM EP13 and 24 existing manufacturer-land DRC errors remain']}
(R/'support/reports/connectors-verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print(result['status'],result['passed'],'/',result['total']);raise SystemExit(result['status']!='PASS')
