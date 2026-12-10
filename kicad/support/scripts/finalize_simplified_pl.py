"""Install the 8-column Artifact draft while retaining unrelated native features."""
from pathlib import Path
# Reuse the validated style/typed-cell preservation helpers only, without its writer.
helper=Path(__file__).with_name('finalize_compact_pl_workbook.py').read_text().split('meta=json.loads')[0]
exec(helper.replace('pl-row-cleanup-20261208','pl-columns-20261208'),globals())
meta=json.loads((R/'cells.json').read_text());edits={'xl/styles.xml':xml(sa)};checks=[]
def replace_element(parent,tag,value):
 old=parent.find(q(tag))
 if old is not None:
  if value is None:parent.remove(old)
  else:parent.replace(old,deepcopy(value))
 elif value is not None:
  if tag=='mergeCells':parent.insert(list(parent).index(parent.find(q('sheetData')))+1,deepcopy(value))
  else:raise ValueError('Missing original element '+tag)
for name,idx,end in [('구매 검토',1,46),('메인 PL',2,85),('GNSS PL',3,26)]:
 path=f'xl/worksheets/sheet{idx}.xml';orig=parse(A,path);draft=parse(B,path)
 if idx==1:
  ds={int(row.get('r')):row for row in draft.find(q('sheetData'))};out=orig.find(q('sheetData'))
  for row in list(out):
   nr=int(row.get('r'))
   if 6<=nr<=18 or nr in [21,29,34]:
    new=deepcopy(ds[nr]);new[:]=[convert(c) for c in ds[nr]];out.replace(row,new)
  replace_element(orig,'mergeCells',draft.find(q('mergeCells')))
 else:
  out=deepcopy(draft.find(q('sheetData')))
  for row in list(out):
   if int(row.get('r'))>end:out.remove(row);continue
   row[:]=[convert(c) for c in row if col(c.get('r'))<=9]
  replace_element(orig,'sheetData',out)
  cols=deepcopy(draft.find(q('cols')))
  for c in list(cols):
   if int(c.get('min'))>9:cols.remove(c)
   elif int(c.get('max'))>9:c.set('max','9')
  replace_element(orig,'cols',cols)
  for tag in ['sheetViews','mergeCells']:replace_element(orig,tag,draft.find(q(tag)))
  orig.find(q('dimension')).set('ref',f'A1:I{end}')
  relpath=f'xl/worksheets/_rels/sheet{idx}.xml.rels';rels=parse(A,relpath);hls=orig.find(q('hyperlinks'));hls[:]=[]
  for rel in list(rels):
   if rel.get('Type')==RID+'/hyperlink':rels.remove(rel)
  ridmax=max([0,*[int(re.search(r'\d+$',r.get('Id')).group()) for r in rels]])
  for link in meta['links']:
   if link['sheet']!=name:continue
   ridmax+=1;rid=f'rId{ridmax}';E.SubElement(rels,'{'+REL+'}Relationship',Id=rid,Type=RID+'/hyperlink',Target=link['url'],TargetMode='External');E.SubElement(hls,q('hyperlink'),ref=link['cell'],attrib={'{'+RID+'}id':rid})
  for part in orig.findall('s:tableParts/s:tablePart',NS):
   rid=part.get('{'+RID+'}id');target=next(r.get('Target') for r in rels if r.get('Id')==rid);tp=posixpath.normpath(posixpath.join(posixpath.dirname(path),target)).lstrip('/');table=parse(A,tp)
   table.set('ref',f'B10:I{end}');table.find(q('autoFilter')).set('ref',f'B10:I{end}');tc=table.find(q('tableColumns'));tc[:]=[]
   for i,h in enumerate(meta['headers'],1):E.SubElement(tc,q('tableColumn'),id=str(i),name=h)
   tc.set('count','8');edits[tp]=xml(table)
  edits[relpath]=xml(rels);checks.append({'sheet':name,'columns':8,'rows':end-10,'table':f'B10:I{end}','hyperlinks':len(hls)})
 edits[path]=xml(orig)
with zipfile.ZipFile(OUT,'w',zipfile.ZIP_DEFLATED) as z:
 for item in A.infolist():z.writestr(deepcopy(item),edits.get(item.filename,A.read(item.filename)))
C=zipfile.ZipFile(OUT)
assert all(A.read(n)==C.read(n) for n in A.namelist() if n not in edits)
for name,idx in [('메인 PL',2),('GNSS PL',3)]:
 sh=parse(C,f'xl/worksheets/sheet{idx}.xml');cells={c.get('r'):c for c in sh.findall('.//s:sheetData/s:row/s:c',NS)}
 assert max(map(col,cells))==9
 for n,row in enumerate(meta['rows'][name],11):
  for column,index in [('E',3),('H',6)]:
   c=cells.get(f'{column}{n}');v=None if c is None or c.find(q('v')) is None else float(c.find(q('v')).text)
   assert v==row[index] and (c is None or c.get('t') not in ['s','inlineStr']),(name,n,column,v,row[index])
report={'date':'2026-12-08','xlsx_sha256':hashlib.sha256(OUT.read_bytes()).hexdigest(),'sheets':checks,'quantity_and_stock':'numeric, reconciled','unrelated_two_sheets':'byte-preserved including links','changed_zip_members':sorted(edits),'quantity_definition':'All purchase positions per board, including optional positions; mounting conditions retain current and optional counts. Nonpurchase=0.','hyperlinks':sum(len(parse(C,n).findall('s:hyperlinks/s:hyperlink',NS)) for n in C.namelist() if re.match(r'xl/worksheets/sheet\d+\.xml$',n))}
(R/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print(json.dumps(report,ensure_ascii=False,indent=2))
