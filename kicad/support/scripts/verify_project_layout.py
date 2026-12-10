from pathlib import Path
import hashlib,json,zipfile,re,sys,xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(R/'support/scripts'))
from support_sexpr import parse,children,child,walk,getprop
report=json.loads((R/'support/reports/folder-layout-migration.json').read_text());checks=[]
def ck(ok,name):
    checks.append({'check':name,'pass':bool(ok)})
    if not ok: print('FAIL',name)
sha=lambda b:hashlib.sha256(b).hexdigest()
with zipfile.ZipFile(R/report['archive']) as z:
    old=ET.fromstring(z.read('before-netlist.xml'))
    for name,item in report['files'].items():
        before=z.read(name);after=(R/item['path']).read_bytes()
        expected=before
        if name=='sailing_device_reference.kicad_sch':
            for oldname,d in report['files'].items():
                if d['path'].startswith('sheets/'):
                    expected=expected.replace(('"'+oldname+'"').encode(),('"'+d['path']+'"').encode())
        elif name.endswith('.kicad_pcb'):
            expected=expected.replace(b'${KIPRJMOD}/libs/',b'${KIPRJMOD}/../libs/')
        ck(expected==after,name+': only allowed path changes, no electrical/geometric edit')
        ck(sha(before)==item['before_sha256'] and sha(after)==item['after_sha256'],name+': before/after hashes match')
for rel,digest in report['library_hashes'].items():ck(sha((R/rel).read_bytes())==digest,rel+': shared library unchanged')
cur=ET.parse(R/'support/reports/support-netlist.xml').getroot()
def components(t):
    return {c.get('ref'):{tag:c.findtext(tag,'') for tag in ['value','footprint','datasheet','description']} for c in t.findall('components/comp')}
def nets(t):
    return {n.get('name'):sorted((e.get('ref'),e.get('pin'),e.get('pinfunction'),e.get('pintype')) for e in n.findall('node')) for n in t.findall('nets/net')}
ck(components(old)==components(cur),'All 177 component references/values/footprints/datasheets preserved')
ck(nets(old)==nets(cur),'Every named net and pin endpoint preserved exactly')
root=parse((R/'sailing_device_reference.kicad_sch').read_text())
sheets=children(root,'sheet');ck(len(sheets)==11,'Main schematic includes exactly 11 child sheets')
for s in sheets:
    path=getprop(s,'Sheetfile');ck(path.startswith('sheets/') and (R/path).is_file(),path+': child sheet resolves')
for folder in [R,R/'support/tests']:
    for table in ['sym-lib-table','fp-lib-table']:
        for lib in children(parse((folder/table).read_text()),'lib'):
            uri=child(lib,'uri')[1]
            target=Path(uri.replace('${KIPRJMOD}',str(folder))).resolve()
            ck(target.is_relative_to(R) and target.exists(),str(folder.relative_to(R))+'/'+table+': '+child(lib,'name')[1]+' resolves locally')
for f in (R/'support/tests').glob('*.kicad_pcb'):
    tree=parse(f.read_text())
    for model in walk(tree,'model'):
        target=Path(model[1].replace('${KIPRJMOD}',str(f.parent))).resolve()
        ck(target.is_relative_to(R) and target.is_file(),f.name+': STEP '+target.name+' resolves locally')
    for fp in children(tree,'footprint'):
        if ':' in fp[1]:
            lib,name=fp[1].split(':',1)
            ck((R/f'libs/{lib}.pretty/{name}.kicad_mod').is_file(),f.name+': footprint '+name+' resolves locally')
ck([p.name for p in R.glob('*.kicad_sch')]==['sailing_device_reference.kicad_sch'],'Only main schematic at top level')
ck([p.name for p in R.glob('*.kicad_pcb')]==['sailing_device_reference.kicad_pcb'],'Only main product PCB at top level')
ck([p.name for p in R.glob('*.kicad_pro')]==['sailing_device_reference.kicad_pro'],'Only main project at top level')
board=parse((R/'sailing_device_reference.kicad_pcb').read_text())
ck(not children(board,'footprint') and not children(board,'segment') and not children(board,'zone') and not children(board,'gr_line'),'New PCB is explicitly empty, no invented placement/routing/outline')
erc=(R/'support/reports/support-erc.rpt').read_text();ck('Errors 1  Warnings 0' in erc and 'U301 Pin 13' in erc,'No new ERC issues; previous PAM EP13 remains')
a4=json.loads((R/'support/reports/support-pdf-a4.json').read_text());ck(a4['status']=='PASS' and a4['page_count']==12,'12-page A4 export still succeeds')
# Check current markdown CAD links without altering historical snapshots.
for f in [R/'README.md',R/'support/tests/README.md',*(R/'support/docs').glob('*.md')]:
    for target in re.findall(r'\]\(([^)\n]+)\)',f.read_text()):
        if '://' in target or target.startswith('#'):continue
        target=target.split('#')[0]
        if '.kicad_' in target or target.endswith('-lib-table'):
            ck((f.parent/target).exists(),str(f.relative_to(R))+': link '+target)
report.update(status='PASS' if all(c['pass'] for c in checks) else 'FAIL',passed=sum(c['pass'] for c in checks),total=len(checks),checks=checks,components=len(components(cur)),nets=len(nets(cur)),netlist_sha256=sha((R/'support/reports/support-netlist.xml').read_bytes()),new_board='Empty product PCB placeholder; zero components/tracks/outline. Layout not started.')
(R/'support/reports/folder-layout-migration.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(report['status'],report['passed'],'/',report['total'],'checks;',report['components'],'components,',report['nets'],'nets unchanged')
sys.exit(report['status']!='PASS')
