from pathlib import Path
import hashlib,json,shutil,xml.etree.ElementTree as E
from support_sexpr import *
K=Path(__file__).resolve().parents[2];B=K/'support/reports/unified-before/kicad';O=K/'support/reports/unified-staging';R=K/'support/reports/unified-board';R.mkdir(exist_ok=True)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert not (R/'installed.json').exists(),'One-shot migration already installed. Do not overwrite hand edits.'
for f in [*B.glob('*.kicad_sch'),*B.glob('*.kicad_pcb'),*B.glob('*.kicad_pro'),*(B/'sheets').glob('*.kicad_sch')]:assert sha(f)==sha(K/f.relative_to(B)),f
old={};new={}
for board in ['main','gnss']:
 for n in E.parse(B.parent/(board+'-netlist.xml')).getroot().findall('nets/net'):
  for q in n.findall('node'):old[q.get('ref'),q.get('pin')]=n.get('name').split('/')[-1]
x=E.parse(O/'netlist.xml').getroot()
for n in x.findall('nets/net'):
 for q in n.findall('node'):new[q.get('ref'),q.get('pin')]=n.get('name').split('/')[-1]
changed=[]
for k,v in new.items():
 expected=old[k].replace('RF_PATCH','RF_CHIP')
 if k[0]=='J2':expected={'1':'VBUS_5V','2':'USB_DM','3':'USB_DP','4':'GND'}[k[1]]
 assert v==expected,(k,v,expected)
 if v!=old[k]:changed.append([*k,old[k],v])
removed={'J7','J15','U9','R37','R38','TP3','C34'};assert all(k[0] in removed for k in set(old)-set(new)),set(old)-set(new)
for f in [O/'sailing_device_main.kicad_sch',*(O/'sheets').glob('*.kicad_sch')]:assert child(parse(f.read_text()),'paper')[1]=='A4'
report=json.loads((O/'placement.json').read_text());assert not report['courtyard_collisions'] and report['tracks']==0 and report['filled_copper_zones']==0
for f in [O/'sailing_device_main.kicad_sch',O/'sailing_device_main.kicad_pcb',*(O/'sheets').glob('*.kicad_sch')]:shutil.copy2(f,K/f.relative_to(O))
shutil.copy2(O/'sailing_device_reference.kicad_sym',K/'libs/sailing_device_reference.kicad_sym')
for suffix in ['kicad_sch','kicad_pcb','kicad_pro','kicad_prl']:
 f=K/('sailing_device_gnss.'+suffix)
 if f.exists():f.unlink() # Exact prior versions are preserved in unified-before.
for name in ['netlist.xml','erc.json','drc.json','placement.json']:
 shutil.copy2(O/name,R/name)
for name in ['main-netlist.xml','support-netlist.xml']:shutil.copy2(O/'netlist.xml',K/'support/reports'/name)
for name in ['main-circuits.pdf','support-circuits.pdf']:shutil.copy2(O/'schematic.pdf',K/'support/preview'/name)
g=K/'support/preview/gnss-circuits.pdf'
if g.exists():shutil.move(g,R/'previous-gnss-circuits.pdf')
for name in ['gnss-netlist.xml','gnss-erc.json','gnss-drc.json']:
 f=K/'support/reports'/name
 if f.exists():shutil.move(f,R/('previous-'+name))
shutil.copy2(O/'erc.json',K/'support/reports/main-erc.json');shutil.copy2(O/'drc.json',K/'support/reports/main-drc.json')
check={'date':'2026-12-08','project':'sailing_device_main','schematic_components':len(x.findall('components/comp')),'schematic_pages':11,'paper':'A4 landscape','pcb_footprints':192,'outline_mm':[100,85],'copper_layers':4,'tracks_vias':0,'copper_fill_zones':0,'removed_refs':sorted(removed),'changed_pin_nets':changed,'other_pin_assignments_preserved':True,'library_old_footprints_models':'all unchanged','existing_erc':'U3 EP13 unconnected','existing_drc':'24 intra-footprint clearance violations','cad_sha256':{f.name:sha(f) for f in K.glob('sailing_device_main.kicad_*') if f.suffix in ['.kicad_sch','.kicad_pcb','.kicad_pro']}}
for f in (B/'libs').rglob('*'):
 if f.is_file() and f.suffix!='.kicad_sym':assert sha(f)==sha(K/'libs'/f.relative_to(B/'libs'))
(R/'installed.json').write_text(json.dumps(check,ensure_ascii=False,indent=2));print(json.dumps(check,ensure_ascii=False,indent=2))
