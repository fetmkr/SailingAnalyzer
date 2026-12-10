"""Install Artifact-authored cells while preserving unrelated workbook features."""
from pathlib import Path
from copy import deepcopy
from collections import defaultdict
import json, zipfile, posixpath, hashlib
from lxml import etree as E
from openpyxl import load_workbook

ROOT=Path(__file__).resolve().parents[3]
R=ROOT/'kicad/support/reports/eink-8pin'
REL=Path('outputs/01a24af4-7313-7d73-ad4b-991217d8d4cc')
S='http://schemas.openxmlformats.org/spreadsheetml/2006/main'
RID='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
NS={'s':S}
q=lambda x:'{'+S+'}'+x
parse=lambda z,n:E.fromstring(z.read(n))
xml=lambda x:E.tostring(x,encoding='utf-8',xml_declaration=True)

def sheets(z):
    wb=parse(z,'xl/workbook.xml')
    rels={r.get('Id'):r.get('Target') for r in parse(z,'xl/_rels/workbook.xml.rels')}
    return {s.get('name'):posixpath.normpath(posixpath.join('xl',rels[s.get('{'+RID+'}id')])).lstrip('/') for s in wb.find(q('sheets'))}

reports=[]
for spec in json.loads((R/'workbook-edits.json').read_text()):
    before=R/'before'/REL/spec['name'];target=ROOT/REL/spec['name']
    with zipfile.ZipFile(before) as a,zipfile.ZipFile(R/(spec['tag']+'-artifact.xlsx')) as b:
        am,bm=sheets(a),sheets(b)
        shared=list(parse(b,'xl/sharedStrings.xml')) if 'xl/sharedStrings.xml' in b.namelist() else []
        edited={};group=defaultdict(list)
        for sheet,cell,value in spec['edits']:group[sheet].append((cell,value))
        for name,cells in group.items():
            path=am[name];orig=parse(a,path);draft=parse(b,bm[name])
            oc={c.get('r'):c for c in orig.findall('.//s:sheetData/s:row/s:c',NS)}
            dc={c.get('r'):c for c in draft.findall('.//s:sheetData/s:row/s:c',NS)}
            for ref,value in cells:
                old=oc[ref];new=deepcopy(dc[ref])
                if new.get('t')=='s':
                    idx=int(new.find(q('v')).text);new.remove(new.find(q('v')));new.set('t','inlineStr')
                    inline=E.SubElement(new,q('is'))
                    for part in shared[idx]:inline.append(deepcopy(part))
                # Keep the original workbook's styles; change only stock status color.
                if old.get('s') is None:new.attrib.pop('s',None)
                else:new.set('s',old.get('s'))
                if name=='통합 PL' and ref=='H47':new.set('s',oc['H12'].get('s'))
                old.getparent().replace(old,new)
                for attr in ['ht','customHeight']:
                    v=dc[ref].getparent().get(attr)
                    if v is not None:new.getparent().set(attr,v)
            links=[x for x in spec['links'] if x[0]==name]
            if links:
                relpath=posixpath.join(posixpath.dirname(path),'_rels',posixpath.basename(path)+'.rels')
                rels=parse(a,relpath)
                for _,ref,url in links:
                    h=next(h for h in orig.find(q('hyperlinks')) if h.get('ref')==ref)
                    rid=h.get('{'+RID+'}id')
                    next(r for r in rels if r.get('Id')==rid).set('Target',url)
                edited[relpath]=xml(rels)
            edited[path]=xml(orig)
        wb=parse(a,'xl/workbook.xml');calc=wb.find(q('calcPr'))
        if calc is None:calc=E.SubElement(wb,q('calcPr'))
        calc.set('calcMode','autoNoTable');calc.set('iterate','1');calc.set('iterateCount','100');calc.set('iterateDelta','0.001')
        edited['xl/workbook.xml']=xml(wb)
        with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED) as dest:
            for member in a.infolist():dest.writestr(deepcopy(member),edited.get(member.filename,a.read(member.filename)))
        with zipfile.ZipFile(target) as dest:
            assert set(a.namelist())==set(dest.namelist())
            assert all(a.read(n)==dest.read(n) for n in a.namelist() if n not in edited)
    before_wb=load_workbook(before);after_wb=load_workbook(target)
    expected={(s,c):v for s,c,v in spec['edits']}
    expected_links={(s,c):url for s,c,url in spec['links']}
    assert before_wb.sheetnames==after_wb.sheetnames
    changed=[];changed_links=[]
    for old in before_wb:
        new=after_wb[old.title]
        assert old.max_row==new.max_row and old.max_column==new.max_column
        assert str(old.merged_cells)==str(new.merged_cells)
        for row in old:
            for a in row:
                b=new[a.coordinate];key=(old.title,a.coordinate)
                assert b.value==expected.get(key,a.value),(key,a.value,b.value)
                if a.value!=b.value:changed.append(list(key))
                al=a.hyperlink.target if a.hyperlink else None
                bl=b.hyperlink.target if b.hyperlink else None
                assert bl==expected_links.get(key,al),(key,al,bl)
                if al!=bl:changed_links.append(list(key))
                if key!=('통합 PL','H47'):assert a._style==b._style,key
        assert old.sheet_state==new.sheet_state
    reports.append({'file':str(target.relative_to(ROOT)),'changed_cells':changed,'changed_hyperlinks':changed_links,'unrelated_cells_styles_and_zip_members':'preserved','changed_zip_members':sorted(edited),'sha256':hashlib.sha256(target.read_bytes()).hexdigest()})
(R/'workbook-verification.json').write_text(json.dumps(reports,ensure_ascii=False,indent=2)+'\n')
print(json.dumps([{'file':r['file'],'cells':len(r['changed_cells']),'links':len(r['changed_hyperlinks'])} for r in reports],ensure_ascii=False))
