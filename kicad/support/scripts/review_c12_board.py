"""C12 one-time migration from captured C11; do not rerun after manual layout edits."""
from review_c12_helpers import *
import xml.etree.ElementTree as ET
import pcbnew as p

t=parse((B/'sailing_device_main.kicad_pcb').read_text())
old={getprop(f,'Reference'):f for f in children(t,'footprint')}
replace={'D5','U17'}
t=[z for z in t if not (isinstance(z,list) and z[0]=='footprint' and getprop(z,'Reference') in replace|{'R63'})]
x=ET.parse(O/'netlist.xml');cs={c.get('ref'):c for c in x.findall('.//components/comp')}
nets={(v.get('ref'),v.get('pin')):net.get('name') for net in x.findall('.//nets/net') for v in net.findall('node')}
for ref in ['D5','U17','F1','L2']:
    c=cs[ref];lid=c.findtext('footprint')
    f=parse((K/'libs/sailing_device_reference.pretty'/(lid.split(':')[-1]+'.kicad_mod')).read_text())
    f[1]=lid;setprop(f,'Reference',ref)
    for v in walk(f,'uuid'):v[1]=uid()
    if child(f,'uuid') is None:f.append([Atom('uuid'),uid()])
    if ref in old:child(f,'uuid')[1]=child(old[ref],'uuid')[1]
    if child(f,'at') is None:f.append([Atom('at'),n(0),n(0)])
    t.append(f)
rootid=child(parse((K/'sailing_device_main.kicad_sch').read_text()),'uuid')[1]
for f in children(t,'footprint'):
    ref=getprop(f,'Reference');c=cs[ref]
    setprop(f,'Value',c.findtext('value'))
    path='/'+rootid+c.find('sheetpath').get('tstamps','/')+c.findtext('tstamps').split()[0]
    if child(f,'path'):child(f,'path')[1]=path
    else:f.append([Atom('path'),path])
    for key in ['MPN','Manufacturer','Datasheet','Selection_Status']:
        field=c.find(f"fields/field[@name='{key}']")
        val=field.text if field is not None else c.findtext(key.lower(),'')
        if val:setprop(f,key,val)
    for pad in children(f,'pad'):
        pad[:]=[z for z in pad if not(isinstance(z,list) and z[0]=='net')]
        net=nets.get((ref,str(pad[1])))
        if net:pad.append([Atom('net'),net])
for z in children(t,'gr_text'):z[1]=z[1].replace('C11','C12')
child(child(t,'title_block'),'rev')[1]='C12'
path=K/'sailing_device_main.kicad_pcb';save(path,t)
board=p.LoadBoard(str(path));fps={f.GetReference():f for f in board.GetFootprints()}
def place(ref,x,y,deg,side):
    f=fps[ref]
    if (f.GetLayer()==p.F_Cu)!=(side=='F'):f.Flip(f.GetPosition(),p.FLIP_DIRECTION_TOP_BOTTOM)
    f.SetPosition(p.VECTOR2I(p.FromMM(x),p.FromMM(y)));f.SetOrientationDegrees(deg)
    for field in [f.Reference(),f.Value()]:
        field.SetTextSize(p.VECTOR2I(p.FromMM(.8),p.FromMM(.8)));field.SetTextThickness(p.FromMM(.12))
    f.Value().SetVisible(False);f.Reference().SetPosition(p.VECTOR2I(p.FromMM(x),p.FromMM(y-2)))
for row in [('U17',104,144,0,'B'),('D5',104,139,0,'B'),('F1',106,147.3,0,'F'),('L2',115.5,143.2,90,'B'),('R62',115.5,147.4,0,'B'),('C53',115.8,150.5,90,'B'),('C67',105,151.3,90,'F')]:place(*row)
for ref,x,y in [('U17',105,147),('D5',104,135.8),('F1',106,147.3),('L2',119,143.2)]:
    field=fps[ref].Reference();field.SetPosition(p.VECTOR2I(p.FromMM(x),p.FromMM(y)));field.SetTextAngle(p.EDA_ANGLE(0,p.DEGREES_T))
p.SaveBoard(str(path),board)
print('C12 footprints',len(fps),'tracks/vias',len(list(board.GetTracks())))
