from pathlib import Path
import sys,json,hashlib,xml.etree.ElementTree as E
from collections import Counter
sys.path.insert(0,'kicad/support/scripts')
from support_sexpr import *
from pypdf import PdfReader
K=Path('kicad'); O=K/'support/reports/review-c11'; B=O/'before'
checks={}
def chk(k,v):
 checks[k]=bool(v)
 if not v: print('FAIL',k)
def netgraph(p):
 t=E.parse(p).getroot()
 g=Counter(tuple(sorted((n.get('ref'),n.get('pin')) for n in x.findall('node'))) for x in t.findall('nets/net'))
 c={x.get('ref'):(x.findtext('value'),x.findtext('footprint'),x.findtext('tstamps')) for x in t.findall('components/comp')}
 return g,c
bg,bc=netgraph(B/'support/reports/main-netlist.xml');ag,ac=netgraph(O/'netlist.xml')
chk('electrical_pin_groups_unchanged',bg==ag);chk('component_reference_value_footprint_uuid_unchanged',bc==ac)
old=parse((B/'sailing_device_main.kicad_pcb').read_text());new=parse((K/'sailing_device_main.kicad_pcb').read_text())
def parts(t):return {getprop(x,'Reference'):x for x in children(t,'footprint')}
a,b=parts(old),parts(new)
chk('footprint_references_178',a.keys()==b.keys() and len(b)==178)
def pads(f):
 return sorted((str(p[1:4]),str(child(p,'size')),str(child(p,'drill')),str(child(p,'net')),str(child(p,'roundrect_rratio')),str(child(p,'uuid'))) for p in children(f,'pad'))
chk('footprint_library_value_uuid_and_pad_geometry_nets_preserved',all(a[r][1]==b[r][1] and getprop(a[r],'Value')==getprop(b[r],'Value') and child(a[r],'uuid')==child(b[r],'uuid') and pads(a[r])==pads(b[r]) for r in a))
chk('BNO_GNSS_buzzer_pose_preserved',all(child(a[r],'at')==child(b[r],'at') and child(a[r],'layer')==child(b[r],'layer') for r in ['U2','U10','BZ1']))
chk('four_copper_layers',len([x for x in child(new,'layers')[1:] if x[1].endswith('.Cu')])==4)
chk('no_tracks_vias_copper_fills',not children(new,'segment') and not children(new,'via') and not list(walk(new,'filled_polygon')) and all(child(z,'keepout') for z in children(new,'zone')))
chk('board_outline_preserved',children(old,'gr_rect')==children(new,'gr_rect'))
root=parse((K/'sailing_device_main.kicad_sch').read_text());sheets=[K/'sailing_device_main.kicad_sch']+[K/getprop(s,'Sheetfile') for s in children(root,'sheet')]
chk('eleven_A4_sheets',len(sheets)==11 and all(child(parse(p.read_text()),'paper')==['paper','A4'] for p in sheets))
bat=parse((K/'sheets/main_battery.kicad_sch').read_text());j=next(x for x in children(bat,'symbol') if getprop(x,'Reference')=='J2')
chk('J2_PCB_schematic_path',child(b['J2'],'path')[1]==next(walk(child(j,'instances'),'path'))[1]+'/'+child(j,'uuid')[1])
refs={getprop(s,'Reference'):s for p in sheets for s in children(parse(p.read_text()),'symbol') if not getprop(s,'Reference').startswith('#')}
chk('schematic_components_193',len(refs)==193)
chk('TVS_and_CAN_regulator_not_replaced',getprop(refs['D6'],'Value')=='SMBJ16CA' and getprop(refs['U17'],'Value')=='R-78E5.0-0.5')
for r in ['J2','J6','J3','J4','J5','J8','J9','J13']:
 f=b[r];side=child(f,'layer')[1];at=child(f,'at');angle=float(at[3]) if len(at)>3 else 0
 chk('downward_connector_'+r,(side=='F.Cu' and angle==0) or (side=='B.Cu' and angle==180))
m=json.loads((O/'manifest.json').read_text());bad=[p for p,h in m['held'].items() if hashlib.sha256(Path(p).read_bytes()).hexdigest()!=h]
chk('held_workbooks_local_diagrams_libraries_165_unchanged',not bad and len(m['held'])==165)
def violations(p,erc=False):
 d=json.loads(p.read_text());v=[v for s in d['sheets'] for v in s['violations']] if erc else d['violations']
 return Counter((v['type'],v['severity'],v['description'],tuple(sorted(x['uuid'] for x in v['items']))) for v in v)
ev=violations(O/'erc.json',True);dv=violations(O/'drc.json')
chk('ERC_only_original_one',ev==violations(B/'support/reports/main-erc.json',True) and sum(ev.values())==1)
chk('DRC_only_original_22',dv==violations(K/'support/reports/review-c10/drc.json') and sum(dv.values())==22)
pdf=PdfReader(O/'schematic.pdf');sizes=[[round(float(p.mediabox.width)*25.4/72,2),round(float(p.mediabox.height)*25.4/72,2)] for p in pdf.pages]
chk('PDF_eleven_landscape_A4',len(sizes)==11 and all(abs(w-297)<.1 and abs(h-210)<.1 for w,h in sizes))
r={'revision':'C11','passed':all(checks.values()),'checks':checks,'component_count':len(ac),'pcb_count':len(b),'net_count':sum(ag.values()),'erc_existing':sum(ev.values()),'drc_existing':sum(dv.values()),'unconnected':len(json.loads((O/'drc.json').read_text())['unconnected_items']),'held_files':len(m['held']),'changed_held_files':bad,'pdf_sizes_mm':sizes,'files_sha256':{str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in [K/'sailing_device_main.kicad_pcb',*sheets,O/'schematic.pdf',O/'netlist.xml']}}
(O/'verification.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k not in ['files_sha256','pdf_sizes_mm','checks']},ensure_ascii=False))
if not r['passed']:raise SystemExit(1)
