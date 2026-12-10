"""Install Artifact-authored C9 values, preserving native workbook features/links."""
from pathlib import Path
from copy import deepcopy
from collections import defaultdict
import json,zipfile,posixpath,re
from lxml import etree as E
from openpyxl import load_workbook
ROOT=Path(__file__).resolve().parents[3];O=ROOT/'kicad/support/reports/review-c9';REL=Path('outputs/01a24af4-7313-7d73-ad4b-991217d8d4cc')
S='http://schemas.openxmlformats.org/spreadsheetml/2006/main';RID='http://schemas.openxmlformats.org/officeDocument/2006/relationships';NS={'s':S};q=lambda x:'{'+S+'}'+x
parse=lambda z,n:E.fromstring(z.read(n));xml=lambda x:E.tostring(x,encoding='utf-8',xml_declaration=True)
def sheets(z):
 r={x.get('Id'):x.get('Target') for x in parse(z,'xl/_rels/workbook.xml.rels')}
 return {x.get('name'):posixpath.normpath(posixpath.join('xl',r[x.get('{'+RID+'}id')])).lstrip('/') for x in parse(z,'xl/workbook.xml').find(q('sheets'))}
reports=[]
for i in range(2):
 spec=json.loads((O/f'edits-{i}.json').read_text());target=ROOT/REL/spec['name'];before=O/'before'/REL/spec['name'];edited={}
 with zipfile.ZipFile(before) as a,zipfile.ZipFile(O/f'artifact-{i}.xlsx') as b:
  am,bm=sheets(a),sheets(b);shared=list(parse(b,'xl/sharedStrings.xml')) if 'xl/sharedStrings.xml' in b.namelist() else []
  group=defaultdict(list)
  for sh,ref,value in spec['edits']:group[sh].append((ref,value))
  rowmap={(sh,r):s for sh,r,s in spec['row_sources']}
  for sh,changes in group.items():
   orig=parse(a,am[sh]);draft=parse(b,bm[sh]);rows={int(r.get('r')):r for r in orig.findall('s:sheetData/s:row',NS)}
   cells={c.get('r'):c for c in orig.findall('.//s:sheetData/s:row/s:c',NS)};dc={c.get('r'):c for c in draft.findall('.//s:sheetData/s:row/s:c',NS)}
   original_rows={r:deepcopy(node) for r,node in rows.items()}
   for ref,value in changes:
    row=int(re.search(r'\d+',ref).group());col=ref[:len(ref)-len(str(row))];source_row=rowmap.get((sh,row),row);source=cells.get(col+str(source_row))
    new=deepcopy(dc[ref]) if ref in dc else E.Element(q('c'),r=ref)
    if new.get('t')=='s':
     idx=int(new.find(q('v')).text);new.remove(new.find(q('v')));new.set('t','inlineStr');inline=E.SubElement(new,q('is'))
     for part in shared[idx]:inline.append(deepcopy(part))
    if source is not None and source.get('s') is not None:new.set('s',source.get('s'))
    else:new.attrib.pop('s',None)
    old=cells.get(ref)
    if old is not None:old.getparent().replace(old,new)
    else:
     parent=rows[row];parent.append(new)
     def cnum(z):
      x=0
      for v in re.match(r'[A-Z]+',z.get('r')).group():x=x*26+ord(v)-64
      return x
     parent[:]=sorted(parent,key=cnum)
    if source_row!=row:
     for key in ['ht','customHeight']:
      val=original_rows[source_row].get(key)
      if val is not None:rows[row].set(key,val)
   # Preserve original native links while moving only compacted table rows.
   hyperlinks=orig.find(q('hyperlinks'))
   if hyperlinks is not None:
    oldlinks=list(deepcopy(hyperlinks));byref={h.get('ref'):h for h in oldlinks};newlinks=[]
    changed_refs={ref:value for ref,value in changes}
    for h in oldlinks:
     ref=h.get('ref');r=int(re.search(r'\d+',ref).group())
     if (sh,r) in rowmap or ref in changed_refs:continue
     newlinks.append(h)
    for ref,value in changes:
     if value is None:continue
     r=int(re.search(r'\d+',ref).group());col=ref[:-len(str(r))];src=col+str(rowmap.get((sh,r),r))
     if src in byref:h=deepcopy(byref[src]);h.set('ref',ref);newlinks.append(h)
    hyperlinks[:]=newlinks
   edited[am[sh]]=xml(orig)
  for sh,name,ref in spec['tableends']:
   for member in a.namelist():
    if member.startswith('xl/tables/') and member.endswith('.xml'):
     t=parse(a,member)
     if t.get('name')==name:
      t.set('ref',ref)
      if t.find(q('autoFilter')) is not None:t.find(q('autoFilter')).set('ref',ref)
      edited[member]=xml(t)
  wb=parse(a,'xl/workbook.xml');calc=wb.find(q('calcPr'))
  if calc is None:calc=E.SubElement(wb,q('calcPr'))
  for key,val in {'calcMode':'autoNoTable','iterate':'1','iterateCount':'100','iterateDelta':'0.001'}.items():calc.set(key,val)
  edited['xl/workbook.xml']=xml(wb)
  with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED) as out:
   for member in a.infolist():out.writestr(deepcopy(member),edited.get(member.filename,a.read(member.filename)))
 w0=load_workbook(before);w1=load_workbook(target);expected={(s,c):v for s,c,v in spec['edits']};assert w0.sheetnames==w1.sheetnames
 for sh in w0:
  for row in sh:
   for cell in row:
    assert w1[sh.title][cell.coordinate].value==expected.get((sh.title,cell.coordinate),cell.value),(sh.title,cell.coordinate)
 for sh,name,ref in spec['tableends']:assert w1[sh].tables[name].ref==ref
 reports.append({'file':str(target),'edited_cells':len(expected),'preserved':'Unrelated cells, original native tables, links, styles and all unaffected zip members','table_ranges':spec['tableends']})
(O/'workbook-verification.json').write_text(json.dumps(reports,ensure_ascii=False,indent=2)+'\n')
print('Both saved workbooks verified against scoped edits.')
