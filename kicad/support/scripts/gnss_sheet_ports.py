import copy,uuid,xml.etree.ElementTree as ET
from schematic_groups import *
def uid(s):return str(uuid.uuid5(uuid.NAMESPACE_URL,'sailing-a4-20261208:'+s))
def pins(z,cache):
 at=child(z,'at');x,y=xy(at);ang=float(at[3]);theta=math.radians(ang);unit=int(child(z,'unit')[1]);lib=cache[child(z,'lib_id')[1]]
 for u in children(lib,'symbol'):
  if int(u[1].rsplit('_',2)[-2]) not in [0,unit]:continue
  for p in children(u,'pin'):
   a,b=xy(child(p,'at'));pa=float(child(p,'at')[3]);yield str(child(p,'number')[1]),(round(x+a*math.cos(theta)+b*math.sin(theta),5),round(y-a*math.sin(theta)-b*math.cos(theta),5)),(pa+ang)%360

def labelize(t,netxml,selected):
 t=copy.deepcopy(t);cache={s[1]:s for s in children(child(t,'lib_symbols'),'symbol')};wires=children(t,'wire');pos={};parent={}
 def find(p):
  parent.setdefault(p,p)
  if parent[p]!=p:parent[p]=find(parent[p])
  return parent[p]
 def union(a,b):parent[find(a)]=find(b)
 for w in wires:
  a,b=[xy(q) for q in walk(w,'xy')];union(a,b)
 for z in children(t,'symbol'):
  for pn,p,a in pins(z,cache):pos[(getprop(z,'Reference'),pn)]=(p,a);find(p)
 for typ in ['junction','label','global_label']:
  for z in children(t,typ):find(xy(child(z,'at')))
 for w in wires:
  a,b=[xy(q) for q in walk(w,'xy')]
  for p in list(parent):
   if min(a[0],b[0])-.0001<=p[0]<=max(a[0],b[0])+.0001 and min(a[1],b[1])-.0001<=p[1]<=max(a[1],b[1])+.0001 and abs((p[0]-a[0])*(b[1]-a[1])-(p[1]-a[1])*(b[0]-a[0]))<.001:union(a,p)
 targets={};ends=[]
 for net in netxml.findall('nets/net'):
  name=net.get('name').rsplit('/',1)[-1]
  if name not in selected:continue
  for q in net.findall('node'):
   key=q.get('ref'),q.get('pin')
   if key in pos:
    p,a=pos[key];targets[find(p)]=name;ends.append((key,p,a,name))
 for z in list(t):
  if not isinstance(z,list):continue
  if z[0]=='wire':p=xy(next(walk(z,'xy')))
  elif z[0] in ['label','global_label','junction']:p=xy(child(z,'at'))
  else:continue
  if find(p) in targets:t.remove(z)
 for key,(x,y),angle,name in ends:
  d=3.81;r=math.radians(angle);ex=round(x-d*math.cos(r),5);ey=round(y+d*math.sin(r),5)
  t.append(parse(f'(wire (pts (xy {x} {y}) (xy {ex} {ey})) (stroke (width 0) (type default)) (uuid "{uid(str(key)+"stub")}"))'))
  # Long labels to the outside of each IC, and horizontal for test points.
  la=180 if angle==0 else 0
  just='right' if la==180 else 'left'
  t.append(parse(f'(global_label "{name}" (shape passive) (at {ex} {ey} {la}) (effects (font (size 0.889 0.889)) (justify {just})) (uuid "{uid(str(key)+"label")}"))'))
 # 1.8V crosses the new GNSS sheet boundary.
 for z in children(t,'label'):
  if z[1]=='+1V8_GNSS':z[0]=Atom('global_label');z.insert(2,[Atom('shape'),Atom('passive')])
 return t
