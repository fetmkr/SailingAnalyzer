#!/usr/bin/env python3
"""One-shot project split. Preserve circuitry, UUIDs and the original files."""
from pathlib import Path
import copy, hashlib, json, shutil, uuid, xml.etree.ElementTree as ET
from support_sexpr import Atom as A, parse, dump, child, children, walk, getprop, setprop

K = Path(__file__).resolve().parents[2]
P = K.parent
B = K/'support/reports/two-board-before'
REPORT = K/'support/reports/two-board-migration.json'
OLD = 'sailing_device_reference'
MAIN = 'sailing_device_main'
GNSS = 'sailing_device_gnss'
assert not B.exists() and not REPORT.exists(), 'Already started/applied; do not overwrite later edits.'
B.mkdir()
paths = [*K.glob('*.kicad_*'), *K.glob('sheets/*.kicad_sch'), K/'sym-lib-table', K/'fp-lib-table',
         K/'AGENTS.md', K/'README.md', K/'support/README.md', P/'AGENTS.md', P/'specs/README.md',
         *K.glob('support/docs/*.md'), *K.glob('support/docs/diagrams/*'),
         *K.glob('support/reports/support-*'), K/'support/reports/module-pinmap.json',
         K/'support/reports/connectors.json',
         P/'outputs/01a24af4-7313-7d73-ad4b-991217d8d4cc/경기정_부품목록_ESP32_전체핀맵.xlsx']
for f in paths:
    if f.is_file():
        d=B/f.relative_to(P); d.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(f,d)
libhash={str(f.relative_to(K)):hashlib.sha256(f.read_bytes()).hexdigest() for f in (K/'libs').rglob('*') if f.is_file()}
def uid(name): return str(uuid.uuid5(uuid.NAMESPACE_URL, 'sailing:two-board:20261208:'+name))
def num(v): return A(f'{float(v):g}')
def save(path,s): path.write_text(dump(s)+'\n')
def shift(z, dx, dy):
    # Top-level drawing objects: symbol property coordinates are also sheet coordinates.
    def move(v):
        if isinstance(v,list):
            if v and v[0] in ('at','xy'):
                v[1]=num(float(v[1])+dx); v[2]=num(float(v[2])+dy)
            else:
                for q in v: move(q)
    move(z)
def text(s, txt, x,y,size=1.27):
    s.append(parse(f'(text {json.dumps(txt)} (at {x} {y} 0) (effects (font (size {size} {size})) (justify left)) (uuid "{uid(txt)}"))'))
def new_sheet(id,title,paper='A4'):
    return parse(f'(kicad_sch (version 20250114) (generator "eeschema") (uuid "{id}") (paper "{paper}") (title_block (title "{title}") (date "2026-12-08") (rev "B1 - two boards, unrouted")) (lib_symbols) (embedded_fonts no))')
def reproject(s, project, oldpath=None, newpath=None):
    for pr in walk(s,'project'):
        pr[1]=project
        if oldpath:
            for path in children(pr,'path'):
                if path[1].startswith(oldpath): path[1]=newpath+path[1][len(oldpath):]
def sheet_box(parent, title, filename, sid, page, x,y,w=120,h=14):
    rid=child(parent,'uuid')[1]
    parent.append(parse(f'(sheet (at {x} {y}) (size {w} {h}) (stroke (width .254) (type default)) (fill (color 0 0 0 0)) (uuid "{sid}") (property "Sheetname" "{title}" (at {x} {y-2.54} 0) (effects (font (size 1.016 1.016)) (justify left))) (property "Sheetfile" "{filename}" (at {x} {y+h+2.54} 0) (effects (font (size 1.016 1.016)) (justify left))) (instances (project "{GNSS}" (path "/{rid}" (page "{page}")))))'))

root=parse((K/f'{OLD}.kicad_sch').read_text())
rootid=child(root,'uuid')[1]
gnssrootid=uid('gnss-root')
gnss=parse((K/'sheets/support_gnss.kicad_sch').read_text())
gnssbox=next(z for z in children(root,'sheet') if getprop(z,'Sheetfile')=='sheets/support_gnss.kicad_sch')
gnssid=child(gnssbox,'uuid')[1]
gpath='/'+gnssrootid+'/'+gnssid
reproject(gnss,GNSS,'/'+rootid+'/'+gnssid,gpath)
j7=next(z for z in children(gnss,'symbol') if getprop(z,'Reference')=='J7')
setprop(j7,'Design_Note','GNSS daughter input from main J15. Straight pin-number harness 1-1 through 6-6. 1=3V3,2=GND,3=MCU_TX43,4=MCU_RX44,5=PPS,6=HOST_RESET_HIGH. Not USB; internal harness only.')

# Move the existing RF option, with its wiring, from the expansion page.
ep=K/'sheets/support_expansion_select.kicad_sch'
exp=parse(ep.read_text()); expsid=child(exp,'uuid')[1]
rfsid=uid('gnss-rf-sheet'); rf=new_sheet(rfsid,'GNSS daughter - external antenna option')
def in_rf_region(z):
    if z[0]=='symbol':return getprop(z,'Reference') in ('R81','J14')
    if z[0] not in ('wire','junction','label','global_label','text','no_connect'):return False
    points=list(walk(z,'xy')) if z[0]=='wire' else ([child(z,'at')] if child(z,'at') else [])
    return bool(points) and all(float(p[1])>140 and float(p[2])>140 for p in points)
moved=[z for z in exp if isinstance(z,list) and in_rf_region(z)]
assert len([z for z in moved if z[0]=='symbol'])==2
for z in moved:
    exp.remove(z); q=copy.deepcopy(z); shift(q,-110,-85); rf.append(q)
for z in children(rf,'symbol'):
    lid=child(z,'lib_id')[1]
    child(rf,'lib_symbols').append(copy.deepcopy(next(v for v in children(child(exp,'lib_symbols'),'symbol') if v[1]==lid)))
reproject(rf,GNSS,'/'+rootid+'/'+expsid,'/'+gnssrootid+'/'+rfsid)
text(rf,'EXTERNAL GNSS RF OPTION - DAUGHTER BOARD',20.32,20.32,1.524)
text(rf,'R43 onboard patch OR R81 external RF; never fit both.\nKeep the selected path short and 50 ohm. J14 supplies no antenna DC bias.',20.32,30.48)
text(exp,'GNSS RF option R81/J14 moved to sailing_device_gnss project.',154.94,153.67,1.016)
child(child(exp,'title_block'),'title')[1]='Main board - display / CAN assembly options'

# New main-side header reuses the existing audited six-pin connector symbol.
ifsid=uid('main-gnss-interface'); interface=new_sheet(ifsid,'Main board - GNSS daughter cable')
lid=child(j7,'lib_id')[1]
cache=copy.deepcopy(next(s for s in children(child(gnss,'lib_symbols'),'symbol') if s[1]==lid))
child(interface,'lib_symbols').append(cache)
j15=copy.deepcopy(j7);shift(j15,40.64,-165.1)
for u in walk(j15,'uuid'):u[1]=uid('J15:'+str(u[1]))
setprop(j15,'Reference','J15')
setprop(j15,'Design_Note','Main output to GNSS daughter J7. Pin-number 1-1 through 6-6. UART labels are MCU-centric; do not cross pins 3/4 in the cable.')
pr=child(child(j15,'instances'),'project');pr[1]=MAIN;pp=child(pr,'path');pp[1]='/'+rootid+'/'+ifsid;child(pp,'reference')[1]='J15'
interface.append(j15)
text(interface,'GNSS DAUGHTER LINK - J15 TO J7',20.32,20.32,1.524)
text(interface,'Internal keyed GH6 harness: connect equal pin numbers, not visual left/right.\nGNSS UART TX43/RX44 and PPS21 preserved. Both boards share system GND.\nThis is not J1 MCU service and not a USB connector.',20.32,30.48)
nets=['+3V3','GND','HOST_TX_3V3','HOST_RX_3V3','HOST_PPS_3V3','HOST_RESET_HIGH']
at=child(j15,'at')
for p in walk(cache,'pin'):
    pn=int(child(p,'number')[1]);pa=child(p,'at');x=float(at[1])+float(pa[1]);y=float(at[2])-float(pa[2]);q=x-12.7
    interface.append(parse(f'(wire (pts (xy {x:g} {y:g}) (xy {q:g} {y:g})) (stroke (width 0) (type default)) (uuid "{uid("J15-wire-"+str(pn))}"))'))
    interface.append(parse(f'(global_label "{nets[pn-1]}" (shape passive) (at {q:g} {y:g} 180) (effects (font (size 1.016 1.016)) (justify right)) (uuid "{uid("J15-label-"+str(pn))}") (property "Intersheetrefs" "${{INTERSHEET_REFS}}" (at {q:g} {y:g} 0) (effects (font (size 1.016 1.016)) hide)))'))
text(interface,'1  3.3V supply -> GNSS local 1.8V LDO\n2  System GND\n3  MCU TX43 -> GNSS RX\n4  GNSS TX -> MCU RX44\n5  GNSS PPS -> GPIO21\n6  Reset control from TCA9535 P10 (HIGH asserts reset)',154.94,63.5)
text(interface,'No hot-plug or long external-cable qualification. Final cable length, strain relief and PCB placement pending.',20.32,132.08,1.016)

# Main hierarchy retains its existing sheet UUIDs and page numbering.
child(gnssbox,'uuid')[1]=ifsid
setprop(gnssbox,'Sheetname','GNSS daughter link - J15 to J7')
setprop(gnssbox,'Sheetfile','sheets/support_gnss_link.kicad_sch')
for s in children(root,'sheet'):
    if getprop(s,'Sheetfile')=='sheets/support_expansion_select.kicad_sch':setprop(s,'Sheetname','Selectable display / Grove expansion')
reproject(root,MAIN)
child(child(root,'title_block'),'title')[1]='Sailing device MAIN board - connected reference circuits'
child(child(root,'title_block'),'rev')[1]='B1 - two boards, unrouted'
for t in children(root,'text'):
    t[1]='MAIN BOARD: RAK3112 / central BNO086 / SD / power / UI / optional NMEA\nGNSS is a separate project: sailing_device_gnss.kicad_pro. J15 connects to daughter J7.\nExisting placement is provisional; heading-first re-layout, routing and release checks remain.'
    child(child(t,'effects'),'font')[1]=[A('size'),A('1.6'),A('1.6')]
for p in (K/'sheets').glob('*.kicad_sch'):
    if p.name in ['support_gnss.kicad_sch','support_expansion_select.kicad_sch']:continue
    s=parse(p.read_text());reproject(s,MAIN);save(p,s)
reproject(exp,MAIN);save(ep,exp)
save(K/'sheets/support_gnss.kicad_sch',gnss)
save(K/'sheets/support_gnss_rf.kicad_sch',rf)
save(K/'sheets/support_gnss_link.kicad_sch',interface)
save(K/f'{MAIN}.kicad_sch',root)
gr=new_sheet(gnssrootid,'Sailing device GNSS daughter board')
gr.append(parse('(sheet_instances (path "/" (page "1")))'))
text(gr,'GNSS DAUGHTER BOARD - SHARED BY ATHLETE AND COACH VARIANTS',20.32,20.32,1.524)
text(gr,'Patch antenna + Telit SE868SY-D + local 1.8V LDO + UART/PPS translation.\nJ7 receives 3.3V, GND, MCU TX/RX, PPS and reset through main J15.\nKeep separated from main BNO086; do not assume stacked boards are magnetically safe.',20.32,30.48)
sheet_box(gr,'GNSS receiver / local power / host interface','sheets/support_gnss.kicad_sch',gnssid,2,25.4,63.5,235,20.32)
sheet_box(gr,'External RF assembly option','sheets/support_gnss_rf.kicad_sch',rfsid,3,25.4,109.22,235,20.32)
text(gr,'4 copper layers. Current PCB is a transferred placement draft, NOT a validated antenna layout.\nGVLB256.A: nominal 70 x 70 mm ground plane and centered placement require re-layout.\nNo fabrication release; RF, heading, case integration and cable verification remain.',25.4,152.4)
save(K/f'{GNSS}.kicad_sch',gr)
oldpro=json.loads((K/f'{OLD}.kicad_pro').read_text())
for name in [MAIN,GNSS]:
    pro=copy.deepcopy(oldpro);pro['meta']['filename']=name+'.kicad_pro';pro['sheets']=[];pro['boards']=[]
    (K/f'{name}.kicad_pro').write_text(json.dumps(pro,ensure_ascii=False,indent=2)+'\n')
oldnet=ET.parse(B/'kicad/support/reports/support-netlist.xml').getroot()
gnssrefs={c.get('ref') for c in oldnet.findall('components/comp') if c.find('sheetpath').get('names').startswith('/GNSS -')}
gnssrefs|={'J14','R81'}
assert len(gnssrefs)==38
REPORT.write_text(json.dumps({'date':'2026-12-08','phase':'schematics_split_pending_validation','backup':str(B.relative_to(K)),
 'main':MAIN,'gnss':GNSS,'main_root_uuid':rootid,'gnss_root_uuid':gnssrootid,'gnss_refs':sorted(gnssrefs),
 'added_refs':['J15'],'harness':{str(i):n for i,n in enumerate(nets,1)},'library_sha256_before':libhash,
 'scope':'Preserve circuitry, component reference numbers, pins and library assets. Physical re-layout and routing are follow-up.'},ensure_ascii=False,indent=2)+'\n')
print('Created main and GNSS projects; moved 38 existing references and added main J15. Original source backed up.')
