"""C4 downward connector revision from the preserved C3 board. Never changes circuits or pads.

Run with KiCad Python. Generates a staged board; --install checks the live board
still matches the preserved input before replacing it. Does not route or fill.
"""
from pathlib import Path
import json, hashlib, shutil, sys, math, csv
import pcbnew as p
from support_sexpr import parse, dump, child

K=Path(__file__).resolve().parents[2]
O=K/'support/reports/bottom-connectors'
O.mkdir(parents=True,exist_ok=True)
live=K/'sailing_device_main.kicad_pcb'
before=O/'before.kicad_pcb'
if not before.exists(): shutil.copy2(live,before)
def sha(q): return hashlib.sha256(q.read_bytes()).hexdigest()
b=p.LoadBoard(str(before)); mm=p.FromMM
assert len(list(b.GetTracks()))==0,'Refuse to discard routing'
assert all(z.GetIsRuleArea() for z in b.Zones()),'Refuse to discard copper zones'
fps={f.GetReference():f for f in b.GetFootprints()}
oldgroups={x['ref']:x['group'] for x in json.loads((K/'support/reports/strip-100x50/placement.json').read_text())['placements']}
groups={r:oldgroups[r].replace('IMU center','IMU between antennas') for r in fps}
def pt(x,y): return p.VECTOR2I(mm(x),mm(y))
def pos(f): return (p.ToMM(f.GetPosition().x)-100,p.ToMM(f.GetPosition().y)-100)
def bounds(f):
    bs=[g.GetBoundingBox() for g in f.GraphicalItems() if g.GetLayer() in (p.F_CrtYd,p.B_CrtYd)]
    if not bs: bs=[f.GetBoundingBox(False,False)]
    return [p.ToMM(v)-100 for v in (min(q.GetLeft() for q in bs),min(q.GetTop() for q in bs),max(q.GetRight() for q in bs),max(q.GetBottom() for q in bs))]
def overlap(a,c,gap=.1): return a[0]<c[2]+gap and c[0]<a[2]+gap and a[1]<c[3]+gap and c[1]<a[3]+gap
def put(r,x,y,a=None,side=None,center=False):
    f=fps[r]
    if side and (f.GetLayer()==p.F_Cu)!=(side=='F'): f.Flip(f.GetPosition(),p.FLIP_DIRECTION_TOP_BOTTOM)
    if a is not None: f.SetOrientationDegrees(a)
    if center:
        q=bounds(f);px,py=pos(f);x+=px-(q[0]+q[2])/2;y+=py-(q[1]+q[3])/2
    f.SetPosition(pt(100+x,100+y))
def move_group(name,anchor,x,y,side=None):
    ax,ay=pos(fps[anchor])
    for r in fps:
        if groups[r]!=name:continue
        px,py=pos(fps[r]);put(r,x+px-ax,y+py-ay,side=side)

# Incremental changes only; preserve C3 IMU, RF, buzzer and isolation geometry.
move_group('Cell protection','U6',8,20,'B')
# Rear SD connector mouth is +Y at 180deg; side-entry JST follows the same convention.
for r,x,y,a,sd in [
 ('J1',37,46,180,'B'),('J2',8,46,0,'F'),('J6',18,46,0,'F'),
 ('J9',23,43,180,'B'),('J8',92,46,180,'B'),
 ('U17',96,34,180,'F'),('D6',93,46,0,'F'),('TP12',87.8,46,0,'F')]:put(r,x,y,a,sd)
# Keep SD pullups/decoupling near its new upper contact/rail approach.
for r,x,y in [('C55',13,31),('C56',13,34),('R64',16,31),('R65',16,33),('R66',19,34),('R67',23,34),('R68',27,34)]:put(r,x,y,side='B')
for r,x,y in [('C53',95,38),('C54',91,38),('R62',86,47),('R63',95,40.5)]:put(r,x,y,side='B')
antenna_areas=[[8,0,32,6],[77,0,99.7,3.5]]
imu_clear=[40,0,60,22]
isolation=[[76,22,100,30],[76,30,84,50]]
isolated={'U17','J8','D5','D6','D7','C52','C53','C54','R62','R63','TP12'}
def allowed(r,q):
    if q[0]<.25 or q[1]<.25 or q[2]>99.75 or q[3]>49.75:return False
    if any(overlap(q,z,0) for z in antenna_areas):return False
    if groups[r]!='IMU between antennas' and overlap(q,imu_clear,0):return False
    if r in isolated:return q[0]>=84 and q[1]>=30
    if r=='U16':return True
    return not any(overlap(q,z,0) for z in isolation) and not overlap(q,[84,30,100,50],0)

fixed=[r for r in fps if not r.startswith(('R','C','TP'))]
placed={r:bounds(fps[r]) for r in fixed}
issues=[]
for r in fixed:
    if not allowed(r,placed[r]):issues.append(('fixed outside/reserve',r,placed[r]))
    for t in fixed:
        if r<t and fps[r].GetLayer()==fps[t].GetLayer() and overlap(placed[r],placed[t],.1):issues.append(('fixed collision',r,t))
if issues:
    print(json.dumps(issues,indent=2));sys.exit(1)
pth=[]
for r,f in fps.items():
    for pad in f.Pads():
        if pad.GetAttribute() in (p.PAD_ATTRIB_PTH,p.PAD_ATTRIB_NPTH):
            q=pad.GetBoundingBox();pth.append((r,[p.ToMM(v)-100 for v in (q.GetLeft(),q.GetTop(),q.GetRight(),q.GetBottom())]))
for r in fixed:
    for t,q in pth:
        if r!=t and overlap(placed[r],q,.15):issues.append(('fixed PTH collision',r,t))
if issues:print(json.dumps(issues,indent=2));sys.exit(1)
offsets=sorted([(i*.25,j*.25) for i in range(-24,25) for j in range(-24,25)],key=lambda v:v[0]**2+v[1]**2)
adjust=[]
for r in sorted(set(fps)-set(fixed),key=lambda r:(0 if r.startswith('C') else 1 if r.startswith('R') else 2,int(''.join(c for c in r if c.isdigit())))):
    f=fps[r];x,y=pos(f);bb=bounds(f)
    for dx,dy in offsets:
        q=[bb[0]+dx,bb[1]+dy,bb[2]+dx,bb[3]+dy]
        if not allowed(r,q):continue
        if any(fps[t].GetLayer()==f.GetLayer() and overlap(q,z,.15) for t,z in placed.items()):continue
        if any(t!=r and overlap(q,z,.2) for t,z in pth):continue
        put(r,x+dx,y+dy);placed[r]=q
        if dx or dy:adjust.append([r,dx,dy])
        break
    else:
        print('Nearby fixed/pads', {t:q for t,q in placed.items() if t in isolated}, [q for q in pth if q[0]=='U17'])
        raise RuntimeError(('No local position',r,x,y,groups[r]))

old_graphics={d.m_Uuid.AsString() for d in b.GetDrawings()}|{z.m_Uuid.AsString() for z in b.Zones()}
def line(a,c,ly,w=.1):
    d=p.PCB_SHAPE(b);d.SetShape(p.SHAPE_T_SEGMENT);d.SetStart(pt(100+a[0],100+a[1]));d.SetEnd(pt(100+c[0],100+c[1]));d.SetLayer(ly);d.SetWidth(mm(w));b.Add(d)
def box(q,ly=p.Dwgs_User):
    x,y,X,Y=q
    for a,c in [((x,y),(X,y)),((X,y),(X,Y)),((X,Y),(x,Y)),((x,Y),(x,y))]:line(a,c,ly,.05 if ly==p.Edge_Cuts else .1)
def text(s,x,y,size=.8):
    t=p.PCB_TEXT(b);t.SetText(s);t.SetPosition(pt(100+x,100+y));t.SetLayer(p.Dwgs_User);t.SetTextSize(pt(size,size));t.SetTextThickness(mm(.12));b.Add(t)
box([0,0,100,50],p.Edge_Cuts)
for q in antenna_areas:box(q)
box(imu_clear)
text('BLE/Wi-Fi ANT RESERVE',20,2.3,.65);text('GNSS ANT / TBD',88,1.8,.65)
text('MPN / keepout TBD',20,4.5,.55)
text('BNO086 / clear reverse',50,20,.55)
for i in range(4):box([62+3.3*i,2,64+3.3*i,5]);text('D'+str(i+1),63+3.3*i,3.5,.55)
box([37,7,39,10]);text('D12',38,8.5,.45)
z=p.ZONE(b);z.SetIsRuleArea(True);ls=p.LSET()
for ly in [p.F_Cu,p.In1_Cu,p.In2_Cu,p.B_Cu]:ls.AddLayer(ly)
z.SetLayerSet(ls);z.SetDoNotAllowTracks(True);z.SetDoNotAllowVias(True);z.SetDoNotAllowZoneFills(True);z.SetDoNotAllowPads(True);z.SetDoNotAllowFootprints(False)
poly=z.Outline();poly.NewOutline()
for x,y in [(76,22),(100,22),(100,30),(84,30),(84,50),(76,50)]:poly.Append(mm(100+x),mm(100+y))
b.Add(z)
for r,f in fps.items():
    t=f.Reference();t.SetTextSize(pt(.65,.65));t.SetTextThickness(mm(.1));t.SetTextAngle(p.EDA_ANGLE(0,p.DEGREES_T));t.SetLayer(p.F_Fab if f.GetLayer()==p.F_Cu else p.B_Fab);t.SetPosition(f.GetPosition());f.Value().SetVisible(False)
text('C4 | 100 x 50 mm | 4 LAYERS | PLACEMENT DRAFT / NO ROUTING',50,-4,1)
text('BOTTOM: USB / Qi / DISPLAY (F); BATTERY / SD / SERVICE / BUTTONS / NMEA (B)',50,53,.65)
text('Antenna footprints, RF feed option, enclosure, magnetic/RF tests remain pending.',50,56,.65)
b.GetTitleBlock().SetTitle('Sailing device - 100x50 placement draft');b.GetTitleBlock().SetRevision('C4');b.GetTitleBlock().SetDate('2026-12-08');b.GetTitleBlock().SetComment(0,'100 x 50 mm / 4 layers / no routing / provisional')
b.GetDesignSettings().SetAuxOrigin(pt(100,150));b.GetDesignSettings().SetGridOrigin(pt(100,100))
staged=O/'sailing_device_main.kicad_pcb';p.SaveBoard(str(staged),b)
tree=parse(staged.read_text())
tree[:]=[n for n in tree if not (isinstance(n,list) and (n[0].startswith('gr_') or n[0]=='zone') and child(n,'uuid') and str(child(n,'uuid')[1]) in old_graphics)]
staged.write_text(dump(tree)+'\n')
report={'revision':'C4','date':'2026-12-08','outline_mm':[100,50],'layers':b.GetCopperLayerCount(),'footprints':len(fps),'front':sum(f.GetLayer()==p.F_Cu for f in fps.values()),'back':sum(f.GetLayer()==p.B_Cu for f in fps.values()),'tracks_and_vias':len(list(b.GetTracks())),'filled_copper_zones':sum(not z.GetIsRuleArea() for z in b.Zones()),'input_sha256':sha(before),'board_sha256':sha(staged),'antenna_reservations_mm':antenna_areas,'imu_reverse_clear_mm':imu_clear,'isolation_gap_mm':8,'adjustments':adjust,'placements':[{'ref':r,'value':f.GetValue(),'x':round(pos(f)[0],3),'y':round(pos(f)[1],3),'rotation':f.GetOrientationDegrees(),'side':'F' if f.GetLayer()==p.F_Cu else 'B','group':groups[r],'bounds':bounds(f)} for r,f in sorted(fps.items())]}
(O/'placement.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
with (O/'placement.csv').open('w') as out:
    w=csv.DictWriter(out,fieldnames=['ref','value','x','y','rotation','side','group'],extrasaction='ignore');w.writeheader();w.writerows(report['placements'])
print({k:v for k,v in report.items() if k not in ['adjustments','placements']})
if '--install' in sys.argv:
    assert sha(live)==sha(before),'Live board changed; inspect edits before replacing'
    shutil.copy2(staged,live);print('Installed C4, preserved original in',before)
