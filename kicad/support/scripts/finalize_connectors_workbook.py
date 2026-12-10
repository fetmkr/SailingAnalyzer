"""Add native source links to artifact export; verify all prior worksheet content/style."""
from pathlib import Path
import copy,hashlib,json,posixpath,zipfile,xml.etree.ElementTree as ET
from openpyxl import load_workbook
R=Path(__file__).resolve().parents[3];tmp=Path('/tmp/sailing-jst-20261208');path=tmp/'connectors-updated.xlsx'
# Artifact help exposes no hyperlink API in this runtime. Insert only the two
# native hyperlink relationships using OOXML schema order, never formula links.
N='http://schemas.openxmlformats.org/spreadsheetml/2006/main';REL='http://schemas.openxmlformats.org/officeDocument/2006/relationships';PKG='http://schemas.openxmlformats.org/package/2006/relationships'
with zipfile.ZipFile(path) as z:files={i.filename:z.read(i.filename) for i in z.infolist()}
w=ET.fromstring(files['xl/workbook.xml']);rels=ET.fromstring(files['xl/_rels/workbook.xml.rels']);sheet=next(s for s in w.find('{'+N+'}sheets') if s.get('name')=='커넥터');rid=sheet.get('{'+REL+'}id');target=next(r.get('Target') for r in rels if r.get('Id')==rid);part=target.lstrip('/') if target.startswith('/') else posixpath.normpath('xl/'+target);t=ET.fromstring(files[part]);links=ET.Element('{'+N+'}hyperlinks')
relpart=posixpath.dirname(part)+'/_rels/'+posixpath.basename(part)+'.rels';rr=ET.fromstring(files[relpart]) if relpart in files else ET.Element('{'+PKG+'}Relationships')
for i,(cell,url) in enumerate([('F43','https://www.jst.com/wp-content/uploads/2025/06/eGH.pdf'),('F45','https://media.digikey.com/PDF/Data%20Sheets/Hirose%20PDFs/DM3D-SF.pdf')],1):
 id='rIdConnectorSource'+str(i);ET.SubElement(links,'{'+N+'}hyperlink',{'ref':cell,'{'+REL+'}id':id});ET.SubElement(rr,'{'+PKG+'}Relationship',{'Id':id,'Type':REL+'/hyperlink','Target':url,'TargetMode':'External'})
after={'printOptions','pageMargins','pageSetup','headerFooter','rowBreaks','colBreaks','customProperties','cellWatches','ignoredErrors','smartTags','drawing','legacyDrawing','legacyDrawingHF','drawingHF','picture','oleObjects','controls','webPublishItems','tableParts','extLst'}
index=next((i for i,c in enumerate(t) if c.tag.split('}')[-1] in after),len(t));t.insert(index,links)
files[part]=ET.tostring(t,encoding='utf-8',xml_declaration=True);files[relpart]=ET.tostring(rr,encoding='utf-8',xml_declaration=True)
with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as z:
 for name,content in files.items():z.writestr(name,content)
rel=Path('outputs/01a24af4-7313-7d73-ad4b-991217d8d4cc/경기정_부품목록_ESP32_전체핀맵.xlsx');before=R/'kicad/support/reports/connectors-before'/rel
old=load_workbook(before);new=load_workbook(path);edits={(s,a):v for s,a,v in json.loads((tmp/'connectors-edits.json').read_text())};checks=[]
def ck(ok,text):
 checks.append({'check':text,'pass':bool(ok)})
 if not ok:print('FAIL',text)
ck(new.sheetnames==old.sheetnames+['커넥터'],'Only new connector sheet appended')
for s in old:
 n=new[s.title]
 for row in s:
  for c in row:
   key=(s.title,c.coordinate);actual=n[c.coordinate]
   ck(actual.value==edits.get(key,c.value),s.title+'!'+c.coordinate+' value preserved/scoped edit')
   ck(copy.copy(c.font)==copy.copy(actual.font) and copy.copy(c.fill)==copy.copy(actual.fill) and copy.copy(c.border)==copy.copy(actual.border) and copy.copy(c.alignment)==copy.copy(actual.alignment) and c.number_format==actual.number_format,s.title+'!'+c.coordinate+' formatting preserved')
 ck(str(s.merged_cells)==str(n.merged_cells),s.title+' merges preserved')
 ck(s.freeze_panes==n.freeze_panes,s.title+' freeze panes preserved')
 ck(set(s.tables)==set(n.tables),s.title+' tables preserved')
 ck([(x.ref,x.displayName) for x in s.tables.values()]==[(x.ref,x.displayName) for x in n.tables.values()],s.title+' table bounds/names preserved')
 for key,val in s.row_dimensions.items():ck(val.height==n.row_dimensions[key].height,s.title+' row '+str(key)+' height')
 for key,val in s.column_dimensions.items():ck(val.width==n.column_dimensions[key].width,s.title+' column '+key+' width')
d=json.loads((R/'kicad/support/reports/connector-pinmap.json').read_text());sh=new['커넥터']
ck([[sh.cell(i+9,j+2).value for j in range(8)] for i in range(9)]==d['summary_rows'],'All 9 connector definitions equal CAD-derived manifest')
ck([[str(sh.cell(i+24,j+2).value) for j in range(3)] for i in range(41)]==[r[:3] for r in d['pin_rows']],'All 41 connector pin rows equal current netlist')
for cell,url in [('F43','https://www.jst.com/wp-content/uploads/2025/06/eGH.pdf'),('F45','https://media.digikey.com/PDF/Data%20Sheets/Hirose%20PDFs/DM3D-SF.pdf')]:ck(sh[cell].hyperlink and sh[cell].hyperlink.target==url,cell+' native manufacturer link')
ck(not any(c.data_type=='e' for s in new for row in s for c in row),'No saved Excel error values')
result={'status':'PASS' if all(c['pass'] for c in checks) else 'FAIL','passed':sum(c['pass'] for c in checks),'total':len(checks),'changed_existing_cells':list(map(list,edits)),'added_sheet':'커넥터','connector_count':9,'pin_count':41,'checks':checks}
(R/'kicad/support/reports/connectors-workbook-verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(result['status'],result['passed'],'/',result['total'])
if result['status']!='PASS':raise SystemExit(1)
(R/rel).write_bytes(path.read_bytes())
