from pathlib import Path
from copy import deepcopy
import json,uuid,math
from support_sexpr import *
K=Path(__file__).resolve().parents[2];O=K/'support/reports/review-c12';B=O/'before'
def uid():return str(uuid.uuid4())
def n(x):return Atom(f'{x:.5f}'.rstrip('0').rstrip('.') if x else '0')
def save(p,t):p.write_text('(\n'+'\n'.join(dump(x) for x in t)+'\n)\n')
class Page:
    def __init__(self,name):
        self.name=name;self.path=K/'sheets'/name;self.old=parse((B/'sheets'/name).read_text())
        self.parts={getprop(x,'Reference'):x for x in children(self.old,'symbol')}
        self.lib={s[1]:s for s in children(child(self.old,'lib_symbols'),'symbol')}
        self.t=[deepcopy(s) for s in self.old if not isinstance(s,list) or s[0] not in ['symbol','wire','global_label','label','junction','no_connect','text','polyline']]
        self.placed={}
    def add(self,s):self.t.append(parse(s))
    def importpart(self,source,ref):
        s=deepcopy(source.parts[ref]);path=next(walk(child(s,'instances'),'path'));path[1]=next(walk(child(next(iter(self.parts.values())),'instances'),'path'))[1];self.parts[ref]=s
        lid=child(s,'lib_id')[1]
        if lid not in self.lib:
            self.lib[lid]=deepcopy(source.lib[lid]);child(self.t,'lib_symbols').append(deepcopy(source.lib[lid]))
    def part(self,ref,x,y,angle=None,mirror=False):
        s=deepcopy(self.parts[ref]);at=child(s,'at');dx=x-float(at[1]);dy=y-float(at[2]);a=float(at[3]) if angle is None else angle
        at[1:]=[n(x),n(y),n(a)];s[:]=[v for v in s if not isinstance(v,list) or v[0]!='mirror']
        if mirror:s.append([Atom('mirror'),Atom('y')])
        for p in children(s,'property'):
            pt=child(p,'at');pt[1:]=[n(float(pt[1])+dx),n(float(pt[2])+dy),n(0)]
        self.t.append(s);self.placed[ref]=s
        if not ref.startswith('#'):
            h=ref.startswith(('C','R','D')) and self.pt(ref,1)[0]==self.pt(ref,2)[0]
            if ref.startswith(('C','R','D')):
                for key,off in [('Reference',-1.27),('Value',1.27)]:
                    self.prop(ref,key,x+3.81 if h else x,y+off if h else y-6.35+off,left=h)
        return s
    def prop(self,ref,key,x,y,left=False):
        p=next(p for p in children(self.placed[ref],'property') if p[1]==key);child(p,'at')[1:]=[n(x),n(y),n(float(child(self.placed[ref],'at')[3])%180)]
        ef=child(p,'effects');ef[:]=[Atom('effects'),[Atom('font'),[Atom('size'),n(1.016),n(1.016)]]]+([[Atom('justify'),Atom('left')]] if left else [])
    def pt(self,ref,num):
        s=self.placed[ref];pin=next(p for p in walk(self.lib[child(s,'lib_id')[1]],'pin') if child(p,'number')[1]==str(num));px,py=map(float,child(pin,'at')[1:3]);x,y,a=map(float,child(s,'at')[1:]);
        if child(s,'mirror'):px=-px
        c=round(math.cos(math.radians(a)));q=round(math.sin(math.radians(a)))
        return round(x+px*c-py*q,5),round(y-px*q-py*c,5)
    def wire(self,*pts):
        for a,b in zip(pts,pts[1:]):
            if a==b:continue
            assert a[0]==b[0] or a[1]==b[1],(self.name,a,b)
            self.add(f'(wire (pts (xy {a[0]} {a[1]}) (xy {b[0]} {b[1]})) (stroke (width 0) (type default)) (uuid "{uid()}"))')
    def label(self,name,p,global_=False):
        typ='global_label' if global_ else 'label'
        self.add(f'({typ} {json.dumps(name)} {"(shape passive)" if global_ else ""} (at {p[0]} {p[1]} 0) (effects (font (size 1.016 1.016)) (justify left {"" if global_ else "bottom"})) (uuid "{uid()}"))')
    def ground(self,p,net='GND',length=3.81):
        end=(p[0],round(p[1]+length,5));self.wire(p,end);self.label(net,end,net=='GND')
    def join(self,p):self.add(f'(junction (at {p[0]} {p[1]}) (diameter 0) (color 0 0 0 0) (uuid "{uid()}"))')
    def nc(self,r,p):
        x,y=self.pt(r,p);self.add(f'(no_connect (at {x} {y}) (uuid "{uid()}"))')
    def text(self,s,x,y,size=1.27):self.add(f'(text {json.dumps(s)} (at {x} {y} 0) (effects (font (size {size} {size})) (justify left)) (uuid "{uid()}"))')
    def line(self,a,b):self.add(f'(polyline (pts (xy {a[0]} {a[1]}) (xy {b[0]} {b[1]})) (stroke (width 0.254) (type dash)) (fill (type none)) (uuid "{uid()}"))')
    def title(self,s):
        t=child(self.t,'title_block');child(t,'title')[1]=s;child(t,'date')[1]='2026-12-09';child(t,'rev')[1]='C12'
    def save(self):save(self.path,self.t)

