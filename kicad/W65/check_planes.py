"""RB01 W65 fill regression. Run after KiCad refill, Python 3.10+ and Shapely 2.x. Dimensions in mm relative to (100,100) mm. See plane-review.md for limits."""
"""Small lossless atom/string-aware KiCad S-expression helpers (stdlib only)."""
import json,re
class Atom(str): pass
def parse(text):
    stack=[]; root=None
    for t in re.findall(r'"(?:\\.|[^"\\])*"|[()]|[^\s()]+',text):
        if t=='(':
            v=[]
            if stack:stack[-1].append(v)
            else:root=v
            stack.append(v)
        elif t==')':stack.pop()
        else:stack[-1].append(json.loads(t) if t.startswith('"') else Atom(t))
    assert not stack
    return root
def dump(v):
    if isinstance(v,list):return '('+' '.join(dump(x) for x in v)+')'
    return str(v) if isinstance(v,Atom) else json.dumps(str(v),ensure_ascii=False)
def children(v,k):return [x for x in v if isinstance(x,list) and x and x[0]==k]
def child(v,k):return next((x for x in children(v,k)),None)
def walk(v,k):
    for x in v:
        if isinstance(x,list):
            if x and x[0]==k:yield x
            yield from walk(x,k)
def setprop(v,key,value):
    p=next((x for x in children(v,'property') if x[1]==key),None)
    if p:p[2]=value
    else:v.append([Atom('property'),key,value,[Atom('at'),Atom('0'),Atom('0'),Atom('0')],[Atom('effects'),[Atom('font'),[Atom('size'),Atom('1.27'),Atom('1.27')]],Atom('hide')]])
def getprop(v,key,default=''):
    return next((x[2] for x in children(v,'property') if x[1]==key),default)

from pathlib import Path
import shapely as sh
from shapely.geometry import Polygon,LineString,Point,box
from shapely.ops import unary_union as union
from collections import defaultdict,Counter
import sys,math
def t(x,n):return child(x,n)[1]
def xy(x):return tuple(round(float(i)-100,6) for i in x[1:3])
def net(v):return t(v,'net').split('/')[-1]
def seg(v):return LineString([xy(child(v,i)) for i in ('start','end')])
def layer(v):return t(v,'layer')
def via(v):return Point(xy(child(v,'at')))
def dia(v):return float(t(v,'size'))
def parsefile(f):
 a=parse(Path(f).read_text())
 z=defaultdict(list)
 for q in children(a,'zone'):
  if not child(q,'name') or child(q,'keepout'):continue
  for p in children(q,'filled_polygon'):
   geom=Polygon([xy(u) for u in children(child(p,'pts'),'xy')]).buffer(0)
   z[t(q,'name')].append(geom)
 Z={k:union(v) for k,v in z.items()}
 V=defaultdict(list)
 for v in children(a,'via'):V[net(v)].append(v)
 T=defaultdict(list)
 for v in children(a,'segment'):
  T[(layer(v),net(v))].append(v)
 return a,Z,V,T
def polys(g):return sorted([i for i in sh.get_parts(g) if i.area>.00001],key=lambda i:-i.area)
def islands(z,V):return [(p,[xy(child(v,'at')) for v in V['GND'] if p.distance(via(v))<dia(v)/2-.002]) for p in polys(z)]
import hashlib,cmath
def pathline(v):
 if v[0]=='segment':return seg(v)
 a,m,b=[complex(*xy(child(v,r))) for r in ['start','mid','end']]
 w=(b-a)/(m-a)
 c=a+(m-a)*(w-abs(w)**2)/(2j*w.imag)
 st=cmath.phase(a-c);df=(cmath.phase(b-c)-st)%(math.pi*2)
 if (cmath.phase(m-c)-st)%(math.pi*2)>df:df-=math.pi*2
 z=[c+abs(a-c)*cmath.exp(1j*(st+df*i/256)) for i in range(257)]
 return LineString([(i.real,i.imag) for i in z])
def report(f):
 a,Z,V,T=parsefile(f)
 for q in children(a,'arc'):T[layer(q),net(q)].append(q)
 result={'sha256':hashlib.sha256(Path(f).read_bytes()).hexdigest(),'vias':sum(map(len,V.values())),'GND_vias':len(V['GND'])}
 ls=Z['L2 continuous SYSTEM GND']
 result['L2_parts']=len(polys(ls))
 result['L2_connected_GND_vias']=sum(ls.contains(via(v)) for v in V['GND'])
 result['L3_parts']={k:len(polys(g)) for k,g in Z.items() if k.startswith(('L3','SD card'))}
 result['L3_area_mm2']={k:round(g.area,3) for k,g in Z.items() if k.startswith(('L3','SD card'))}
 result['L3_trunk_3mm_U10_to_U1']=any(p.contains(Point(31.61,44.90)) and p.contains(Point(32.90,46.875)) and p.contains(Point(10.36,10.10)) for p in polys(Z['L3 main 3V3'].buffer(-1.50,quad_segs=60)))
 result['SD_switch_pad_vias_inside_L3_zone']=all(Z['SD card switched 3V3'].contains(via(v)) for v in V['SD_3V3'])
 z=Z['L4 stitched GND']
 result['L4_total_mm2']=round(z.area,3)
 result['L4_largest_mm2']=round(polys(z)[0].area,3)
 result['L4_parts']=len(polys(z));result['L4_areas_and_L2_vias']=[]
 for p in polys(z):
  pts=[xy(child(v,'at')) for v in V['GND'] if ls.contains(via(v)) and p.distance(via(v))<dia(v)/2-.002]
  result['L4_areas_and_L2_vias'].append(dict(mm2=round(p.area,3),count=len(pts),via_xy_mm=pts))
 result['L4_below_2_vias']=sum(el['count']<2 for el in result['L4_areas_and_L2_vias'])
 result['sample_widths_mm']={}
 for label,k,x,u,v in [('under GNSS','L3 residual SYSTEM GND',36.6,10.2,15.0),('at U1','L4 stitched GND',10.35,11,13.6),('at buzzer','L4 stitched GND',7.05,12.1,14.6)]:
  s=Z[k].intersection(LineString([(x,u),(x,v)]));result['sample_widths_mm'][label]=round(max([i.length for i in sh.get_parts(s)] or [0]),5)
 result['L4_projection_outside_target_mm2']={}
 for n in ('HOST_PPS_3V3','HOST_RX_3V3','BUZZ_PWM','BNO_SDA','BNO_INT_N','GNSS_TX_1V8','GNSS_RX_1V8','HOST_TX_3V3','SD_MOSI','SD_MISO','SD_CS_N','SD_DAT1','UI_SDA','UI_SCL','BNO_SCL','SVC_TX','SVC_RX','GNSS_PPS_1V8'):
  target='L3 GNSS 1V8' if n.startswith(('GNSS','SVC')) else 'L3 main 3V3'
  assert T['B.Cu',n],n
  g=union([pathline(v).buffer(float(t(v,'width'))/2) for v in T['B.Cu',n]]).difference(union([via(j).buffer(.55)for j in V[n]]))
  if g.area<1e-7:result.setdefault('entirely_in_via_radius',[]).append(n)
  result['L4_projection_outside_target_mm2'][n]=round(g.difference(Z[target]).area,7)
 result['L4_other_nets_crossing_plane_gaps_mm']={}
 for (l,n),ts in T.items():
  if l!='B.Cu' or n in result['L4_projection_outside_target_mm2']:continue
  g=union([pathline(v)for v in ts]).difference(union([via(j).buffer(.55)for j in V[n]]))
  gap=g.difference(union([Z[k]for k in result['L3_parts']])).length
  if gap>.0001:result['L4_other_nets_crossing_plane_gaps_mm'][n]=round(gap,4)
 result['GNSS_fences']={}
 for k,x,u in [('left',30.90,31.86),('right',33.4,34.5)]:
  pts=sorted([xy(child(v,'at'))for v in V['GND'] if x<via(v).x<u and 10.5<via(v).y<26.2],key=lambda p:p[1])
  result['GNSS_fences'][k]=dict(via_xy_mm=pts,max_step_mm=round(max(math.dist(p,q)for p,q in zip(pts,pts[1:])),5))
 result['RF_SD_USB_checks']={}
 ca=ls.union(box(0,0,6.6,6.5)).union(box(25,0,40,10.3))
 for n in ['GNSS_RF_FEED','RF_IN','LORA_RF_ANT','WIFI_ONBOARD_RF','GNSS_ANT_MATCHED','LORA_RF','Net-(AE1-FTE2)','Net-(AE1-FTE3)','Net-(AE1-RF)','Net-(AE2-RF)','Net-(C44-Pad2)','Net-(C46-Pad2)','WIFI_RF','SD_SCK','SD_SCK_SRC','USB_DP','USB_DN']:
  ts=T['F.Cu',n];assert ts,n
  ref=ls if n.startswith(('SD_','USB')) else ca
  geom=sorted((list(pathline(v).coords),float(t(v,'width'))) for v in ts)
  result['RF_SD_USB_checks'][n]=dict(geometry_sha256=hashlib.sha256(json.dumps(geom).encode()).hexdigest(),vias=len(V[n]),all_L1=not any(l!='F.Cu'and m==n and st for (l,m),st in T.items()),no_reference_mm=round(sum(pathline(t).difference(ref).length for t in ts),6))
 result['U13_land_intrusions']= [(n,xy(child(v,'at')))for n,vs in V.items() for v in vs if via(v).distance(box(24.6,17.85,27.2,19.65))<dia(v)/2-1e-8]
 result['via_dimensions_land_drill_mm']=dict(Counter('%s/%s'%(dia(v),t(v,'drill'))for n,vs in V.items()for v in vs))
 return result
if __name__=='__main__':
 path=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent/'raceboat.kicad_pcb'
 r=report(path);print(json.dumps(r,indent=2))
 assert r['L2_parts']==1 and r['GND_vias']==r['L2_connected_GND_vias']
 assert len(r['L3_parts'])==5 and all(i==1 for i in r['L3_parts'].values())
 assert r['L3_trunk_3mm_U10_to_U1'] and r['SD_switch_pad_vias_inside_L3_zone']
 assert not r['L4_below_2_vias'] and not r['U13_land_intrusions']
 assert not any(r['L4_projection_outside_target_mm2'].values())
 assert all(z['max_step_mm']<=2.000001 for z in r['GNSS_fences'].values())
 assert all(v['all_L1'] and not v['vias'] and not v['no_reference_mm']for v in r['RF_SD_USB_checks'].values())
