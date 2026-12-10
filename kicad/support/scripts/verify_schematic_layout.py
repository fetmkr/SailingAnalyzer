#!/usr/bin/env python3
"""Independently verify that the readable drawing preserves the original circuit."""
from pathlib import Path
from project_paths import current_path, relocation_preserved
import hashlib,json,xml.etree.ElementTree as ET
from support_sexpr import *
ROOT=Path(__file__).resolve().parents[2]
BASE=ROOT/'support/reports/schematic-layout-before'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
ncpath=ROOT/'support/reports/nc-visibility-verification.json'
nc=json.loads(ncpath.read_text()) if ncpath.exists() else {}
def verified_nc_change(rel,old_digest):
    return (nc.get('status')=='PASS' and nc.get('before_sha256',{}).get(rel)==old_digest
        and nc.get('after_sha256',{}).get(rel)==sha(current_path(rel))
        and nc.get('netlist_sha256')==sha(ROOT/'support/reports/support-netlist.xml'))
before=ET.parse(BASE/'reports/support-netlist.xml').getroot()
after=ET.parse(ROOT/'support/reports/support-netlist.xml').getroot()
def components(t):
    return {c.get('ref'):{'value':c.findtext('value'),'footprint':c.findtext('footprint'),
      'source':c.find('libsource').attrib,'fields':{f.get('name'):f.text for f in c.findall('fields/field')},
      'properties':sorted(tuple(sorted(p.attrib.items())) for p in c.findall('property'))} for c in t.findall('components/comp')}
def partitions(t):
    return {frozenset((p.get('ref'),p.get('pin')) for p in n.findall('node') if not p.get('ref').startswith('#')) for n in t.findall('nets/net')}
assert components(before)==components(after),'A component value, footprint, DNP state or metadata changed'
assert partitions(before)==partitions(after),'Electrical pin-to-pin connections changed'
assert len(components(after))==126
layout=json.loads((ROOT/'support/reports/schematic-layout.json').read_text())
for rel,digest in layout['after_sha256'].items():assert sha(current_path(rel))==digest or verified_nc_change(rel,digest),rel+' changed after layout'
protected=json.loads((BASE/'protected-hashes.json').read_text())
for rel,digest in protected.items():assert sha(current_path(rel))==digest or verified_nc_change(rel,digest),rel+' must remain unchanged'
oldlib=parse((BASE/'libs/symbols/Sailing_Support.kicad_sym').read_text())
support_rel='libs/symbols/Sailing_Support.kicad_sym'
if verified_nc_change(support_rel,layout['after_sha256'][support_rel]):
    # Compare the original layout against its preserved pre-NC copy. The
    # independent NC audit checks the later symbol/pin and netlist changes.
    earlier=ROOT/'support/reports/nc-visibility-before'/support_rel
    assert sha(earlier)==layout['after_sha256'][support_rel]
    newlib=parse(earlier.read_text())
else:newlib=parse((ROOT/support_rel).read_text())
olds={s[1]:s for s in children(oldlib,'symbol')};news={s[1]:s for s in children(newlib,'symbol')}
assert set(news)-set(olds)=={'GND'}
assert all(news[name]==s for name,s in olds.items()),'Existing symbol definitions changed'
assert all(not s['routing_fallbacks'] for s in layout['sheets'].values()),'An intended direct wire fell back to labels'
erc=(ROOT/'support/reports/support-erc.rpt').read_text()
assert 'Errors 1  Warnings 0' in erc and 'U301 Pin 13' in erc and '[pin_not_connected]' in erc
old_labels=new_labels=old_wires=new_wires=0
for slug in layout['sheets']:
    rel=f'support_{slug}.kicad_sch';old=parse((BASE/rel).read_text());new=parse((current_path(rel)).read_text())
    old_labels+=len(children(old,'global_label'));new_labels+=len(children(new,'global_label'))
    old_wires+=len(children(old,'wire'));new_wires+=len(children(new,'wire'))
    for wire in children(new,'wire'):
        points=children(child(wire,'pts'),'xy');a,b=[tuple(map(float,p[1:3])) for p in points]
        assert a[0]==b[0] or a[1]==b[1],rel+' diagonal wire'
        assert all(abs(v/1.27-round(v/1.27))<1e-6 for p in [a,b] for v in p),rel+' wire off grid'
out={'status':'PASS','components_preserved':126,'electrical_partitions_preserved':len(partitions(after)),
 'component_values_footprints_dnp_metadata':'identical','direct_connections':sum(s['direct_connections'] for s in layout['sheets'].values()),
 'global_labels_before':old_labels,'global_labels_after':new_labels,'wire_segments_before':old_wires,'wire_segments_after':new_wires,
 'erc':'Only existing U301 EP13 error; no new errors or warnings','protected_files':len(protected),
 'before_sha256':layout['before_sha256'],'after_sha256':{rel:sha(current_path(rel)) for rel in layout['after_sha256']},
 'later_nc_visibility_verification':'reports/nc-visibility-verification.json' if nc.get('status')=='PASS' else None,
 'netlist_sha256':sha(ROOT/'support/reports/support-netlist.xml'),'pcb_or_footprint_changes':False}
(ROOT/'support/reports/schematic-layout-verification.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({k:v for k,v in out.items() if 'sha256' not in k},ensure_ascii=False))
