"""Add the two C14 USB protection parts; preserve every existing placement."""
from pathlib import Path
import uuid, xml.etree.ElementTree as E
from support_sexpr import *
import pcbnew as p

K=Path(__file__).resolve().parents[2]; O=K/'support/reports/review-c14'
path=K/'sailing_device_main.kicad_pcb'
assert path.read_bytes()==(O/'before/sailing_device_main.kicad_pcb').read_bytes(), 'Existing board changed; review before merging'
t=parse(path.read_text())
x=E.parse(O/'netlist.xml');cs={c.get('ref'):c for c in x.findall('.//components/comp')}
nets={(v.get('ref'),v.get('pin')):n.get('name') for n in x.findall('.//nets/net') for v in n.findall('node')}
root=child(parse((K/'sailing_device_main.kicad_sch').read_text()),'uuid')[1]
for ref in ['U21','C70']:
    c=cs[ref];lid=c.findtext('footprint')
    f=parse((K/'libs/sailing_device_reference.pretty'/(lid.split(':')[-1]+'.kicad_mod')).read_text());f[1]=lid
    for u in walk(f,'uuid'):u[1]=str(uuid.uuid4())
    if child(f,'uuid') is None:f.append([Atom('uuid'),str(uuid.uuid4())])
    setprop(f,'Reference',ref);setprop(f,'Value',c.findtext('value'))
    for key in ['MPN','Manufacturer','Datasheet','Selection_Status','Design_Note','Assembly_Variant']:
        field=c.find(f"fields/field[@name='{key}']")
        if field is not None and field.text:setprop(f,key,field.text)
    f.append([Atom('path'),'/'+root+c.find('sheetpath').get('tstamps','/')+c.findtext('tstamps')])
    f.append([Atom('at'),Atom('0'),Atom('0')])
    for pad in children(f,'pad'):
        pad[:]=[v for v in pad if not(isinstance(v,list) and v[0]=='net')]
        if (ref,str(pad[1])) in nets:pad.append([Atom('net'),nets[ref,str(pad[1])]])
    t.append(f)
child(child(t,'title_block'),'rev')[1]='C14'
t.append(parse(r'(gr_text "C14 USB ESD: U21/C70 beside J2, back side. Route USB through U21; ground vias close to pin2.\nNo tracks or vias added; existing placements preserved." (at 150 178) (layer "Dwgs.User") (effects (font (size 1 1) (thickness .15))))'))
path.write_text('(\n'+'\n'.join(dump(z) for z in t)+'\n)\n')
b=p.LoadBoard(str(path));fps={f.GetReference():f for f in b.GetFootprints()}
for ref,x,y in [('U21',132,156.5),('C70',133,152.8)]:
    f=fps[ref];f.Flip(f.GetPosition(),p.FLIP_DIRECTION_TOP_BOTTOM)
    f.SetPosition(p.VECTOR2I(p.FromMM(x),p.FromMM(y)));f.SetOrientationDegrees(0)
    for a in [f.Reference(),f.Value()]:a.SetTextSize(p.VECTOR2I(p.FromMM(.8),p.FromMM(.8)));a.SetTextThickness(p.FromMM(.12))
    f.Value().SetVisible(False)
    f.Reference().SetPosition(p.VECTOR2I(p.FromMM(x),p.FromMM(y-2.1)))
    f.Reference().SetTextAngle(p.EDA_ANGLE(0,p.DEGREES_T))
p.SaveBoard(str(path),b)
print('C14:',len(fps),'footprints;',len(list(b.GetTracks())),'tracks/vias')
