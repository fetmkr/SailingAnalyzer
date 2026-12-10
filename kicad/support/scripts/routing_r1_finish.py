"""Incremental R1 cleanup driven by actual DRC airwires, preserving previous routes."""
from pathlib import Path
import hashlib,json
K=Path(__file__).resolve().parents[2];O=K/'support/reports/routing-r1';live=K/'sailing_device_main.kicad_pcb'
assert not (O/'incremental.json').exists(), 'Already applied; do not overwrite subsequent routing.'
(O/'before-incremental.kicad_pcb').write_bytes(live.read_bytes())
(O/'working-hash.txt').write_text(hashlib.sha256(live.read_bytes()).hexdigest())
s=(K/'support/scripts/routing_r1.py').read_text().split('# Explicit sensitive/local routes')[0]
s=s.replace("t=parse((O/'before'/live.name).read_text())", "t=parse(live.read_text())")
s=s.replace("pads=[];by={};netpads={}", "put('D13',53.25,48.5)\nt[:]=[q for q in t if not(isinstance(q,list) and q and q[0]=='segment' and child(q,'uuid')[1]=='f4657e69-edcd-4ed0-a717-b6e6eb5c0401')]\npads=[];by={};netpads={}")
exec(compile(s,str(K/'support/scripts/routing_r1.py'),'exec'),globals())
# Recover the existing route geometries for collision checking.
for q in children(t,'segment'):
 a=tuple(map(float,child(q,'start')[1:]));b=tuple(map(float,child(q,'end')[1:]));w=float(child(q,'width')[1]);ly=str(child(q,'layer')[1]);net=str(child(q,'net')[-1])
 tracks.append({'net':net,'layers':[ly],'geom':LineString([a,b]).buffer(w/2),'path':[a,b],'width':w,'kind':'existing'})
for q in children(t,'via'):
 xy=tuple(map(float,child(q,'at')[1:]));sz=float(child(q,'size')[1]);net=str(child(q,'net')[-1]);vias.append({'net':net,'layers':allcu,'geom':Point(xy).buffer(sz/2),'xy':xy,'kind':'existing'})
start_n=(len(tracks),len(vias));fixed=[]
q=by['U8','10'];xy=(144.2,147)
path=findpath(q['xy'],xy,'GND','F.Cu',.23)
if path and via('GND',xy):addroute('GND','F.Cu',path,.23,'PGND escape');fixed.append('U8 PGND: cleared backside D13 obstruction')
# Actual DRC pairs identify disconnected pads, including a previous nearby-via
# optimization that had not added the final short connection to some pads.
d=json.loads((O/'drc-final.json').read_text());uuidpads={q['uuid']:q for q in pads}
pending={}
for v in d['unconnected_items']:
 for it in v['items']:
  if it['uuid'] in uuidpads:
   q=uuidpads[it['uuid']]
   if q['net'] in {'GND','+3V3','+1V8_GNSS','SYS_RAW','/NMEA2000 CAN/N2K_GND'}:pending[q['uuid']]=q
for q in pending.values():
 net=q['net'];ly='F.Cu' if on(q,'F.Cu') else 'B.Cu'
 candidates=sorted((math.dist(q['xy'],v['xy']),v['xy']) for v in vias if v['net']==net and math.dist(q['xy'],v['xy'])<12)
 for dist,xy in candidates[:7]:
  w=.4 if q['ref'] in {'U1','C1','C2','C3','C26','C27','C28','C29','C30','C31','C32','D13','J9'} else .2
  path=findpath(q['xy'],xy,net,ly,w,5)
  if path:addroute(net,ly,path,w,'DRC power/ground cleanup');fixed.append(q['ref']+'.'+q['pin']+' -> '+net);break
print('Ground/power cleanup',len(fixed),flush=True)
# Route supply input paths with wider tracks. No topology or part changes.
supply_nets=['NMEA_ISO_5V','SYS_RAW','VBAT_PROT','VBUS_5V','VEXT_CHG','SOLAR_5V','QWIIC_3V3','/NMEA2000 CAN/N2K_NET_S','/NMEA2000 CAN/N2K_FUSED','/NMEA2000 CAN/N2K_VIN','/NMEA2000 CAN/N2K_5V']
supply_pending=[]
for net in supply_nets:
 ps=netpads.get(net,[]);parent=list(range(len(ps)))
 def rt(i):
  while parent[i]!=i:i=parent[i]
  return i
 # Skip plane-distributed SYS_RAW except the moved D13 cathode.
 if net=='SYS_RAW':continue
 edges=sorted((math.dist(a['xy'],b['xy']),i,j) for i,a in enumerate(ps) for j,b in enumerate(ps[:i]))
 for _,i,j in edges:
  if rt(i)==rt(j):continue
  a=(ps[i]['ref'],ps[i]['pin']);b=(ps[j]['ref'],ps[j]['pin']);w=.35 if net in ['QWIIC_3V3','/NMEA2000 CAN/N2K_5V'] else .6
  if crosslink(a,b,w):parent[rt(i)]=rt(j)
  else:supply_pending.append([net,a,b])
 print('Supply reviewed:',net,flush=True)
# New D13 cathode connection to the existing SYS_RAW plane entry.
q=by['D13','1']
for _,xy in sorted((math.dist(q['xy'],v['xy']),v['xy']) for v in vias if v['net']=='SYS_RAW')[:6]:
 path=findpath(q['xy'],xy,'SYS_RAW','B.Cu',.6,8)
 if path:addroute('SYS_RAW','B.Cu',path,.6,'NMEA OR output');fixed.append('D13.1 -> SYS_RAW');break
live.write_text('(\n'+'\n'.join(dump(v) for v in t)+'\n)\n');(O/'working-hash.txt').write_text(sha(live))
r={'moved':['D13',53.25,48.5],'fixed':fixed,'supply_pending':supply_pending,'tracks_added':len(tracks)-start_n[0],'vias_added':len(vias)-start_n[1]}
(O/'incremental.json').write_text(json.dumps(r,ensure_ascii=False,indent=2));print('Incremental pass:',len(tracks),'tracks',len(vias),'vias',flush=True)
