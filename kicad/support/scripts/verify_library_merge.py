#!/usr/bin/env python3
"""Verify the namespace-only merge against the immutable pre-merge archive.
This migration audit deliberately fails after subsequent functional CAD edits.
"""
from pathlib import Path
import hashlib,json,zipfile,subprocess,os,sys,xml.etree.ElementTree as ET
from support_sexpr import *
from library_catalog import LIBRARY,OLD_LIBRARIES,normalize_tree,normalize_id,SYMBOL_FILE,FOOTPRINT_DIR,MODEL_DIR
R=Path(__file__).resolve().parents[2]
rec=json.loads((R/'support/reports/library-merge.json').read_text());checks=[]
def ck(value,message):
 checks.append({'check':message,'pass':bool(value)})
 if not value:print('FAIL',message)
sha=lambda b:hashlib.sha256(b).hexdigest()
merged=parse(SYMBOL_FILE.read_text());syms={s[1]:s for s in children(merged,'symbol')}
ck(len(syms)==40 and len(children(merged,'symbol'))==40,'Exactly 40 unique symbols; no shadowed name')
ck(len(list(FOOTPRINT_DIR.glob('*.kicad_mod')))==40,'Exactly 40 unique footprints')
ck(len(list(MODEL_DIR.glob('*.step')))==22,'All 22 existing STEP models retained')
with zipfile.ZipFile(R/rec['archive']) as z:
 for origin,group in rec['groups'].items():
  old=parse(z.read(f'libs/symbols/{origin}.kicad_sym').decode())
  for s in children(old,'symbol'):
   ck(dump(normalize_tree(s))==dump(syms[s[1]]),s[1]+': full symbol pins/types/numbers/graphics/properties unchanged except namespace')
  for name in group['footprints']:
   old=parse(z.read(f'libs/{origin}.pretty/{name}.kicad_mod').decode());new=parse((FOOTPRINT_DIR/(name+'.kicad_mod')).read_text())
   expected=normalize_tree(old)
   if origin=='Sailing_GNSS' and name=='C_0805_2012Metric':
    expected+=children(new,'model')
    ck(len(children(new,'model'))==1,'C0805 dedup retains existing Support STEP link')
   ck(dump(expected)==dump(new),origin+':'+name+': every pad/shape/size/layer preserved; existing 3D path renamed')
 for rel,item in rec['files'].items():
  old=z.read(rel);new=(R/item['path']).read_bytes()
  ck(sha(old)==item['before_sha256'] and sha(new)==item['after_sha256'],rel+': audited before/after hash')
  if rel.endswith('.step'):ck(old==new,rel+': STEP geometry byte-identical')
  if rel.endswith(('.kicad_sch','.kicad_pcb')):
   ck(dump(normalize_tree(parse(old.decode())))==dump(parse(new.decode())),rel+': only library namespace/path changed; all UUIDs/placement/wires retained')
 for role,path in [('main',R/'sailing_device_reference.kicad_sch'),('gnss',R/'support/tests/telit_gvlb256_reference.kicad_sch'),('catalogue',R/'support/tests/selected_parts_library_review.kicad_sch')]:
  out=R/'support/reports'/('library-merge-'+role+'-netlist.xml');env=os.environ.copy();env['FONTCONFIG_FILE']='/private/tmp/sailing-support-fontconfig.xml'
  if role=='main':new=ET.parse(R/'support/reports/support-netlist.xml').getroot()
  else:
   result=subprocess.run(['/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli','sch','export','netlist','--format','kicadxml',str(path),'-o',str(out)],env=env,capture_output=True,text=True);assert result.returncode==0,result.stderr
   new=ET.parse(out).getroot()
  old=ET.fromstring(z.read('baseline-'+role+'.xml'))
  def parts(t):return {c.get('ref'):{k:normalize_id(c.findtext(k)) for k in ['value','footprint','datasheet']} for c in t.findall('components/comp')}
  def nets(t):return {n.get('name'):sorted((p.get('ref'),p.get('pin'),p.get('pinfunction'),p.get('pintype')) for p in n.findall('node')) for n in t.findall('nets/net')}
  ck(parts(old)==parts(new),role+': component identity/value/footprint preserved with new namespace')
  ck(nets(old)==nets(new),role+': every named net and pin endpoint identical')
  if role!='main':
   erc=R/'support/reports'/('library-merge-'+role+'-erc.json')
   result=subprocess.run(['/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli','sch','erc','--format','json',str(path),'-o',str(erc)],env=env,capture_output=True,text=True);assert result.returncode==0,result.stderr
   ck(not any(s['violations'] for s in json.loads(erc.read_text())['sheets']),role+': ERC zero after merge')
# Libraries and CAD caches resolve without old aliases or global paths.
for folder in [R,R/'support/tests']:
 for typ in ['sym','fp']:
  libs=children(parse((folder/(typ+'-lib-table')).read_text()),'lib')
  ck(len(libs)==1 and child(libs[0],'name')[1]==LIBRARY,str(folder.relative_to(R))+': one '+typ+' library named after project')
  target=Path(child(libs[0],'uri')[1].replace('${KIPRJMOD}',str(folder))).resolve()
  ck(target.is_relative_to(R) and target.exists(),str(folder.relative_to(R))+': '+typ+' table path resolves locally')
for p in [R/'sailing_device_reference.kicad_sch',*(R/'sheets').glob('*.kicad_sch'),*(R/'support/tests').glob('*.kicad_sch')]:
 t=parse(p.read_text())
 for s in children(t,'symbol'):
  lid=child(s,'lib_id')[1];ck(lid.startswith(LIBRARY+':') and lid.split(':',1)[1] in syms,p.name+': '+getprop(s,'Reference')+' symbol resolves')
  fp=getprop(s,'Footprint')
  if fp:ck(fp.startswith(LIBRARY+':') and (FOOTPRINT_DIR/(fp.split(':',1)[1]+'.kicad_mod')).is_file(),p.name+': '+getprop(s,'Reference')+' footprint resolves')
for p in [*FOOTPRINT_DIR.glob('*.kicad_mod'),*(R/'support/tests').glob('*.kicad_pcb')]:
 project=p.parent if p.suffix=='.kicad_pcb' else R
 t=parse(p.read_text())
 for m in walk(t,'model'):
  target=Path(m[1].replace('${KIPRJMOD}',str(project))).resolve()
  ck(target.is_relative_to(R) and target.is_file(),p.name+': '+target.name+' local STEP resolves')
erc=(R/'support/reports/support-erc.rpt').read_text();ck('Errors 1  Warnings 0' in erc and 'U301 Pin 13' in erc,'Main ERC remains only the old PAM EP13 issue')
rec.update(status='PASS' if all(c['pass'] for c in checks) else 'FAIL',passed=sum(c['pass'] for c in checks),total=len(checks),checks=checks,netlist_sha256=sha((R/'support/reports/support-netlist.xml').read_bytes()))
(R/'support/reports/library-merge.json').write_text(json.dumps(rec,ensure_ascii=False,indent=2)+'\n')
print(rec['status'],rec['passed'],'/',rec['total'],'checks; library namespace only')
sys.exit(rec['status']!='PASS')
