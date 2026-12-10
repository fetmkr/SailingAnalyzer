from pathlib import Path
from copy import deepcopy
import json,math,uuid,xml.etree.ElementTree as ET
from support_sexpr import *
K=Path(__file__).resolve().parents[2]; O=K/'support/reports/review-c10'; B=O/'before'
def uid(): return str(uuid.uuid4())
def n(v): return Atom(f'{v:.5f}'.rstrip('0').rstrip('.') if v else '0')
def save(p,t): p.write_text('(\n'+'\n'.join(dump(x) for x in t)+'\n)\n')
def endpoints(p):
    t=ET.parse(p)
    return {(a.get('ref'),a.get('pin')):net.get('name') for net in t.findall('.//nets/net') for a in net.findall('node')}
oldnets=endpoints(B/'kicad/support/reports/main-netlist.xml')

class Page:
    def __init__(self,name):
        self.path=K/'sheets'/name
        self.old=parse((B/'kicad/sheets'/name).read_text())
        self.parts={getprop(s,'Reference'):deepcopy(s) for s in children(self.old,'symbol')}
        self.lib={s[1]:s for s in children(child(self.old,'lib_symbols'),'symbol')}
        self.t=[deepcopy(s) for s in self.old if not isinstance(s,list) or s[0] not in ['symbol','wire','global_label','label','junction','no_connect','text','polyline']]
        self.placed={};self.used=set()
    def add(self,s):self.t.append(parse(s))
    def part(self,ref,x,y,angle=None):
        s=deepcopy(self.parts[ref]);at=child(s,'at');dx=x-float(at[1]);dy=y-float(at[2]);a=int(at[3]) if angle is None else angle
        at[1:]=[n(x),n(y),n(a)]
        for p in children(s,'property'):
            z=child(p,'at');z[1]=n(float(z[1])+dx);z[2]=n(float(z[2])+dy)
        if ref.startswith(('R','C','D')):
            vertical=ref.startswith(('R','C')) and a in [0,180]
            for key,offset in [('Reference',-1.27),('Value',1.27)]:
                p=next(p for p in children(s,'property') if p[1]==key)
                child(p,'at')[1:]=[n(x+3.81 if vertical else x),n(y+offset if vertical else y-3.81+offset),n(a if ref.startswith(('R','C')) else 0)]
                ef=child(p,'effects');ef[:]=[Atom('effects'),[Atom('font'),[Atom('size'),n(1.016),n(1.016)]]]+([[Atom('justify'),Atom('left')]] if vertical else [])
        self.t.append(s);self.placed[ref]=s
        return s
    def pt(self,ref,pin):
        s=self.placed[ref];lib=self.lib[child(s,'lib_id')[1]]
        p=next(p for p in walk(lib,'pin') if child(p,'number')[1]==str(pin));x,y,a=map(float,child(s,'at')[1:]);px,py,pa=map(float,child(p,'at')[1:]);c=round(math.cos(math.radians(a)));ss=round(math.sin(math.radians(a)))
        return (round(x+px*c-py*ss,5),round(y-px*ss-py*c,5))
    def wire(self,*points):
        for a,b in zip(points,points[1:]):
            if a==b:continue
            assert a[0]==b[0] or a[1]==b[1],(a,b)
            self.add(f'(wire (pts (xy {a[0]} {a[1]}) (xy {b[0]} {b[1]})) (stroke (width 0) (type default)) (uuid "{uid()}"))')
    def label(self,name,p,global_=False,angle=0):
        if name.startswith('/'):name=name.rsplit('/',1)[-1]
        typ='global_label' if global_ else 'label'
        self.add(f'({typ} {json.dumps(name)} {"(shape passive)" if global_ else ""} (at {p[0]} {p[1]} {angle}) (effects (font (size 1.016 1.016)) (justify {"right" if angle==180 else "left"}{"" if global_ else " bottom"})) (uuid "{uid()}"))')
    def stub(self,ref,pin,name=None,global_=True,direction=None,length=5.08):
        p=self.pt(ref,pin)
        s=self.placed[ref];lib=self.lib[child(s,'lib_id')[1]];lp=next(q for q in walk(lib,'pin') if child(q,'number')[1]==str(pin))
        a=(float(child(lp,'at')[3])+float(child(s,'at')[3]))%360
        if direction is not None:a=direction
        q=(round(p[0]-length*math.cos(math.radians(a)),5),round(p[1]+length*math.sin(math.radians(a)),5))
        self.wire(p,q);self.label(name or oldnets[ref,str(pin)],q,global_,180 if a==0 else 0)
    def join(self,p):self.add(f'(junction (at {p[0]} {p[1]}) (diameter 0) (color 0 0 0 0) (uuid "{uid()}"))')
    def text(self,s,x,y,size=1.27):self.add(f'(text {json.dumps(s)} (at {x} {y} 0) (effects (font (size {size} {size})) (justify left)) (uuid "{uid()}"))')
    def save(self):
        title=child(self.t,'title_block');child(title,'date')[1]='2026-12-09';child(title,'rev')[1]='C10'
        save(self.path,self.t)

