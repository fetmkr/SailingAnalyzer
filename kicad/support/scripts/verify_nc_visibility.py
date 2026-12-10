#!/usr/bin/env python3
"""Independently check visible NC pins and exact preservation of the circuit."""
from pathlib import Path
from project_paths import current_path, relocation_preserved
import copy,hashlib,json,math,xml.etree.ElementTree as ET
from support_sexpr import *
ROOT=Path(__file__).resolve().parents[2];BASE=ROOT/'support/reports/nc-visibility-before'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def hidden(p):return Atom('hide') in p or (child(p,'hide') is not None and child(p,'hide')[1:]!=['no'])
def pinmap(s):return {str(child(p,'number')[1]):p for p in walk(s,'pin')}
def semantics(p):
    p=copy.deepcopy(p)
    if Atom('hide') in p:p.remove(Atom('hide'))
    for key in ['hide','at']:
        if child(p,key):p.remove(child(p,key))
    return p
def comps(t):
    return {c.get('ref'):{'value':c.findtext('value'),'footprint':c.findtext('footprint'),'source':c.find('libsource').attrib,
       'fields':{f.get('name'):f.text for f in c.findall('fields/field')},
       'properties':sorted(tuple(sorted(p.attrib.items())) for p in c.findall('property'))} for c in t.findall('components/comp')}
def nets(t):return {frozenset((p.get('ref'),p.get('pin')) for p in n.findall('node') if not p.get('ref').startswith('#')) for n in t.findall('nets/net')}
old=ET.parse(BASE/'reports/support-netlist.xml').getroot();new=ET.parse(ROOT/'support/reports/support-netlist.xml').getroot()
assert comps(old)==comps(new),'Component metadata changed'
assert nets(old)==nets(new),'Electrical net partitions changed'
change=json.loads((ROOT/'support/reports/nc-visibility-change.json').read_text())
for rel,digest in change['before_sha256'].items():assert sha(BASE/rel)==digest
for rel,digest in change['after_sha256'].items():assert sha(current_path(rel))==digest
protected=json.loads((BASE/'protected-hashes.json').read_text())
for rel,digest in protected.items():assert sha(current_path(rel))==digest,rel
targets={'BNO086':9,'RAK3112_RF_16MB':9,'RAK3112_IPEX_16MB':11,'BQ29700DSE':1}
libpins={}
for lib in ['Sailing_Device','Sailing_Support']:
    rel=f'libs/symbols/{lib}.kicad_sym'
    before={s[1]:s for s in children(parse((BASE/rel).read_text()),'symbol')}
    after={s[1]:s for s in children(parse((current_path(rel)).read_text()),'symbol')}
    assert set(before)==set(after)
    for name,s in after.items():
        if name not in targets:assert s==before[name];continue
        a=pinmap(before[name]);b=pinmap(s);assert set(a)==set(b)
        assert all(semantics(a[n])==semantics(b[n]) for n in a),'Pin identity/type/name changed'
        assert all(not hidden(p) for p in b.values()),name+' has hidden pins'
        assert sum(p[1]=='no_connect' for p in b.values())==targets[name]
        # No change to footprint/BOM/selection properties.
        assert {p[1]:p[2] for p in children(before[name],'property')}=={p[1]:p[2] for p in children(s,'property')}
        rect=next(walk(s,'rectangle'));xs=[float(child(rect,k)[1]) for k in ['start','end']];ys=[float(child(rect,k)[2]) for k in ['start','end']]
        for num,p in b.items():
            x,y,angle=map(float,child(p,'at')[1:]);assert abs(x/2.54-round(x/2.54))<1e-6 and abs(y/2.54-round(y/2.54))<1e-6
            assert x<min(xs) or x>max(xs) or y<min(ys) or y>max(ys),'Pin connection inside body'
            if a[num][1]!='no_connect' and not(name=='BNO086' and num in ['2','3','25','28']):assert child(a[num],'at')==child(p,'at')
        libpins[lib+':'+name]=b
active=[];review=[]
for path in [ROOT/'sailing_device_reference.kicad_sch', *(ROOT/'sheets').glob('*.kicad_sch'), *(ROOT/'support/tests').glob('*.kicad_sch')]:
    t=parse(path.read_text());lib=child(t,'lib_symbols')
    if lib is None:continue
    cache={s[1]:s for s in children(lib,'symbol')}
    markers={tuple(round(float(v),6) for v in child(n,'at')[1:3]) for n in children(t,'no_connect')}
    for inst in children(t,'symbol'):
        lid=child(inst,'lib_id')[1]
        if lid not in libpins:continue
        cp=pinmap(cache[lid]);assert cp==libpins[lid],'Schematic cache differs from library'
        at=child(inst,'at');x,y,a=map(float,at[1:]);a=math.radians(a)
        assert child(inst,'mirror') is None
        for num,p in cp.items():
            if p[1]!='no_connect':continue
            px,py=map(float,child(p,'at')[1:3]);pos=(round(x+px*math.cos(a)-py*math.sin(a),6),round(y-px*math.sin(a)-py*math.cos(a),6))
            assert pos in markers,f'{path.name} {getprop(inst,"Reference")}.{num} lacks visible no-connect marker'
            for w in children(t,'wire'):
                ends=[tuple(map(float,z[1:3])) for z in children(child(w,'pts'),'xy')]
                (x1,y1),(x2,y2)=ends
                assert not((x1==x2==pos[0] and min(y1,y2)<=pos[1]<=max(y1,y2)) or (y1==y2==pos[1] and min(x1,x2)<=pos[0]<=max(x1,x2))),f'Wire touches NC {num}'
            (active if path.name.startswith('support_') else review).append([path.name,getprop(inst,'Reference'),num])
assert len(active)==19
erc=(ROOT/'support/reports/support-erc.rpt').read_text()
assert 'Errors 1  Warnings 0' in erc and 'U301 Pin 13' in erc and '[pin_not_connected]' in erc
out={'status':'PASS','active_nc_pins_exposed':active,'catalogue_nc_pins_exposed':review,
     'components_preserved':len(comps(new)),'electrical_partitions_preserved':len(nets(new)),
     'component_values_footprints_dnp_metadata':'identical','pin_numbers_names_types':'identical',
     'protected_assets_unchanged':len(protected),'before_sha256':change['before_sha256'],
     'after_sha256':change['after_sha256'],'netlist_sha256':sha(ROOT/'support/reports/support-netlist.xml'),
     'erc':'Only existing U301 EP13 error; no new errors or warnings'}
(ROOT/'support/reports/nc-visibility-verification.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print('PASS: 19 active NC pins visible with markers;',len(review),'catalogue NC pins;',len(comps(new)),'components and',len(nets(new)),'electrical partitions preserved')
