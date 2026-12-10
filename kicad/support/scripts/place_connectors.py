#!/usr/bin/env python3
"""One-shot replacement of temporary contacts and placement of selected connectors."""
from pathlib import Path
import hashlib,json,xml.etree.ElementTree as ET
import pcbnew as p
R=Path(__file__).resolve().parents[2];B=R/'support/reports/connectors-before/kicad'
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
board=R/'sailing_device_reference.kicad_pcb';pro=R/'sailing_device_reference.kicad_pro';probytes=pro.read_bytes()
assert sha(board)==sha(B/board.name),'Applied or PCB manually changed'
data=json.loads((R/'support/reports/connectors-definition.json').read_text());cfg=data['connectors']
n=ET.parse(R/'support/reports/support-netlist.xml').getroot();cs={c.get('ref'):c for c in n.findall('components/comp')}
nodes={(q.get('ref'),q.get('pin')):net.get('name') for net in n.findall('nets/net') for q in net.findall('node')}
b=p.LoadBoard(str(board));fps={f.GetReference():f for f in b.GetFootprints()};nets={str(q.GetNetname()):q for q in b.GetNetsByNetcode().values()};ids={}
for ref,c in cfg.items():
 old=fps.get(ref);f=p.FootprintLoad(str(R/'libs/sailing_device_reference.pretty'),c['footprint'])
 if old:ids[f.m_Uuid.AsString()]=old.m_Uuid.AsString();f.SetPath(old.GetPath())
 else:f.SetPath(p.KIID_PATH(c['path']))
 f.SetReference(ref);f.SetValue(c['Value']);f.SetFPID(p.LIB_ID('sailing_device_reference',c['footprint']));b.Add(f)
 for pad in f.Pads():
  name=nodes.get((ref,pad.GetNumber()),'')
  if name:
   if name not in nets:nets[name]=p.NETINFO_ITEM(b,name);b.Add(nets[name])
   pad.SetNet(nets[name])
 if c['side']=='B':f.Flip(f.GetPosition(),p.FLIP_DIRECTION_TOP_BOTTOM)
 f.SetOrientationDegrees(c['rotation_deg']);f.SetPosition(p.VECTOR2I(p.FromMM(100+c['x_mm']),p.FromMM(100+c['y_mm'])))
 f.Reference().SetTextSize(p.VECTOR2I(p.FromMM(.8),p.FromMM(.8)));f.Reference().SetTextThickness(p.FromMM(.12));f.Reference().SetVisible(True);f.Reference().SetTextAngle(p.EDA_ANGLE(0,p.DEGREES_T))
 # Refs on Fab initially avoid packing silk over existing components; assembly drawing labels all connectors.
 f.Reference().SetLayer(p.B_Fab if c['side']=='B' else p.F_Fab);f.Reference().SetPosition(f.GetPosition());f.Value().SetVisible(False)
 for key in ['Datasheet','Description','MPN','Design_Note','Selection_Status','Manufacturer','Mating_Part']:
  field=next((q for q in f.GetFields() if q.GetName()==key),None)
  if field is None:field=p.PCB_FIELD(f,p.FIELD_T_USER,key);f.Add(field)
  field.SetText(c[key]);field.SetVisible(False);field.SetPosition(f.GetPosition());field.SetLayer(p.B_Fab if c['side']=='B' else p.F_Fab)
 for field in f.GetFields():
  if field.GetName() not in ['Reference','Value']:field.SetVisible(False)
 if old:b.Delete(old)
 fps[ref]=f
# Remove the obsolete SD placeholder only, preserve the four LED reservations.
removed=[]
for d in list(b.GetDrawings()):
 if isinstance(d,p.PCB_TEXT) and ('microSD' in d.GetText() or 'SD SOCKET' in d.GetText()):removed.append(d.GetText());b.Delete(d)
 # P2 SD reservation bounds, checked against original placement script.
 if isinstance(d,p.PCB_SHAPE) and d.GetLayer()==p.Dwgs_User:
  bb=d.GetBoundingBox()
  if p.ToMM(bb.GetLeft())>150 and p.ToMM(bb.GetRight())<170 and p.ToMM(bb.GetTop())<115 and p.ToMM(bb.GetBottom())<121:
   removed.append('SD planning rectangle');b.Delete(d)
p.SaveBoard(str(board),b);pro.write_bytes(probytes)
s=board.read_text()
for new,old in ids.items():assert s.count(new)==1;s=s.replace(new,old)
board.write_text(s)
manifest=json.loads((R/'support/reports/placement-4layer.json').read_text());manifest.update(revision='P2-CONNECTORS',date='2026-12-08',board_sha256=sha(board),status='PLACEMENT_DRAFT_UNROUTED')
manifest['reservations']=[r for r in manifest['reservations'] if 'J1201' not in r['refs']]
for ref,c in cfg.items():
 f=fps[ref];item=next((q for q in manifest['placements'] if q.get('reference',q.get('ref'))==ref),None)
 if item is None:item={'reference':ref};manifest['placements'].append(item)
 item.update(value=f.GetValue(),footprint=c['Footprint'],side=c['side'],x_mm=c['x_mm'],y_mm=c['y_mm'],rotation_deg=c['rotation_deg'],pads=len(list(f.Pads())))
manifest['connector_update']='Seven internal GH harnesses selected, J501 PH retained; DM3D-SF added with its two footprint copper keepouts. No routing.'
(R/'support/reports/placement-4layer.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
print('Placed connectors; removed',removed)
print('Footprints',len(list(b.GetFootprints())),'board rule areas',len(list(b.Zones())))
