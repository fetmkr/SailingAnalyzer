"""Preserve the original XLSX while grafting Artifact-authored JLC columns."""
from pathlib import Path
from copy import deepcopy
from lxml import etree as E
import json,zipfile,posixpath,hashlib,re
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'kicad/support/reports/jlc-stock-20261208'
OUT=ROOT/'outputs/01a24af4-7313-7d73-ad4b-991217d8d4cc/경기정_메인_GNSS_PL.xlsx'
A=zipfile.ZipFile(R/'before.xlsx');B=zipfile.ZipFile(R/'artifact-draft.xlsx')
S='http://schemas.openxmlformats.org/spreadsheetml/2006/main';REL='http://schemas.openxmlformats.org/package/2006/relationships';RID='http://schemas.openxmlformats.org/officeDocument/2006/relationships';NS={'s':S}
def q(t):return '{'+S+'}'+t
def parse(z,n):return E.fromstring(z.read(n))
def xml(x):return E.tostring(x,encoding='utf-8',xml_declaration=True)
def sig(x):return (x.tag,tuple(sorted(x.attrib.items())),x.text or '',tuple(sig(y) for y in x))
def col(ref):
 n=0
 for c in re.match('[A-Z]+',ref)[0]:n=n*26+ord(c)-64
 return n
def intern(collection,item):
 key=sig(item)
 for i,v in enumerate(collection):
  if sig(v)==key:return i
 collection.append(item);collection.set('count',str(len(collection)));return len(collection)-1

stylesA=parse(A,'xl/styles.xml');stylesB=parse(B,'xl/styles.xml');maps={}
for tag in ['fonts','fills','borders']:
 dst=stylesA.find(q(tag));maps[tag]={i:intern(dst,deepcopy(v)) for i,v in enumerate(stylesB.find(q(tag)))}
dst=stylesA.find(q('numFmts'));nf={int(v.get('numFmtId')):v.get('formatCode') for v in dst};numMap={}
for v in stylesB.find(q('numFmts')):
 code=v.get('formatCode');existing=next((i for i,c in nf.items() if c==code),None)
 if existing is None:
  existing=max([163,*nf])+1;nf[existing]=code;item=deepcopy(v);item.set('numFmtId',str(existing));dst.append(item)
 numMap[int(v.get('numFmtId'))]=existing
dst.set('count',str(len(dst)))
for tag in ['cellStyleXfs','cellXfs']:
 dst=stylesA.find(q(tag));maps[tag]={}
 for i,v in enumerate(stylesB.find(q(tag))):
  item=deepcopy(v)
  for attr,typ in [('fontId','fonts'),('fillId','fills'),('borderId','borders')]:
   if attr in item.attrib:item.set(attr,str(maps[typ][int(item.get(attr))]))
  if 'numFmtId' in item.attrib:item.set('numFmtId',str(numMap.get(int(item.get('numFmtId')),int(item.get('numFmtId')))))
  if tag=='cellXfs' and 'xfId' in item.attrib:item.set('xfId',str(maps['cellStyleXfs'][int(item.get('xfId'))]))
  maps[tag][i]=intern(dst,item)

shared=[]
if 'xl/sharedStrings.xml' in B.namelist():shared=list(parse(B,'xl/sharedStrings.xml'))
meta=json.loads((R/'new-cells.json').read_text());edits={'xl/styles.xml':xml(stylesA)};results=[]
for sheetName,idx,end in [('메인 PL',2,112),('GNSS PL',3,26)]:
 path=f'xl/worksheets/sheet{idx}.xml';orig=parse(A,path);draft=parse(B,path)
 data=orig.find(q('sheetData'));rows={int(r.get('r')):r for r in data};oldcells={c.get('r'):sig(c) for c in data.iter(q('c'))}
 newcount=0
 for dr in draft.find(q('sheetData')):
  nr=int(dr.get('r'));added=[deepcopy(c) for c in dr if col(c.get('r'))>=26]
  if not added:continue
  row=rows.get(nr)
  if row is None:row=E.SubElement(data,q('row'),r=str(nr));rows[nr]=row
  for c in added:
   if c.get('t')=='s':
    v=int(c.find(q('v')).text);c.remove(c.find(q('v')));c.set('t','inlineStr');inline=E.SubElement(c,q('is'))
    for part in shared[v]:inline.append(deepcopy(part))
   if c.get('s') is not None:c.set('s',str(maps['cellXfs'][int(c.get('s'))]))
   row.append(c);newcount+=1
  row[:]=sorted(row,key=lambda c:col(c.get('r')))
 data[:]=sorted(data,key=lambda r:int(r.get('r')))
 dimension=orig.find(q('dimension'))
 if dimension is None:
  dimension=E.Element(q('dimension'));orig.insert(1 if orig.find(q('sheetPr')) is not None else 0,dimension)
 dimension.set('ref',f'A1:AI{end}')
 dst=orig.find(q('cols'))
 for c in draft.find(q('cols')):
  if int(c.get('max'))>=26:
   n=deepcopy(c);n.set('min',str(max(26,int(c.get('min')))));dst.append(n)
 merges=orig.find(q('mergeCells'))
 if merges is None:
  merges=E.Element(q('mergeCells'));orig.insert(list(orig).index(data)+1,merges)
 for m in draft.findall('s:mergeCells/s:mergeCell',NS):
  if col(m.get('ref').split(':')[0])>=26:merges.append(deepcopy(m))
 merges.set('count',str(len(merges)))
 relpath=f'xl/worksheets/_rels/sheet{idx}.xml.rels';rels=parse(A,relpath)
 ridmax=max([0,*[int(re.search(r'\d+$',x.get('Id')).group()) for x in rels]])
 hls=orig.find(q('hyperlinks'));oldlinks=len(hls)
 for link in meta['links']:
  if link['sheet']!=sheetName:continue
  ridmax+=1;rid=f'rId{ridmax}';E.SubElement(rels,'{'+REL+'}Relationship',Id=rid,Type=RID+'/hyperlink',Target=link['url'],TargetMode='External');E.SubElement(hls,q('hyperlink'),ref=link['cell'],attrib={'{'+RID+'}id':rid})
 # Extend the original native table and its filter; old columns and formula refs survive.
 for part in orig.findall('s:tableParts/s:tablePart',NS):
  rid=part.get('{'+RID+'}id');target=next(x.get('Target') for x in rels if x.get('Id')==rid);tp=posixpath.normpath(posixpath.join(posixpath.dirname(path),target)).lstrip('/');table=parse(A,tp)
  table.set('ref',f'B10:AI{end}');table.find(q('autoFilter')).set('ref',f'B10:AI{end}');columns=table.find(q('tableColumns'));cid=max(int(c.get('id')) for c in columns)
  for title in meta['headers']:cid+=1;E.SubElement(columns,q('tableColumn'),id=str(cid),name=title)
  columns.set('count',str(len(columns)));edits[tp]=xml(table)
 # Validate all original cells, formulas, style references and row heights.
 current={c.get('r'):sig(c) for c in data.iter(q('c'))}
 assert all(current[k]==v for k,v in oldcells.items()),'Original cell changed'
 for r in parse(A,path).find(q('sheetData')):assert rows[int(r.get('r'))].attrib==r.attrib,'Original row height/style changed'
 edits[path]=xml(orig);edits[relpath]=xml(rels);results.append({'sheet':sheetName,'rows':end-10,'new_cells':newcount,'previous_cells_formulas_styles_row_heights':'unchanged','old_hyperlinks':oldlinks,'added_hyperlinks':len(hls)-oldlinks,'native_table':'B10:AI'+str(end)})

with zipfile.ZipFile(OUT,'w',zipfile.ZIP_DEFLATED) as z:
 for item in A.infolist():z.writestr(deepcopy(item),edits.get(item.filename,A.read(item.filename)))
C=zipfile.ZipFile(OUT)
assert all(C.read(n)==A.read(n) for n in A.namelist() if n not in edits),'Unrelated ZIP member changed'
# Verify numeric stock is never a string; missing MPN is a blank, not zero.
for name,idx in [('메인 PL',2),('GNSS PL',3)]:
 sh=parse(C,f'xl/worksheets/sheet{idx}.xml');cells={c.get('r'):c for c in sh.findall('.//s:sheetData/s:row/s:c',NS)}
 for i,values in enumerate(meta['rows'][name],11):
  c=cells.get(f'AB{i}');v=None if c is None or c.find(q('v')) is None else float(c.find(q('v')).text)
  assert v==values[2],(name,i,v,values[2]);assert c is None or c.get('t') not in ('s','inlineStr')
report={'date':'2026-12-08','file':str(OUT.relative_to(ROOT)),'sha256':hashlib.sha256(OUT.read_bytes()).hexdigest(),'sheets':results,'changed_zip_members':sorted(edits),'other_sheets_and_formulas':'byte-preserved','known_stock_quantities':'numeric including true zero','unknown_stock_quantities':'blank','native_hyperlinks':sum(len(parse(C,n).findall('s:hyperlinks/s:hyperlink',NS)) for n in C.namelist() if re.match(r'xl/worksheets/sheet\d+\.xml$',n))}
(R/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print(json.dumps(report,ensure_ascii=False,indent=2))
