"""Exploratory R1 placement/routing. Rebuild only this in-progress draft, never later edits.
Uses the captured C15 board and exact existing pads/nets. Not a fabrication autorouter.
"""
from pathlib import Path
import sys,json,math,uuid,hashlib,heapq,time
sys.path.insert(0,'/tmp/sailing-routing-deps')
import numpy as np
from shapely.geometry import Point,LineString,Polygon,box
from shapely.affinity import rotate,translate
from shapely.ops import unary_union
from shapely import contains_xy
from support_sexpr import *
K=Path(__file__).resolve().parents[2];O=K/'support/reports/routing-r1';live=K/'sailing_device_main.kicad_pcb'
assert not (O/'complete.json').exists(), 'R1 initial pass is archived; do not overwrite later manual work.'
state=O/'working-hash.txt'
sha=lambda q:hashlib.sha256(q.read_bytes()).hexdigest()
assert sha(live)==(state.read_text().strip() if state.exists() else sha(O/'before'/live.name)), 'Manual changes detected; do not rebuild.'
t=parse((O/'before'/live.name).read_text());fps={getprop(f,'Reference'):f for f in children(t,'footprint')}
def num(x): return Atom(str(round(float(x),6)))
def put(r,x,y,angle=None):
 f=fps[r];a=child(f,'at');old=float(a[3]) if len(a)>3 else 0
 a[1:3]=[num(x+100),num(y+100)]
 if angle is not None:
  if len(a)>3:a[3]=num(angle)
  else:a.append(num(angle))
  for pad in children(f,'pad'):
   pa=child(pad,'at');v=(float(pa[3]) if len(pa)>3 else old)+angle-old
   if len(pa)>3:pa[3]=num(v)
   else:pa.append(num(v))
placements=[('L1',46.3,47,-90),('C26',42.6,43.5,90),('C27',46.3,40.5,90),('C28',50,40.5,90),('C29',42.6,50.75,-90),('C30',46,52.5,0),('C31',49.75,52.5,0),('C32',53.5,52.5,0),('C33',38.5,47.25,180),('R33',39,43.2,0),('R34',39,50.8,0),('R35',39,52.5,180),('R36',38.5,45.2,0),('Y1',49.5,5.5,0),('C10',46,3.2,180),('C11',53,3.2,0),('C7',45.6,6.5,180),('C8',42.3,6.2,180)]
for x in placements:put(*x)
# Module supply enters at pads 20/21 along its bottom edge.
for i,x in enumerate([31,34,37],1):
 row=('C'+str(i),x,36.5,-90);placements.append(row);put(*row)
row=('C4',27,36.2,180);placements.append(row);put(*row)
# Existing U2, U1, GNSS, all connectors, buzzer and NMEA remain in place.
pads=[];by={};netpads={}
for r,f in fps.items():
 a=child(f,'at');fx,fy=map(float,a[1:3]);fa=float(a[3]) if len(a)>3 else 0
 for pd in children(f,'pad'):
  ly=child(pd,'layers')[1:];cu=[s for s in ly if s.endswith('.Cu')]
  if not cu:continue
  at=child(pd,'at');px,py=map(float,at[1:3]);ang=math.radians(-fa)
  x=fx+px*math.cos(ang)-py*math.sin(ang);y=fy+px*math.sin(ang)+py*math.cos(ang)
  w,h=map(float,child(pd,'size')[1:]);pa=float(at[3]) if len(at)>3 else fa
  # Rectangular envelope is conservative for rounded/oval pads.
  g=Point(0,0).buffer(w/2,quad_segs=12) if pd[3]=='circle' else box(-w/2,-h/2,w/2,h/2)
  g=translate(rotate(g,-pa,origin=(0,0)),x,y)
  net=child(pd,'net');net=str(net[-1]) if net else '__NONE__'+r+str(pd[1])
  q={'ref':r,'pin':str(pd[1]),'net':net,'xy':(x,y),'layers':cu,'geom':g,'width':w,'height':h,'angle':pa,'uuid':str(child(pd,'uuid')[1]),'type':str(pd[2])}
  pads.append(q);by[r,str(pd[1])]=q;netpads.setdefault(net,[]).append(q)
# Full-depth isolation gaps are inherited, never deleted or bridged.
barriers=[]
for z in children(t,'zone'):
 if child(z,'keepout'):
  poly=child(child(z,'polygon'),'pts');barriers.append(Polygon([(float(v[1]),float(v[2])) for v in poly[1:]]))
# Antenna reservations: physical placements/ground requirements await chosen MPN.
# Keep signal/via routing out, but do NOT invent all-layer copper cutouts.
rf_reserves=[box(108,100,132,106),box(177,100,200,103.5)]
footprint_keepouts=[]
for f in fps.values():
 for z in children(f,'zone'):
  if child(z,'keepout'):
   ly=child(z,'layer')[1];poly=child(child(z,'polygon'),'pts')
   footprint_keepouts.append((ly,Polygon([(float(v[1]),float(v[2])) for v in poly[1:]])))
tracks=[];vias=[];failures=[];connected=[]
edge=box(100.5,100.5,199.5,161.5)
allcu=['F.Cu','In1.Cu','In2.Cu','B.Cu']
def on(q,ly):return ly in q['layers'] or '*.Cu' in q['layers']
def blocked(net,ly,width,extra=.205):
 geos=[q['geom'].buffer(extra+width/2,join_style=2) for q in pads if q['net']!=net and on(q,ly)]
 geos += [q['geom'].buffer(extra+width/2) for q in tracks+vias if q['net']!=net and ly in q['layers']]
 geos += [g.buffer(width/2+.02) for g in barriers+rf_reserves]
 geos += [g.buffer(width/2+.02) for layer,g in footprint_keepouts if layer==ly]
 return unary_union(geos)
def clear(points,obs,width):
 line=LineString(points)
 return edge.buffer(-width/2).covers(line) and not line.intersects(obs)
def compact(points):
 out=[]
 for q in points:
  q=tuple(round(v,6) for v in q)
  if out and math.dist(out[-1],q)<1e-5:continue
  if len(out)>1:
   a,b=out[-2:];v=(b[0]-a[0],b[1]-a[1]);w=(q[0]-b[0],q[1]-b[1])
   if abs(v[0]*w[1]-v[1]*w[0])<1e-7 and v[0]*w[0]+v[1]*w[1]>0:out.pop()
  out.append(q)
 return out
def findpath(a,b,net,ly,w=.2,limit=8):
 obs=blocked(net,ly,w);ax,ay=a;bx,byy=b;dx=bx-ax;dy=byy-ay;z=min(abs(dx),abs(dy));sx=1 if dx>=0 else -1;sy=1 if dy>=0 else -1
 candidates=[[a,b],[a,(bx,ay),b],[a,(ax,byy),b],[a,(ax+sx*z,ay+sy*z),b],[a,(bx-sx*z,byy-sy*z),b]]
 for path in sorted(candidates,key=lambda v:sum(math.dist(v[i],v[i+1]) for i in range(len(v)-1))):
  if clear(path,obs,w):return compact(path)
 # Grid search is only a fallback for short local digital/analog connections.
 for margin in [2,limit]:
  step=.2;x0=math.floor((min(ax,bx)-margin)/step)*step;y0=math.floor((min(ay,byy)-margin)/step)*step
  nx=int((abs(dx)+2*margin)/step)+3;ny=int((abs(dy)+2*margin)/step)+3
  xs=x0+np.arange(nx)*step;ys=y0+np.arange(ny)*step
  xx,yy=np.meshgrid(xs,ys);mask=contains_xy(obs,xx,yy)|~contains_xy(edge.buffer(-w/2),xx,yy)
  def nearby(q):
   ix=round((q[0]-x0)/step);iy=round((q[1]-y0)/step);ns=[]
   for i in range(max(0,ix-4),min(nx,ix+5)):
    for j in range(max(0,iy-4),min(ny,iy+5)):
     if not mask[j,i] and clear([q,(xs[i],ys[j])],obs,w):ns.append((math.dist(q,(xs[i],ys[j])),(i,j)))
   return sorted(ns)[:8]
  starts=nearby(a);ends=nearby(b)
  if not starts or not ends:continue
  endmap={q:d for d,q in ends};pq=[];dist={};parent={}
  for d,q in starts:dist[q]=d;parent[q]=None;heapq.heappush(pq,(d+math.dist((xs[q[0]],ys[q[1]]),b),d,q))
  steps=0;found=None
  while pq and steps<70000:
   _,cost,q=heapq.heappop(pq)
   if cost>dist.get(q,1e9):continue
   if q in endmap:found=q;break
   steps+=1;i,j=q
   for di,dj in [(1,0),(-1,0),(0,1),(0,-1),(1,1),(-1,1),(1,-1),(-1,-1)]:
    u,v=i+di,j+dj
    if not(0<=u<nx and 0<=v<ny) or mask[v,u]:continue
    if di and dj and (mask[j,u] or mask[v,i]):continue
    nc=cost+step*(1.414213562 if di and dj else 1)
    if nc<dist.get((u,v),1e9):
     dist[u,v]=nc;parent[u,v]=q;h=math.dist((xs[u],ys[v]),b);heapq.heappush(pq,(nc+h,nc,(u,v)))
  if found:
   rev=[];q=found
   while q is not None:rev.append((xs[q[0]],ys[q[1]]));q=parent[q]
   path=compact([a]+list(reversed(rev))+[b])
   if clear(path,obs,w):return path
 return None

def addroute(net,ly,path,w=.2,kind='local'):
 if not path or len(path)<2:return
 for a,b in zip(path,path[1:]):
  if math.dist(a,b)<1e-6:continue
  t.append(parse(f'(segment (start {a[0]} {a[1]}) (end {b[0]} {b[1]}) (width {w}) (layer "{ly}") (net {json.dumps(net)}) (uuid "{uuid.uuid4()}"))'))
  tracks.append({'net':net,'layers':[ly],'geom':LineString([a,b]).buffer(w/2),'path':[a,b],'width':w,'kind':kind})
def via(net,xy,kind='power'):
 x,y=xy;g=Point(x,y).buffer(.3)
 if any(math.dist(v['xy'],xy)<.56 for v in vias):return False
 if any(g.intersects(v) for ly,v in footprint_keepouts):return False
 for q in pads+tracks+vias:
  if q['net']!=net and g.distance(q['geom'])<.205:return False
 if any(g.intersects(v) for v in barriers+rf_reserves) or not edge.covers(g):return False
 t.append(parse(f'(via (at {x} {y}) (size 0.6) (drill 0.3) (layers "F.Cu" "B.Cu") (net {json.dumps(net)}) (uuid "{uuid.uuid4()}"))'))
 vias.append({'net':net,'layers':allcu,'geom':g,'xy':xy,'kind':kind});return True

def link(a,b,w=.2,manual=None):
 pa,pb=by[a],by[b];assert pa['net']==pb['net'],(a,b,pa['net'],pb['net']);net=pa['net']
 layers=[ly for ly in ['F.Cu','B.Cu'] if on(pa,ly) and on(pb,ly)]
 for ly in layers:
  path=manual or findpath(pa['xy'],pb['xy'],net,ly,w)
  if path and clear(path,blocked(net,ly,w),w):addroute(net,ly,path,w);connected.append([a,b]);return True
 failures.append({'a':a,'b':b,'net':net,'reason':'No legal same-layer local path in this pass'})
 return False

def via_allowed(net,xy):
 g=Point(xy).buffer(.3)
 return (edge.covers(g) and not any(g.intersects(v) for v in barriers+rf_reserves+[g for ly,g in footprint_keepouts])
  and not any(math.dist(v['xy'],xy)<.56 for v in vias)
  and not any(q['net']!=net and g.distance(q['geom'])<.205 for q in pads+tracks+vias))
def crosslink(a,b,w=.2):
 pa,pb=by[a],by[b];net=pa['net'];assert net==pb['net']
 common=[ly for ly in ['F.Cu','B.Cu'] if on(pa,ly) and on(pb,ly)]
 for ly in common:
  path=findpath(pa['xy'],pb['xy'],net,ly,w)
  if path:addroute(net,ly,path,w,'interconnect');connected.append([a,b]);return True
 # One outer-layer transition close to a terminal; leave L2/L3 free of signals.
 for src,dst in [(pa,pb),(pb,pa)]:
  sl='F.Cu' if on(src,'F.Cu') else 'B.Cu';dl='B.Cu' if sl=='F.Cu' else 'F.Cu'
  if not on(dst,dl):continue
  fa=child(fps[src['ref']],'at');ang0=math.atan2(src['xy'][1]-float(fa[2]),src['xy'][0]-float(fa[1]))
  tries=0
  for radius in [1.1,1.5,2,2.8]:
   for angle in [ang0,0,math.pi/2,math.pi,-math.pi/2,math.pi/4,-math.pi/4]:
    xy=(round(src['xy'][0]+radius*math.cos(angle),3),round(src['xy'][1]+radius*math.sin(angle),3))
    if not via_allowed(net,xy) or not clear([src['xy'],xy],blocked(net,sl,w),w):continue
    path=findpath(xy,dst['xy'],net,dl,w)
    tries+=1
    if path and via(net,xy,'signal' if w<.4 else 'supply'):
     addroute(net,sl,[src['xy'],xy],w,'escape');addroute(net,dl,path,w,'interconnect');connected.append([a,b]);return True
    if tries>=5:break
   if tries>=5:break
 # If both terminals are on the same crowded outer side, use two vias.
 if common:
  sl=common[0];dl='B.Cu' if sl=='F.Cu' else 'F.Cu'
  def escapes(q):
   out=[];fa=child(fps[q['ref']],'at');a0=math.atan2(q['xy'][1]-float(fa[2]),q['xy'][0]-float(fa[1]))
   obs=blocked(net,sl,w)
   for r in [1.1,1.6,2.3,3]:
    for ang in [a0,0,math.pi/2,math.pi,-math.pi/2]:
     xy=(round(q['xy'][0]+r*math.cos(ang),3),round(q['xy'][1]+r*math.sin(ang),3))
     if via_allowed(net,xy) and clear([q['xy'],xy],obs,w):out.append(xy)
     if len(out)>=4:return out
   return out
  ea,eb=escapes(pa),escapes(pb)
  for _,a1,b1 in sorted((math.dist(a1,b1),a1,b1) for a1 in ea for b1 in eb)[:6]:
   if math.dist(a1,b1)<.56:continue
   path=findpath(a1,b1,net,dl,w)
   if path and via(net,a1,'signal') and via(net,b1,'signal'):
    addroute(net,sl,[pa['xy'],a1],w,'escape');addroute(net,dl,path,w,'interconnect');addroute(net,sl,[b1,pb['xy']],w,'escape');connected.append([a,b]);return True
 return False

# Explicit sensitive/local routes before general control signals.
for a,b,w in [(('U2','27'),('Y1','1'),.2),(('U2','26'),('Y1','2'),.2),(('Y1','1'),('C10','1'),.2),(('Y1','2'),('C11','1'),.2),(('U2','9'),('C9','1'),.2), (('U2','3'),('C5','1'),.25),(('U2','28'),('C7','1'),.2), (('C5','1'),('C6','1'),.3),(('C7','1'),('C8','1'),.3), (('U8','3'),('C33','1'),.2),(('U8','5'),('R34','2'),.2),(('R34','2'),('R35','1'),.2),(('U8','14'),('R33','2'),.2),(('U8','2'),('R36','2'),.2)]:link(a,b,w)
# Switch nodes: no vias. Narrow only at existing QFN pads, then broaden.
for pin,lpin,route in [('11','1',[(142.775,146.5),(143.5,146.5),(144.2,145.8),(146.3,145.815)]),('9','2',[(142.775,147.5),(143.5,147.5),(144.2,148.2),(146.3,148.185)])]:
 net=by['U8',pin]['net'];a,b=by['U8',pin],by['L1',lpin]
 assert math.dist(a['xy'],route[0])<.001 and math.dist(b['xy'],route[-1])<.001
 # First 1.025 mm is the escape; broad section starts outside the package.
 if clear(route[:3],blocked(net,'F.Cu',.23),.23) and clear(route[2:],blocked(net,'F.Cu',.65),.65):
  addroute(net,'F.Cu',route[:3],.23,'switch');addroute(net,'F.Cu',route[2:],.65,'switch');connected.append([['U8',pin],['L1',lpin]])
 else:failures.append({'net':net,'reason':'Switch-node clearance; requires manual review'})
for a,b,w in [(('U8','13'),('C26','1'),.45),(('U8','7'),('C29','1'),.45),(('C26','1'),('C27','1'),.6),(('C27','1'),('C28','1'),.6),(('C29','1'),('C30','1'),.6),(('C30','1'),('C31','1'),.6),(('C31','1'),('C32','1'),.6)]:link(a,b,w)

# Ground connections at converter before the rest of the board.
for pin,xy in [('10',(144.2,147)),('15',(141.275,144.5))]:
 q=by['U8',pin];path=findpath(q['xy'],xy,'GND','F.Cu',.23)
 if path and via('GND',xy):addroute('GND','F.Cu',path,.23,'converter GND')
# Other short same-side nets. Deliberately leave RF, differential USB/CAN,
# long SD SPI and the unresolved audio EP for controlled follow-up routing.
skip={'USB_DM','USB_DP','SD_SCK','SD_MOSI','SD_MISO','SD_CS_N'}
exclude_refs={'U3','BZ1','J14'}
power={'GND','+3V3','+1V8_GNSS','SYS_RAW','VBAT_PROT','VBUS_5V','VEXT_CHG','QWIIC_3V3'}
priority=[]
for net,ps in netpads.items():
 if len(ps)<2 or net in skip|power or net.startswith('unconnected') or net.startswith('__NONE__'):continue
 if any(q['ref'] in exclude_refs for q in ps) or any(s in net for s in ['RF','CAN_H','CAN_L','N2K_', 'DCDC_L']):continue
 # Local point-to-point within groups, greedily connect shortest spanning edges.
 ps=[q for q in ps if q['ref'] not in exclude_refs];edges=[]
 for i,a in enumerate(ps):
  for j,b in enumerate(ps[:i]):
   d=math.dist(a['xy'],b['xy'])
   if d<=22 and any(on(a,ly) and on(b,ly) for ly in ['F.Cu','B.Cu']):edges.append((d,i,j))
 parent=list(range(len(ps)))
 def root(i):
  while parent[i]!=i:i=parent[i]
  return i
 for d,i,j in sorted(edges):
  if root(i)!=root(j):parent[root(i)]=root(j);priority.append((d,net,ps[i],ps[j]))
for d,net,a,b in sorted(priority,key=lambda v:v[0]):
 aa=(a['ref'],a['pin']);bb=(b['ref'],b['pin'])
 if any(set(map(tuple,p))=={aa,bb} for p in connected):continue
 link(aa,bb)

# Bypass-to-IC local connections, independent of how the supply reaches L3.
for a,b in [(('U1','20'),('C1','1')),(('C1','1'),('C2','1')),(('C2','1'),('C3','1')),(('C3','1'),('C4','1')),
 (('U11','1'),('C35','1')),(('U11','1'),('U11','3')),(('U11','5'),('C36','1')),
 (('U12','1'),('C41','1')),(('U12','6'),('C42','1')),(('U13','1'),('C43','1')),(('U13','6'),('C44','1')),(('U14','1'),('C45','1')),(('U14','6'),('C46','1')),(('U15','24'),('C50','1'))]:
 if by[a]['net']==by[b]['net']:crosslink(a,b,.5 if a[0] in {'U1','C1','C2','C3'} else .25)

# Complete core digital control trunks across F/B. SD is routed here for
# connectivity review only; edge-rate/return path and final timing remain open.
core_nets=['BNO_SCL','BNO_SDA','BNO_INT_N','BNO_RST_N','UI_SCL','UI_SDA','PANEL_BUTTON_N','PANEL_BUTTON2_N','HOST_RX_3V3','HOST_TX_3V3','HOST_PPS_3V3','GNSS_TX_1V8','GNSS_RX_1V8','GNSS_PPS_1V8','HOST_RESET_HIGH','QWIIC_PWR_EN','VBAT_ADC','SD_SCK','SD_MOSI','SD_MISO','SD_CS_N','MCU_GPIO38','MCU_GPIO42','CAN_TX','CAN_RX']
trunk_pending=[]
for net in core_nets:
 ps=netpads.get(net,[]);keys=[(q['ref'],q['pin']) for q in ps];parent={key:key for key in keys}
 def rt(k):
  while parent[k]!=k:k=parent[k]
  return k
 for a,b in connected:
  a,b=tuple(a),tuple(b)
  if a in parent and b in parent:parent[rt(a)]=rt(b)
 edges=sorted((math.dist(a['xy'],b['xy']),(a['ref'],a['pin']),(b['ref'],b['pin'])) for i,a in enumerate(ps) for b in ps[:i])
 for _,a,b in edges:
  if rt(a)==rt(b):continue
  if crosslink(a,b):parent[rt(a)]=rt(b)
  else:trunk_pending.append([net,a,b])

# Retry only the local connections that were blocked on their original side.
for f in failures:
 if 'a' in f and f['net'] not in core_nets:crosslink(tuple(f['a']),tuple(f['b']))

# Ground/power planes. L2 is GND with the genuine isolated bus island only.
# L3 uses +3V3/SYS_RAW/1V8 domains and fills the remainder with GND.
def zone(net,ly,points,name,priority=0,thermal=False):
 pts=' '.join(f'(xy {x+100} {y+100})' for x,y in points)
 th='yes' if thermal else 'no'
 t.append(parse(f'(zone (net {json.dumps(net)}) (layer "{ly}") (uuid "{uuid.uuid4()}") (name {json.dumps(name)}) (hatch edge 0.5) (priority {priority}) (connect_pads {"" if thermal else "yes"} (clearance 0.2)) (min_thickness 0.2) (filled_areas_thickness no) (fill yes (thermal_gap 0.3) (thermal_bridge_width 0.3) (island_removal_mode 1) (island_area_min 0)) (polygon (pts {pts})))'))
sys_poly=[(.5,.5),(99.5,.5),(99.5,61.5),(21.3,61.5),(21.3,45.5),(26.2,45.5),(26.2,37.3),(18.2,37.3),(18.2,29.8),(.5,29.8)]
bus_poly=[(.5,38.2),(17.8,38.2),(17.8,61.5),(.5,61.5)]
ng='/NMEA2000 CAN/N2K_GND'
zone('GND','In1.Cu',sys_poly,'L2 continuous SYSTEM GND')
zone(ng,'In1.Cu',bus_poly,'L2 isolated NMEA GND')
zone('GND','In2.Cu',sys_poly,'L3 residual SYSTEM GND')
zone(ng,'In2.Cu',bus_poly,'L3 isolated NMEA GND')
zone('+3V3','In2.Cu',[(18.5,6.5),(99,6.5),(99,61),(27,61),(27,36),(18.5,29.5)],'L3 main 3V3',2)
zone('SYS_RAW','In2.Cu',[(34.5,36),(53.5,36),(53.5,45),(34.5,45)],'L3 local SYS_RAW',3)
zone('+1V8_GNSS','In2.Cu',[(74,10),(98.8,10),(98.8,21.5),(74,21.5)],'L3 GNSS 1V8',2)
zone(ng,'B.Cu',[(.5,41.4),(10.8,41.4),(10.8,50.7),(.5,50.7)],'CAN LDO heat spread - isolated GND',1)
# Via fanout: power/ground only, modest length and no via-in-pad.
# All vias pass both outer sides, so clearance is checked against ALL pads.
feednets={'GND',ng,'+3V3','+1V8_GNSS','SYS_RAW'}
feed_fails=[]
for q in sorted(pads,key=lambda q:(q['ref'] not in {'U8','U2','U1','U10','U11','U17'},q['ref'])):
 net=q['net']
 if net not in feednets or q['type']!='smd':continue
 # Avoid taking switching/logic grounds through opposite-side components;
 # lateral escape stays on original component side.
 ly='F.Cu' if on(q,'F.Cu') else 'B.Cu';x,y=q['xy']
 fw=.4 if q['ref'] in {'U1','C1','C2','C3','C26','C27','C28','C29','C30','C31','C32'} else .2
 if any(v['net']==net and math.dist(v['xy'],q['xy'])<.8 for v in vias):continue
 # Prefer directly away from the IC center, then cardinal positions.
 f=fps[q['ref']];fa=child(f,'at');cx,cy=float(fa[1]),float(fa[2]);a0=math.atan2(y-cy,x-cx)
 cand=[]
 for radius in [.85,1.1,1.4,1.8,2.3]:
  for ang in [a0,0,math.pi/2,math.pi,-math.pi/2,math.pi/4,3*math.pi/4,-math.pi/4,-3*math.pi/4]:
   xx=round(x+radius*math.cos(ang),3);yy=round(y+radius*math.sin(ang),3)
   # Supply via only where the intended L3 plane exists (or connects to a future feeder).
   if net=='+3V3' and not (Polygon([(118.8,106.8),(198.7,106.8),(198.7,160.7),(127.3,160.7),(127.3,135.7),(118.8,129.2)]).contains(Point(xx,yy)) and not(134.2<xx<153.8 and 135.7<yy<145.3) and not(173.7<xx<199.1 and 109.7<yy<121.8)):continue
   if net=='+1V8_GNSS' and not(174.3<xx<198.5 and 110.3<yy<121.2):continue
   if net=='SYS_RAW' and not(134.8<xx<153.2 and 136.3<yy<144.7):continue
   if q['geom'].buffer(.15).intersects(Point(xx,yy).buffer(.3)):continue
   cand.append((radius,(xx,yy)))
 success=False
 for radius,xy in cand:
  if any(v['net']!=net and Point(xy).buffer(.3).distance(v['geom'])<.205 for v in pads+tracks+vias):continue
  obs=blocked(net,ly,fw)
  if clear([q['xy'],xy],obs,fw) and via(net,xy):
   addroute(net,ly,[q['xy'],xy],fw,'plane fanout');success=True;break
 if not success:feed_fails.append([q['ref'],q['pin'],net])
# Retry dense power/ground escapes to an already placed same-net plane via.
remaining=[]
for ref,pin,net in feed_fails:
 q=by[ref,pin];ly='F.Cu' if on(q,'F.Cu') else 'B.Cu';done=False
 candidates=sorted((math.dist(q['xy'],v['xy']),v['xy']) for v in vias if v['net']==net and math.dist(q['xy'],v['xy'])<7)
 for d,xy in candidates[:4]:
  path=findpath(q['xy'],xy,net,ly,.2,4)
  if path:addroute(net,ly,path,.2,'plane fanout retry');done=True;break
 if not done:remaining.append([ref,pin,net])
feed_fails=remaining
# Additional isolated thermal vias adjacent to the MCP1792 tab, never system GND.
for xy in [(110.3,144.4),(110.3,146.4),(108.9,147.5),(108.9,143.3)]:via(ng,xy,'thermal')
child(child(t,'title_block'),'title')[1]='Sailing device - placement and initial routing'
child(child(t,'title_block'),'rev')[1]='R1-draft'
child(child(t,'title_block'),'comment')[2]='100 x 62 mm / L2 GND / L3 power + GND / routing review'
for g in children(t,'gr_text'):
 if '| 100 x 62 mm' in str(g[1]):g[1]='R1 DRAFT | 100 x 62 mm | L2 GND / L3 POWER+GND'
 if str(g[1]).startswith('C14 USB ESD:'):g[1]='USB differential routing / antenna matching / audio EP13 remain pending.'
# Save and lock this working output hash; never overwrite unrelated later edits.
live.write_text('(\n'+'\n'.join(dump(v) for v in t)+'\n)\n');state.write_text(sha(live))
report={'revision':'R1-draft','placements':placements,'tracks':len(tracks),'vias':len(vias),'zones':sum(child(z,'keepout') is None for z in children(t,'zone')),'routed_links':connected,'local_route_failures':failures,'plane_fanout_pending':feed_fails,'trunk_pending':trunk_pending,'preserved_U2':[50,10],'note':'Initial routing pass, not fabrication approval. No RF antenna MPN/keepout or impedance stackup claimed.'}
(O/'routing.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
(O/'pads.json').write_text(json.dumps([{k:v for k,v in q.items() if k!='geom'} for q in pads],indent=2))
print(json.dumps({k:v for k,v in report.items() if k not in ['routed_links','local_route_failures','plane_fanout_pending']},indent=2));print('local pending',len(failures),'plane pending',len(feed_fails),flush=True)
