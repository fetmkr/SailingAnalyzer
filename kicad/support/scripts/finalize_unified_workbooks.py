from pathlib import Path
import json,zipfile,posixpath,copy,xml.etree.ElementTree as E
K=Path(__file__).resolve().parents[2];O=K/'support/reports/unified-staging';B=K/'support/reports/unified-before'
S='http://schemas.openxmlformats.org/spreadsheetml/2006/main';R='http://schemas.openxmlformats.org/package/2006/relationships';I='http://schemas.openxmlformats.org/officeDocument/2006/relationships';ns={'s':S};q=lambda x:'{'+S+'}'+x
for draft,old in [('통합_PL.xlsx','경기정_메인_GNSS_PL.xlsx'),('부품목록_핀맵.xlsx','경기정_부품목록_ESP32_전체핀맵.xlsx')]:
 def sheets(z):
  rr={r.get('Id'):posixpath.normpath(posixpath.join('xl',r.get('Target'))).lstrip('/') for r in E.fromstring(z.read('xl/_rels/workbook.xml.rels'))};return {s.get('name'):rr[s.get('{'+I+'}id')] for s in E.fromstring(z.read('xl/workbook.xml')).find(q('sheets'))}
 oz=zipfile.ZipFile(B/old);z=zipfile.ZipFile(O/draft);oldnames=sheets(oz);names=sheets(z);edit={};num=0
 for name,path in names.items():
  sheet=E.fromstring(z.read(path));rp=posixpath.join(posixpath.dirname(path),'_rels',posixpath.basename(path)+'.rels');rels=E.fromstring(z.read(rp)) if rp in z.namelist() else E.Element('{'+R+'}Relationships');h=sheet.find(q('hyperlinks'))
  if h is not None:sheet.remove(h)
  for rel in list(rels):
   if rel.get('Type')==I+'/hyperlink':rels.remove(rel)
  links=[]
  if name=='통합 PL':links=[{'ref':x['cell'],'url':x['url']} for x in json.loads((O/'pl-links.json').read_text())]
  elif name in oldnames:
   op=oldnames[name];oldsh=E.fromstring(oz.read(op));orp=posixpath.join(posixpath.dirname(op),'_rels',posixpath.basename(op)+'.rels');ors={r.get('Id'):r.get('Target') for r in E.fromstring(oz.read(orp))} if orp in oz.namelist() else {}
   for l in oldsh.findall('s:hyperlinks/s:hyperlink',ns):
    ref=l.get('ref');url=ors.get(l.get('{'+I+'}id'));loc=l.get('location')
    if name=='외장과 하네스' and (ref.endswith('8') or ref.endswith('21')):continue
    if name=='부품 목록' and ref in ['C11','G11','C27','G27']:continue
    if name=='커넥터' and any(ref.endswith(str(r)) for r in [16,48,49,50,51,52,53,80]):continue
    if loc:loc=loc.replace('메인 PL','통합 PL') if draft=='통합_PL.xlsx' else loc
    if loc and 'GNSS PL' in loc:loc="'통합 PL'!B2"
    links.append({'ref':ref,'url':url,'location':loc})
  if name=='외장과 하네스':
   links += [{'ref':'H8','url':'https://www.digikey.kr/en/products?keywords=GHR-04V-S'}, {'ref':'I8','url':'https://www.jst.com/wp-content/uploads/2025/06/eGH.pdf'}]
  if links:
   h=E.Element(q('hyperlinks'))
   # hyperlinks precede print/page/drawing/table elements per OOXML order.
   after={'printOptions','pageMargins','pageSetup','headerFooter','rowBreaks','colBreaks','customProperties','cellWatches','ignoredErrors','smartTags','drawing','legacyDrawing','legacyDrawingHF','picture','oleObjects','controls','webPublishItems','tableParts','extLst'}
   ix=next((i for i,c in enumerate(sheet) if c.tag.split('}')[-1] in after),len(sheet));sheet.insert(ix,h)
   for i,l in enumerate(links):
    attrs={'ref':l['ref']}
    if l['url']:
     rid='unifiedLink'+str(i);E.SubElement(rels,'{'+R+'}Relationship',{'Id':rid,'Type':I+'/hyperlink','Target':l['url'],'TargetMode':'External'});attrs['{'+I+'}id']=rid
    elif l['location']:attrs['location']=l['location']
    else:continue
    E.SubElement(h,q('hyperlink'),attrs);num+=1
  edit[path]=E.tostring(sheet,encoding='utf-8',xml_declaration=True);edit[rp]=E.tostring(rels,encoding='utf-8',xml_declaration=True)
 tmp=O/(draft+'.tmp')
 with zipfile.ZipFile(tmp,'w',zipfile.ZIP_DEFLATED) as out:
  for item in z.infolist():out.writestr(item,edit.pop(item.filename,z.read(item.filename)))
  for n,v in edit.items():out.writestr(n,v)
 z.close();tmp.replace(O/draft);print(draft,'native links',num)
