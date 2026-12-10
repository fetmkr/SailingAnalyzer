"""Read current CAD only; never regenerate circuits or placement."""
from pathlib import Path
import subprocess,os,shutil,csv,xml.etree.ElementTree as E
from support_sexpr import *
K=Path(__file__).resolve().parents[2];cli='/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli';env=os.environ.copy();env['FONTCONFIG_FILE']='/private/tmp/sailing-support-fontconfig.xml'
for f in [K/'sailing_device_main.kicad_sch',*(K/'sheets').glob('*.kicad_sch')]:assert child(parse(f.read_text()),'paper')[1]=='A4',f
for args in [('sch','export','netlist','--format','kicadxml','-o',str(K/'support/reports/main-netlist.xml')),('sch','export','pdf','-o',str(K/'support/preview/support-circuits.pdf')),('sch','erc','--format','json','-o',str(K/'support/reports/main-erc.json'))]:subprocess.run([cli,*args,str(K/'sailing_device_main.kicad_sch')],env=env,check=True)
shutil.copy2(K/'support/reports/main-netlist.xml',K/'support/reports/support-netlist.xml');shutil.copy2(K/'support/preview/support-circuits.pdf',K/'support/preview/main-circuits.pdf')
for side in ['F','B']:
 subprocess.run([cli,'pcb','export','pdf','--layers',f'{side}.Cu,{side}.Silkscreen,{side}.Fab,Edge.Cuts,Dwgs.User','--mode-single','-o',str(K/f'support/preview/unified-{side}.pdf'),str(K/'sailing_device_main.kicad_pcb')],env=env,check=True)
x=E.parse(K/'support/reports/main-netlist.xml').getroot()
with (K/'support/reports/support-bom-review.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['Reference','Value','Footprint','MPN','Manufacturer','Sheet','DNP','Exclude from BOM'])
 for c in x.findall('components/comp'):
  fields={v.get('name'):v.text or '' for v in c.findall('fields/field')};props={v.get('name') for v in c.findall('property')};w.writerow([c.get('ref'),c.findtext('value',''),c.findtext('footprint',''),fields.get('MPN',''),fields.get('Manufacturer',''),c.find('sheetpath').get('names'),'dnp' in props,'exclude_from_bom' in props])
print('Exported unified A4 schematics, PCB review PDFs and reference BOM.')
