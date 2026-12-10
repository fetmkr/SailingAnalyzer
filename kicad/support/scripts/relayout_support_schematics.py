#!/usr/bin/env python3
"""Read the backed-up, edited schematics; change presentation, never circuitry.

The original generator's hashes deliberately remain unchanged: it must refuse
to overwrite this later layout. Re-running this script also preserves manual edits.
"""
if __name__ == '__main__':
    raise SystemExit('Historical one-time generator: current edited project is in sheets/ and tests/. Do not regenerate. See kicad/README.md.')

from pathlib import Path
import copy, hashlib, heapq, json, math, uuid
import xml.etree.ElementTree as ET
from collections import defaultdict
from support_sexpr import *

ROOT=Path(__file__).resolve().parents[2]
BASE=ROOT/'support/reports/schematic-layout-before'
REPORT=ROOT/'support/reports/schematic-layout.json'
GRID=1.27
NS=uuid.UUID('b051930b-15ec-437d-8b1a-0d304554ee67')
def uid(s): return str(uuid.uuid5(NS,s))
def n(v): return f'{float(v):.6f}'.rstrip('0').rstrip('.') if v else '0'
def mm(v): return n(v*GRID)
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def vec(x,y): return (round(float(x)/GRID),round(float(y)/GRID))
def quoted(s): return json.dumps(str(s),ensure_ascii=False)
def effect(size=1.016,justify='left bottom'):
    return f'(effects (font (size {size} {size})) (justify {justify}))'
prior=json.loads(REPORT.read_text()) if REPORT.exists() else {}
tree=ET.parse(BASE/'reports/support-netlist.xml').getroot()
net_by_pin={}
for net in tree.findall('nets/net'):
    for node in net.findall('node'):
        net_by_pin[(node.get('ref'),node.get('pin'))]=net.get('name')
for ref,net in [('#FLG500','GND'),('#FLG501','CELL_MINUS'),('#FLG502','VBAT_PROT'),('#FLG503','PROTECT_BAT')]:
    net_by_pin[(ref,'1')]=net
def short(net): return net.rsplit('/',1)[-1]
POWER={'GND','+3V3','+1V8_GNSS','VBAT_PROT','SYS_RAW','VBUS_5V','CELL_MINUS'}
ref_sheet={}
for p in BASE.glob('support_*.kicad_sch'):
    for s in children(parse(p.read_text()),'symbol'): ref_sheet[getprop(s,'Reference')]=p.stem
net_sheets=defaultdict(set)
for (ref,pin),net in net_by_pin.items(): net_sheets[net].add(ref_sheet.get(ref,''))

# Official, portable ground symbol. It has no PCB footprint or BOM item.
powerlib=ROOT/'libs/upstream/GND.kicad_sym'
gnd=copy.deepcopy(next(s for s in children(parse(powerlib.read_text()),'symbol') if s[1]=='GND'))
setprop(gnd,'Description','Global ground reference')
for pin in walk(gnd,'pin'):
    child(pin,'name')[1]='GND'
    if child(pin,'hide') is None:pin.append([Atom('hide'),Atom('yes')])
support_lib_path=ROOT/'libs/symbols/Sailing_Support.kicad_sym'
base_lib=parse((BASE/'libs/symbols/Sailing_Support.kicad_sym').read_text())
base_lib.append(gnd)
gnd_cache=copy.deepcopy(gnd);gnd_cache[1]='Sailing_Support:GND'

# Positions are on the 50mil schematic grid, not PCB placement coordinates.
LAYOUT={
 'buzzer':{'U301':(140,90),'BZ301':(205,108),'C301':(145,52),
  'C302':(112,96,180),'C303':(100,114,180),'C304':(173,88),
  'R302':(80,68),'R303':(95,73),'R301':(110,78)},
 'bno086':{'U201':(140,105),'C201':(125,60),'C202':(145,60),'C203':(165,60),'C204':(185,60),
  'R201':(90,65),'R202':(108,75),'R203':(85,88),'R205':(180,130),'R204':(200,130),
  'Y201':(96,109,270),'C206':(70,125),'C207':(95,130),'C205':(117,137),'TP201':(75,72)},
 'rak3112':{'U101':(135,105),'C101':(130,52),'C102':(150,52),'C103':(170,52),
  'R101':(90,65),'C104':(92,104),'R102':(190,110),'J101':(235,125)},
 'pogo_usb':{'U701':(150,95),'J102':(65,92,180),'R701':(120,115),
  'C701':(195,90),'R702':(215,110),'TP701':(240,120)},
 'interfaces':{'U401':(90,73),'J401':(50,70,180),'R402':(125,69,90),
  'R401':(150,53),'C401':(150,85),'R403':(215,60),'R404':(215,85),'C402':(240,85),
  'R410':(90,145,90),'C410':(65,160),'C411':(120,160),'J410':(155,149),
  'R420':(90,190,90),'C420':(65,205),'C421':(120,205),'J420':(155,194)},
 'buckboost':{'U601':(145,105),'L601':(145,70,90),'R601':(110,78),
  'R602':(185,100),'R603':(185,125),'R604':(212,105),'C608':(115,130),
  'C601':(80,50),'C602':(100,50),'C603':(120,50),
  'C604':(170,160),'C605':(195,160),'C606':(220,160),'C607':(245,160)},
 'power_1s':{'BT501':(26,65),'J501':(65,52),'U501':(65,95),'R501':(45,70,90),
  'C501':(35,90),'R502':(30,110,180),'Q501':(105,115),'Q502':(145,115),
  'R503':(95,135),'R504':(135,135),'U502':(230,115),
  'C502':(197,77),'C503':(222,77),'C504':(268,77),
  'R505':(202,145),'R506':(182,137),'R507':(170,120),'R508':(170,100),
  'R509':(260,100),'R510':(280,110),'RT501':(180,50),'J502':(230,50),
  '#FLG500':(25,190),'#FLG501':(60,190),'#FLG502':(95,190),'#FLG503':(56,82)},
 'gnss':{'U801':(145,95),'U802':(50,42),'C801':(25,53),'C802':(75,53),
  'U803':(230,50),'U804':(230,100),'U805':(230,150),
  'C803':(105,27),'C804':(125,27),'C805':(145,27),'C806':(165,27),
  'C807':(210,27),'C808':(250,27),'C809':(210,77),'C810':(250,77),'C811':(210,127),'C812':(250,127),
  'R801':(273,85),'R802':(185,37),'R803':(190,160),'R804':(90,88),'Q801':(100,75),
  'AE801':(25,115),'R901':(55,125),'C903':(105,125),'C901':(40,145),'C902':(80,145),
  'J801':(48,190),'TP801':(280,25),'TP802':(300,25),'TP803':(100,57),
  'TP804':(185,58),'TP805':(185,100),'TP806':(185,140),'TP807':(185,180),'TP808':(215,180)},
}
BANKS={'bno086':[['C201','C202','C203','C204']], 'rak3112':[['C101','C102','C103']],
 'buckboost':[['C601','C602','C603'],['C604','C605','C606','C607']],
 'gnss':[['C803','C804','C805','C806']]}

class Sheet:
    def __init__(self,slug):
        self.slug=slug;self.rel=f'support_{slug}.kicad_sch';self.filepath=ROOT/self.rel
        source=(BASE/self.rel).read_text();self.t=parse(source)
        self.cache={s[1]:s for s in children(child(self.t,'lib_symbols'),'symbol')}
        self.parts={getprop(s,'Reference'):s for s in children(self.t,'symbol')}
        self.original_nc={}
        for ref,s in self.parts.items():
            self.original_nc[ref]=[net_by_pin.get((ref,child(p,'number')[1])) for p in walk(self.cache[child(s,'lib_id')[1]],'pin')]
        # Keep symbols, metadata and their UUIDs. Replace only the drawing layer.
        self.t[:]=[x for x in self.t if not (isinstance(x,list) and x[0] in ['wire','junction','label','global_label','no_connect','text','polyline','rectangle'])]
        child(self.t,'lib_symbols').append(copy.deepcopy(gnd_cache))
        self.pins={};self.body=set();self.fields=set();self.wire_cells=defaultdict(set)
        self.segments=[];self.wire_ends=defaultdict(set);self.done=set();self.gnd_count=0;self.failed=[];self.connected=[];self.seq=0
        self.netpoints=defaultdict(list)
        for ref,s in self.parts.items():
            self.place(ref,*LAYOUT[slug][ref])
        for ref in self.parts:
            for pin,xy,a,kind in self.pinlist(ref):
                self.pins[(ref,pin)]=(xy,a,kind)
                net=net_by_pin.get((ref,pin))
                if net and not net.startswith('unconnected'):self.netpoints[net].append((ref,pin,xy,a))
        self.occupied_pins={xy for xy,a,kind in self.pins.values()}
    def add(self,s):self.t.append(parse(s))
    def ident(self):self.seq+=1;return uid(self.slug+'/'+str(self.seq))
    def point(self,ref,pin): return self.pins[(ref,str(pin))][0]
    def transformed(self,s,xy):
        at=child(s,'at');x,y=vec(*at[1:3]);ang=float(at[3]);a=math.radians(ang)
        xx,yy=xy
        return (round(x+xx*math.cos(a)-yy*math.sin(a)),round(y-xx*math.sin(a)-yy*math.cos(a)))
    def pinlist(self,ref):
        s=self.parts[ref];lib=self.cache[child(s,'lib_id')[1]];angle=float(child(s,'at')[3])
        for p in walk(lib,'pin'):
            at=child(p,'at');yield str(child(p,'number')[1]),self.transformed(s,vec(*at[1:3])),(float(at[3])+angle)%360,p[1]
    def place(self,ref,x,y,angle=0):
        s=self.parts[ref];at=child(s,'at');at[1:]=[Atom(mm(x)),Atom(mm(y)),Atom(str(angle))]
        if child(s,'mirror'):s.remove(child(s,'mirror'))
        lib=self.cache[child(s,'lib_id')[1]]
        graphic=[]
        for typ in ['rectangle','polyline','circle','arc']:
            for g in walk(lib,typ):
                for key in ['start','end','center','xy']:
                    for a in walk(g,key):graphic.append(self.transformed(s,vec(*a[1:3])))
        if graphic:
            minx=min(v[0] for v in graphic);maxx=max(v[0] for v in graphic)
            miny=min(v[1] for v in graphic);maxy=max(v[1] for v in graphic)
        else:minx,maxx,miny,maxy=x-2,x+2,y-2,y+2
        for xx in range(minx,maxx+1):
            for yy in range(miny,maxy+1):self.body.add((xx,yy))
        small=ref.startswith(('R','C','L')) and not ref.startswith('RT')
        pinxy=[self.transformed(s,vec(*child(p,'at')[1:3])) for p in walk(lib,'pin')]
        horizontal=bool(pinxy) and max(p[0] for p in pinxy)-min(p[0] for p in pinxy)>max(p[1] for p in pinxy)-min(p[1] for p in pinxy)
        if small and not horizontal:fx,fy,align=maxx+3,y-1,'left'
        elif small:fx,fy,align=x,miny-5,''
        elif ref.startswith('Q'):fx,fy,align=maxx+4,y-2,'left'
        elif ref.startswith('U'):fx,fy,align=x,max(12,miny-9),''
        else:fx,fy,align=x,miny-7,''
        if ref=='U801':fx,fy,align=145,42,''
        if ref in ['U803','U804','U805']:fx,fy,align=244,y+4,'left'
        if ref=='BT501':fx,fy,align=x+10,y-5,'left'
        if ref in ['C302','C303','C501']:fx,fy,align=x-10,y-1,''
        for p in children(s,'property'):
            loc=child(p,'at');loc[1:]=[Atom(mm(x)),Atom(mm(y)),Atom('0')]
            if p[1] in ['Reference','Value']:
                yy=fy+(2 if p[1]=='Value' else 0);loc[1:]=[Atom(mm(fx)),Atom(mm(yy)),Atom('90' if angle%180 else '0')]
                ef=child(p,'effects');font=child(ef,'font');child(font,'size')[1:]=[Atom('1.016'),Atom('1.016')]
                if child(ef,'justify'):ef.remove(child(ef,'justify'))
                if align:ef.append([Atom('justify'),Atom(align)])
                # Text exclusion, including visible reference and value fields.
                width=max(2,math.ceil(len(str(p[2]))*.52));left=fx-width if align=='right' else fx if align else fx-width//2
                for xx in range(left-1,left+width+1):
                    for yy2 in range(yy-1,yy+2):self.fields.add((xx,yy2))
    def text(self,txt,x,y,size=1.27):
        self.add(f'(text {quoted(txt)} (at {mm(x)} {mm(y)} 0) {effect(size,"left")} (uuid {quoted(self.ident())}))')
    def line(self,net,a,b):
        if a==b:return
        assert a[0]==b[0] or a[1]==b[1],(a,b)
        self.segments.append((net,a,b))
        self.wire_ends[a].add(net);self.wire_ends[b].add(net)
        if a[0]==b[0]:points=[(a[0],y) for y in range(min(a[1],b[1]),max(a[1],b[1])+1)]
        else:points=[(x,a[1]) for x in range(min(a[0],b[0]),max(a[0],b[0])+1)]
        for p in points:self.wire_cells[p].add(net)
    def path(self,net,points):
        for a,b in zip(points,points[1:]):self.line(net,a,b)
    def label(self,net,xy,global_=None,angle=0,left=False):
        name=short(net)
        if global_ is None:global_=len(net_sheets[net])>1 or name in POWER and not net.startswith('/')
        kind='global_label' if global_ else 'label'
        shape='(shape passive)' if global_ else ''
        # Global label left/right convention differs from plain net labels.
        just='right' if global_ and angle==180 else 'right bottom' if left and not global_ else 'left bottom'
        self.add(f'({kind} {quoted(name)} {shape} (at {mm(xy[0])} {mm(xy[1])} {angle}) {effect(.889,just)} (uuid {quoted(self.ident())}))')
    def ground(self,xy):
        self.gnd_count+=1;ref=f'#PWR{(list(LAYOUT).index(self.slug)+1)*100+self.gnd_count:04}'
        rootid=child(parse((BASE/'sailing_device_reference.kicad_sch').read_text()),'uuid')[1]
        sid=child(self.t,'uuid')[1]
        self.add(f'(symbol (lib_id "Sailing_Support:GND") (at {mm(xy[0])} {mm(xy[1])} 0) (unit 1) (in_bom no) (on_board no) (dnp no) (uuid {quoted(self.ident())}) (property "Reference" {quoted(ref)} (at {mm(xy[0])} {mm(xy[1]+5)} 0) (effects (font (size 1.27 1.27)) hide)) (property "Value" "GND" (at {mm(xy[0])} {mm(xy[1]+3.5)} 0) (effects (font (size 1.016 1.016)))) (instances (project "sailing_device_reference" (path {quoted("/"+rootid+"/"+sid)} (reference {quoted(ref)}) (unit 1)))))')
    def escape(self,xy,a,d=3):
        r=math.radians(a);return (round(xy[0]-d*math.cos(r)),round(xy[1]+d*math.sin(r)))
    def bank(self,refs):
        for pin in ['1','2']:
            net=net_by_pin[(refs[0],pin)];pts=[self.point(r,pin) for r in refs]
            assert all(net_by_pin[(r,pin)]==net for r in refs)
            rail=pts[0][1]+(-5 if pin=='1' else 5)
            for r,p in zip(refs,pts):self.line(net,p,(p[0],rail));self.done.add((r,pin))
            self.line(net,(min(p[0] for p in pts),rail),(max(p[0] for p in pts),rail))
            anchor=(pts[0][0],rail)
            if short(net)=='GND':self.ground(anchor)
            else:self.label(net,anchor)
    def power(self):
        for refs in BANKS.get(self.slug,[]):self.bank(refs)
        grouped=defaultdict(list)
        for net,points in self.netpoints.items():
            if short(net) in POWER:
                for ref,pin,xy,a in points:
                    if (ref,pin) not in self.done:grouped[(ref,net,a)].append((pin,xy))
        for (ref,net,a),nodes in grouped.items():
            unique=list(dict.fromkeys(xy for pin,xy in nodes));ends=[self.escape(xy,a,6 if a in [0,180] else 3) for xy in unique]
            for xy,e in zip(unique,ends):self.line(net,xy,e)
            if len(ends)>1:
                if a in [90,270]:self.line(net,min(ends),max(ends))
                else:self.line(net,min(ends,key=lambda p:p[1]),max(ends,key=lambda p:p[1]))
            point=ends[len(ends)//2]
            if short(net)=='GND':
                target=(point[0],point[1]+3)
                self.line(net,point,target);self.ground(target)
            else:
                self.label(net,point,angle=180 if a==0 and not net.startswith('/') else 0)
            for pin,xy in nodes:self.done.add((ref,pin))
    def route(self,net,start,goal):
        if start==goal:return [start]
        # Body/text/pin exclusions and other wires, with controlled straight crossings.
        dirs=[(1,0),(-1,0),(0,1),(0,-1)]
        h=lambda p:abs(goal[0]-p[0])+abs(goal[1]-p[1])
        queue=[(h(start),0,start,4)];cost={(start,4):0};prev={};last=None
        for step in range(150000):
            if not queue:break
            f,g,xy,d=heapq.heappop(queue)
            if cost.get((xy,d))!=g:continue
            if xy==goal:last=(xy,d);break
            for nd,(dx,dy) in enumerate(dirs):
                p=(xy[0]+dx,xy[1]+dy)
                if not (12<=p[0]<=310 and 20<=p[1]<=215):continue
                if p not in [start,goal] and (p in self.body or p in self.fields or p in self.occupied_pins):continue
                other=self.wire_cells.get(p,set())-{net}
                prevother=self.wire_cells.get(xy,set())-{net}
                if self.wire_ends.get(p,set())-{net}:continue
                if (other or prevother) and d!=4 and nd!=d:continue
                # Do not overlap another net longitudinally.
                if other and prevother:continue
                ng=g+10+(9 if d!=4 and d!=nd else 0)+(100 if other else 0)
                key=(p,nd)
                if ng<cost.get(key,10**12):
                    cost[key]=ng;prev[key]=(xy,d);heapq.heappush(queue,(ng+10*h(p),ng,p,nd))
        if last is None:return None
        chain=[]
        while last in prev:chain.append(last[0]);last=prev[last]
        chain.append(start);chain.reverse()
        out=[chain[0]]
        for i in range(1,len(chain)-1):
            if (chain[i][0]-chain[i-1][0],chain[i][1]-chain[i-1][1])!=(chain[i+1][0]-chain[i][0],chain[i+1][1]-chain[i][1]):out.append(chain[i])
        out.append(chain[-1]);return out
    def signals(self):
        groups=[]
        for net,points in self.netpoints.items():
            pts=[];seen=set()
            for ref,pin,xy,a in points:
                if (ref,pin) in self.done or xy in seen:continue
                seen.add(xy);pts.append((ref,pin,xy,a))
            if pts:groups.append((net,pts))
        # Short local RLC connections first, then longer inter-block connections.
        priority={'PROTECT_MID':0,'PROTECT_VMINUS':1,'RF_IN':0,'RF_MATCH':1,'RF_PATCH':2,'DCDC_L1':0,'DCDC_L2':1}
        groups.sort(key=lambda item:(priority.get(short(item[0]),10),len(item[1])==1,max(p[2][0] for p in item[1])-min(p[2][0] for p in item[1])+max(p[2][1] for p in item[1])-min(p[2][1] for p in item[1])))
        for net,pts in groups:
            endpoints=[]
            for ref,pin,xy,a in pts:
                end=self.escape(xy,a,3);endpoints.append(end)
            connected={0};separate=[]
            while len(connected)<len(endpoints):
                options=[(abs(endpoints[i][0]-endpoints[j][0])+abs(endpoints[i][1]-endpoints[j][1]),i,j) for i in connected for j in range(len(endpoints)) if j not in connected]
                dist,i,j=min(options)
                # Remote external interface blocks keep named ports instead of sheet-spanning wires.
                if len(net_sheets[net])>1 and dist>70:
                    separate.append(j);connected.add(j);continue
                path=self.route(net,endpoints[i],endpoints[j])
                if path is None:
                    self.failed.append({'net':net,'from':pts[i][:2],'to':pts[j][:2]});separate.append(j)
                else:self.path(net,path);self.connected.append({'net':net,'from':pts[i][:2],'to':pts[j][:2]})
                connected.add(j)
            # One name per wired network; external ports are global, intra-sheet names local.
            for index in [0,*separate]:
                end=endpoints[index];a=pts[index][3]
                self.label(net,end,angle=180 if len(net_sheets[net])>1 and a==0 else 0,left=a==0)
    def finish(self):
        # Reserve every signal's pin escape before any longer route is drawn.
        for net,points in self.netpoints.items():
            if short(net) not in POWER:
                seen=set()
                for ref,pin,xy,a in points:
                    if xy not in seen:self.line(net,xy,self.escape(xy,a,3));seen.add(xy)
        self.power();self.signals()
        for (ref,pin),(xy,a,kind) in self.pins.items():
            net=net_by_pin.get((ref,pin),'')
            if not net or net.startswith('unconnected'):
                if ref=='U301' and pin=='13':continue
                self.add(f'(no_connect (at {mm(xy[0])} {mm(xy[1])}) (uuid {quoted(self.ident())}))')
        # Split same-net T-junctions, never the crossings of different nets.
        endpoints=defaultdict(set)
        for net,a,b in self.segments:endpoints[net].update([a,b])
        segments=set()
        for net,a,b in self.segments:
            pts=[p for p in endpoints[net] if (a[0]==b[0]==p[0] and min(a[1],b[1])<=p[1]<=max(a[1],b[1])) or (a[1]==b[1]==p[1] and min(a[0],b[0])<=p[0]<=max(a[0],b[0]))]
            pts=sorted(set(pts))
            for p,q in zip(pts,pts[1:]):segments.add((net,p,q))
        terminals={xy for xy,a,kind in self.pins.values()}
        for kind in ['label','global_label','symbol']:
            for item in children(self.t,kind):
                if kind!='symbol' or getprop(item,'Reference').startswith('#PWR'):
                    terminals.add(vec(*child(item,'at')[1:3]))
        # Eliminate unused tails of the three-grid pin escapes, without removing
        # a pin, label, power symbol or any connection between real terminals.
        while True:
            deg=defaultdict(int)
            for net,a,b in segments:deg[(net,a)]+=1;deg[(net,b)]+=1
            remove={s for s in segments if any(deg[(s[0],p)]==1 and p not in terminals for p in s[1:])}
            if not remove:break
            segments-=remove
        degree=defaultdict(set)
        for net,a,b in sorted(segments):
            self.add(f'(wire (pts (xy {mm(a[0])} {mm(a[1])}) (xy {mm(b[0])} {mm(b[1])})) (stroke (width 0) (type default)) (uuid {quoted(self.ident())}))')
            degree[(net,a)].add(b);degree[(net,b)].add(a)
        for (net,xy),neighbors in degree.items():
            if len(neighbors)>=3:self.add(f'(junction (at {mm(xy[0])} {mm(xy[1])}) (diameter 0) (color 0 0 0 0) (uuid {quoted(self.ident())}))')
        notes={
          'buzzer':'PAM8904E / PT-2040PQ - direct charge-pump and differential-output wiring\nC302/C303: flying capacitors. R301-R303: default LOW. EP13 remains UNRESOLVED.',
          'bno086':'BNO086 - SPI straps, crystal and load capacitors\nVDD/VDDIO decoupling grouped above. Actual PCB bypass and crystal loops must be short.',
          'rak3112':'RAK3112 RF module / 16MB Flash / 8MB PSRAM\nUSB, GNSS, IMU and buzzer ports use global labels. Reset/boot networks are wired locally.',
          'pogo_usb':'OCVPB21 - reversible 4-contact power + USB\nNormal head order: 1=5V, 2=D-, 3=D+, 4=GND. Raw power contacts are NOT system ground.',
          'interfaces':'External button filter / battery ADC divider / RF matching networks\nIP68 panel button MPN remains unselected. RF shunt capacitors remain DNP pending tuning.',
          'power_1s':'18650 1S1P - protection and BQ24074 PowerPath charger\nCELL_MINUS and system GND must remain separate. R507 fitted: 100mA; R508 DNP: 500mA option.',
          'buckboost':'TPS63070 - 3.3V buck-boost regulator\nInductor and feedback divider wired directly. Actual PCB switching loops require close placement.',
          'gnss':'Telit SE868SY-D standard 1.8V / Taoglas GVLB256.A\nRF matching, reset, UART/PPS translation and local bypass groups. Original electrical partitions retained.'}
        compact=self.slug in ['buzzer','bno086','rak3112','pogo_usb']
        if compact:
            child(self.t,'paper')[1]='A4'
            pts=list(self.body)+[p for _,a,b in segments for p in [a,b]]
            x0,x1=min(p[0] for p in pts),max(p[0] for p in pts)
            y0,y1=min(p[1] for p in pts),max(p[1] for p in pts)
            dx=round(117-(x0+x1)/2);dy=round(79-(y0+y1)/2)
            for item in self.t:
                if not isinstance(item,list) or item[0] not in ['symbol','wire','label','global_label','junction','no_connect']:continue
                ats=[]
                if child(item,'at'):ats.append(child(item,'at'))
                if item[0]=='symbol':ats.extend(child(p,'at') for p in children(item,'property'))
                for at in ats:
                    at[1]=Atom(n(float(at[1])+dx*GRID));at[2]=Atom(n(float(at[2])+dy*GRID))
                if item[0]=='wire':
                    for xy in children(child(item,'pts'),'xy'):
                        xy[1]=Atom(n(float(xy[1])+dx*GRID));xy[2]=Atom(n(float(xy[2])+dy*GRID))
        self.text(notes[self.slug],18,14)
        self.text('Connected reference; PCB layout and hardware validation remain separate.',18,153 if compact else 224,.9)
        return dump(self.t)+'\n'

def write_guarded(rel,data):
    p=ROOT/rel;expected=prior.get('after_sha256',{}).get(rel)
    baseline=BASE/rel
    if p.exists() and p.read_text()!=data:
        assert (expected and digest(p)==expected) or (baseline.exists() and p.read_bytes()==baseline.read_bytes()),f'Preserve manual edits: {rel}'
    p.write_text(data)

if __name__=='__main__':
    results={};after={}
    write_guarded('libs/symbols/Sailing_Support.kicad_sym',dump(base_lib)+'\n')
    after['libs/symbols/Sailing_Support.kicad_sym']=digest(support_lib_path)
    for slug in LAYOUT:
        s=Sheet(slug);data=s.finish();write_guarded(s.rel,data)
        results[slug]={'direct_connections':len(s.connected),'connections':s.connected,'routing_fallbacks':s.failed,'ground_symbols':s.gnd_count}
        after[s.rel]=digest(s.filepath)
        print(slug,len(s.connected),'direct connections;',len(s.failed),'fallbacks',flush=True)
    report={'status':'AWAITING_NETLIST_AND_VISUAL_CHECK','purpose':'User-requested schematic readability only; no component/footprint/value changes',
      'before_sha256':{p.name:digest(p) for p in BASE.glob('support_*.kicad_sch')},'after_sha256':after,'sheets':results,
      'ground_symbol_source':str(powerlib.relative_to(ROOT)),'ground_symbol_source_sha256':digest(powerlib)}
    REPORT.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
