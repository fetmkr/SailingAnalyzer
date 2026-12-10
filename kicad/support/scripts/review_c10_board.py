from review_c10_helpers import *
import pcbnew as p
change=json.loads((O/'change.json').read_text());removed=set(change['removed'])
t=parse((B/'kicad/sailing_device_main.kicad_pcb').read_text());old={getprop(f,'Reference'):f for f in children(t,'footprint')}
t=[z for z in t if not(isinstance(z,list) and z[0]=='footprint' and getprop(z,'Reference') in removed)]
x=ET.parse(K/'support/reports/main-netlist.xml');cs={c.get('ref'):c for c in x.findall('.//components/comp')};nets=endpoints(K/'support/reports/main-netlist.xml')
rootid=child(parse((K/'sailing_device_main.kicad_sch').read_text()),'uuid')[1]
for ref,template in [('U20',None),('D13','D9'),('C67','C53'),('C68','C54'),('C69','C52')]:
 c=cs[ref]
 f=deepcopy(old[template]) if template else parse((K/'libs/sailing_device_reference.pretty'/(c.findtext('footprint').split(':')[-1]+'.kicad_mod')).read_text())
 f[1]=c.findtext('footprint');setprop(f,'Reference',ref)
 for u in walk(f,'uuid'):u[1]=uid()
 if child(f,'uuid') is None:f.append([Atom('uuid'),uid()])
 if child(f,'at') is None:f.append(parse('(at 0 0)'))
 for prop in children(f,'property'):
  if prop[1]=='Value':prop[2]=c.findtext('value')
 t.append(f)
for f in children(t,'footprint'):
 ref=getprop(f,'Reference');c=cs[ref];setprop(f,'Value',c.findtext('value'))
 path='/'+rootid+c.find('sheetpath').get('tstamps','/')+c.findtext('tstamps')
 if child(f,'path'):child(f,'path')[1]=path
 else:f.append([Atom('path'),path])
 for key in ['MPN','Manufacturer','Datasheet']:
  field=c.find(f"fields/field[@name='{key}']");val=field.text if field is not None else c.findtext(key.lower(),'')
  if val:setprop(f,key,val)
 for pad in children(f,'pad'):
  pad[:]=[z for z in pad if not(isinstance(z,list) and z[0]=='net')]
  net=nets.get((ref,str(pad[1])))
  if net:pad.append([Atom('net'),net])
# Extend only lower edge to make room for the isolated converter; retain old 8mm CAN rule area.
for z in t:
 if isinstance(z,list) and child(z,'layer')==[Atom('layer'),'Edge.Cuts']:
  for a in ['start','end','mid']:
   q=child(z,a)
   if q and float(q[2])==150:q[2]=n(162)
 if isinstance(z,list) and z[0]=='gr_text':z[1]=z[1].replace('100 x 50','100 x 62').replace('100x50','100x62').replace('C9','C10')
child(child(t,'title_block'),'rev')[1]='C10'
# Local clearance reservation between TMR primary/secondary pin groups (not a mains isolation certification).
t.append(parse(f'(zone (net 0) (net_name "") (layers "*.Cu") (uuid "{uid()}") (name "TMR functional isolation - 3.0mm reserve") (hatch edge 0.5) (connect_pads (clearance 0)) (min_thickness 0.25) (keepout (tracks not_allowed) (vias not_allowed) (pads not_allowed) (copperpour not_allowed) (footprints allowed)) (fill (thermal_gap 0.3) (thermal_bridge_width 0.3)) (polygon (pts (xy 178.9 150) (xy 181.9 150) (xy 181.9 162) (xy 178.9 162))))'))
path=K/'sailing_device_main.kicad_pcb';save(path,t);board=p.LoadBoard(str(path));fps={f.GetReference():f for f in board.GetFootprints()}
def place(ref,x,y,deg,side):
 f=fps[ref]
 if (f.GetLayer()==p.F_Cu)!=(side=='F'):f.Flip(f.GetPosition(),p.FLIP_DIRECTION_TOP_BOTTOM)
 f.SetPosition(p.VECTOR2I(p.FromMM(x),p.FromMM(y)));f.SetOrientationDegrees(deg)
 for field in [f.Reference(),f.Value()]:field.SetTextSize(p.VECTOR2I(p.FromMM(.8),p.FromMM(.8)));field.SetTextThickness(p.FromMM(.12))
 f.Value().SetVisible(False)
 f.Reference().SetPosition(p.VECTOR2I(p.FromMM(x),p.FromMM(y-2)))
for row in [('U20',188,156,180,'F'),('D13',110,126,0,'B'),('C67',196,155,90,'F'),('C68',164,155,0,'F'),('C69',164,158,0,'F'),('R58',170,132,0,'B')]:place(*row)
p.SaveBoard(str(path),board)
print('footprints',len(fps),'tracks',len(list(board.GetTracks())))
