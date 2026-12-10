"""One-time C5 connector conversion, preserving circuits except J13 pin permutation."""
from pathlib import Path
import copy, hashlib, json, shutil, sys, csv
import pcbnew as p

from support_sexpr import *
K=Path(__file__).resolve().parents[2]; O=K/'support/reports/qwiic'; O.mkdir(exist_ok=True)
before=O/'before'; before.mkdir(exist_ok=True)
name='JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal'; lib='sailing_device_reference'
share=Path('/Applications/KiCad/KiCad.app/Contents/SharedSupport')
schs=[K/'sailing_device_main.kicad_sch',*sorted((K/'sheets').glob('*.kicad_sch'))]
files=[*schs,K/'sailing_device_main.kicad_pcb',K/f'libs/{lib}.kicad_sym',K/'libs/upstream-footprints.json',K/'support/reports/main-netlist.xml',K/'support/reports/main-erc.json']
# Final C5 also has R80 B(67,41) and grid-aligned Qwiic symbol; verify_qwiic.py checks installed result.
assert not (O/'applied.json').exists(),'Already applied; do not overwrite later edits'
for f in files:
 q=before/f.relative_to(K); q.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(f,q) if not q.exists() else None
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
original=share/f'footprints/Connector_JST.pretty/{name}.kicad_mod'
step=share/f'3dmodels/Connector_JST.3dshapes/{name}.step'
target=K/f'libs/{lib}.pretty/{name}.kicad_mod'
text=original.read_text().replace('${KICAD10_3DMODEL_DIR}/Connector_JST.3dshapes/',f'${{KIPRJMOD}}/libs/3dmodels/{lib}.3dshapes/')
target.write_text(text); shutil.copy2(step,K/f'libs/3dmodels/{lib}.3dshapes/{name}.step')
provenance=json.loads((before/'libs/upstream-footprints.json').read_text()); provenance['additions'].append({'date':'2026-12-08','source':f'KiCad 10.0.8 bundled Connector_JST.pretty/{name}.kicad_mod','local_name':name,'license':'CC-BY-SA-4.0 with KiCad libraries exception','modification':'Only model path changed to project-local STEP. All pad/graphic geometry unchanged; manufacturer SH land and pin-1 orientation checked.','original_sha256':sha(original),'step_original_sha256':sha(step)})
(K/'libs/upstream-footprints.json').write_text(json.dumps(provenance,ensure_ascii=False,indent=2)+'\n')
t=parse((before/f'libs/{lib}.kicad_sym').read_text()); old=next(s for s in children(t,'symbol') if s[1]=='Grove_I2C_3V3'); sym=copy.deepcopy(old); sym[1]='Qwiic_I2C_3V3'
fields={'Value':'Qwiic_I2C_3V3','Footprint':lib+':'+name,'Datasheet':'https://www.jst-mfg.com/product/pdf/eng/eSH.pdf','MPN':'SM04B-SRSS-TB(LF)(SN)','Manufacturer':'JST','Description':'Qwiic 3.3V I2C connector, JST SH 1mm side-entry, 1=GND 2=3V3 3=SDA 4=SCL','ki_keywords':'Qwiic JST SH I2C 3.3V','ki_fp_filters':'JST?SH?SM04B-SRSS-TB?1x04*'}
for key,val in fields.items():setprop(sym,key,val)
# Keep signal wire endpoints; change physical pin numbers to Qwiic order.
for sub in children(sym,'symbol'):sub[1]=sub[1].replace('Grove','Qwiic')
for pin in walk(sym,'pin'):
 n=child(pin,'number');n[1]=str(5-int(n[1]))
 if child(pin,'name')[1]=='VCC':child(pin,'name')[1]='3V3'
for size in walk(sym,'size'):size[1:]=[Atom('1.27'),Atom('1.27')]
t[:]=[s for s in t if not(isinstance(s,list) and s[0]=='symbol' and s[1]=='Qwiic_I2C_3V3')];t.append(sym);(K/f'libs/{lib}.kicad_sym').write_text(dump(t)+'\n')
for f in schs:
 tree=parse((before/f.relative_to(K)).read_text())
 if f.name=='main_expansion.kicad_sch':
  cache=child(tree,'lib_symbols');cache[:]=[v for v in cache if not(isinstance(v,list) and v[0]=='symbol' and v[1]==lib+':Grove_I2C_3V3')]
  c=copy.deepcopy(sym);c[1]=lib+':Qwiic_I2C_3V3';cache.append(c)
  ins=next(v for v in children(tree,'symbol') if getprop(v,'Reference')=='J13')
  child(ins,'lib_id')[1]=lib+':Qwiic_I2C_3V3'
  for key in ['Footprint','Datasheet','MPN','Manufacturer']:setprop(ins,key,fields[key])
  setprop(ins,'Value','Qwiic 3V3');setprop(ins,'Design_Note','JST SH side-entry; Qwiic 1=GND 2=3V3 3=SDA 4=SCL')
  for pin in children(ins,'pin'):pin[1]=str(5-int(pin[1]))
 # Net names and active page labels now use the selected connector standard.
 content=dump(tree).replace('GROVE','QWIIC').replace('Grove','Qwiic')+'\n'
 if content!=f.read_text():f.write_text(content)
print('load board',flush=True);b=p.LoadBoard(str(before/'sailing_device_main.kicad_pcb'));print('loaded board',flush=True);old=next(f for f in b.GetFootprints() if f.GetReference()=='J13')
nets={q.GetNumber():q.GetNet() for q in old.Pads()}; print('load footprint',flush=True);f=p.FootprintLoad(str(target.parent),name);print('loaded footprint',flush=True);b.Add(f)
f.SetReference('J13');f.SetValue('Qwiic 3V3');f.SetFPID(p.LIB_ID(lib,name));f.SetPath(old.GetPath());old_uuid=old.m_Uuid.AsString()
f.Flip(f.GetPosition(),p.FLIP_DIRECTION_TOP_BOTTOM);f.SetOrientationDegrees(180);f.SetPosition(p.VECTOR2I(p.FromMM(170),p.FromMM(146)))
for q in f.Pads():
 if q.GetNumber() in ['1','2','3','4']:q.SetNet(nets[str(5-int(q.GetNumber()))])
f.SetAttributes(p.FP_SMD)

ref=f.Reference();ref.SetTextSize(p.VECTOR2I(p.FromMM(.65),p.FromMM(.65)));ref.SetTextThickness(p.FromMM(.1));ref.SetTextAngle(p.EDA_ANGLE(0,p.DEGREES_T));ref.SetLayer(p.B_Fab);ref.SetPosition(f.GetPosition());f.Value().SetVisible(False)
b.Remove(old)
for d in b.GetDrawings():
 if isinstance(d,p.PCB_TEXT):d.SetText(d.GetText().replace('C4 |','C5 |').replace('BUTTONS / NMEA','BUTTONS / QWIIC / NMEA'))
b.GetTitleBlock().SetRevision('C5');p.SaveBoard(str(K/'sailing_device_main.kicad_pcb'),b)
board=K/'sailing_device_main.kicad_pcb';tree=parse(board.read_text());fp=next(v for v in children(tree,'footprint') if getprop(v,'Reference')=='J13');child(fp,'uuid')[1]=old_uuid;oldfp=next(v for v in children(parse((before/'sailing_device_main.kicad_pcb').read_text()),'footprint') if getprop(v,'Reference')=='J13')
for prop in children(oldfp,'property'):
 if prop[1] not in ['Reference','Value'] and not any(q[1]==prop[1] for q in children(fp,'property')):fp.append(copy.deepcopy(prop))
for key in ['MPN','Manufacturer','Datasheet']:
 prop=next((q for q in children(fp,'property') if q[1]==key),None)
 if prop is None:
  prop=copy.deepcopy(next(q for q in children(fp,'property') if q[1]=='MPN'));prop[1]=key;fp.append(prop)
 prop[2]=fields[key]
board.write_text(dump(tree)+'\n');board.write_text(board.read_text().replace('GROVE','QWIIC').replace('Grove','Qwiic'))
b=p.LoadBoard(str(board));fps={f.GetReference():f for f in b.GetFootprints()}
report=json.loads((K/'support/reports/bottom-connectors/placement.json').read_text());report['revision']='C5';report['board_sha256']=sha(board);report['input_sha256']=sha(before/'sailing_device_main.kicad_pcb')
for row in report['placements']:
 f=fps[row['ref']];row['value']=f.GetValue();row['group']=row['group'].replace('Grove','Qwiic')
 if row['ref']=='J13':
  boxes=[g.GetBoundingBox() for g in f.GraphicalItems() if g.GetLayer()==p.B_CrtYd]
  row.update(x=70,y=46,rotation=180,side='B',bounds=[p.ToMM(v)-100 for v in [min(q.GetLeft() for q in boxes),min(q.GetTop() for q in boxes),max(q.GetRight() for q in boxes),max(q.GetBottom() for q in boxes)]])
(O/'placement.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
with (O/'placement.csv').open('w') as out:
 w=csv.DictWriter(out,fieldnames=['ref','value','x','y','rotation','side','group'],extrasaction='ignore');w.writeheader();w.writerows(report['placements'])
(O/'applied.json').write_text(json.dumps({'revision':'C5','board_sha256':sha(board),'changed_connector':'J13','pin_map':{'1':'GND','2':'QWIIC_3V3','3':'QWIIC_SDA','4':'QWIIC_SCL'},'position_mm':[70,46],'side':'B','rotation':180},indent=2)+'\n')
print('Applied C5 Qwiic, J13 rear (70,46)mm, 180 degrees')
