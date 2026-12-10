"""Independent C12->C13 connectivity, library, board and held-output audit."""
from pathlib import Path
import json,hashlib,xml.etree.ElementTree as E
from collections import Counter
from support_sexpr import *
from pypdf import PdfReader
K=Path(__file__).resolve().parents[2];ROOT=K.parent;O=K/'support/reports/review-c13';B=O/'before'
checks={}
def ck(k,v):
 checks[k]=bool(v)
 if not v:print('FAIL',k)
def xml(p):
 t=E.parse(p);c={c.get('ref'):c for c in t.findall('.//components/comp')}
 groups=[frozenset((n.get('ref'),n.get('pin')) for n in net.findall('node')) for net in t.findall('.//nets/net')]
 nets={net.get('name'):set((n.get('ref'),n.get('pin')) for n in net.findall('node')) for net in t.findall('.//nets/net')}
 return c,groups,nets
bc,bg,bn=xml(K/'support/reports/review-c12/netlist.xml');ac,ag,an=xml(O/'netlist.xml')
ck('193_components_L2_only_removed',set(ac)==set(bc)-{'L2'} and len(ac)==193)
excluded={('U17','1'),('U17','4'),('D13','1'),('L2','1'),('L2','2')}
def reduced(gs):return Counter(tuple(sorted(g-excluded)) for g in gs if g-excluded)
ck('all_unaffected_pin_groups_preserved',reduced(bg)==reduced(ag))
for r in ac:
 ck('UUID_'+r,ac[r].findtext('tstamps')==bc[r].findtext('tstamps'))
 if r not in {'U17','C53','C54','C67'}:
  ck('unchanged_value_and_footprint_'+r,all(ac[r].findtext(k)==bc[r].findtext(k) for k in ['value','footprint']))
def net(suffix):return next(v for n,v in an.items() if n==suffix or n.endswith('/'+suffix))
ck('LDO_direct_N2K_VIN',net('N2K_VIN')=={('C53','1'),('C67','1'),('D5','1'),('U17','1'),('U20','2')})
ck('LDO_GND_and_TAB_in_bus_domain',{('U17','2'),('U17','4'),('U20','1'),('U16','5')}<=net('N2K_GND'))
ck('LDO_output_CAN_only',net('N2K_5V')=={('C52','1'),('C54','1'),('U16','8'),('U17','3')})
ck('bus_system_grounds_separate',not net('N2K_GND')&net('GND'))
ck('isolated_output_D13_anode',net('NMEA_ISO_5V')=={('C68','1'),('C69','1'),('D13','2'),('U20','6')})
ck('NMEA_D13_to_TPS_input',('D13','1') in net('SYS_RAW') and ('U8','12') in net('SYS_RAW') and ('D10','1') in net('SYS_RAW'))
ck('NMEA_not_charger_input',('D13','1') not in net('VEXT_CHG') and ('U7','4') in net('VEXT_CHG'))
old=parse((B/'sailing_device_main.kicad_pcb').read_text());new=parse((K/'sailing_device_main.kicad_pcb').read_text())
def fps(t):return {getprop(f,'Reference'):f for f in children(t,'footprint')}
a,b=fps(old),fps(new);replaced={'U17','C53','C54','C67'}
ck('178_PCB_footprints',set(b)==set(a)-{'L2'} and len(b)==178)
ck('footprint_UUIDs_preserved',all(child(a[r],'uuid')==child(b[r],'uuid') for r in b))
def geometry(f):
 return [(p[1:4],[x for x in p[4:] if not (isinstance(x,list) and x[0]=='net')]) for p in children(f,'pad')]
ck('unreplaced_pad_geometry_preserved',all(geometry(a[r])==geometry(b[r]) for r in b if r not in replaced))
ck('other_174_poses_preserved',all(child(a[r],'at')==child(b[r],'at') and child(a[r],'layer')==child(b[r],'layer') for r in b if r not in replaced))
ck('outline_and_isolation_preserved',children(old,'gr_rect')==children(new,'gr_rect') and children(old,'zone')==children(new,'zone'))
ck('four_layers',len([l for l in child(new,'layers')[1:] if l[1].endswith('.Cu')])==4)
ck('no_tracks_vias_filled_copper',not children(new,'segment') and not children(new,'via') and not list(walk(new,'filled_polygon')))
expected={p:n for n,ps in an.items() for p in ps}
badpads=[]
for r,f in b.items():
 for p in children(f,'pad'):
  v=child(p,'net');got=v[-1] if v else None;exp=expected.get((r,str(p[1])))
  if got!=exp:badpads.append((r,p[1],got,exp))
ck('all_PCB_pad_nets_match',not badpads)
root=parse((K/'sailing_device_main.kicad_sch').read_text());paths=[K/'sailing_device_main.kicad_sch']+[K/getprop(s,'Sheetfile') for s in children(root,'sheet')]
pages=[parse(p.read_text()) for p in paths]
ck('eleven_A4_sheets',len(pages)==11 and all(child(p,'paper')==['paper','A4'] for p in pages))
parts={getprop(s,'Reference'):s for p in pages for s in children(p,'symbol')}
for r in ['Q6','U7','J5','BT1']:
 ck('wired_variant_omits_'+r,'omit in NMEA wired build' in getprop(parts[r],'Assembly_Variant'))
for r,f in b.items():
 valid=[]
 for page in pages:
  for s in children(page,'symbol'):
   if getprop(s,'Reference')==r:valid += [p[1]+'/'+child(s,'uuid')[1] for p in walk(child(s,'instances'),'path')]
 ck('PCB_schematic_path_'+r,child(f,'path')[1] in valid)
lib=parse((K/'libs/sailing_device_reference.kicad_sym').read_text());blib=parse((B/'libs/sailing_device_reference.kicad_sym').read_text())
ls={s[1]:s for s in children(lib,'symbol')};bls={s[1]:s for s in children(blib,'symbol')}
ck('legacy_library_symbols_preserved',all(ls[n]==s for n,s in bls.items()))
for ref in replaced:
 sym=parts[ref];lid=child(sym,'lib_id')[1];name=lid.split(':')[-1]
 cache=next(s for p in pages for s in children(child(p,'lib_symbols'),'symbol') if s[1]==lid)
 cp=[name if i==1 else v for i,v in enumerate(cache)]
 ck('cache_matches_library_'+ref,cp==ls[name])
 pins={child(p,'number')[1] for p in walk(ls[name],'pin')};pads={str(p[1]) for p in children(b[ref],'pad')}
 ck('pad_pin_numbers_'+ref,pins==pads)
 ck('replacement_value_footprint_'+ref,getprop(b[ref],'Value')==ac[ref].findtext('value') and b[ref][1]==ac[ref].findtext('footprint'))
 models=[m[1] for m in children(b[ref],'model')]
 ck('local_model_'+ref,bool(models) and all(m.startswith('${KIPRJMOD}/') and (K/m.removeprefix('${KIPRJMOD}/')).is_file() for m in models))
legacy_files=[p for p in (B/'libs').rglob('*') if p.is_file() and p.suffix in {'.kicad_mod','.step'}]
ck('legacy_footprints_models_unchanged',all((K/'libs'/p.relative_to(B/'libs')).read_bytes()==p.read_bytes() for p in legacy_files))
held=json.loads((O/'held-hashes.json').read_text());changed=[p for p,h in held.items() if hashlib.sha256((ROOT/p).read_bytes()).hexdigest()!=h]
ck('held_Excel_PL_diagrams_unchanged',not changed and len(held)==86)
def vios(p,erc=False):
 d=json.loads(p.read_text());v=[v for s in d['sheets'] for v in s['violations']] if erc else d['violations']
 return Counter((v['type'],v['severity'],v['description'],tuple(sorted(i['uuid'] for i in v['items']))) for v in v)
erc=vios(O/'erc.json',True);drc=vios(O/'drc.json')
ck('ERC_original_one_only',erc==vios(K/'support/reports/review-c12/erc.json',True) and sum(erc.values())==1)
ck('DRC_original_22_only',drc==vios(K/'support/reports/review-c12/drc.json') and sum(drc.values())==22)
pdf=PdfReader(K/'support/preview/main-circuits.pdf');sizes=[[float(p.mediabox.width)*25.4/72,float(p.mediabox.height)*25.4/72] for p in pdf.pages]
ck('PDF_eleven_landscape_A4',len(sizes)==11 and all(abs(w-297)<.1 and abs(h-210)<.1 for w,h in sizes))
out={'revision':'C13','passed':all(checks.values()),'checks':checks,'component_count':len(ac),'pcb_count':len(b),'net_count':len(an),'held_files':len(held),'changed_held_files':changed,'badpads':badpads,'ERC_existing':sum(erc.values()),'DRC_existing':sum(drc.values()),'unconnected':len(json.loads((O/'drc.json').read_text())['unconnected_items']),'files_sha256':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths+[K/'sailing_device_main.kicad_pcb',K/'support/preview/main-circuits.pdf',O/'netlist.xml']}}
(O/'verification.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({k:v for k,v in out.items() if k not in {'checks','files_sha256'}},ensure_ascii=False));print('Checks:',len(checks))
if not out['passed']:raise SystemExit(1)
