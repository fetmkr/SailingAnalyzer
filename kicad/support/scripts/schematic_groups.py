from pathlib import Path
import sys,math,collections,json
sys.path.insert(0,str(Path.cwd()/'kicad/support/scripts'))
from support_sexpr import *
K=Path.cwd()/'kicad'
def xy(p):return round(float(p[1]),5),round(float(p[2]),5)
def visible(p):
 e=child(p,'effects')
 return not (e and ('hide' in e or child(e,'hide'))) and not child(p,'hide')
def textbb(p,txt=None):
 a=child(p,'at');x,y=xy(a);e=child(p,'effects');font=child(e,'font') if e else None;sz=child(font,'size') if font else None;s=float(sz[1]) if sz else 1.27
 val=str(txt if txt is not None else p[1]);lines=val.split('\n');w=max(len(l) for l in lines)*s*.60+1;h=len(lines)*s*1.45+1
 just=child(e,'justify') if e else None;angle=float(a[3]) if len(a)>3 else 0
 if p[0] in ['global_label','label']:
  if angle==180:return (x-w,y-h/2,x+1,y+h/2)
  if angle==0:return (x-1,y-h/2,x+w,y+h/2)
 if just and 'left' in just:return (x,y-h/2,x+w,y+h/2)
 if just and 'right' in just:return (x-w,y-h/2,x,y+h/2)
 return (x-w/2,y-h/2,x+w/2,y+h/2)
def unite(bbs):return (min(b[0] for b in bbs),min(b[1] for b in bbs),max(b[2] for b in bbs),max(b[3] for b in bbs))
def symgeom(z,cache):
 at=child(z,'at');x,y=xy(at);theta=math.radians(float(at[3]));unit=int(child(z,'unit')[1]);mir=child(z,'mirror')
 def trans(pt):
  a,b=xy(pt)
  if mir and mir[1]=='x':b=-b
  if mir and mir[1]=='y':a=-a
  return (round(x+a*math.cos(theta)+b*math.sin(theta),5),round(y-a*math.sin(theta)-b*math.cos(theta),5))
 lib=cache[child(z,'lib_id')[1]];pts=[];pins=[]
 for u in children(lib,'symbol'):
  un=int(u[1].rsplit('_',2)[-2])
  if un not in [0,unit]:continue
  for p in walk(u,'pin'):
   pins.append(trans(child(p,'at')))
  for typ in ['start','end','center','xy','at']:
   for q in walk(u,typ):pts.append(trans(q))
 if not pts:pts=[(x-1,y-1),(x+1,y+1)]
 bb=(min(a for a,b in pts)-2,min(b for a,b in pts)-2,max(a for a,b in pts)+2,max(b for a,b in pts)+2)
 bbs=[bb]+[textbb(p,p[2]) for p in children(z,'property') if visible(p)]
 return pins,unite(bbs),bb
def analyze(t):
 cache={s[1]:s for s in children(child(t,'lib_symbols'),'symbol')}
 obs=[z for z in t if isinstance(z,list) and z[0] in ['symbol','wire','junction','no_connect','label','global_label','hierarchical_label']]
 pts=[];bbs=[];parent=list(range(len(obs)))
 def find(i):
  while parent[i]!=i:parent[i]=parent[parent[i]];i=parent[i]
  return i
 def union(i,j):parent[find(i)]=find(j)
 for z in obs:
  if z[0]=='symbol':ps,bb,_=symgeom(z,cache)
  elif z[0]=='wire':ps=[xy(p) for p in walk(z,'xy')];bb=unite([(x,y,x,y) for x,y in ps])
  else:
   x,y=xy(child(z,'at'));ps=[(x,y)];bb=textbb(z) if 'label' in z[0] else (x-.7,y-.7,x+.7,y+.7)
  pts.append(ps);bbs.append(bb)
 bypt=collections.defaultdict(list)
 for i,ps in enumerate(pts):
  for p in ps:bypt[p].append(i)
 for inds in bypt.values():
  for i in inds:union(inds[0],i)
 for i,z in enumerate(obs):
  if z[0]!='wire':continue
  (x1,y1),(x2,y2)=pts[i]
  for (x,y),inds in bypt.items():
   if min(x1,x2)-.0001<=x<=max(x1,x2)+.0001 and min(y1,y2)-.0001<=y<=max(y1,y2)+.0001 and abs((x-x1)*(y2-y1)-(y-y1)*(x2-x1))<.001:
    for j in inds:union(i,j)
 groups=collections.defaultdict(list)
 for i in range(len(obs)):groups[find(i)].append(i)
 out=[]
 for inds in groups.values():
  out.append({'objects':[obs[i] for i in inds],'bb':unite([bbs[i] for i in inds]),'refs':[getprop(obs[i],'Reference')+('u'+str(child(obs[i],'unit')[1]) if getprop(obs[i],'Reference')=='U5' else '') for i in inds if obs[i][0]=='symbol']})
 return out
if __name__=='__main__':
 for p in sorted((K/'sheets').glob('*.kicad_sch')):
  gs=analyze(parse(p.read_text()));print('\n',p.stem)
  for i,g in enumerate(gs):
   b=g['bb'];print(i,','.join(g['refs']),[round(v,1) for v in b], 'size',round(b[2]-b[0],1),round(b[3]-b[1],1))

def compact(g,t,gap=5.08):
 import copy
 g=copy.deepcopy(g);cache={s[1]:s for s in children(child(t,'lib_symbols'),'symbol')};bbs=[]
 for z in g['objects']:
  if z[0]=='symbol':bbs.append(symgeom(z,cache)[1])
  elif 'label' in z[0]:bbs.append(textbb(z))
 def mapper(axis):
  intervals=sorted([(b[axis],b[axis+2]) for b in bbs]);merged=[]
  for a,b in intervals:
   if merged and a<=merged[-1][1]+gap:merged[-1][1]=max(b,merged[-1][1])
   else:merged.append([a,b])
  cuts=[(l[1],r[0],math.floor((r[0]-l[1]-gap)/1.27)*1.27) for l,r in zip(merged,merged[1:])]
  def fn(v):
   out=v;in_gap=False
   for a,b,cut in cuts:
    if v>=b:out-=cut
    elif v>a:out-=cut*(v-a)/(b-a);in_gap=True
   return round(round(out/1.27)*1.27 if in_gap else out,5)
  return fn
 fx,fy=mapper(0),mapper(1)
 for z in g['objects']:
  for typ in ['at','xy']:
   for a in walk(z,typ):a[1]=Atom(f'{fx(float(a[1])):.5f}');a[2]=Atom(f'{fy(float(a[2])):.5f}')
 s=['kicad_sch',copy.deepcopy(child(t,'lib_symbols'))]+g['objects']
 newgs=analyze(s)
 # Original connected components should stay connected because symbol extents were protected.
 assert len(newgs)==1,(g['refs'],len(newgs))
 return newgs[0]
