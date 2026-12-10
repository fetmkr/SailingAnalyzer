#!/usr/bin/env python3
"""One-shot, hash-guarded J501 connector replacement. Run with KiCad Python."""
from pathlib import Path
import copy,hashlib,json,shutil
import pcbnew as p
from support_sexpr import parse,dump,child,children,getprop,setprop
R=Path(__file__).resolve().parents[2];B=R/'support/reports/jst-battery-before/kicad'
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
name='JST_PH_S2B-PH-SM4-TB_1x02-1MP_P2.00mm_Horizontal'
symbol='JST_S2B-PH-SM4-TB';fid='sailing_device_reference:'+name
rels=['sailing_device_reference.kicad_pcb','sailing_device_reference.kicad_pro','sheets/support_power_1s.kicad_sch','libs/sailing_device_reference.kicad_sym']
assert all(sha(R/x)==sha(B/x) for x in rels),'Already applied or manually edited; stop'
up=Path('/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints/Connector_JST.pretty')/(name+'.kicad_mod')
source=R/'support/sources/jst-ph-2026-12-08';shutil.copy2(up,source/up.name)
fp=up.read_text().replace('${KICAD10_3DMODEL_DIR}/Connector_JST.3dshapes/','${KIPRJMOD}/libs/3dmodels/sailing_device_reference.3dshapes/')
(R/'libs/sailing_device_reference.pretty'/up.name).write_text(fp)
lib=parse((R/rels[3]).read_text());s=copy.deepcopy(next(x for x in children(lib,'symbol') if x[1]=='Conn_01x02'))
s[1]=symbol
for x in children(s,'symbol'):x[1]=x[1].replace('Conn_01x02',symbol)
props={'Value':'S2B-PH-SM4-TB','Footprint':fid,'Datasheet':'https://www.jst-mfg.com/product/pdf/eng/ePH.pdf','Description':'JST PH 2-position, 2mm pitch, side-entry SMT battery header; mates PHR-2.','ki_keywords':'JST PH battery connector 2mm SMT','ki_fp_filters':'JST?PH?S2B?PH?SM4?TB?1x02*','MPN':'S2B-PH-SM4-TB(LF)(SN)','Manufacturer':'JST'}
for k,v in props.items():setprop(s,k,v)
setprop(s,'Value',symbol)
lib.append(s);(R/rels[3]).write_text(dump(lib)+'\n')
sheet=parse((R/rels[2]).read_text());cached=copy.deepcopy(s);cached[1]='sailing_device_reference:'+symbol
child(sheet,'lib_symbols').append(cached)
j=next(x for x in children(sheet,'symbol') if getprop(x,'Reference')=='J501')
child(j,'lib_id')[1]=cached[1]
for k,v in props.items():
    if not k.startswith('ki_'):setprop(j,k,v)
setprop(j,'Design_Note','Athlete only. Pin1=VBAT_PROT (cell+), pin2=CELL_MINUS (not system GND). Mates PHR-2. One unprotected 1S cell; verify cable polarity. Exact header is engineering package selection.')
setprop(j,'Selection_Status','JST-PH family approved 2026-12-08; SMT header engineering selection')
(R/rels[2]).write_text(dump(sheet)+'\n')
pro=(R/rels[1]).read_bytes();b=p.LoadBoard(str(R/rels[0]));fps={f.GetReference():f for f in b.GetFootprints()};old=fps['J501']
new=p.FootprintLoad(str(R/'libs/sailing_device_reference.pretty'),name)
old_uuid=old.m_Uuid.AsString();new_uuid=new.m_Uuid.AsString();new.SetPath(old.GetPath());new.SetReference('J501');new.SetValue(props['Value']);new.SetFPID(p.LIB_ID('sailing_device_reference',name))
oldnets={q.GetNumber():q.GetNet() for q in old.Pads()}
for q in new.Pads():
    if q.GetNumber() in oldnets:q.SetNet(oldnets[q.GetNumber()])
b.Add(new)
new.Flip(new.GetPosition(),p.FLIP_DIRECTION_TOP_BOTTOM)
# +Y is the mating face in the official footprint. Back-side flip and 180deg
# put that face toward the board's bottom edge, with cable space outside PCB.
new.SetOrientationDegrees(180);new.SetPosition(p.VECTOR2I(p.FromMM(107),p.FromMM(164)))
new.Reference().SetPosition(p.VECTOR2I(p.FromMM(107),p.FromMM(157.8)))
new.Reference().SetTextAngle(p.EDA_ANGLE(0,p.DEGREES_T));new.Reference().SetTextSize(p.VECTOR2I(p.FromMM(.8),p.FromMM(.8)));new.Reference().SetTextThickness(p.FromMM(.12));new.Reference().SetVisible(True)
new.Value().SetVisible(False)
for key in ['Datasheet','Description','MPN','Design_Note','Selection_Status','Manufacturer']:
    field=next((q for q in new.GetFields() if q.GetName()==key),None)
    if field is None:field=p.PCB_FIELD(new,p.FIELD_T_USER,key);new.Add(field)
    field.SetText(getprop(j,key));field.SetVisible(False);field.SetPosition(new.GetPosition());field.SetLayer(p.B_Fab)
for field in new.GetFields():
    if field.GetName() not in ['Reference','Value']:field.SetVisible(False)
b.Delete(old)
ntc=fps['J502'];delta=p.VECTOR2I(p.FromMM(4),0);ntc.Move(delta)
p.SaveBoard(str(R/rels[0]),b);(R/rels[1]).write_bytes(pro)
text=(R/rels[0]).read_text();assert text.count(new_uuid)==1
(R/rels[0]).write_text(text.replace(new_uuid,old_uuid))
manifest=json.loads((R/'support/reports/placement-4layer.json').read_text());manifest['revision']='P2-JST';manifest['date']='2026-12-08';manifest['status']='PLACEMENT_DRAFT_UNROUTED';manifest['board_sha256']=sha(R/rels[0]);manifest['jst_update']='J501 B(7,64) 180deg; J502 B(16,67) 90deg; local coordinates mm. Mating face toward bottom edge.'
# Preserve the established placement record format.
for item in manifest.get('placements',[]):
    ref=item.get('reference',item.get('ref'))
    if ref in ['J501','J502']:
        f=new if ref=='J501' else ntc
        item.update(value=f.GetValue(),footprint=str(f.GetFPID().GetLibNickname())+':'+str(f.GetFPID().GetLibItemName()),x_mm=p.ToMM(f.GetPosition().x)-100,y_mm=p.ToMM(f.GetPosition().y)-100,rotation_deg=f.GetOrientationDegrees(),pads=len(list(f.Pads())))
(R/'support/reports/placement-4layer.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
print('Replaced J501; moved J502 4mm; net assignments retained; no routing.')
