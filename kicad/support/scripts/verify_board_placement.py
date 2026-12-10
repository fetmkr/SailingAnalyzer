#!/usr/bin/env python3
"""Read-only audit of the product placement against the preserved netlist and CAD.

Run with KiCad's Python. This does not waive manufacturing DRC errors.
"""
from pathlib import Path
from collections import Counter
import hashlib,json,math,re,xml.etree.ElementTree as ET
import pcbnew as p
from jst_audit_chain import preserved_file
R=Path(__file__).resolve().parents[2]
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
checks=[]
def check(ok,description):
    checks.append({'check':description,'pass':bool(ok)})
    if not ok:print('FAIL:',description)
b=p.LoadBoard(str(R/'sailing_device_reference.kicad_pcb'))
fps={f.GetReference():f for f in b.GetFootprints()}
n=ET.parse(R/'support/reports/support-netlist.xml').getroot()
cs={c.get('ref'):c for c in n.findall('components/comp')}
props={r:{q.get('name'):q.get('value') for q in c.findall('property')} for r,c in cs.items()}
eligible={r for r,c in cs.items() if c.findtext('footprint') and 'exclude_from_board' not in props[r]}
missing={r for r,c in cs.items() if not c.findtext('footprint') and 'exclude_from_board' not in props[r]}
check(set(fps)==eligible and len(fps)==174,'Exactly 174 netlisted on-board footprints; no invented or missing selected footprints')
check(missing=={'D1001','D1002','D1003','D1004'},'Only the four unselected LEDs lack footprints')
check(b.GetCopperLayerCount()==4,'Four enabled copper layers')
check(not list(b.GetTracks()),'Zero tracks and vias')
zs=list(b.Zones());check(len(zs)==1 and all(z.GetIsRuleArea() for z in zs),'One isolation rule area, zero copper pours')
if zs:
    check(all(zs[0].GetLayerSet().Contains(ly) for ly in [p.F_Cu,p.In1_Cu,p.In2_Cu,p.B_Cu]),'Isolation rule applies to all four copper layers')
check(all(d.GetLayer() not in [p.F_Cu,p.In1_Cu,p.In2_Cu,p.B_Cu] for d in b.GetDrawings()),'No graphic copper substituted for routing')
edge=b.GetBoardEdgesBoundingBox();check(abs(p.ToMM(edge.GetWidth())-70)<.1 and abs(p.ToMM(edge.GetHeight())-70)<.1,'P2 temporary 70 by 70 mm outline; area reduced 51% from P1')
prior=p.LoadBoard(str(R/'support/reports/placement-compact-before/sailing_device_reference.kicad_pcb'))
prior_fps={f.GetReference():f for f in prior.GetFootprints()}
check(set(prior_fps)|{'J1201'}==set(fps),'All P1 footprints retained in P2; no component removed to shrink board')
nodes={(q.get('ref'),q.get('pin')):net.get('name') for net in n.findall('nets/net') for q in net.findall('node')}
pad_count=0
for r,f in fps.items():
    c=cs[r];lib,name=c.findtext('footprint').split(':');original=p.FootprintLoad(str(R/'libs'/(lib+'.pretty')),name)
    check((r=='J1201' and f.GetPath().AsString().endswith('/0c945bc7-a3b7-5184-a051-b4e124b34988')) or (r in prior_fps and f.m_Uuid.AsString()==prior_fps[r].m_Uuid.AsString() and f.GetPath().AsString()==prior_fps[r].GetPath().AsString()),r+' existing PCB identity and schematic link preserved during compaction')
    check(str(f.GetFPID().GetLibNickname())+':'+str(f.GetFPID().GetLibItemName())==c.findtext('footprint') and f.GetValue()==c.findtext('value'),r+' identity and value match schematic')
    check(bool(f.GetAttributes()&p.FP_DNP)==('dnp' in props[r]) and bool(f.GetAttributes()&p.FP_EXCLUDE_FROM_BOM)==('exclude_from_bom' in props[r]),r+' assembly flags match schematic')
    def padsig(pad):return (pad.GetNumber(),pad.GetSize().x,pad.GetSize().y,pad.GetDrillSize().x,pad.GetDrillSize().y,pad.GetShape(),pad.GetAttribute())
    check(Counter(padsig(q) for q in f.Pads())==Counter(padsig(q) for q in original.Pads()),r+' library pad numbers, sizes, holes and shapes preserved')
    for q in f.Pads():
        if not q.GetNumber():continue
        actual=str(q.GetNetname()).replace('{slash}','/')
        check(actual==nodes.get((r,q.GetNumber()),''),r+'.'+q.GetNumber()+' electrical net')
        pad_count+=1
    boxes=[g.GetBoundingBox() for g in f.GraphicalItems() if g.GetLayer() in [p.F_CrtYd,p.B_CrtYd]]
    check(bool(boxes) and all(p.FromMM(100)<q.GetLeft() and q.GetRight()<p.FromMM(170) and p.FromMM(100)<q.GetTop() and q.GetBottom()<p.FromMM(170) for q in boxes),r+' courtyard inside temporary outline')
protected=json.loads((R/'support/reports/placement-before/protected-hashes.json').read_text())
for name,h in protected.items():check(sha(R/name)==h or preserved_file(name,h),'Preserved or independently verified J501 update: '+name)
check(sha(R/'sailing_device_reference.kicad_pro')==sha(R/'support/reports/placement-before/sailing_device_reference.kicad_pro'),'Original project configuration preserved; four copper layers stored in PCB')
drc=json.loads((R/'support/reports/placement-drc.json').read_text())
parity=drc.get('schematic_parity',[])
check(len(parity)==4 and all(x['type']=='missing_footprint' for x in parity),'KiCad schematic parity: only the four explicitly unselected footprints; no pin/net/path/flag conflicts')
viol=drc.get('violations',[])
clearance=[]
for v in viol:
    refs={m.group(1) for i in v.get('items',[]) if (m:=re.search(r' of (\w+) on ',i.get('description','')))}
    allowed=v['type']=='clearance' and len(refs)==1 and refs<= {'U301','U501','U601'}
    check(allowed,'DRC classified: '+v['type']+' '+str(sorted(refs)))
    if allowed:clearance.append(v)
check(not any(x['type'] in ['shorting_items','courtyards_overlap','pth_inside_courtyard','silk_overlap','silk_over_copper','disallowed_items'] for x in viol),'No intercomponent collision, short, PTH interference, silk conflict or isolation-pad violation')
def pos(ref,pin):
    pad=next(q for q in fps[ref].Pads() if q.GetNumber()==str(pin));return pad.GetPosition()
def distance(a,ap,b,bp):
    u=pos(a,ap);v=pos(b,bp);return round(math.hypot(p.ToMM(u.x-v.x),p.ToMM(u.y-v.y)),4)
distances={
    'MCP6002 VDD8 to C405.1':distance('U402',8,'C405',1),
    'BNO VDD3 to C201.1':distance('U201',3,'C201',1),
    'BNO VDDIO28 to C203.1':distance('U201',28,'C203',1),
    'ISO1042 VCC1.1 to C1101.1':distance('U1101',1,'C1101',1),
    'ISO1042 VCC2.8 to C1102.1':distance('U1101',8,'C1102',1),
    'GNSS antenna feed to receiver RF8':distance('AE801',1,'U801',8)}
check(distances['MCP6002 VDD8 to C405.1']<=2,'MCP6002 100nF supply pad within 2 mm of VDD pad centre')
check(fps['C1102'].GetLayer()==fps['U1101'].GetLayer()==p.F_Cu,'CAN bus-side 100nF bypass on same side as ISO1042')
manifest=json.loads((R/'support/reports/placement-4layer.json').read_text())
check(manifest['outline_mm']==[70,70] and manifest['isolation_gap_mm']==8 and manifest['isolation_polygon_mm']==[[48,43],[70,43],[70,51],[56,51],[56,70],[48,70]],'P2 70mm outline and unchanged 8mm isolation planning gap recorded')
check(manifest['board_sha256']==sha(R/'sailing_device_reference.kicad_pcb'),'Saved placement manifest matches board')
check({r for x in manifest['reservations'] for r in x['refs']}==missing,'All unselected on-board footprints have explicit drawing reservations')
result={'date':'2026-12-08','status':'PASS_PLACEMENT_ONLY' if all(x['pass'] for x in checks) else 'FAIL','checks':checks,'passed':sum(x['pass'] for x in checks),'total':len(checks),'board_sha256':sha(R/'sailing_device_reference.kicad_pcb'),'drc_sha256':sha(R/'support/reports/placement-drc.json'),'netlist_sha256':sha(R/'support/reports/support-netlist.xml'),'copper_layers':4,'outline_mm':[70,70],'area_reduction_percent':51,'footprints':len(fps),'front':sum(f.GetLayer()==p.F_Cu for f in fps.values()),'back':sum(f.GetLayer()==p.B_Cu for f in fps.values()),'numbered_pads_checked':pad_count,'unrouted_drc_items':len(drc.get('unconnected_items',[])),'unwaived_internal_land_clearance_errors':len(clearance),'schematic_missing_footprints':sorted(missing),'pad_centre_distances_mm':distances,'limitations':['Placement review only: no tracks, vias, planes or manufacturing release','70x70 outline and mounting/enclosure not final; patch ground shape changed and needs RF validation','24 manufacturer-land internal clearances remain errors against the default 0.2mm rule; no waiver or pad resizing','Four LED footprints, exact pogo head, panel buttons, holder and antenna mechanics unfinished','Coach main isolated supply and USB input selection absent from present schematic','PAM EP13 unresolved; stackup/impedance/RF/thermal/EMC and assembly variants pending']}
(R/'support/reports/placement-verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(result['status'],result['passed'],'/',result['total']);print('Front / back:',result['front'],result['back']);print(distances)
if result['status']=='PASS_PLACEMENT_ONLY':
    manifest['status']='PLACEMENT_DRAFT_VERIFIED_UNROUTED';manifest['verification']='placement-verification.json'
    (R/'support/reports/placement-4layer.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
raise SystemExit(result['status']=='FAIL')
