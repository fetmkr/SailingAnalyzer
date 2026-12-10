"""Read-only final routing review: preserve netlist/pads and inspect DRC results."""
from pathlib import Path
import hashlib,json,collections,math
from copy import deepcopy
from support_sexpr import *
K=Path(__file__).resolve().parents[2];O=K/'support/reports/routing-r1';checks={}
def ck(n,v):checks[n]=bool(v)
def sha(q):return hashlib.sha256(q.read_bytes()).hexdigest()
a=parse((O/'before/sailing_device_main.kicad_pcb').read_text());b=parse((K/'sailing_device_main.kicad_pcb').read_text())
af={getprop(f,'Reference'):f for f in children(a,'footprint')};bf={getprop(f,'Reference'):f for f in children(b,'footprint')}
ck('all_183_footprints_preserved',af.keys()==bf.keys() and len(bf)==183)
for r in af:
 def pad_identity(f):
  out=[]
  for p in children(f,'pad'):
   q=deepcopy(p);v=child(q,'at');v[3:]=[] # absolute pad angle follows footprint rotation
   out.append(q)
  return out
 ck(r+'_pad_geometry_and_net_preserved',pad_identity(af[r])==pad_identity(bf[r]))
 ck(r+'_MPN_value_library_preserved',af[r][1]==bf[r][1] and all(getprop(af[r],v)==getprop(bf[r],v) for v in ['Value','MPN','Selection_Status']))
ck('schematics_and_libraries_unchanged',all(sha(K/f)==h for f,h in json.loads((O/'protected-hashes.json').read_text()).items()))
for n in ['sailing_device_main.kicad_pro','sailing_device_main.kicad_dru']:ck(n+'_unchanged',sha(K/n)==sha(O/'before'/n))
for r in ['U1','U2','U10','U16','U17','U20','BZ1','J1','J2','J3','J4','J5','J6','J8','J9','J12','J13','J14']:
 ck(r+'_anchor_preserved',child(af[r],'at')==child(bf[r],'at') and child(af[r],'layer')==child(bf[r],'layer'))
ck('four_layers',len([x for x in child(b,'layers')[1:] if str(x[1]).endswith('.Cu')])==4)
ck('L2_no_tracks_L3_power_tracks_only',all(child(x,'layer')[1] in ['F.Cu','B.Cu'] or (child(x,'layer')[1]=='In2.Cu' and str(child(x,'net')[-1]) in ['NMEA_ISO_5V','SYS_RAW']) for x in children(b,'segment')))
old_keep=[z for z in children(a,'zone') if child(z,'keepout')];new_keep=[z for z in children(b,'zone') if child(z,'keepout')]
ck('NMEA_keepout_geometry_preserved',[(child(z,'polygon'),child(z,'keepout')) for z in old_keep]==[(child(z,'polygon'),child(z,'keepout')) for z in new_keep])
ck('board_outline_preserved',[q for q in children(a,'gr_line') if child(q,'layer')[1]=='Edge.Cuts']==[q for q in children(b,'gr_line') if child(q,'layer')[1]=='Edge.Cuts'])
zones=[z for z in children(b,'zone') if not child(z,'keepout')]
ck('L2_GND_only_system_and_isolated_bus',set(str(child(z,'net')[-1]) for z in zones if child(z,'layer')[1]=='In1.Cu')=={'GND','/NMEA2000 CAN/N2K_GND'})
ck('L3_power_and_GND',set(str(child(z,'net')[-1]) for z in zones if child(z,'layer')[1]=='In2.Cu')=={'GND','/NMEA2000 CAN/N2K_GND','+3V3','+1V8_GNSS','SYS_RAW'})
ck('zones_actually_filled',all(children(z,'filled_polygon') for z in zones))
d=json.loads((O/'drc-final.json').read_text());ck('DRC_no_clearance_short_keepout_hole_courtyard_errors',not d['violations'])
baseline=json.loads((K/'support/reports/review-c15/drc.json').read_text())
ck('no_additional_DRC_checks_disabled',d.get('ignored_checks')==baseline.get('ignored_checks'))
remaining=collections.Counter()
for q in d['unconnected_items']:
 s=q['items'][0]['description'];net=s.split('[')[1].split(']')[0] if '[' in s else s;remaining[net]+=1
moved=[]
for r in af:
 if child(af[r],'at')!=child(bf[r],'at'):
  v=lambda f:[float(x)-100 for x in child(f,'at')[1:3]]
  moved.append({'ref':r,'from_mm':v(af[r]),'to_mm':v(bf[r])})
lengths=collections.defaultdict(float)
for q in children(b,'segment'):
 st,en=child(q,'start'),child(q,'end');lengths[str(child(q,'net')[-1])]+=math.dist([float(v) for v in st[1:]],[float(v) for v in en[1:]])
out={'revision':'R1-draft','passed':all(checks.values()),'footprints':len(bf),'tracks':len(children(b,'segment')),'vias':len(children(b,'via')),'zones':len(zones),'DRC_other':len(d['violations']),'unconnected_before':423,'unconnected_after':len(d['unconnected_items']),'remaining_by_net':dict(remaining),'moved_parts':moved,'trace_lengths_mm':dict(lengths),'checks':checks,'board_sha256':sha(K/'sailing_device_main.kicad_pcb'),'limitations':['Not ready for fabrication','USB differential/RF antenna selection and matching unfinished','Remaining airwires include supply feeders and optional interfaces','Thermal, signal integrity, RF and physical EMC not validated']}
(O/'verification.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({k:v for k,v in out.items() if k not in ['checks','trace_lengths_mm','moved_parts']},ensure_ascii=False,indent=2))
print('FAILED:',[k for k,v in checks.items() if not v]);print('Checks:',len(checks))
if not all(checks.values()):raise SystemExit(1)
