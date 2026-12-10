#!/usr/bin/env python3
"""Refresh review PDF, netlist, ERC report and BOM from the EDITED schematic.

Does not regenerate/overwrite the schematic or PCB. Does not produce production
Gerbers or promise JLC stock. No Python packages beyond the standard library.
"""
from pathlib import Path
from project_paths import current_path, relocation_preserved
import csv, os, shutil, subprocess, sys, tempfile
import xml.etree.ElementTree as ET

root=Path(__file__).resolve().parents[2]
cli=shutil.which('kicad-cli') or '/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli'
sch=current_path('telit_gvlb256_reference.kicad_sch')
env=os.environ.copy()
# Per-process font configuration for the sandboxed macOS CLI, not user settings.
if sys.platform=='darwin':
    fc=Path(tempfile.gettempdir())/'sailing-kicad-fontconfig.xml'
    cache=Path(tempfile.gettempdir())/'sailing-kicad-fontcache'
    fc.write_text(f'<?xml version="1.0"?><!DOCTYPE fontconfig SYSTEM "fonts.dtd"><fontconfig><dir>/System/Library/Fonts</dir><dir>/Library/Fonts</dir><cachedir>{cache}</cachedir></fontconfig>')
    env['FONTCONFIG_FILE']=str(fc)
def run(*args):subprocess.run([cli,*map(str,args)],env=env,check=True)
for sub in ['reports','preview']:(root/'support'/sub).mkdir(exist_ok=True)
run('sch','erc',sch,'-o',root/'support/reports/erc.rpt','--exit-code-violations')
run('sch','export','netlist','--format','kicadxml',sch,'-o',root/'support/reports/netlist.xml')
run('sch','export','pdf',sch,'-o',root/'support/preview/schematic.pdf')
tree=ET.parse(root/'support/reports/netlist.xml').getroot()
rows=[]
for c in tree.findall('./components/comp'):
    props={v.get('name'):v.get('value','') for v in c.findall('property')}
    if 'exclude_from_bom' in props:continue
    fields={v.get('name'):v.text or '' for v in c.findall('./fields/field')}
    ref=c.get('ref');mpn=fields.get('MPN','');value=c.findtext('value','')
    rows.append({'Designator':ref,'Comment':mpn or value,'Footprint':c.findtext('footprint','').split(':')[-1],
                 'LCSC Part #':fields.get('LCSC',''),'Quantity':1,'Value':value,
                 'Manufacturer':fields.get('Manufacturer',''),'MPN':mpn,'DNP':'yes' if 'dnp' in props else 'no',
                 'Assembly':'manual pin solder + adhesive' if ref=='AE1' else ('through-hole header' if ref=='J1' else 'SMT'),
                 'Status':'DRAFT - supplier/MPN/stock and rotation require review'})
with (root/'support/reports/bom-review.csv').open('w',newline='',encoding='utf-8-sig') as f:
    writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
with (root/'support/reports/jlcpcb-bom-DRAFT.csv').open('w',newline='',encoding='utf-8-sig') as f:
    writer=csv.DictWriter(f,fieldnames=['Comment','Designator','Footprint','LCSC Part #']);writer.writeheader()
    for row in rows:
        if row['DNP']=='no' and row['Assembly']=='SMT':writer.writerow({k:row[k] for k in writer.fieldnames})
print(f'Review refreshed: {len(rows)} BOM rows; DNPs preserved in review, excluded from SMT BOM.')
print('AE1 and J1 excluded from SMT BOM: manual/through-hole assembly plan. No fabrication package generated.')
