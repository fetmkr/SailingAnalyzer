"""Preserve workbook features while installing Artifact-authored compact PL rows."""
from pathlib import Path
from copy import deepcopy
from lxml import etree as E
import json,zipfile,posixpath,re,hashlib
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'kicad/support/reports/pl-row-cleanup-20261208'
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
def intern(dst,x):
 for i,v in enumerate(dst):
  if sig(v)==sig(x):return i
 dst.append(x);dst.set('count',str(len(dst)));return len(dst)-1
sa=parse(A,'xl/styles.xml');sb=parse(B,'xl/styles.xml');maps={}
for tag in ['fonts','fills','borders']:maps[tag]={i:intern(sa.find(q(tag)),deepcopy(v)) for i,v in enumerate(sb.find(q(tag)))}
nf=sa.find(q('numFmts'));num={int(v.get('numFmtId')):v.get('formatCode') for v in nf};nm={}
for v in sb.find(q('numFmts')):
 code=v.get('formatCode');idx=next((i for i,c in num.items() if c==code),None)
 if idx is None:
  idx=max([163,*num])+1;num[idx]=code;item=deepcopy(v);item.set('numFmtId',str(idx));nf.append(item)
 nm[int(v.get('numFmtId'))]=idx
nf.set('count',str(len(nf)))
for tag in ['cellStyleXfs','cellXfs']:
 maps[tag]={};dst=sa.find(q(tag))
 for i,v in enumerate(sb.find(q(tag))):
  item=deepcopy(v)
  for attr,typ in [('fontId','fonts'),('fillId','fills'),('borderId','borders')]:
   if attr in item.attrib:item.set(attr,str(maps[typ][int(item.get(attr))]))
  if 'numFmtId' in item.attrib:item.set('numFmtId',str(nm.get(int(item.get('numFmtId')),int(item.get('numFmtId')))))
  if tag=='cellXfs' and 'xfId' in item.attrib:item.set('xfId',str(maps['cellStyleXfs'][int(item.get('xfId'))]))
  maps[tag][i]=intern(dst,item)
shared=list(parse(B,'xl/sharedStrings.xml')) if 'xl/sharedStrings.xml' in B.namelist() else []
def convert(c):
 c=deepcopy(c)
 if c.get('t')=='s':
  idx=int(c.find(q('v')).text);c.remove(c.find(q('v')));c.set('t','inlineStr');inline=E.SubElement(c,q('is'))
  for part in shared[idx]:inline.append(deepcopy(part))
 if c.get('s') is not None:c.set('s',str(maps['cellXfs'][int(c.get('s'))]))
 return c
meta=json.loads((R/'new-cells.json').read_text());edits={'xl/styles.xml':xml(sa)};checks=[]
for name,idx,end in [('구매 검토',1,0),('메인 PL',2,85),('GNSS PL',3,26)]:
 path=f'xl/worksheets/sheet{idx}.xml';orig=parse(A,path);draft=parse(B,path);data=orig.find(q('sheetData'));drs={int(r.get('r')):r for r in draft.find(q('sheetData'))}
 touched=['B5','C12','D12','E12','F12','G12'] if idx==1 else ['B5','B7','I10']
 for row in list(data):
  nr=int(row.get('r'));dr=drs.get(nr)
  if idx>1 and nr>10:
   if nr>end:data.remove(row);continue
   for c in list(row):
    if col(c.get('r'))>=2:row.remove(c)
   for c in dr:
    if col(c.get('r'))>=2:row.append(convert(c))
   for attr in ['ht','customHeight']:
    if attr in dr.attrib:row.set(attr,dr.get(attr))
  else:
   for c in list(row):
    if c.get('r') in touched:
     dc=next(x for x in dr if x.get('r')==c.get('r'));row.replace(c,convert(dc))
  row[:]=sorted(row,key=lambda c:col(c.get('r')))
 if idx>1:
  orig.find(q('dimension')).set('ref',f'A1:AI{end}')
  relpath=f'xl/worksheets/_rels/sheet{idx}.xml.rels';rels=parse(A,relpath);hls=orig.find(q('hyperlinks'))
  removed=set()
  for hl in list(hls):
   if int(re.search(r'\d+',hl.get('ref')).group())>=11:removed.add(hl.get('{'+RID+'}id'));hls.remove(hl)
  for rel in list(rels):
   if rel.get('Id') in removed:rels.remove(rel)
  ridmax=max([0,*[int(re.search(r'\d+$',r.get('Id')).group()) for r in rels]])
  for link in meta['links']:
   if link['sheet']!=name:continue
   ridmax+=1;rid=f'rId{ridmax}';E.SubElement(rels,'{'+REL+'}Relationship',Id=rid,Type=RID+'/hyperlink',Target=link['url'],TargetMode='External');E.SubElement(hls,q('hyperlink'),ref=link['cell'],attrib={'{'+RID+'}id':rid})
  for part in orig.findall('s:tableParts/s:tablePart',NS):
   rid=part.get('{'+RID+'}id');target=next(r.get('Target') for r in rels if r.get('Id')==rid);tp=posixpath.normpath(posixpath.join(posixpath.dirname(path),target)).lstrip('/');table=parse(A,tp)
   table.set('ref',f'B10:AI{end}');table.find(q('autoFilter')).set('ref',f'B10:AI{end}');table.find(q('tableColumns'))[7].set('name','CAD 품번 / 값');edits[tp]=xml(table)
  edits[relpath]=xml(rels);checks.append({'sheet':name,'rows':end-10,'table_range':f'B10:AI{end}','links':len(hls)})
 edits[path]=xml(orig)
with zipfile.ZipFile(OUT,'w',zipfile.ZIP_DEFLATED) as z:
 for item in A.infolist():z.writestr(deepcopy(item),edits.get(item.filename,A.read(item.filename)))
C=zipfile.ZipFile(OUT)
assert all(A.read(n)==C.read(n) for n in A.namelist() if n not in edits)
for name,idx in [('메인 PL',2),('GNSS PL',3)]:
 sh=parse(C,f'xl/worksheets/sheet{idx}.xml');cells={c.get('r'):c for c in sh.findall('.//s:sheetData/s:row/s:c',NS)}
 for i,row in enumerate(meta['rows'][name],11):
  c=cells.get(f'AB{i}');v=None if c is None or c.find(q('v')) is None else float(c.find(q('v')).text)
  assert v==row[26],(name,i,v,row[26]);assert c is None or c.get('t') not in ['s','inlineStr']
report={'date':'2026-12-08','xlsx_sha256':hashlib.sha256(OUT.read_bytes()).hexdigest(),'sheets':checks,'stock_values':'numeric snapshot preserved; unknown remains blank','unchanged_zip_members':'byte-preserved','changed_zip_members':sorted(edits),'reference_coverage':json.loads((R/'summary.json').read_text()),'hyperlinks':sum(len(parse(C,n).findall('s:hyperlinks/s:hyperlink',NS)) for n in C.namelist() if re.match(r'xl/worksheets/sheet\d+\.xml$',n))}
(R/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print(json.dumps(report,ensure_ascii=False,indent=2))
