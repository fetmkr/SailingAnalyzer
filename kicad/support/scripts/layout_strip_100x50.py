"""C3 placement draft from the preserved C1 board. Never changes circuits or pads.

Run with KiCad Python. Generates a staged board; --install checks the live board
still matches the preserved input before replacing it. Does not route or fill.
"""
from pathlib import Path
import json, hashlib, shutil, sys, math, csv
import pcbnew as p
from support_sexpr import parse, dump, child

K=Path(__file__).resolve().parents[2]
O=K/'support/reports/strip-100x50'
O.mkdir(parents=True,exist_ok=True)
live=K/'sailing_device_main.kicad_pcb'
before=O/'before.kicad_pcb'
if not before.exists(): shutil.copy2(live,before)
def sha(q): return hashlib.sha256(q.read_bytes()).hexdigest()
b=p.LoadBoard(str(before)); mm=p.FromMM
assert len(list(b.GetTracks()))==0,'Refuse to discard routing'
assert all(z.GetIsRuleArea() for z in b.Zones()),'Refuse to discard copper zones'
fps={f.GetReference():f for f in b.GetFootprints()}
oldgroups={x['ref']:x['group'] for x in json.loads((K/'support/reports/unified-board/placement.json').read_text())['placements']}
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

# Functional placement targets, not scaled from the old board.
move_group('MCU / LoRa','U1',18,22,'F')
move_group('IMU between antennas','U2',50,10,'F')
move_group('Audio','U3',44,25,'B')
put('BZ1',58.4,28,0,'F',True)
move_group('Battery ADC','U5',33,23,'B')
move_group('Cell protection','U6',19,32,'B')
move_group('3V3 converter','U8',34,24,'F')
put('L1',35,30,0,'F')
move_group('UI expander','U15',65,16.7,'B')
move_group('Buttons','U4',39,18,'B')
move_group('Charging / power selection','U7',18,26,'B')
move_group('GNSS receiver / RF','U10',81,13.9,'F')
move_group('GNSS IO','U13',80,14,'B')
move_group('Grove reset','U19',69,24,'B')
move_group('SD','J9',7,18,'B')
move_group('Display options','R71',34,30,'B')
for r,x,y,a,sd in [
 ('J1',27,36,0,'B'),('J2',4,26,-90,'F'),('J3',49,35,180,'B'),('J4',58,35,180,'B'),
 ('J5',10,34,180,'B'),('J6',4,14,-90,'F'),('J9',7,18,-90,'B'),('J12',36.7,36.5,0,'F'),('J13',69,8.8,90,'B'),
 ('U7',18,26,0,'B'),('Q6',27,26,0,'B'),('D8',19,8,0,'B'),('D9',26,8,0,'B'),('D10',32,8,0,'B'),('D11',34,12,0,'B'),
 ('Q1',34,29.5,0,'B'),('Q2',38,29.5,0,'B'),('Q3',23,31,0,'B'),('Q4',26.5,31,0,'B'),
 ('U11',94,15,0,'F'),('J14',94,8.7,0,'F'),('Q5',92,19.6,0,'F'),
 ('U12',76,12,0,'B'),('U13',82,12,0,'B'),('U14',82,19,0,'B'),
 ('U18',75,25.5,0,'B'),('U19',69,24,0,'B'),
 ('U16',83,27,0,'F'),('U17',91,37.2,0,'F'),('J8',96,29.75,-90,'B'),
 ('D6',95,27,0,'F'),('D5',90,26.5,90,'B'),('D7',89.5,31.5,0,'B')]: put(r,x,y,a,sd)

# Local passive targets are kept beside their functional parent.
targets={
 'C1':(29,15,'F'),'C2':(29,18,'F'),'C3':(29,21,'F'),'C4':(27,25,'F'),'R1':(8,32,'F'),'R2':(8,35,'F'),
 'C23':(18,22.5,'B'),'C24':(22,26,'B'),'C25':(26,11,'B'),'R27':(17,29,'B'),'R28':(20,29,'B'),'R29':(27,23,'B'),
 'C35':(91,12,'F'),'C36':(97,15,'F'),'C37':(76,20,'B'),'C38':(75,17,'B'),'C39':(79,16.5,'B'),'C40':(86,17,'B'),
 'C47':(80,5,'F'),'R43':(84,5,'F'),'C48':(88,5,'F'),'C49':(90,5,'F'),'R81':(90,8,'F'),
 'R42':(92,18,'F'),'TP4':(96,20,'F'),'TP5':(96,22,'F'),'TP6':(89,21,'F'),
 'C41':(73,12,'B'),'C42':(79,12,'B'),'C43':(85,12,'B'),'C44':(82,15,'B'),'C45':(79,19,'B'),'C46':(85,19,'B'),
 'R39':(76,15,'B'),'R40':(85,15,'B'),'R41':(82,22,'B'),'TP7':(72,16,'B'),'TP8':(88,15,'B'),'TP9':(88,19,'B'),'TP10':(89,9,'B'),'TP11':(89,12,'B'),
 'C51':(75,27,'F'),'R61':(75,30,'F'),'C52':(91,28,'F'),'R62':(89,34,'B'),'C53':(89,38,'B'),'C54':(98.5,37.2,'B'),'R63':(95,23.4,'B'),'TP12':(96,23.6,'F'),
 'C55':(16,16,'B'),'C56':(16,19,'B'),'R64':(16,12,'B'),'R65':(19,12,'B'),'R66':(22,12,'B'),'R67':(22,15,'B'),'R68':(22,18,'B'),
 'C61':(37,34,'B'),'C62':(40,34,'B'),'C63':(73,28,'B'),'C64':(77,28,'B'),'C65':(65,23,'B'),'C66':(75,29,'B'),
 'R77':(70,28,'B'),'R78':(67,28,'B'),'R79':(70,21,'B'),'R80':(74,34,'B'),'TP13':(74,37,'B')}
for i in range(4):
    targets['R'+str(44+i)]=(63+3*i,9,'F');targets['R'+str(50+i)]=(63+3*i,12,'F')
for r,(x,y,sd) in targets.items():put(r,x,y,side=sd)
put('C54',98.5,37.2,90,'B')
put('R62',88,37.6,90,'B')

# User follow-up: enlarge the buzzer and isolation areas. Keep 100 mm width,
# extend height to 50 mm; reserve 8 mm on the left AND above the CAN island.
move_group('Audio','U3',48,34,'B');put('BZ1',58.4,37,0,'F',True)
move_group('3V3 converter','U8',34,28,'F');put('L1',39,28,0,'F')
move_group('Battery ADC','U5',33,28,'B')
move_group('Cell protection','U6',19,38,'B')
move_group('UI expander','U15',65,10,'B')
move_group('Buttons','U4',36,18,'B')
for r,x,y,a,sd in [
 ('J1',27,46,0,'B'),('J3',49,46,180,'B'),('J4',58,46,180,'B'),('J5',10,44,180,'B'),
 ('J6',4,36,-90,'F'),('J12',34.5,46,0,'F'),('J13',70.8,21.5,90,'B'),
 ('Q1',34,36,0,'B'),('Q2',38,36,0,'B'),('Q3',23,38,0,'B'),('Q4',26.5,38,0,'B'),
 ('U16',80,35,0,'F'),('U17',91,46,0,'F'),('J8',96,36.5,-90,'B'),
 ('D6',94,33,0,'F'),('D5',87.5,33.5,90,'B'),('D7',87.5,39.5,0,'B'),
 ('U19',70,32,0,'B'),('U18',70,38,0,'B')]:put(r,x,y,a,sd)
for r,x,y,a,sd in [
 ('C37',76,20,0,'B'),('C38',75,17,0,'B'),('C39',79,16.5,0,'B'),('C40',86,17,0,'B'),('TP5',98,20,0,'F'),
 ('C51',72,35,0,'F'),('R61',72,38,0,'F'),('C52',88.5,37.3,0,'F'),
 ('C53',87,43.5,0,'B'),('C54',96,43.5,0,'B'),('R62',87,47,0,'B'),('R63',92,43.5,0,'B'),('TP12',95,37.2,0,'F'),
 ('C63',67,38,0,'B'),('C64',73,38,0,'B'),('C65',66,30,0,'B'),('C66',72,41,0,'B'),
 ('R77',65,33,0,'B'),('R78',65,36,0,'B'),('R79',72,35,0,'B'),('R80',70,42,0,'B'),('TP13',74,46,0,'F')]:put(r,x,y,a,sd)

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
text('C3 | 100 x 50 mm | 4 LAYERS | PLACEMENT DRAFT / NO ROUTING',50,-4,1)
text('BLE -- BNO086 -- GNSS / LoRa at LEFT CASE WALL / battery + Qi OFF BOARD',50,53,.7)
text('Antenna footprints, RF feed option, enclosure, magnetic/RF tests remain pending.',50,56,.65)
b.GetTitleBlock().SetTitle('Sailing device - 100x50 placement draft');b.GetTitleBlock().SetRevision('C3');b.GetTitleBlock().SetDate('2026-12-08');b.GetTitleBlock().SetComment(0,'100 x 50 mm / 4 layers / no routing / provisional')
b.GetDesignSettings().SetAuxOrigin(pt(100,150));b.GetDesignSettings().SetGridOrigin(pt(100,100))
staged=O/'sailing_device_main.kicad_pcb';p.SaveBoard(str(staged),b)
tree=parse(staged.read_text())
tree[:]=[n for n in tree if not (isinstance(n,list) and (n[0].startswith('gr_') or n[0]=='zone') and child(n,'uuid') and str(child(n,'uuid')[1]) in old_graphics)]
staged.write_text(dump(tree)+'\n')
report={'revision':'C3','date':'2026-12-08','outline_mm':[100,50],'layers':b.GetCopperLayerCount(),'footprints':len(fps),'front':sum(f.GetLayer()==p.F_Cu for f in fps.values()),'back':sum(f.GetLayer()==p.B_Cu for f in fps.values()),'tracks_and_vias':len(list(b.GetTracks())),'filled_copper_zones':sum(not z.GetIsRuleArea() for z in b.Zones()),'input_sha256':sha(before),'board_sha256':sha(staged),'antenna_reservations_mm':antenna_areas,'imu_reverse_clear_mm':imu_clear,'isolation_gap_mm':8,'adjustments':adjust,'placements':[{'ref':r,'value':f.GetValue(),'x':round(pos(f)[0],3),'y':round(pos(f)[1],3),'rotation':f.GetOrientationDegrees(),'side':'F' if f.GetLayer()==p.F_Cu else 'B','group':groups[r],'bounds':bounds(f)} for r,f in sorted(fps.items())]}
(O/'placement.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
with (O/'placement.csv').open('w') as out:
    w=csv.DictWriter(out,fieldnames=['ref','value','x','y','rotation','side','group'],extrasaction='ignore');w.writeheader();w.writerows(report['placements'])
print({k:v for k,v in report.items() if k not in ['adjustments','placements']})
if '--install' in sys.argv:
    assert sha(live)==sha(before),'Live board changed; inspect edits before replacing'
    shutil.copy2(staged,live);print('Installed C3, preserved original in',before)
