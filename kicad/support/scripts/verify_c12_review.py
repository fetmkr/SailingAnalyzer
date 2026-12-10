"""Verify actual C12 netlist, PCB, retained design and held artifacts against C11."""
from pathlib import Path
import sys,json,hashlib,xml.etree.ElementTree as E
from collections import Counter
sys.path.insert(0,str(Path(__file__).resolve().parent))
from support_sexpr import *
from pypdf import PdfReader
K=Path(__file__).resolve().parents[2];P=K.parent;O=K/'support/reports/review-c12';B=O/'before';checks={}
def chk(k,v):
 checks[k]=bool(v)
 if not v:print('FAIL',k)
def netdata(p):
 t=E.parse(p).getroot();nets={x.get('name'):frozenset((n.get('ref'),n.get('pin')) for n in x.findall('node')) for x in t.findall('nets/net')}
 comps={x.get('ref'):(x.findtext('value'),x.findtext('footprint'),x.findtext('tstamps')) for x in t.findall('components/comp')}
 return nets,comps
bn,bc=netdata(B/'support/reports/main-netlist.xml');an,ac=netdata(O/'netlist.xml')
changed={'F1','L2','D5','D6','U17','R63'}
chk('194_components_correct_reference_delta',len(ac)==194 and set(ac)==set(bc)-{'R63'}|{'F1','L2'})
chk('unchanged_component_value_footprint_uuid',all(ac[r]==bc[r] for r in bc if r not in changed))
def reduced(nets):return Counter(tuple(sorted((r,p) for r,p in pins if r not in changed)) for pins in nets.values() if any(r not in changed for r,p in pins))
chk('all_unaffected_pin_connectivity_preserved',reduced(bn)==reduced(an))
for short,pins in {
 'N2K_NET_S':{('J8','2'),('F1','1')},
 'N2K_FUSED':{('F1','2'),('D5','2'),('D6','2')},
 'N2K_VIN':{('D5','1'),('C67','1'),('C53','1'),('L2','1'),('U20','2')},
 'N2K_5V':{('U17','3'),('U16','8'),('C54','1'),('C52','1')},
}.items():chk('net_'+short,an['/NMEA2000 CAN/'+short]==pins)
chk('CAN_input_series_filter',an['Net-(U17-IN)']=={('L2','2'),('U17','1')})
chk('bus_and_system_ground_separate',('U20','1') in an['/NMEA2000 CAN/N2K_GND'] and ('U16','5') in an['/NMEA2000 CAN/N2K_GND'] and ('U20','7') in an['GND'] and ('U16','4') in an['GND'] and not an['GND']&an['/NMEA2000 CAN/N2K_GND'])
chk('isolated_output_OR_unchanged',an['NMEA_ISO_5V']==bn['NMEA_ISO_5V'] and an['VEXT_CHG']==bn['VEXT_CHG'])
old=parse((B/'sailing_device_main.kicad_pcb').read_text());new=parse((K/'sailing_device_main.kicad_pcb').read_text())
def parts(t):return {getprop(f,'Reference'):f for f in children(t,'footprint')}
a,b=parts(old),parts(new)
chk('179_PCB_references',len(b)==179 and set(b)==set(a)-{'R63'}|{'F1','L2'})
chk('existing_footprint_UUIDs_preserved',all(child(a[r],'uuid')==child(b[r],'uuid') for r in a if r!='R63'))
def pads(f):return sorted((str(p[1:4]),str(child(p,'size')),str(child(p,'drill')),str(child(p,'roundrect_rratio')),str(child(p,'uuid'))) for p in children(f,'pad'))
chk('unreplaced_pad_geometry_UUIDs_preserved',all(pads(a[r])==pads(b[r]) for r in a if r not in {'R63','D5','U17'}))
moved={'U17','D5','C53','C67','R62'}
chk('all_unrelated_poses_preserved',all(child(a[r],'at')==child(b[r],'at') and child(a[r],'layer')==child(b[r],'layer') for r in a if r not in moved|{'R63'}))
endpoints={(r,p):net for net,pins in an.items() for r,p in pins}
chk('every_PCB_pad_matches_schematic_net',all((child(pad,'net')[1] if child(pad,'net') else None)==endpoints.get((ref,str(pad[1]))) for ref,f in b.items() for pad in children(f,'pad')))
for ref in ['D5','D6','U17','F1','L2']:
 chk('value_footprint_'+ref,getprop(b[ref],'Value')==ac[ref][0] and b[ref][1]==ac[ref][1])
chk('four_copper_layers',len([x for x in child(new,'layers')[1:] if x[1].endswith('.Cu')])==4)
chk('unrouted',not children(new,'segment') and not children(new,'via') and not list(walk(new,'filled_polygon')) and all(child(z,'keepout') for z in children(new,'zone')))
chk('outline_isolation_reservations_preserved',children(old,'gr_rect')==children(new,'gr_rect') and children(old,'zone')==children(new,'zone'))
root=parse((K/'sailing_device_main.kicad_sch').read_text());sheets=[K/'sailing_device_main.kicad_sch']+[K/getprop(s,'Sheetfile') for s in children(root,'sheet')]
chk('eleven_A4_sheets',len(sheets)==11 and all(child(parse(p.read_text()),'paper')==['paper','A4'] for p in sheets))
refs={getprop(s,'Reference'):s for p in sheets for s in children(parse(p.read_text()),'symbol') if not getprop(s,'Reference').startswith('#')}
paths={}
for file in sheets:
 for s in children(parse(file.read_text()),'symbol'):
  paths.setdefault(getprop(s,'Reference'),set()).add(next(walk(child(s,'instances'),'path'))[1]+'/'+child(s,'uuid')[1])
chk('every_PCB_schematic_path_matches',all(child(f,'path')[1] in paths[r] for r,f in b.items()))
for r in ['J2','J6','J3','J4','J5','J8','J9','J13']:
 f=b[r];side=child(f,'layer')[1];at=child(f,'at');angle=float(at[3]) if len(at)>3 else 0
 chk('downward_connector_'+r,(side=='F.Cu' and angle==0) or (side=='B.Cu' and angle==180))
m=json.loads((O/'manifest.json').read_text());bad=[p for p,h in m['held'].items() if hashlib.sha256((P/p).read_bytes()).hexdigest()!=h]
chk('held_workbooks_PL_diagrams_unchanged',not bad)
def violations(p,erc=False):
 d=json.loads(p.read_text());v=[v for s in d['sheets'] for v in s['violations']] if erc else d['violations']
 return Counter((v['type'],v['severity'],v['description'],tuple(sorted(x['uuid'] for x in v['items']))) for v in v)
ev=violations(O/'erc.json',True);dv=violations(O/'drc.json')
chk('ERC_only_original_one',ev==violations(B/'support/reports/main-erc.json',True) and sum(ev.values())==1)
chk('DRC_only_original_22',dv==violations(B/'support/reports/review-c11/drc.json') and sum(dv.values())==22)
lib=parse((K/'libs/sailing_device_reference.kicad_sym').read_text());blib=parse((B/'libs/sailing_device_reference.kicad_sym').read_text());al={s[1]:s for s in children(lib,'symbol')}
chk('all_legacy_library_symbols_unchanged',all(al[s[1]]==s for s in children(blib,'symbol')))
selected={'U17':'R-78HE5.0-0.3','D6':'SMBJ26CA','D5':'STPS2H100A','F1':'UMT250_T1.6A','L2':'RLS-126-R'}
can=parse((K/'sheets/main_can.kicad_sch').read_text());cache={s[1]:s for s in children(child(can,'lib_symbols'),'symbol')}
for ref,name in selected.items():
 s=al[name];cached=cache['sailing_device_reference:'+name];cached[1]=name
 chk('symbol_cache_matches_library_'+ref,cached==s)
 pins={child(v,'number')[1] for v in walk(s,'pin')};fp=parse((K/'libs/sailing_device_reference.pretty'/(getprop(s,'Footprint').split(':')[-1]+'.kicad_mod')).read_text())
 chk('pad_pin_numbers_'+ref,{str(v[1]) for v in children(fp,'pad')}==pins)
 chk('local_3D_'+ref,all(v[1].startswith('${KIPRJMOD}/libs/') and (K/v[1].replace('${KIPRJMOD}/','')).is_file() for v in children(fp,'model')))
pdf=PdfReader(O/'schematic.pdf');sizes=[[round(float(p.mediabox.width)*25.4/72,2),round(float(p.mediabox.height)*25.4/72,2)] for p in pdf.pages]
chk('PDF_eleven_landscape_A4',len(sizes)==11 and all(abs(w-297)<.1 and abs(h-210)<.1 for w,h in sizes))
r={'revision':'C12','passed':all(checks.values()),'checks':checks,'component_count':len(ac),'pcb_count':len(b),'net_count':len(an),'erc_existing':sum(ev.values()),'drc_existing':sum(dv.values()),'unconnected':len(json.loads((O/'drc.json').read_text())['unconnected_items']),'held_files':len(m['held']),'changed_held_files':bad,'pdf_sizes_mm':sizes,'files_sha256':{str(p.relative_to(P)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [K/'sailing_device_main.kicad_pcb',*sheets,O/'schematic.pdf',O/'netlist.xml']}}
(O/'verification.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k not in ['files_sha256','pdf_sizes_mm','checks']},ensure_ascii=False))
if not r['passed']:raise SystemExit(1)
