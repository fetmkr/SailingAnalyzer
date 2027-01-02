"""W65 positive X2 export from KiCad 10. Compare connectivity from plotted geometry with the schematic pin sets.
Run Python 3.10+ and Shapely 2, argument directory with four copper plots, separate drill files and netlist.xml.
"""
import csv,re,sys,math,hashlib,json
from pathlib import Path
import shapely as sh
from shapely.geometry import Point,box,LineString,Polygon
from shapely.affinity import translate
from collections import Counter,defaultdict
import xml.etree.ElementTree as ET
from check_fitcam import holes,single
if not __debug__:raise RuntimeError('do not use -O')
d=Path(sys.argv[1])
tree_xml=ET.parse(d/'netlist.xml')
sch={n.get('name'):{(p.get('ref'),p.get('pin'))for p in n.findall('node')} for n in tree_xml.findall('.//nets/net')}
assert len(sch)==151
# Compare the field values in the actual schematic export, including the external pack.
base=Path(__file__).resolve().parent
components=tree_xml.findall('.//components/comp')
refs={q.get('ref') for q in components}
assert len(refs)==len(components)==181
for mode in ['Race_I2C','Race_UART']:
 with (base/(mode+'.csv')).open(encoding='utf-8-sig',newline='') as stream:
  rows=list(csv.reader(stream))[1:]
 parts={r[0]:r for r in rows}
 assert len(rows)==len(refs) and set(parts)==refs,mode
 for q in components:
  ref=q.get('ref')
  fields={v.get('name'):v.text or '' for v in q.findall('fields/field')}
  r=parts[ref]
  assert (q.findtext('value'),fields.get('MPN',''),(q.findtext('footprint') or '').split(':')[-1])==(r[4],r[5],r[7]),(mode,ref)
  if fields.get('Manufacturer'):assert fields['Manufacturer']==r[6],(mode,ref)
 for ref,value in [('R31','2.49k'),('R77','10k'),('R79','3.3k'),('R80','68k'),('R37','470k 1%'),('R38','150k 1%')]:
  assert parts[ref][4]==value and parts[ref][1]=='실장',(mode,ref)
 for ref in ('R46','R78','R42'):assert parts[ref][1]=='미실장',(mode,ref)
for n,pinlist in {
 'VEXT_CHG':'U6.6 U6.13 R77.1',
 'GND':'U6.5 U6.8 U6.17 R78.2 R31.2 R79.2 R80.2 R38.2 C28.2 C29.2 C30.2 C31.2',
 '/Battery and charging/CE_N':'R77.2 R78.1 U6.4',
 '/Battery and charging/PACK_TS':'J4.3 U6.1',
 'VBAT':'J4.1 U6.2 U6.3',
 'Net-(U6-ISET)':'U6.16 R31.1',
 'Net-(U6-ILIM)':'U6.12 R79.1',
 'Net-(U6-TMR)':'U6.14 R80.1',
 '3V3_AON':'U8.7 U8.8 U10.1 R37.1 C28.1 C29.1 C30.1 C31.1',
 '/3V3 and watchdog/DCDC_FB':'R37.2 R38.1 U8.5'
}.items():
 assert {tuple(k.split('.')) for k in pinlist.split()}<=sch[n],n

def plot(f):
 data=f.read_text()
 assert '%FSLAX46Y46*%' in data and '%MOMM*%' in data and '%LPD*%' in data and data.strip().endswith('M02*')
 m={};geom=[];names=[];pads=[];region=None;arc=0;pin=None;net=None
 def emit(shape):
  assert net and shape.area>0,(net,shape.bounds)
  names.append(net);geom.append(shape)
 for line in data.splitlines():
  if line.startswith('%ADD'):
   k,kind,s=re.fullmatch(r'%ADD(\d+)(\w+),([^*]+)\*%',line).groups()
   a=list(map(float,s.split('X')))
   if kind=='RoundRect' and len(a)==10 and not a[9]:g=Polygon(list(zip(a[1:9:2],a[2:9:2]))).buffer(a[0],quad_segs=64)
   elif kind=='C':g=Point(0,0).buffer(a[0]/2,quad_segs=64)
   elif kind=='R':g=box(-a[0]/2,-a[1]/2,a[0]/2,a[1]/2)
   else:raise ValueError(line)
   m[k]=(g,a[0] if kind=='C' else None)
  elif line.startswith('%TO.N,'):net=line[6:-2].replace('{slash}','/')
  elif line.startswith('%TO.P,'):pin=tuple(line[6:-2].split(',')[:2])
  elif line=='%TD*%':net=pin=None
  elif line.startswith('D'):tool,r=m[line[1:-1]]
  elif line=='G36*':region=[]
  elif line=='G37*':emit(Polygon(region).buffer(0));region=None
  elif line in ('G01*','G02*','G03*'):arc={'G01*':0,'G02*':1,'G03*':-1}[line]
  elif line.startswith('X'):
   x,y,i,j,cmd=re.fullmatch('X(-?[0-9]+)Y(-?[0-9]+)(?:I(-?[0-9]+)J(-?[0-9]+))?D0([123])[*]',line).groups()
   xy=(int(x)/1e6,-int(y)/1e6)
   if region is not None:
    assert not arc and ((not region and cmd=='2')or(region and cmd=='1'))
    region.append(xy)
   elif cmd=='3':
    if pin:pads.append((len(geom),pin,xy))
    emit(translate(tool,*xy))
   elif cmd=='1':
    assert r
    pts=[prev,xy]
    if arc:
     center=(prev[0]+int(i)/1e6,prev[1]-int(j)/1e6)
     def arg(p):return math.atan2(p[1]-center[1],p[0]-center[0])
     t=arg(prev);s=arc*((arc*(arg(xy)-t))%(2*math.pi));rad=math.dist(center,prev)
     pts=[(center[0]+rad*math.cos(t+s*l/256),center[1]+rad*math.sin(t+s*l/256))for l in range(257)]
    emit(LineString(pts).buffer(r/2,quad_segs=64))
   prev=xy
  elif line.startswith(('%LPC','Y','%LM','%LS','%LR','%SR','%AB')):raise ValueError(line)
 assert region is None and geom
 return names,geom,pads
H=[(p,w) for p,w,k in holes(single(d,'*-PTH.drl')) if k]
M=[(p,w) for p,w,k in holes(single(d,'*-NPTH.drl'))]
from check_planes import parsefile, xy, child, t
_,_,via_by_net,_=parsefile(base/'raceboat.kicad_pcb')
wanted=Counter((*xy(child(v,'at')),float(t(v,'drill')))for vs in via_by_net.values()for v in vs)
actual=Counter((round(p.x-100,6),round(p.y-100,6),w)for p,w in H)
# KiCad Excellon uses 0.001 mm coordinates. Pair the remainder within half of one output increment per axis.
assert len(M)==3 and actual.total()==wanted.total()
free=list((actual-wanted).elements())
for x,y,dr in (wanted-actual).elements():
 matches=[pt for pt in free if pt[2]==dr and max(abs(pt[0]-x),abs(pt[1]-y))<=.00050001]
 assert len(matches)==1,(x,y,dr,matches)
 free.remove(matches[0])
assert not free,free
through=sh.union_all([p.buffer(w/2,quad_segs=64)for p,w in H+M])
parent={};marked=defaultdict(list);stats={'schematic_nets':len(sch),'vias':len(H),'NPTH':len(M),'plots':{}}
def root(i):
 parent.setdefault(i,i)
 if parent[i]!=i:parent[i]=root(parent[i])
 return parent[i]
def join(a,b):parent[root(a)]=root(b)
allpins=defaultdict(set)
features=set()
mechanical=set()
def normalise(f):
 return hashlib.sha256(('\n'.join(l for l in f.read_text().splitlines() if 'CreationDate' not in l and not l.startswith(('G04 Created','; DRILL file')))+'\n').encode()).hexdigest()
stats['drill_sha256_no_timestamp']={f.name:normalise(f) for f in sorted(d.glob('*.drl'))}

for suffix in ['gtl','g1','g2','gbl']:
 f=single(d,'*.'+suffix)
 N,G,P=plot(f)
 K=sh.STRtree(G)
 for i,g in enumerate(G):
  for j in K.query(g,predicate='intersects'):
   assert N[i]==N[j],(suffix,N[i],N[j],g.bounds,G[j].bounds)
 pieces=[q for q in sh.get_parts(sh.union_all(G).difference(through)) if q.area>1e-7]
 tree=sh.STRtree(pieces)
 features.update((suffix,j) for j in range(len(pieces)))
 for i,(p,w) in enumerate(H):
  # Connectivity only. This 5 um probe does not represent a process tolerance.
  ring=p.buffer(w/2+.005,quad_segs=64)
  at=tree.query(ring,predicate='intersects')
  assert len(at)==1,(suffix,i,p,at)
  j=int(at[0])
  join(('hole',i),(suffix,j))
 for idx,pin,pt in P:
  js=tree.query(G[idx],predicate='intersects')
  assert len(js)==1,(pin,pt,js)
  net=N[idx]
  if net=='N/C':mechanical.add((suffix,int(js[0])))
  if net!='N/C':
   assert pin in sch[net],(pin,net)
   marked[(suffix,int(js[0]))].append(net)
   allpins[net].add(pin)
 stats['plots'][suffix]={'sha256_no_timestamp':normalise(f),'pad_flashes':len(P),'pieces_after_drill':len(pieces)}
stats['BOM_rows_per_variant_including_BT1']=len(refs)
stats['schematic_pins']=sum(map(len,sch.values()))
for n,pin in [('VBAT','1'),('GND','2'),('/Battery and charging/PACK_TS','3')]:
 assert ('BT1',pin) in sch[n] and ('J4',pin) in allpins[n]
 sch[n].remove(('BT1',pin))
stats['external_pins_verified_at_J4']=3
assert dict(allpins)==sch,[(n,v-allpins[n])for n,v in sch.items()if not v<=allpins[n]]
regions=defaultdict(set)
for k,nn in marked.items():
 for n in set(nn):regions[n].add(root(k))
assert all(len(t)==1 for t in regions.values()),[(k,v)for k,v in regions.items()if len(v)>1]
assert len(set.union(*regions.values()))==len(sch)
live=set.union(*regions.values())
holes_unassigned=[i for i in range(len(H)) if root(('hole',i))not in live]
floating={root(k) for k in features if root(k)not in live and k not in mechanical}
assert not floating and not holes_unassigned,(floating,holes_unassigned)
assert len(mechanical)==10 and {root(k)for k in mechanical}.isdisjoint(live)
stats['reference_pcb_sha256']=hashlib.sha256((Path(__file__).resolve().parent/'raceboat.kicad_pcb').read_bytes()).hexdigest()
stats['mechanical_NC']=len(mechanical)
stats['floating_geometry_except_NC']=len(floating)
stats['unassigned_PTH']=len(holes_unassigned)
stats.update(pins=sum(map(len,sch.values())),shorts=0,opens=0,release=False)
print(json.dumps(stats,indent=2))
