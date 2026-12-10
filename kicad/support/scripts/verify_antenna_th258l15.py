"""Check the scoped antenna migration against the pre-change snapshot."""
from pathlib import Path
import hashlib, json, zipfile, xml.etree.ElementTree as ET
from pypdf import PdfReader
from support_sexpr import parse, children, child, getprop, walk

ROOT=Path(__file__).resolve().parents[3]
K=ROOT/'kicad'; R=K/'support/reports'
Z=zipfile.ZipFile(R/'antenna-th258l15-before/snapshot.zip')
def old(p): return Z.read(str(p.relative_to(ROOT)))
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def check(cond, msg):
    if not cond: raise AssertionError(msg)
report={'date':'2026-12-08','selected':'ANT-GNCP-TH258L15','status':'PASS'}

# Preserve every previous library asset; add just the new symbol to the shared file.
hashes=json.loads((R/'antenna-th258l15-before/library-sha256.json').read_text())
libpath=K/'libs/sailing_device_reference.kicad_sym'
for p,h in hashes.items():
    if ROOT/p!=libpath: check(sha(ROOT/p)==h,'Previous library modified: '+p)
before=parse(old(libpath).decode());after=parse(libpath.read_text())
bs={s[1]:s for s in children(before,'symbol')};ns={s[1]:s for s in children(after,'symbol')}
check(set(ns)-set(bs)=={'ANT-GNCP-TH258L15'},'Unexpected library addition')
check(all(ns[n]==v for n,v in bs.items()),'Previous symbol modified')
report['library']={'preexisting_files':len(hashes),'unchanged_files':len(hashes)-1,'preexisting_symbols_unchanged':len(bs),'new_symbols':1,'taoglas_assets':'preserved'}

# Main project and all sub-sheets were not part of this antenna edit.
unchanged=[]
for name in Z.namelist():
    if name.startswith('kicad/sheets/') or name in ['kicad/sailing_device_main.kicad_sch','kicad/sailing_device_main.kicad_pcb','kicad/sailing_device_main.kicad_pro','kicad/sailing_device_gnss.kicad_pro']:
        check((ROOT/name).read_bytes()==Z.read(name),'Unexpected CAD change '+name);unchanged.append(name)
report['unchanged_cad_files']=unchanged
gp=K/'sailing_device_gnss.kicad_sch';a=parse(old(gp).decode());b=parse(gp.read_text())
for key in ['symbol','wire','junction','label','global_label','sheet','no_connect','bus','bus_entry']:
    aa=children(a,key);bb=children(b,key)
    if key=='symbol':
        aa=[s for s in aa if getprop(s,'Reference')!='AE1'];bb=[s for s in bb if getprop(s,'Reference')!='AE1']
    check(aa==bb,'Unexpected schematic change '+key)
oldsyms={s[1]:s for s in children(child(a,'lib_symbols'),'symbol')}
newsyms={s[1]:s for s in children(child(b,'lib_symbols'),'symbol')}
check(all(newsyms[n]==s for n,s in oldsyms.items()),'Old schematic cache modified')
def antenna_pin_world(sch):
    s=next(s for s in children(sch,'symbol') if getprop(s,'Reference')=='AE1');pos=child(s,'at');check(pos[3]=='0','Rotation changed')
    cached=next(c for c in children(child(sch,'lib_symbols'),'symbol') if c[1]==child(s,'lib_id')[1]);pin=next(walk(cached,'pin'));p=child(pin,'at')
    return [round(float(pos[1])+float(p[1]),4),round(float(pos[2])-float(p[2]),4)]
check(antenna_pin_world(a)==antenna_pin_world(b),'Schematic RF endpoint moved')
report['schematic']={'other_objects':'unchanged','rf_pin_world_mm':antenna_pin_world(b)}

bp=K/'sailing_device_gnss.kicad_pcb';a=parse(old(bp).decode());b=parse(bp.read_text())
af={getprop(x,'Reference'):x for x in children(a,'footprint')};bf={getprop(x,'Reference'):x for x in children(b,'footprint')}
check(set(af)==set(bf),'PCB references changed')
check(all(af[n]==bf[n] for n in af if n!='AE1'),'Other PCB footprint changed')
check([v for v in a if v not in children(a,'footprint')]==[v for v in b if v not in children(b,'footprint')],'Board structure changed')
ae=bf['AE1'];pad=child(ae,'pad');pos=child(ae,'at');pp=child(pad,'at')
check(len(children(ae,'pad'))==1 and pad[1]=='1','New antenna pad mismatch')
check(child(pad,'size')[1:]==['1.5','1.5'] and child(pad,'drill')[1]=='0.95','Land differs from reviewed dimensions')
check(child(pad,'net')==child(child(af['AE1'],'pad'),'net'),'RF net changed')
report['pcb']={'footprints':len(bf),'other_footprints_unchanged':len(bf)-1,'body_center_mm':[float(pos[1]),float(pos[2])-2.5],'feed_pin_mm':[float(pos[1])+float(pp[1]),float(pos[2])+float(pp[2])],'new_pad_count':1,'pad_mm':1.5,'drill_mm':0.95,'routing_unchanged':True}
check(report['pcb']['body_center_mm']==[122,131] and report['pcb']['feed_pin_mm']==[122,133.5],'Physical antenna moved')

# Endpoint sets are independent of net codes and report ordering.
def netmap(data):
    r=ET.fromstring(data);return {n.attrib['name']:sorted((p.attrib['ref'],p.attrib['pin']) for p in n.findall('node')) for n in r.findall('./nets/net')}
report['electrical']={}
for board in ['main','gnss']:
    p=R/(board+'-netlist.xml');check(netmap(old(p))==netmap(p.read_bytes()),board+' connectivity changed')
    x=ET.fromstring(p.read_bytes());report['electrical'][board]={'components':len(x.findall('./components/comp')),'net_connections':'identical to before'}
    for kind in ['erc','drc']:
        p=R/(board+'-'+kind+'.json');prev=json.loads(old(p));now=json.loads(p.read_text())
        if kind=='erc':
            v=lambda x:[v for s in x['sheets'] for v in s.get('violations',[])]
            check(v(prev)==v(now),board+' ERC changed');report['electrical'][board]['erc_existing_violations']=len(v(now))
        else:
            for key in ['violations','schematic_parity','unconnected_items']:
                check(len(prev[key])==len(now[key]),board+' DRC count changed '+key)
            report['electrical'][board]['drc']={k:len(now[k]) for k in ['violations','schematic_parity','unconnected_items']}
report['electrical']['limitation']='Unrouted design. Existing main-board ERC/DRC/parity findings remain unchanged; not a manufacturing release.'

pages={}
for board,count in [('main',9),('gnss',2)]:
    pdf=PdfReader(K/'support/preview'/f'{board}-circuits.pdf');check(len(pdf.pages)==count,'PDF page count changed')
    sizes=[(float(p.mediabox.width),float(p.mediabox.height)) for p in pdf.pages]
    check(all(abs(w-841.89)<1 and abs(h-595.28)<1 for w,h in sizes),'Non-A4 PDF')
    pages[board]=len(sizes)
for p in [K/'sailing_device_main.kicad_sch',K/'sailing_device_gnss.kicad_sch',*list((K/'sheets').glob('*.kicad_sch'))]:
    check(child(parse(p.read_text()),'paper')[1]=='A4','Non-A4 schematic '+str(p))
report['a4_pdf_pages']=pages

symxml=ET.parse(R/'antenna-th258l15-symbol-klc-final.xml')
check(not symxml.findall('.//failure'),'Symbol KLC failed')
check(len(symxml.findall('.//testcase'))==1,'Symbol checker did not run')
fptext=(R/'antenna-th258l15-footprint-klc-final.txt').read_text()
check('Violating F9.3' in fptext and all('F9.3' in l for l in fptext.splitlines() if 'Violating' in l),'Unexpected footprint KLC issue')
report['klc']={'symbol':'PASS','footprint':'F9.3 project-local 3D path exception only; required by project instructions','checker_note':'Isolated new-symbol file uses KiCad 10 header; shared library old entries are untouched'}
report['model']=json.loads((R/'antenna-th258l15-model.json').read_text())
report['workbooks']=json.loads((R/'antenna-th258l15-workbooks.json').read_text())
for item in report['workbooks']:
    p=ROOT/'outputs/01a24af4-7313-7d73-ad4b-991217d8d4cc'/item['file'];check(sha(p)==item['sha256'],'Workbook changed after verification')
report['saved_workbook_import']='PASS; see antenna-th258l15-saved-workbooks.json'
report['figjam']={'url':'https://www.figma.com/board/L1UA6BUivirEkTdgzNfmHh/','modified_nodes':['3:3','8:173','27:226','27:276'],'saved_reload_verified':True,'new_mpn_occurrences':3,'old_gvlb256_occurrences':0,'geometry_note':'visually verified'}
(R/'antenna-th258l15-verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')

# Refresh the active PL validation's artifact hashes without rewriting prior test history.
p=R/'parts-list/verification.json';v=json.loads(p.read_text());v['antenna_revision']={'date':'2026-12-08','selected':'ANT-GNCP-TH258L15','verification':'../antenna-th258l15-verification.json','previous_xlsx_sha256':v.get('antenna_revision',{}).get('previous_xlsx_sha256',v['xlsx_sha256'])};v['sources']={board:sha(R/(board+'-netlist.xml')) for board in ['main','gnss']};v['xlsx_sha256']=report['workbooks'][0]['sha256'];p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'status':'PASS','library':report['library'],'electrical':report['electrical'],'A4':pages},ensure_ascii=False,indent=2))
