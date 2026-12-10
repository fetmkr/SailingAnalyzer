"""Official library-utils checks, with narrow documented project exceptions."""
from pathlib import Path
from library_catalog import LIBRARY, SYMBOL_FILE, FOOTPRINT_DIR, MODEL_DIR, symbol_tree, footprint_paths, model_paths, library_preserved
from support_sexpr import dump
import tempfile,subprocess,sys,json,xml.etree.ElementTree as ET,argparse
R=Path(__file__).resolve().parents[2];ap=argparse.ArgumentParser();ap.add_argument('--utils',type=Path,required=True);a=ap.parse_args();out=R/'support/reports/ui-can-klc';out.mkdir(exist_ok=True)
def explain(kind,name,rule,details):
 if kind=='symbols':
  if name in ['Conn_01x05','LED'] and rule=='S6.2' and details==['Datasheet field must not be EMPTY']:return 'No selected physical connector/LED MPN; generic electrical symbol only; no fabricated datasheet.'
  if name=='LED' and rule=='EC01' and all('The same segment appears multiple times' in d for d in details):return 'Upstream Device:LED arrow polylines repeat arrowhead segments; preserved standard graphic, no electrical effect.'
 if kind=='footprints':
  if rule=='F9.3' and all('${KIPRJMOD}' in d or 'Model path should start' in d for d in details):
   assert (R/f'libs/3dmodels/sailing_device_reference.3dshapes/{name}.step').exists()
   return 'User requires project-relative local STEP paths; six model files and roundtrip dimensions verified.'
  if rule=='F6.3' and name in ['Nexperia_SOT23_PESD1CAN_Reflow','TI_DWV0008A_SOIC8_ManufacturerLand','Vishay_SMA_SS14_ManufacturerLand','Vishay_SMB_SMBJ_ManufacturerLand'] and details[0]=='Rectangular SMD pad':return 'Manufacturer rectangular land geometry retained; KLC permits manufacturer precedence.'
  if name=='WirePads_1x05_P2.54mm':
   if rule=='F9.1' and details==['Description field does not contain a URL - add the URL to the datasheet']:return 'Project wire solder pads, not a selected manufacturer connector.'
   if rule=='F9.3' and details==['3D model file path missing from the 3D model settings of the footprint']:return 'Copper solder pads only; no invented connector body.'
   if rule=='F6.3' and details[0]=='Pad(s) potentially missing layers':return 'Manual wire soldering; paste deliberately omitted.'
 return None
diagnostics=[];coverage={};codes={}
with tempfile.TemporaryDirectory(prefix='ui-can-klc-') as d:
 normalized=Path(d)/(LIBRARY+'.kicad_sym')
 source_dir=Path(d)/'source';source_dir.mkdir()
 source=source_dir/(LIBRARY+'.kicad_sym');source.write_text(dump(symbol_tree('Sailing_UI_CAN'))+'\n')
 subprocess.run(['/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli','sym','upgrade','--force','-o',str(normalized),str(source)],check=True,capture_output=True)
 for kind,files,extra in [('symbols',[str(normalized)],['--footprints',str(R/'libs')]),('footprints',[str(p) for p in sorted(footprint_paths('Sailing_UI_CAN'))],[])]:
  xml=out/(kind+'.xml');xml.unlink(missing_ok=True);script=a.utils/'klc-check'/('check_symbol.py' if kind=='symbols' else 'check_footprint.py')
  run=subprocess.run([sys.executable,str(script),*files,'--nocolor','-vv','--junit',str(xml),*extra],capture_output=True,text=True);assert run.returncode in [0,3];codes[kind]=run.returncode;(out/(kind+'.txt')).write_text(run.stdout+run.stderr)
  seen=set()
  for c in ET.parse(xml).findall('.//testcase'):
   name=c.get('name').split(' - ')[0].removeprefix(LIBRARY+':');seen.add(name)
   for f in c.findall('failure'):
    rule=f.get('message').split(':')[0];details=[s.strip() for s in f.text.splitlines()[2:]];diagnostics.append({'kind':kind,'name':name,'rule':rule,'details':details,'explanation':explain(kind,name,rule,details)})
  coverage[kind]=len(seen)
bad=[x for x in diagnostics if not x['explanation']];result={'status':'REVIEWED_WITH_DOCUMENTED_EXCEPTIONS' if not bad else 'UNRESOLVED_DIAGNOSTICS','coverage':coverage,'raw_exit_codes':codes,'unexpected':bad,'diagnostics':diagnostics,'checker_commit':subprocess.check_output(['git','-C',str(a.utils),'rev-parse','HEAD'],text=True).strip()}
(out/'review.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'],coverage,'unresolved',len(bad))
for x in bad:print(x)
raise SystemExit(bool(bad))
