"""Use L3 for the isolated supply OR feeds; keep L2 entirely ground."""
from pathlib import Path
import hashlib,json
K=Path(__file__).resolve().parents[2];O=K/'support/reports/routing-r1';live=K/'sailing_device_main.kicad_pcb'
assert not (O/'layer3-feeds.json').exists(), 'Already applied; preserve later manual routing.'
(O/'before-layer3.kicad_pcb').write_bytes(live.read_bytes())
(O/'working-hash.txt').write_text(hashlib.sha256(live.read_bytes()).hexdigest())
s=(K/'support/scripts/routing_r1.py').read_text().split('# Explicit sensitive/local routes')[0]
s=s.replace("t=parse((O/'before'/live.name).read_text())", "t=parse(live.read_text())")
s=s.replace('pads=[];by={};netpads={}',"put('D13',53.25,48.5)\npads=[];by={};netpads={}")
exec(compile(s,str(K/'support/scripts/routing_r1.py'),'exec'),globals())
for q in children(t,'segment'):
 a=tuple(map(float,child(q,'start')[1:]));b=tuple(map(float,child(q,'end')[1:]));w=float(child(q,'width')[1]);ly=str(child(q,'layer')[1]);net=str(child(q,'net')[-1]);tracks.append({'net':net,'layers':[ly],'geom':LineString([a,b]).buffer(w/2),'path':[a,b],'width':w,'kind':'existing'})
for q in children(t,'via'):
 xy=tuple(map(float,child(q,'at')[1:]));sz=float(child(q,'size')[1]);net=str(child(q,'net')[-1]);vias.append({'net':net,'layers':allcu,'geom':Point(xy).buffer(sz/2),'xy':xy,'kind':'existing'})
results=[]
for pin,xy in [('2',(154.725,149.85)),('1',(151.775,149.85))]:
 q=by['D13',pin];net=q['net'];stub=findpath(q['xy'],xy,net,'B.Cu',.6)
 if not stub or not via_allowed(net,xy):results.append([pin,'no legal via']);continue
 if net=='NMEA_ISO_5V':targets=[by['U20','6']['xy']]
 else:targets=[v['xy'] for v in sorted(vias,key=lambda v:math.dist(v['xy'],xy)) if v['net']==net][:8]
 for target in targets:
  path=findpath(xy,target,net,'In2.Cu',.8,8)
  if path and via(net,xy,'supply'):
   addroute(net,'B.Cu',stub,.6,'OR diode escape');addroute(net,'In2.Cu',path,.8,'L3 supply feeder');results.append([pin,'routed',xy,target]);break
 else:results.append([pin,'no legal L3 path'])
# Remove disconnected scraps rather than retaining copper islands. This changes
# zone-fill policy, not clearance constraints or any isolation boundary.
for z in children(t,'zone'):
 if child(z,'keepout'):continue
 fill=child(z,'fill');child(fill,'island_removal_mode')[1]=Atom('0')
live.write_text('(\n'+'\n'.join(dump(v) for v in t)+'\n)\n');(O/'working-hash.txt').write_text(sha(live))
(O/'layer3-feeds.json').write_text(json.dumps(results,indent=2));print(results)
