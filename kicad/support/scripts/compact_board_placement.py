#!/usr/bin/env python3
"""User-authorized P2 compaction, preserving existing footprints, UUIDs and nets.
Run with KiCad Python. The P1 board is retained in placement-compact-before.
"""
from pathlib import Path
import hashlib,json,math
import pcbnew as p
R=Path(__file__).resolve().parents[2];OUT=R/'sailing_device_reference.kicad_pcb'
BASE=R/'support/reports/placement-compact-before';REPORT=R/'support/reports/placement-4layer.json'
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
assert sha(OUT)==json.loads(REPORT.read_text())['board_sha256'],'Manual board changes detected; preserve them'
project_bytes=(R/'sailing_device_reference.kicad_pro').read_bytes()
b=p.LoadBoard(str(BASE/'sailing_device_reference.kicad_pcb'));fps={f.GetReference():f for f in b.GetFootprints()}
assert len(fps)==173 and not list(b.GetTracks())
mm=p.FromMM
def pt(x,y):return p.VECTOR2I(mm(x),mm(y))
def xy(f):return (p.ToMM(f.GetPosition().x)-100,p.ToMM(f.GetPosition().y)-100)
def at(f,x,y):f.SetPosition(pt(100+x,100+y))
touched=set()
def refs(prefix,lo,hi):return [r for r in fps if r.startswith(prefix) and r[len(prefix):].isdigit() and lo<=int(r[len(prefix):])<=hi]
def group(rs,old,new,flip=False):
    for r in rs:
        assert r not in touched,r
        f=fps[r];x,y=xy(f)
        if flip:f.Flip(f.GetPosition(),p.FLIP_DIRECTION_TOP_BOTTOM)
        at(f,new[0]+x-old[0],new[1]+(-1 if flip else 1)*(y-old[1]));touched.add(r)
def setpos(r,x,y,angle=None,side=None):
    f=fps[r]
    if side and (f.GetLayer()==p.F_Cu)!=(side=='F'):f.Flip(f.GetPosition(),p.FLIP_DIRECTION_TOP_BOTTOM)
    at(f,x,y)
    if angle is not None:f.SetOrientationDegrees(angle)
    touched.add(r)
def block(n):return [r for r in fps if int(''.join(c for c in r if c.isdigit()))//100==n]
group(['AE801'],(36,36),(22,31))
group([r for r in block(1) if r!='J102'],(74,43),(44,30))
setpos('J101',4,24,0,'B')
setpos('C102',47,44,270);setpos('C103',44.5,44,270);setpos('C101',44,47)
setpos('C104',41.5,44.5);setpos('R101',38.5,44.5);setpos('R102',57,40.5,0)
group(block(2),(80,16),(12,10))
group([r for r in block(3) if r!='BZ301'],(37,88),(16,48),True)
setpos('BZ301',10,57)
adc=['U402','C405','C406','Q401','Q402','R403','R404','C404','R407','R408','R411','TP401']
group(adc,(70,65),(59,25))
setpos('R409',57.5,37.7);setpos('C402',57.5,35)
group(['U401','R401','R402','C401','R405','R406','C403'],(12,69),(5,36),True)
setpos('J401',3,24);setpos('J402',3,32)
charge=['U502','C502','C503','C504','R505','R506','R507','R508','R509','R510']
group(charge,(48,85),(29,51),True)
group([r for r in block(5) if r not in charge and r not in ['J501','J502']],(48,94),(29,62),True)
setpos('J501',5,67,90,'B');setpos('J502',12,67,90,'B')
group(block(6),(62,85),(35,58))
group(block(7),(74,88),(43,64),True)
setpos('J102',40,68,90);setpos('TP701',46,67)
group(block(10),(58,66),(12,19),True)
for i in range(4):
    setpos('R'+str(1001+i),27+6*i,12.5,0,'F')
    setpos('R'+str(1007+i),27+6*i,15,0,'F')
# For UI, keep low-speed spare pull-downs below the expander and away from RF feed.
for i in range(6):setpos('R'+str(1012+i),18.5+(i%2)*3.3,23+(i//2)*2.4,0,'B')
setpos('C1001',17.8,15.5,180,'B');setpos('R1005',19.5,18,0,'B');setpos('R1006',19.5,20.5,0,'B');setpos('R1018',6.5,14,0,'B')
group([r for r in block(8) if r!='AE801']+block(9),(49,42),(35,37))
for r,x,y in [('U802',34,14),('C801',30.7,14),('C802',37.3,14),('TP801',31.2,17),('TP802',34.5,17),('C803',42,47),('Q801',39,50),('R804',39,53),('TP803',36,50),('TP804',42.5,50),('TP805',42.5,53),('TP806',36.5,54),('TP807',44,37),('TP808',44,40)]:setpos(r,x,y)
setpos('J801',37,4,90)
for i in range(3):
    y=17+6*i;setpos('U'+str(803+i),48,y)
    setpos('C'+str(807+2*i),44.4,y);setpos('C'+str(808+2*i),51.7,y)
    setpos('R'+str(801+i),48,y-3)
for r,x,y,a,side in [('U1101',52,56.5,0,'F'),('C1101',43.5,54.6,180,'F'),('R1101',43.5,57.5,0,'F'),('C1102',60.2,56.3,0,'F'),('J1101',68,60,0,'B'),('D1101',60,53.8,0,'B'),('D1102',64,53.3,0,'F'),('D1103',58.3,58,0,'B'),('R1102',59,61,0,'B'),('U1102',59.5,67,0,'F'),('C1103',57.5,64,0,'B'),('C1104',64,63,0,'B'),('R1103',66,69,0,'B'),('TP1101',64.5,57,0,'B')]:setpos(r,x,y,a,side)
for r,x,y in [('C1201',56,19.5),('C1202',60,19.5),('R1201',56,22),('R1202',60,22),('R1203',64,22),('R1204',67,22),('R1205',67,25)]:setpos(r,x,y)
assert touched==set(fps),(set(fps)-touched)

def bounds(f):
    boxes=[g.GetBoundingBox() for g in f.GraphicalItems() if g.GetLayer() in [p.F_CrtYd,p.B_CrtYd]]
    return tuple(p.ToMM(v)-100 for v in (min(x.GetLeft() for x in boxes),min(x.GetTop() for x in boxes),max(x.GetRight() for x in boxes),max(x.GetBottom() for x in boxes)))
def overlap(a,c,gap=.06):return a[0]<c[2]+gap and c[0]<a[2]+gap and a[1]<c[3]+gap and c[1]<a[3]+gap
reservations=[{'name':'microSD socket - MPN TBD','rect':[50,1,68,17],'refs':['J1201'],'side':'F'}]+[{'name':f'LED{i+1} - MPN TBD','rect':[25.5+6*i,7.5,28.5+6*i,10.5],'refs':[f'D{1001+i}'],'side':'F'} for i in range(4)]
resrects=[r['rect'] for r in reservations];barriers=[(48,43,70,51),(48,51,56,70)]
fixed=[r for r in fps if not r.startswith(('R','C','TP'))];placed={r:bounds(fps[r]) for r in fixed}
errors=[]
for i,r in enumerate(fixed):
    q=placed[r]
    if min(q[:2])<.15 or max(q[2:])>69.85:errors.append(('major outside',r,q))
    for s in fixed[:i]:
        if fps[r].GetLayer()==fps[s].GetLayer() and overlap(q,placed[s]):errors.append(('major collision',r,s))
    if fps[r].GetLayer()==p.F_Cu and any(overlap(q,v) for v in resrects):errors.append(('major reservation',r))
assert not errors,errors
pth=[]
for r,f in fps.items():
    for pad in f.Pads():
        if pad.GetAttribute() in [p.PAD_ATTRIB_PTH,p.PAD_ATTRIB_NPTH]:
            q=pad.GetBoundingBox();pth.append((r,tuple(p.ToMM(v)-100 for v in (q.GetLeft(),q.GetTop(),q.GetRight(),q.GetBottom()))))
offsets=sorted(((i*.25,j*.25) for i in range(-20,21) for j in range(-20,21)),key=lambda v:(v[0]**2+v[1]**2,abs(v[0]),abs(v[1])))
adjust=[]
for r in sorted((r for r in fps if r not in fixed),key=lambda r:(0 if r.startswith('C') else 1 if r.startswith('R') else 2,int(''.join(c for c in r if c.isdigit())))):
    f=fps[r];x,y=xy(f);start=bounds(f);local=(start[0]-x,start[1]-y,start[2]-x,start[3]-y)
    for dx,dy in offsets:
        q=(local[0]+x+dx,local[1]+y+dy,local[2]+x+dx,local[3]+y+dy)
        if min(q[:2])<.35 or max(q[2:])>69.75:continue
        if any(overlap(q,k,0) for k in barriers):continue
        if f.GetLayer()==p.F_Cu and any(overlap(q,k) for k in resrects):continue
        if any(fps[s].GetLayer()==f.GetLayer() and overlap(q,k) for s,k in placed.items()):continue
        if any(s!=r and overlap(q,k,.15) for s,k in pth):continue
        # Keep each side of the CAN boundary in its original electrical domain.
        if r in ['C1102','C1103','C1104','R1102','R1103','TP1101'] and (q[0]<56 or q[1]<51):continue
        if r in ['C1101','R1101'] and q[2]>48:continue
        at(f,x+dx,y+dy);placed[r]=q
        if dx or dy:adjust.append({'ref':r,'dx_mm':dx,'dy_mm':dy})
        break
    else:raise AssertionError(('no local position',r))

# Clear and reposition reference labels using the actual new geometry.
labels=[]
for r,f in fps.items():
    t=f.Reference();t.SetTextAngle(p.EDA_ANGLE(0,p.DEGREES_T))
    side=f.GetLayer();t.SetLayer((p.F_Fab if side==p.F_Cu else p.B_Fab) if r.startswith(('R','C','TP')) else (p.F_SilkS if side==p.F_Cu else p.B_SilkS))
    t.SetTextSize(pt(1,1));t.SetTextThickness(mm(.15))
    if r not in fixed:continue
    x,y=xy(f);q=placed[r];sx=(q[0]+q[2])/2;sy=q[1]-1
    for dx,dy in offsets:
        t.SetPosition(pt(100+sx+dx,100+sy+dy));z=t.GetBoundingBox()
        bb=tuple(p.ToMM(v)-100 for v in (z.GetLeft(),z.GetTop(),z.GetRight(),z.GetBottom()))
        if min(bb[:2])<.25 or max(bb[2:])>69.75:continue
        if any(fps[s].GetLayer()==side and overlap(bb,k,.15) for s,k in placed.items()):continue
        if any(ly==side and overlap(bb,k,.2) for ly,k in labels):continue
        if any(overlap(bb,k,.2) for _,k in pth):continue
        if side==p.F_Cu and any(overlap(bb,k) for k in resrects):continue
        labels.append((side,bb));break
    else:t.SetPosition(pt(100+x,100+y));t.SetLayer(p.F_Fab if side==p.F_Cu else p.B_Fab)

# Replace only P1 board-level planning graphics and the identical-width isolation gap.
for z in list(b.Zones()):
    assert z.GetIsRuleArea();b.Delete(z)
for d in list(b.GetDrawings()):b.Delete(d)
def segment(a,c,ly,width=.1):
    d=p.PCB_SHAPE(b);d.SetShape(p.SHAPE_T_SEGMENT);d.SetStart(pt(100+a[0],100+a[1]));d.SetEnd(pt(100+c[0],100+c[1]));d.SetLayer(ly);d.SetWidth(mm(width));b.Add(d)
def box(x1,y1,x2,y2,ly=p.Dwgs_User):
    for a,c in [((x1,y1),(x2,y1)),((x2,y1),(x2,y2)),((x2,y2),(x1,y2)),((x1,y2),(x1,y1))]:segment(a,c,ly,.05 if ly==p.Edge_Cuts else .1)
def text(s,x,y,size=.8):
    t=p.PCB_TEXT(b);t.SetText(s);t.SetPosition(pt(100+x,100+y));t.SetLayer(p.Dwgs_User);t.SetTextSize(pt(size,size));t.SetTextThickness(mm(.12));b.Add(t)
box(0,0,70,70,p.Edge_Cuts)
for v in reservations:
    box(*v['rect']);x1,y1,x2,y2=v['rect'];text('SD - TBD' if v['refs']==['J1201'] else v['refs'][0],(x1+x2)/2,(y1+y2)/2,.65)
z=p.ZONE(b);z.SetIsRuleArea(True);ls=p.LSET()
for ly in [p.F_Cu,p.In1_Cu,p.In2_Cu,p.B_Cu]:ls.AddLayer(ly)
z.SetLayerSet(ls);z.SetDoNotAllowTracks(True);z.SetDoNotAllowVias(True);z.SetDoNotAllowZoneFills(True);z.SetDoNotAllowPads(True);z.SetDoNotAllowFootprints(False)
poly=z.Outline();poly.NewOutline();barrier_points=[(48,43),(70,43),(70,51),(56,51),(56,70),(48,70)]
for x,y in barrier_points:poly.Append(mm(100+x),mm(100+y))
b.Add(z)
text('P2 | 70 x 70 mm TEMPORARY | 4 Cu layers | NO ROUTING',35,-4,1)
text('L1 signals / L2 GND / L3 power + local RF GND / L4 signals',35,74,.8)
text('LED / SD reserved only. No holder or final enclosure. Main coach supply pending.',35,77,.7)
text('8 mm isolation planning gap retained. RF / thermal / EMC / routing unverified.',35,80,.7)
b.GetTitleBlock().SetRevision('P2');b.GetTitleBlock().SetComment(0,'70 x 70 mm temporary outline; 51% area reduction vs P1')
b.GetDesignSettings().SetAuxOrigin(pt(100,170));b.GetDesignSettings().SetGridOrigin(pt(100,100))
p.SaveBoard(str(OUT),b);(R/'sailing_device_reference.kicad_pro').write_bytes(project_bytes)
m=json.loads((BASE/'support/reports/placement-4layer.json').read_text())
m.update(status='COMPACT_PLACEMENT_PENDING_REVIEW',revision='P2',outline_mm=[70,70],outline_decision='User requested smaller; 70x70 is temporary placement trial, 51% less area than P1',board_sha256=sha(OUT),reservations=reservations,isolation_polygon_mm=barrier_points,isolation_gap_mm=8,local_adjustments=adjust)
m['placements']=[{'ref':r,'value':f.GetValue(),'footprint':str(f.GetFPID().GetLibNickname())+':'+str(f.GetFPID().GetLibItemName()),'x_mm':round(xy(f)[0],5),'y_mm':round(xy(f)[1],5),'rotation_deg':f.GetOrientationDegrees(),'side':'F' if f.GetLayer()==p.F_Cu else 'B','path':f.GetPath().AsString(),'pads':len(list(f.Pads()))} for r,f in sorted(fps.items())]
m.pop('verification',None);m['prior_board_sha256']=sha(BASE/'sailing_device_reference.kicad_pcb')
REPORT.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
print('Saved P2:70x70;',sum(f.GetLayer()==p.F_Cu for f in fps.values()),'front;',sum(f.GetLayer()==p.B_Cu for f in fps.values()),'back;',len(adjust),'local adjustments')
