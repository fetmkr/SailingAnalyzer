"""Check unmodified KiCad 10 Gerber 4.6 MM and separate Excellon MM files.
Run as python3 check_cam.py GERBER_DIRECTORY [--dam 0.12] [--csv PATH]
Requires Shapely 2. KiCad absolute drill origin, decimal G85 slots.
Only intended for the shapes and positive draws in raceboat W70 R2.
"""
from pathlib import Path
import argparse, csv, math, re
from shapely import STRtree, LineString, Polygon, Point, box, union_all
from shapely.affinity import translate

def require(ok, message):
    if not ok:
        raise ValueError(message)

def single(folder, pattern):
    items = list(folder.glob(pattern))
    require(len(items) == 1, f"Expected one {pattern} file in {folder}")
    return items[0]

def apertures(path):
    text = path.read_text()
    require('%FSLAX46Y46*%' in text and '%MOMM*%' in text, str(path))
    tools, shapes, region = {}, [], None
    for line in text.splitlines():
        if line.startswith('%ADD'):
            k, kind, spec = re.fullmatch(r'%ADD(\d+)(\w+),([^*]+)\*%',line).groups()
            a = list(map(float,spec.split('X')))
            if kind == 'RoundRect' and len(a) == 10 and a[9] == 0:
                shape = Polygon(list(zip(a[1:9:2],a[2:9:2]))).buffer(a[0],quad_segs=128)
            elif kind == 'C' and len(a)==1:
                shape = Point(0,0).buffer(a[0]/2,quad_segs=128)
            elif kind == 'R' and len(a)==2:
                x,y=a
                shape=box(-x/2,-y/2,x/2,y/2)
            elif kind == 'O' and len(a)==2:
                x,y=a
                r=min(a)/2
                shape=LineString([(-x/2+r,-y/2+r),(x/2-r,y/2-r)]).buffer(r,quad_segs=128)
            else:
                raise ValueError(line)
            tools[k]=shape
        elif line.startswith('D'):
            selected=line[1:-1]
        elif line.startswith('G36'):
            region=[]
        elif line.startswith('G37'):
            geom = Polygon(region)
            require(geom.is_valid, 'Unsupported region in '+str(path))
            shapes.append(geom)
            region=None
        elif line.startswith('X'):
            x,y,code=re.fullmatch(r'X(-?\d+)Y(-?\d+)D(0[123])\*',line).groups()
            xy=int(x)/1e6, -int(y)/1e6
            if region is not None:
                require((not region and code=='02') or (region and code=='01'),line)
                region.append(xy)
            elif code=='03':
                shapes.append(translate(tools[selected],*xy))
            else:
                raise ValueError(line)
        elif line.startswith(('G02','G03','%LPC','Y','%LM','%LS','%LR','%SR','%AB')):
            raise ValueError(line)
    require(region is None and len(shapes)>0 and all(not p.is_empty for p in shapes),str(path))
    return shapes

def holes(path):
    tools={}
    text=path.read_text()
    require('absolute / metric / decimal' in text and 'METRIC' in text, str(path))
    via=None
    for line in text.splitlines():
        if 'TA.AperFunction' in line:
            via='ViaDrill' in line
        if line.startswith('T') and 'C' in line:
            t,d=line.split('C')
            require(via is not None,line)
            tools[t]=(float(d),via)
        elif line.startswith('T'):
            width,is_via=tools[line]
        elif line.startswith('X'):
            pts=[]
            for pos in line.split('G85'):
                x,y=re.fullmatch(r'X(-?[\d.]+)Y(-?[\d.]+)',pos).groups()
                pts.append((float(x),-float(y)))
            require(len(pts) in (1,2),line)
            yield (LineString(pts) if len(pts)==2 else Point(*pts[0])),width,is_via
        elif line.startswith(('G00','G01','M15','Y')):
            raise ValueError(line)

def mark_gap(folder):
    """RB01 top legend: straight strokes, semicircles in pairs and solid triangles."""
    s = single(folder,'*.gto').read_text().split('%LPC*%')[0]
    require(not re.search(r'(?m)^(G03|Y)|D03\*',s),'Unexpected legend primitives')
    require(not re.search(r'(?m)^X|G36\*',single(folder,'*.gbo').read_text().split('%LPC*%')[0]),'Unexpected back legend')
    tree = STRtree(apertures(single(folder,'*.gts')))
    widths = {k:float(v) for k,v in re.findall(r'%ADD(\d+)C,([\d.]+)\*%',s)}
    poly, strokes = None, []
    for line in s.splitlines():
        if line.startswith('D'):
            width = widths[line[1:-1]]
            require(width >= .125, 'Mark stroke width')
        elif line.startswith('G36'):
            poly = []
        elif line.startswith('G37'):
            strokes.append(Polygon(poly))
            poly = None
        elif line.startswith('X'):
            a,b = re.match(r'X(-?\d+)Y(-?\d+)',line).groups()
            pos = int(a)/1e6,-int(b)/1e6
            if poly is not None:
                poly.append(pos)
            elif line.endswith('D01*'):
                if 'I' in line:
                    ix,iy = re.search(r'I(-?\d+)J(-?\d+)',line).groups()
                    centre = Point(prev[0]+int(ix)/1e6,prev[1]-int(iy)/1e6)
                    radius = centre.distance(Point(pos))
                    require(abs(radius-math.dist(prev,pos)/2)<1e-6,'Unexpected legend arc')
                    # The two halves of each TP outline form one full circle.
                    strokes.append(centre.buffer(radius,quad_segs=256).exterior.buffer(width/2))
                else:
                    strokes.append(LineString([prev,pos]).buffer(width/2,quad_segs=32))
            prev = pos
    require(poly is None and len(strokes)>6000, 'Incomplete top legend')
    _,dist = tree.query_nearest(strokes,return_distance=True)
    return float(min(dist))

def audit(folder,dam,table):
    errors=[]
    ds=[h for suffix in ['-PTH.drl','-NPTH.drl'] for h in holes(single(folder,'*'+suffix))]
    vias=[(p,w) for p,w,v in ds if v]
    require(len(vias)>0,'Missing ViaDrill tools')
    print(f'{len(ds)} holes incl. {len(vias)} vias')
    for p,w,v in ds:
        slot=p.geom_type=='LineString'
        pitch=.1 if slot else .05
        if abs(w/pitch-round(w/pitch))>1e-6:
            errors.append(('bit increment',p.wkt,w))
        if slot:
            print('slot',p.centroid.wkt,w,round(w+p.length,5),'SPECIAL' if w<.70 else 'standard')
            if w<.70-1e-6 or p.length+1e-6<w+.2:
                errors.append(('slot dimensions',p.wkt,w))
        elif w<.30 or w>6:
            errors.append(('round hole',p.wkt,w))
    min_space=min(p.distance(q)-(a+b)/2 for i,(p,a,_) in enumerate(ds) for q,b,_ in ds[:i])
    print(f'min hole gap incl. slots {min_space:.6f}')
    if min_space<.45-1e-6:
        errors.append(('drill spacing',min_space))
    rows=[]
    for side in ['gts','gbs','gtp']:
        raw=apertures(single(folder,'*.'+side))
        merged=union_all(raw)
        shapes=list(merged.geoms) if merged.geom_type=='MultiPolygon' else [merged]
        tree=STRtree(shapes)
        merged_count=len(raw)-len(shapes)
        print(f'{side} {len(raw)} draws / {len(shapes)} openings')
        if 's' in side:
            # Check dams between independent openings. Inspect any merged artwork.
            if merged_count:
                rtree=STRtree(raw)
                pairs=[(g,raw[j]) for i,g in enumerate(raw) for j in rtree.query(g,predicate='intersects') if j<i]
                for a,b in pairs:
                    centre=(round(a.centroid.x,4), round(a.centroid.y,4))
                    if a.equals(b) and side=='gts' and centre in {(137.8,167.645),(138.6,167.645),(143.4,167.645),(144.2,167.645)}:
                        print('J3 shared terminal',centre)
                    else:
                        errors.append(('unreviewed mask merge',a.bounds,b.bounds))
            gap,i,j=min((a.distance(shapes[k]),i,k) for i,a in enumerate(shapes)
                        for k in tree.query(a,predicate='dwithin',distance=5) if i>k)
            print(f'  minimum dam {gap:.6f} at {shapes[i].centroid.wkt} and {shapes[j].centroid.wkt}')
            if gap<dam-1e-6:
                errors.append(('mask dam',side,gap))
        distances=[]
        for p,w in vias:
            q=shapes[tree.nearest(p)]
            dist=p.distance(q)-w/2
            distances.append((dist,p.x,p.y))
            rows.append((side,p.x,p.y,w,round(dist,6)))
            if dist<.15-1e-6:
                errors.append(('via to opening',side,p.wkt,dist))
        d,x,y=min(distances)
        print(f'  minimum drill edge to opening {d:.6f} at ({x}, {y})')
    clearance=mark_gap(folder)
    print(f'minimum front legend to mask {clearance:.6f}')
    if clearance<.10-1e-6:
        errors.append(('legend clearance',clearance))
    if table:
        with table.open('w',encoding='utf-8-sig',newline='') as f:
            w=csv.writer(f,lineterminator='\n')
            w.writerow(['layer','KiCad_X_mm','KiCad_Y_mm','drill_mm','hole_to_opening_mm'])
            w.writerows(sorted(rows,key=lambda r:(r[0],r[4],r[1],r[2])))
    print(len(errors),'violations')
    for issue in errors:
        print(issue)
    return int(bool(errors))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('folder',type=Path)
    p.add_argument('--dam',type=float,default=.12)
    p.add_argument('--csv',type=Path)
    args=p.parse_args()
    raise SystemExit(audit(args.folder,args.dam,args.csv))
