#!/usr/bin/env python3
"""Transplant artifact-authored antenna cells; preserve all unrelated XLSX XML."""
from pathlib import Path
import zipfile,xml.etree.ElementTree as E,json,copy,hashlib
K=Path(__file__).resolve().parents[2];R=K.parent
TMP=Path('/private/tmp/sailing-th258l15-workbooks')
OUT=R/'outputs/01a24af4-7313-7d73-ad4b-991217d8d4cc'
S='http://schemas.openxmlformats.org/spreadsheetml/2006/main';REL='http://schemas.openxmlformats.org/package/2006/relationships';RID='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
E.register_namespace('',S);E.register_namespace('r',RID);ns={'s':S}
def sheets(z):
 rel={x.get('Id'):x.get('Target').lstrip('/') for x in E.fromstring(z['xl/_rels/workbook.xml.rels'])}
 return {x.get('name'):('xl/'+rel[x.get('{'+RID+'}id')] if not rel[x.get('{'+RID+'}id')].startswith('xl/') else rel[x.get('{'+RID+'}id')]) for x in E.fromstring(z['xl/workbook.xml']).find('s:sheets',ns)}
def strings(z):return [''.join(t.itertext()) for t in E.fromstring(z.get('xl/sharedStrings.xml',b'<sst/>'))]
reports=[]
for record in json.loads((TMP/'edits.json').read_text()):
 p=OUT/record['file']
 with zipfile.ZipFile(p) as z:orig={x:z.read(x) for x in z.namelist()}
 with zipfile.ZipFile(TMP/f"updated-{record['index']}.xlsx") as z:edited={x:z.read(x) for x in z.namelist()}
 contents=dict(orig);mapping=sheets(orig);editedmap=sheets(edited);ss=strings(edited);cache={}
 for name,address,value in record['edits']:
  target=mapping[name];a=cache.setdefault(target,E.fromstring(orig[target]));b=E.fromstring(edited[editedmap[name]])
  old=a.find(f'.//s:c[@r="{address}"]',ns);new=b.find(f'.//s:c[@r="{address}"]',ns);assert old is not None and new is not None
  style=old.get('s');node=copy.deepcopy(new)
  if style is not None:node.set('s',style)
  if node.get('t')=='s':
   text=ss[int(node.find('s:v',ns).text)];node.remove(node.find('s:v',ns));node.set('t','inlineStr');E.SubElement(E.SubElement(node,'{'+S+'}is'),'{'+S+'}t').text=text
  row=a.find(f'.//s:row[@r="{int("".join(c for c in address if c.isdigit()))}"]',ns);ix=list(row).index(old);row.remove(old);row.insert(ix,node)
 for target,tree in cache.items():
  row=tree.find(f'.//s:row[@r="{record["row"]}"]',ns)
  if row is not None:row.set('ht',str(record['height']));row.set('customHeight','1')
  contents[target]=E.tostring(tree,encoding='utf-8',xml_declaration=True)
 if record['hyperlinks']:
  target=mapping['GNSS PL'];tree=cache[target];rp=str(Path(target).parent/'_rels'/(Path(target).name+'.rels'));rels=E.fromstring(orig[rp])
  for address,url in record['hyperlinks'].items():
   link=tree.find(f'.//s:hyperlink[@ref="{address}"]',ns);assert link is not None
   rid=link.get('{'+RID+'}id');node=next(x for x in rels if x.get('Id')==rid);node.set('Target',url)
  contents[rp]=E.tostring(rels,encoding='utf-8',xml_declaration=True)
 changed=[x for x in contents if contents[x]!=orig[x]]
 assert all(x in cache or x.endswith('.xml.rels') for x in changed)
 # Formula text/count and all other cells must be identical.
 edits={(name,a) for name,a,_ in record['edits']}
 for name,target in mapping.items():
  old=E.fromstring(orig[target]);new=E.fromstring(contents[target]);oc={c.get('r'):E.tostring(c) for c in old.findall('.//s:sheetData/s:row/s:c',ns)};nc={c.get('r'):E.tostring(c) for c in new.findall('.//s:sheetData/s:row/s:c',ns)}
  assert oc.keys()==nc.keys()
  assert all(oc[a]==nc[a] for a in oc if (name,a) not in edits),(name,'Unrelated cell mutation')
  assert [E.tostring(f) for f in old.findall('.//s:f',ns)]==[E.tostring(f) for f in new.findall('.//s:f',ns)]
 with zipfile.ZipFile(p,'w',zipfile.ZIP_DEFLATED) as z:
  for n,data in contents.items():z.writestr(n,data)
 reports.append({'file':record['file'],'cells':len(edits),'changed_zip_members':changed,'all_other_cells_formulas_and_sheets':'unchanged','native_hyperlinks':sum(len(E.fromstring(v).findall('.//s:hyperlink',ns)) for n,v in contents.items() if n.startswith('xl/worksheets/sheet') and n.endswith('.xml')),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
(K/'support/reports/antenna-th258l15-workbooks.json').write_text(json.dumps(reports,ensure_ascii=False,indent=2)+'\n');print(json.dumps(reports,ensure_ascii=False,indent=2))
