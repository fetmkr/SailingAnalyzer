from pathlib import Path
import sys,subprocess,json,hashlib
sys.path.insert(0,'kicad/support/scripts');from support_sexpr import *
r=Path('kicad').resolve();l='sailing_device_reference';t=Path('/tmp/sailing-tp4054-klc');t.mkdir(exist_ok=True);(t/'src').mkdir(exist_ok=True)
s=parse((r/f'libs/{l}.kicad_sym').read_text());names={'TP4054_42_SOT235','NCE40P05Y','MBR140SFT1G','LBZT52B5V6T1G'};s[:]=[x for x in s if not(isinstance(x,list) and x[0]=='symbol' and x[1] not in names)];(t/'src'/f'{l}.kicad_sym').write_text(dump(s)+'\n')
(t/f'{l}.kicad_sym').unlink(missing_ok=True)
subprocess.run(['/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli','sym','upgrade','--force','-o',str(t/f'{l}.kicad_sym'),str(t/'src'/f'{l}.kicad_sym')],check=True,capture_output=True)
fps=[r/f'libs/{l}.pretty/{x}.kicad_mod' for x in ['TP4054_SOT-23-5_Normal','NCE40P05Y_SOT-23_Normal','MBR140SF_SOD-123FL_ManufacturerLand','LBZT52B_SOD-123_ManufacturerLand']]
from xml.etree import ElementTree as E
diags=[]
for kind,script,args in [('symbols','check_symbol.py',[t/f'{l}.kicad_sym','--footprints',r/'libs']),('footprints','check_footprint.py',fps)]:
 out=r/f'support/reports/tp4054-klc-{kind}.txt';xml=out.with_suffix('.xml');xml.unlink(missing_ok=True)
 res=subprocess.run([sys.executable,'/tmp/sailing-klc-utils/klc-check/'+script,*map(str,args),'--nocolor','-vv','--junit',str(xml)],capture_output=True,text=True);out.write_text(res.stdout+res.stderr)
 assert res.returncode in (0,3),res.stderr
 for tc in E.parse(xml).findall('.//testcase'):
  for fail in tc.findall('failure'):
   rule=fail.get('message').split(':')[0];details=fail.text;exc=None
   if rule=='S6.2':
    lines=[s.strip() for s in details.splitlines()[2:] if s.strip()]
    if set(lines)=={'Found a unexpected property with the name MPN','Found a unexpected property with the name Manufacturer'}:exc='Project Manufacturer/MPN traceability fields.'
   if rule=='S4.2' and 'TP4054' in tc.get('name'):exc='Explicit user preference for physical pin arrangement: 1/2/3 left, 5/4 right.'
   if rule=='F9.3':exc='Required project-relative STEP paths; all local files verified separately.'
   diags.append({'kind':kind,'object':tc.get('name'),'rule':rule,'details':details,'exception':exc})
 print(kind,res.stdout)
report={'date':'2026-12-08','scope':'Four new power symbols and footprints; not a whole-project certification','diagnostics':diags,'status':'PASS_WITH_PROJECT_EXCEPTIONS' if all(x['exception'] for x in diags) else 'REVIEW','files':{str(p.relative_to(r)):hashlib.sha256(p.read_bytes()).hexdigest() for p in fps}}
(r/'support/reports/tp4054-klc.json').write_text(json.dumps(report,indent=2)+'\n')
print('STATUS',report['status'])
