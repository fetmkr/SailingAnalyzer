#!/usr/bin/env python3
"""Current netlist → unrouted placement draft. Run with KiCad bundled Python.

This is a new scoped placement workflow, not a replay of the historical starter.
It preserves schematics/libraries and refuses to overwrite later manual edits.
"""
from pathlib import Path
import copy,hashlib,json,math,shutil,xml.etree.ElementTree as ET
import pcbnew as p

R=Path(__file__).resolve().parents[2]
OUT=R/'sailing_device_reference.kicad_pcb'
REPORT=R/'support/reports/placement-4layer.json'
BEFORE=R/'support/reports/placement-before'
project_bytes=(R/'sailing_device_reference.kicad_pro').read_bytes()
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
if REPORT.exists():
    assert json.loads(REPORT.read_text()).get('revision','P1')=='P1','P1 builder superseded by user-authorized compact P2; do not restore the 100mm layout'
    assert sha(OUT)==json.loads(REPORT.read_text())['board_sha256'],'Board edited after generated draft; do not overwrite'
else:
    original=p.LoadBoard(str(OUT))
    assert not list(original.GetFootprints()) and not list(original.GetTracks()) and not list(original.Zones()),'Current board is not empty; preserve manual work'
    if BEFORE.exists():
        assert sha(OUT)==sha(BEFORE/'sailing_device_reference.kicad_pcb'), 'Partial attempt has edited the board; inspect before retry'
    else:BEFORE.mkdir()
    for name in ['sailing_device_reference.kicad_pcb','sailing_device_reference.kicad_pro']:
        shutil.copy2(R/name,BEFORE/name)
    protected=[*R.glob('*.kicad_sch'),*R.glob('sheets/*.kicad_sch'),*R.glob('libs/**/*.kicad_sym'),*R.glob('libs/**/*.kicad_mod'),*R.glob('libs/**/*.step'),R/'support/reports/support-netlist.xml']
    (BEFORE/'protected-hashes.json').write_text(json.dumps({str(f.relative_to(R)):sha(f) for f in protected},indent=2)+'\n')

positions={}
def add(ref,x,y,a=0,side='F',group=None):
    assert ref not in positions,ref
    positions[ref]={'x':x,'y':y,'angle':a,'side':side,'group':group or ''.join(c for c in ref if c.isdigit())[:-2]}
def many(items,side='F'):
    for row in items:add(*row,side=side)

# All coordinates below are front-view millimetres relative to the temporary outline.
many([('AE801',36,36),('U101',74,43),('J101',64,45),('C101',77.5,59.2),('C102',77.0,56.7),('C103',80.0,56.7),('C104',72.5,57.0),('R101',69.5,57),('R102',84,54,90)])
many([('U201',80,16),('C201',75.6,15.7,180),('C202',72.6,15.7,180),('C203',76,12.2,180),('C204',73,12.2,180),('C205',79.25,19.4,270),('Y201',80.5,12.2),('C206',78.7,9.6,270),('C207',82,9.6,270),('R201',75.5,18.7),('R202',75.5,21.3),('R203',80,22),('R204',84.5,19),('R205',84.5,21.5),('R206',84.5,13.5),('R207',84.5,16),('TP201',87.5,19)])
# Logic socket not yet selected: leave an honest empty reservation at the right edge.
many([('C1201',85,28),('C1202',89,28),('R1201',87,52),('R1202',90,52),('R1203',93,52),('R1204',96,52),('R1205',96,55)])
many([('U402',72,65),('C405',76,63.1,180),('C406',76,66,180),('Q401',68,72),('Q402',72,72),('R403',67,67),('R404',67,64.5),('C404',67,62),('R407',68,75),('R408',72,75),('R411',76,69,90),('TP401',76,72)],side='B')
many([('R409',84.5,53),('C402',84.5,50.5)])
# Human interface at lower-left; these wire pads do not claim a panel-button footprint.
many([('J401',5,65),('J402',5,73),('U401',12,69),('R401',23,66),('R402',17,66),('C401',20,66),('R405',23,72),('R406',17,72),('C403',20,72),('U1001',58,66),('C1001',63.3,62.5,180),('R1005',65.5,65),('R1006',65.5,67.5),('R1018',52.5,61)])
many([(f'R{1001+i}',22+7*i,61) for i in range(4)])
many([(f'R{1007+i}',22+7*i,58.5) for i in range(4)])
many([(f'R{1012+i}',64.5+(i%2)*3.3,70+(i//2)*2.4) for i in range(6)])
many([('BZ301',15,86),('U301',37,88),('C301',34.5,84.5),('C302',40,90,90),('C303',40,86,90),('C304',37.8,82.5,90),('R301',33.5,88),('R302',33.5,90.5),('R303',33.5,93)])
# Athlete-only charge/protection and common regulator: power loops grouped at bottom.
many([('U502',48,85),('C502',48.8,81.7,90),('C503',51.5,85,180),('C504',44.5,85),('R505',45.5,81.5),('R506',52,81.5),('R507',48,88),('R508',51.5,88),('R509',45,88),('R510',45,90.5),('J501',37,97,90),('J502',43,97,90),('U501',48,94),('Q501',52,93),('Q502',55.5,93),('C501',48,91.4),('R501',45,94),('R502',48,97),('R503',52,97),('R504',55.5,97)])
many([('U601',62,85),('L601',66,85,90),('C601',63,81.7,90),('C602',60,78.8,90),('C603',64,78.8,90),('C604',63,88.3,270),('C605',60,91.5,270),('C606',64,91.5,270),('C607',68,91.5,270),('C608',58.5,84.9),('R601',58.5,81.9),('R602',58.5,87.3),('R603',58.5,89.5),('R604',55.5,83.6)])
# USB/POGO is a cable-pad placeholder; data path runs beside the regulator, not through its loop.
many([('J102',73,96,90),('U701',74,88),('C701',71,88,90),('R701',76,88),('R702',76,91),('TP701',76,94)])
# Coach-only bus island, right of the galvanic boundary. Logic-side parts stay left.
many([('U1101',82,78),('C1101',74,76.1),('R1101',74,79),('C1102',90,76.1,180),('J1101',97,82),('D1101',89.7,71),('D1102',96.1,72),('D1103',90.5,80.5),('R1102',90.5,83.3),('U1102',89.5,92),('C1103',88.5,87),('C1104',96,88.5),('R1103',95.5,97),('TP1101',98,75)])
# GNSS receiver directly behind the patch; all coordinates still front-view.
many([('U801',49,42),('R901',38.8,38.5),('C903',41.5,38.5),('C901',37.8,41,90),('C902',40.3,35.7,90),
 ('C804',52.5,50.8,270),('C805',50.0,50.8,270),('C806',45.5,50.8,270),('C803',46.5,54),
 ('U802',40,55),('C801',37.4,55),('C802',42.6,55),('TP801',37.2,58),('TP802',40.5,58),
 ('U803',58.5,46),('C807',55.8,46),('C808',61.2,46),('R801',58.5,43),
 ('U804',58.5,52),('C809',55.8,52),('C810',61.2,52),('R802',58.5,49),
 ('U805',58.5,58),('C811',55.8,58),('C812',61.2,58),('R803',58.5,55),
 ('Q801',49.5,58),('R804',49.5,61),('J801',66,44),('TP803',45,58),('TP804',53,58),('TP805',53,61),('TP806',46,61),('TP807',60,37),('TP808',60,40)],side='B')

mm=p.FromMM
# Placement refinement after inspecting package courtyards and opposite-side PTHs.
for ref,x,y in [('J101',62.5,48),('R102',85,58),('R409',85,54.8),('R701',74,85.2),('J801',60,26),('U402',70,65),('C405',74.8,66.9),('C406',74.8,64.4),('R403',64.5,67),('R404',64.5,64.5),('C404',64.5,62),('R411',74.8,61.5),('C801',36.7,55),('C802',43.3,55),('L601',67,85),('C604',63,89),('C502',48.8,81),('C504',43.8,85),('C605',60,92.5),('C1101',73.5,76.1),('R1101',73.5,79),('C1102',91,76.1),('U1102',89.5,96),('C1103',88.5,91.5),('C1104',96,91.5),('R1103',97,97),('TP1101',90,74),('C903',40.3,41.5)]:
    positions[ref].update(x=x,y=y)
for ref in ['C405','C406']:positions[ref]['angle']=0
positions['Y201']['y']=11.5
positions['D1102']['y']=71.5
positions['U1102']['y']=97
positions['C405']['x']=75.4
positions['C903']['angle']=90
for ref in ['C1103','C1104','R1103','TP1101']:positions[ref]['side']='B'
for ref in ['U803','U804','U805','R801','R802','R803']:positions[ref]['x']=62
for ref in ['C807','C809','C811']:positions[ref]['x']=58.3
for ref in ['C808','C810','C812']:positions[ref]['x']=65.7
def pt(x,y):return p.VECTOR2I(mm(x),mm(y))
def coord(x,y):return pt(100+x,100+y)
board=p.LoadBoard(str(BEFORE/'sailing_device_reference.kicad_pcb'))
board.SetCopperLayerCount(4)
title=board.GetTitleBlock();title.SetTitle('Sailing device - 4-layer placement draft, UNROUTED');title.SetRevision('P1');title.SetDate('2026-12-07')
title.SetComment(0,'100 x 100 mm temporary outline; enclosure / stackup not finalized')
netlist=ET.parse(R/'support/reports/support-netlist.xml').getroot()
sheetnames={a.get('value') for a in netlist.findall('components/comp/property') if a.get('name')=='Sheetname'}
def pcb_net_name(name):
    if name.startswith('unconnected-'):return name.replace('/','{slash}')
    for sheet in sheetnames:
        if name.startswith('/'+sheet+'/'):return '/'+sheet.replace('/','{slash}')+'/'+name[len(sheet)+2:]
    return name
netobjs={};pin_net={}
for net in netlist.findall('nets/net'):
    name=net.get('name');ni=p.NETINFO_ITEM(board,pcb_net_name(name));board.Add(ni);netobjs[name]=ni
    for node in net.findall('node'):pin_net[(node.get('ref'),node.get('pin'))]=name
root_uuid='a729c322-5241-53ff-80d6-d15cfefef77e'
fps={};omitted=[]
for comp in netlist.findall('components/comp'):
    ref=comp.get('ref');props={a.get('name'):a.get('value') for a in comp.findall('property')};libid=comp.findtext('footprint','')
    if 'exclude_from_board' in props or not libid:
        omitted.append({'ref':ref,'value':comp.findtext('value'),'reason':'schematic exclude_from_board' if 'exclude_from_board' in props else 'MPN/footprint not selected; drawing reservation only'});continue
    assert ref in positions,ref
    pos=positions[ref];lib,name=libid.split(':');assert lib=='sailing_device_reference'
    fp=p.FootprintLoad(str(R/'libs'/f'{lib}.pretty'),name);assert fp,name
    board.Add(fp);fp.SetFPID(p.LIB_ID(lib,name));fp.SetReference(ref);fp.SetValue(comp.findtext('value'))
    fp.SetPosition(coord(pos['x'],pos['y']))
    if pos['side']=='B':fp.Flip(fp.GetPosition(),p.FLIP_DIRECTION_TOP_BOTTOM)
    fp.SetOrientationDegrees(pos['angle'])
    # TOP_BOTTOM reflects Y. All placement coordinates are viewed from the front.
    path=p.KIID_PATH()
    ids=[root_uuid]+comp.find('sheetpath').get('tstamps').strip('/').split('/')+[comp.findtext('tstamps').split()[0]]
    for uid in ids:
        if uid:path.push_back(p.KIID(uid))
    fp.SetPath(path)
    for field in comp.findall('fields/field'):
        if field.get('name') in ['Footprint','Value','Reference']:continue
        fp.SetField(field.get('name'),field.text or '');fp.GetField(field.get('name')).SetVisible(False)
    fp.SetAttributes(fp.GetAttributes() & ~(p.FP_DNP|p.FP_EXCLUDE_FROM_BOM|p.FP_EXCLUDE_FROM_POS_FILES))
    if 'dnp' in props:fp.SetAttributes(fp.GetAttributes()|p.FP_DNP)
    if 'exclude_from_bom' in props:fp.SetAttributes(fp.GetAttributes()|p.FP_EXCLUDE_FROM_BOM|p.FP_EXCLUDE_FROM_POS_FILES)
    fp.Value().SetVisible(False)
    fp.Reference().SetTextSize(pt(1,1));fp.Reference().SetTextThickness(mm(.15));fp.Reference().SetTextAngle(p.EDA_ANGLE(0,p.DEGREES_T))
    # Reference text on fabrication for dense R/C; primary IC references remain silk.
    fp.Reference().SetLayer((p.F_Fab if pos['side']=='F' else p.B_Fab) if ref.startswith(('R','C','TP')) else (p.F_SilkS if pos['side']=='F' else p.B_SilkS))
    for pad in fp.Pads():
        name=pin_net.get((ref,pad.GetNumber()))
        if name:pad.SetNet(netobjs[name])
    fps[ref]=fp
assert set(fps)==set(positions),(set(fps)-set(positions),set(positions)-set(fps))

# Resolve small-part courtyard conflicts locally, keeping the major package locations.
# This moves instances only; no library pad/courtyard or electrical data is modified.
def bounds(fp):
    bs=[g.GetBoundingBox() for g in fp.GraphicalItems() if g.GetLayer() in [p.F_CrtYd,p.B_CrtYd]]
    assert bs,fp.GetReference()
    return tuple(p.ToMM(v)-100 for v in (min(b.GetLeft() for b in bs),min(b.GetTop() for b in bs),max(b.GetRight() for b in bs),max(b.GetBottom() for b in bs)))
def overlap(a,b,gap=.06):return a[0]<b[2]+gap and b[0]<a[2]+gap and a[1]<b[3]+gap and b[1]<a[3]+gap
resrects=[(83,31,99,49)]+[(20.5+7*i,63.5,23.5+7*i,66.5) for i in range(4)]
barriers=[(78,61,100,69),(78,69,86,100)]
fixed=[r for r in fps if not r.startswith(('R','C','TP'))]
placed=list(fixed)
for i,r in enumerate(fixed):
    for s in fixed[:i]:
        assert fps[r].GetLayer()!=fps[s].GetLayer() or not overlap(bounds(fps[r]),bounds(fps[s])),('major package collision',r,s)
pth=[]
for r,fp in fps.items():
    for pad in fp.Pads():
        if pad.GetAttribute() in [p.PAD_ATTRIB_PTH,p.PAD_ATTRIB_NPTH]:
            b=pad.GetBoundingBox();pth.append((r,tuple(p.ToMM(v)-100 for v in (b.GetLeft(),b.GetTop(),b.GetRight(),b.GetBottom()))))
offsets=sorted(((i*.25,j*.25) for i in range(-24,25) for j in range(-24,25)),key=lambda v:(v[0]**2+v[1]**2,abs(v[0]),abs(v[1])))
adjustments=[]
for r in sorted((r for r in fps if r not in fixed),key=lambda r:(0 if r.startswith('C') else 1 if r.startswith('R') else 2,int(''.join(c for c in r if c.isdigit())))):
    fp=fps[r];x=positions[r]['x'];y=positions[r]['y']
    for dx,dy in offsets:
        fp.SetPosition(coord(x+dx,y+dy));b=bounds(fp)
        if min(b[:2])<1 or max(b[2:])>99:continue
        if any(overlap(b,k,0) for k in barriers):continue
        if fp.GetLayer()==p.F_Cu and any(overlap(b,k) for k in resrects):continue
        if any(fps[s].GetLayer()==fp.GetLayer() and overlap(b,bounds(fps[s])) for s in placed):continue
        if any(s!=r and overlap(b,k) for s,k in pth):continue
        if dx or dy:adjustments.append({'ref':r,'dx_mm':dx,'dy_mm':dy})
        placed.append(r);break
    else:raise AssertionError(('no local collision-free placement',r))

# Put visible primary reference text in nearby open space, clear of pads and silk.
labels=[]
bodyboxes=[(f.GetLayer(),bounds(f)) for f in fps.values()]
for r in fixed:
    fp=fps[r];t=fp.Reference();start=t.GetPosition();sx=p.ToMM(start.x)-100;sy=p.ToMM(start.y)-100
    for dx,dy in offsets:
        t.SetPosition(coord(sx+dx,sy+dy));bb=t.GetBoundingBox()
        b=tuple(p.ToMM(v)-100 for v in (bb.GetLeft(),bb.GetTop(),bb.GetRight(),bb.GetBottom()))
        if min(b[:2])<.5 or max(b[2:])>99.5:continue
        if any(layer==fp.GetLayer() and overlap(b,k,.15) for layer,k in bodyboxes):continue
        if any(layer==fp.GetLayer() and overlap(b,k,.2) for layer,k in labels):continue
        if any(overlap(b,k,.2) for _,k in pth):continue
        if fp.GetLayer()==p.F_Cu and any(overlap(b,k) for k in resrects):continue
        labels.append((fp.GetLayer(),b));break
    else:
        t.SetPosition(start);t.SetLayer(p.F_Fab if fp.GetLayer()==p.F_Cu else p.B_Fab)

def segment(a,b,layer,width=.1):
    s=p.PCB_SHAPE(board);s.SetShape(p.SHAPE_T_SEGMENT);s.SetStart(coord(*a));s.SetEnd(coord(*b));s.SetLayer(layer);s.SetWidth(mm(width));board.Add(s)
def box(x1,y1,x2,y2,layer=p.Dwgs_User):
    for a,b in [((x1,y1),(x2,y1)),((x2,y1),(x2,y2)),((x2,y2),(x1,y2)),((x1,y2),(x1,y1))]:segment(a,b,layer,.05 if layer==p.Edge_Cuts else .1)
def text(value,x,y,size=1,layer=p.Dwgs_User):
    t=p.PCB_TEXT(board);t.SetText(value);t.SetPosition(coord(x,y));t.SetLayer(layer);t.SetTextSize(pt(size,size));t.SetTextThickness(mm(.12));board.Add(t)
box(0,0,100,100,p.Edge_Cuts)
# These are mechanical planning graphics, not manufactured connector pad patterns.
reservations=[{'name':'microSD socket - MPN TBD','rect':[83,31,99,49],'refs':['J1201']},
 {'name':'LED1 - MPN TBD','rect':[20.5,63.5,23.5,66.5],'refs':['D1001']},
 {'name':'LED2 - MPN TBD','rect':[27.5,63.5,30.5,66.5],'refs':['D1002']},
 {'name':'LED3 - MPN TBD','rect':[34.5,63.5,37.5,66.5],'refs':['D1003']},
 {'name':'LED4 - MPN TBD','rect':[41.5,63.5,44.5,66.5],'refs':['D1004']}]
for rv in reservations:
    x1,y1,x2,y2=rv['rect'];box(x1,y1,x2,y2);text(rv['name'],(x1+x2)/2,(y1+y2)/2,.65)
text('ANTENNA UP / enclosure side',36,20,1)
text('IMU orientation to be mapped in firmware',80,5,.85)
text('COMMON: MCU / SD',74,29,.9)
text('B-side GNSS receiver + short RF feed',36,53,.85)
text('UI / two panel buttons / four LEDs',30,69,.85)
text('BUZZER',20,73,.85)
text('ATHLETE: charge / protection',46,76.5,.8)
text('COMMON: TPS63070',64,76.5,.8)
text('COACH: N2K bus island',92.5,65,.8)
# A rule area reserves the future insulation gap on all copper layers; no copper pour.
barrier=p.ZONE(board);barrier.SetIsRuleArea(True);layers=p.LSET()
for ly in [p.F_Cu,p.In1_Cu,p.In2_Cu,p.B_Cu]:layers.AddLayer(ly)
barrier.SetLayerSet(layers);barrier.SetDoNotAllowTracks(True);barrier.SetDoNotAllowVias(True);barrier.SetDoNotAllowZoneFills(True);barrier.SetDoNotAllowPads(True);barrier.SetDoNotAllowFootprints(False)
poly=barrier.Outline();poly.NewOutline()
for x,y in [(78,61),(100,61),(100,69),(86,69),(86,100),(78,100)]:poly.Append(mm(100+x),mm(100+y))
board.Add(barrier)
text('No copper across isolation boundary',82,102,.85)
text('P1 | 4 Cu layers | 100 x 100 mm TEMPORARY | NO ROUTING',50,-5,1.2)
text('L1 signals / L2 GND / L3 power + GNSS RF reference GND / L4 signals',50,107,.95)
text('No tracks, vias or copper fill. Layer thickness / impedance are not released.',50,110,.95)
text('LED / SD rectangles are space reservations only. Battery / NTC are off-board wires.',50,114,.9)
text('Coach isolated main supply + USB selection remain schematic follow-up; no invented footprints.',50,117,.9)
text('Mounting holes, cell holder, LoRa/Wi-Fi antenna positions and enclosure not finalized.',50,120,.9)
board.GetDesignSettings().SetAuxOrigin(coord(0,100));board.GetDesignSettings().SetGridOrigin(coord(0,0))
p.SaveBoard(str(OUT),board)
# pcbnew saves unrelated project-schema defaults as a side effect. Preserve the
# pre-call project bytes; copper-layer configuration lives in the PCB itself.
(R/'sailing_device_reference.kicad_pro').write_bytes(project_bytes)
REPORT.write_text(json.dumps({'status':'SAVED_PENDING_REPORT','board_sha256':sha(OUT)},indent=2)+'\n')

# Report geometry from the saved KiCad file, not only the intended positions.
board=p.LoadBoard(str(OUT));actual=[]
for fp in board.GetFootprints():
    pos=fp.GetPosition();ref=fp.GetReference();actual.append({'ref':ref,'value':fp.GetValue(),'footprint':str(fp.GetFPID().GetLibNickname())+':'+str(fp.GetFPID().GetLibItemName()),'x_mm':p.ToMM(pos.x)-100,'y_mm':p.ToMM(pos.y)-100,'rotation_deg':fp.GetOrientationDegrees(),'side':'F' if fp.GetLayer()==p.F_Cu else 'B','path':fp.GetPath().AsString(),'pads':len(list(fp.Pads()))})
record={'date':'2026-12-07','status':'PLACEMENT_DRAFT_PENDING_GEOMETRY_REVIEW','outline_mm':[100,100],'origin_mm':[100,100],'outline_decision':'User approved temporary outline;100x100 is engineering trial, not final product size','copper_layers':board.GetCopperLayerCount(),'tracks_and_vias':len(list(board.GetTracks())),'copper_pours':sum(not z.GetIsRuleArea() for z in board.Zones()),'rule_areas':sum(z.GetIsRuleArea() for z in board.Zones()),'footprint_count':len(actual),'placements':sorted(actual,key=lambda a:a['ref']),'omitted':omitted,'reservations':reservations,'netlist_sha256':sha(R/'support/reports/support-netlist.xml'),'board_sha256':sha(OUT),'release_gates':['No routing, copper pours or thermal/ground vias','SD and four LED footprints missing by design','Exact stackup/controlled impedance and antenna ground performance pending','PAM EP13 unresolved; mounting/cell holder/radio antennas unresolved','Coach main isolated supply and USB selection absent from schematic','Single-board population variants still provisional']}
REPORT.write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
print('Saved placement draft:',len(actual),'footprints;',board.GetCopperLayerCount(),'copper layers; no tracks/vias/copper pours')
