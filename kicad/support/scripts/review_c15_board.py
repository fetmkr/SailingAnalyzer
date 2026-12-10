"""Synchronize C15 nets and three pull-down footprints; retain existing placement."""
from pathlib import Path
from copy import deepcopy
import uuid, xml.etree.ElementTree as E
import pcbnew as p
from support_sexpr import *
K=Path(__file__).resolve().parents[2];O=K/'support/reports/review-c15'
path=K/'sailing_device_main.kicad_pcb'
assert path.read_bytes()==(O/'before/sailing_device_main.kicad_pcb').read_bytes(), 'Board changed; do not rerun'
t=parse(path.read_text());fps={getprop(f,'Reference'):f for f in children(t,'footprint')}
x=E.parse(O/'netlist.xml');cs={c.get('ref'):c for c in x.findall('.//components/comp')}
nets={(p.get('ref'),p.get('pin')):n.get('name') for n in x.findall('.//nets/net') for p in n.findall('node')}
root=child(parse((K/'sailing_device_main.kicad_sch').read_text()),'uuid')[1]
for ref in ['R82','R83','R84']:
    f=deepcopy(fps['R60'])
    for u in walk(f,'uuid'):u[1]=str(uuid.uuid4())
    setprop(f,'Reference',ref)
    child(f,'path')[1]='/'+root+cs[ref].find('sheetpath').get('tstamps')+cs[ref].findtext('tstamps')
    t.append(f);fps[ref]=f
for ref,f in fps.items():
    for pad in children(f,'pad'):
        pad[:]=[v for v in pad if not(isinstance(v,list) and v[0]=='net')]
        if (ref,str(pad[1])) in nets:pad.append([Atom('net'),nets[ref,str(pad[1])]])
    if ref in ['R60','R75','R82','R83','R84','J1','J12']:
        field=cs[ref].find("fields/field[@name='Design_Note']")
        setprop(f,'Design_Note',field.text or '')
child(child(t,'title_block'),'rev')[1]='C15'
child(child(t,'title_block'),'date')[1]='2026-12-09'
for g in children(t,'gr_text'):
    g[1]=g[1].replace('PPS21','PPS41')
path.write_text('(\n'+'\n'.join(dump(z) for z in t)+'\n)\n')
b=p.LoadBoard(str(path));fps={f.GetReference():f for f in b.GetFootprints()}
for ref,x,y in [('R82',161.75,118.25),('R83',165.25,118.25),('R84',165.25,121.0)]:
    f=fps[ref];f.SetPosition(p.VECTOR2I(p.FromMM(x),p.FromMM(y)))
    f.SetOrientationDegrees(0)
    f.Reference().SetPosition(p.VECTOR2I(p.FromMM(x),p.FromMM(y-1.1)))
    f.Reference().SetTextAngle(p.EDA_ANGLE(0,p.DEGREES_T))
    f.Value().SetVisible(False)
p.SaveBoard(str(path),b)
assert not list(b.GetTracks())
print('C15 PCB:',len(fps),'footprints; existing placements preserved; no routing.')
