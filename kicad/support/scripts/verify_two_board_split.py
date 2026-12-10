#!/usr/bin/env python3
"""Independent preservation, cable, footprint and local-path checks."""
from pathlib import Path
import hashlib,json,xml.etree.ElementTree as ET
from support_sexpr import parse,child,children,walk,getprop
K=Path(__file__).resolve().parents[2];B=K/'support/reports/two-board-before/kicad'
m=json.loads((K/'support/reports/two-board-migration.json').read_text())
old=ET.parse(B/'support/reports/support-netlist.xml').getroot()
new=ET.parse(K/'support/reports/support-netlist.xml').getroot()
def comps(t):return {c.get('ref'):c for c in t.findall('components/comp')}
oc,nc=comps(old),comps(new)
assert set(nc)==set(oc)|{'J15'}
for ref,c in oc.items():
    for field in ['value','footprint','tstamps']:
        assert c.findtext(field)==nc[ref].findtext(field),(ref,field)
    flags=lambda x:{q.get('name') for q in x.findall('property') if q.get('name') in ['dnp','exclude_from_bom','exclude_from_board']}
    assert flags(c)==flags(nc[ref]),ref
def partitions(t):
    return {frozenset((q.get('ref'),q.get('pin')) for q in net.findall('node') if q.get('ref')!='J15') for net in t.findall('nets/net')}
assert partitions(old)==partitions(new),'Electrical connectivity changed across the cable.'
oldpcb=parse((B/'sailing_device_reference.kicad_pcb').read_text())
oldfps={getprop(f,'Reference'):f for f in children(oldpcb,'footprint')}
results={};allrefs=set()
for b in ('main','gnss'):
    t=ET.parse(K/f'support/reports/{b}-netlist.xml').getroot();cs=comps(t)
    assert not allrefs&set(cs);allrefs.update(cs)
    if b=='gnss':assert set(cs)==set(m['gnss_refs'])
    pcb=parse((K/f'sailing_device_{b}.kicad_pcb').read_text())
    fps={getprop(f,'Reference'):f for f in children(pcb,'footprint')}
    assert set(fps)=={r for r,c in cs.items() if c.findtext('footprint') and not any(z.get('name')=='exclude_from_board' for z in c.findall('property'))}
    nodes={(q.get('ref'),q.get('pin')):net.get('name') for net in t.findall('nets/net') for q in net.findall('node')}
    pinchecks=0
    for ref,f in fps.items():
        assert f[1]==cs[ref].findtext('footprint')
        assert getprop(f,'Value')==cs[ref].findtext('value')
        assert child(f,'path')[1].endswith('/'+cs[ref].findtext('tstamps'))
        for pad in children(f,'pad'):
            key=(ref,str(pad[1]));net=child(pad,'net')
            if key in nodes:assert net and net[1]==m['boards'][b]['net_name_escaping'].get(nodes[key],nodes[key]),key;pinchecks+=1
            else:assert net is None,key
        if ref in m['boards'][b]['preserved_positions']:
            assert child(f,'at')==child(oldfps[ref],'at') and child(f,'layer')==child(oldfps[ref],'layer'),ref
        for model in children(f,'model'):
            assert model[1].startswith('${KIPRJMOD}/libs/')
            assert (K/model[1].replace('${KIPRJMOD}/','')).is_file()
    assert not children(pcb,'segment') and not children(pcb,'via')
    assert all(child(z,'keepout') for z in children(pcb,'zone'))
    copper=[z[1] for z in child(pcb,'layers')[1:] if isinstance(z,list) and str(z[1]).endswith('.Cu')]
    assert copper==['F.Cu','In1.Cu','In2.Cu','B.Cu']
    ref='J15' if b=='main' else 'J7'
    for pn,net in m['harness'].items():assert nodes[(ref,pn)].rsplit('/',1)[-1]==net
    erc=json.loads((K/f'support/reports/{b}-erc.json').read_text())
    violations=[v for s in erc.get('sheets',[]) for v in s.get('violations',[])]
    if b=='gnss':assert not violations,violations
    else:assert len(violations)==1 and violations[0]['type']=='pin_not_connected' and 'U3 Pin 13' in str(violations)
    drc=json.loads((K/f'support/reports/{b}-drc.json').read_text())
    parity=drc.get('schematic_parity',[])
    assert all(v['type']=='missing_footprint' for v in parity),parity
    assert len(parity)==(5 if b=='main' else 0)
    if b=='gnss':assert not drc.get('violations',[])
    else:assert len(drc['violations'])==24 and all(z['type']=='clearance' for z in drc['violations'])
    results[b]={'components':len(cs),'footprints':len(fps),'pad_net_checks':pinchecks,'erc':len(violations),'drc_violations':len(drc.get('violations',[])),'unconnected_items':len(drc.get('unconnected_items',[])),'schematic_parity':len(drc.get('schematic_parity',[])),'unplaced':m['boards'][b]['parked_unplaced']}
for path,h in m['library_sha256_before'].items():assert hashlib.sha256((K/path).read_bytes()).hexdigest()==h,path
from pypdf import PdfReader
pdfs={}
for b in ('main','gnss','support'):
    r=PdfReader(K/f'support/preview/{b}-circuits.pdf')
    for page in r.pages:
        sides=sorted([float(page.mediabox.width),float(page.mediabox.height)])
        assert abs(sides[0]-595.276)<1 and abs(sides[1]-841.89)<1
    pdfs[b]=len(r.pages)
out={'status':'PASS','date':'2026-12-08','preserved_original_components':len(oc),'preserved_electrical_net_partitions':len(partitions(old)),'added_component':'J15','harness':'J15 pin n to J7 pin n, n=1..6','shared_library_files_unchanged':len(m['library_sha256_before']),'boards':results,'pdf_a4_pages':pdfs,'limits':'Placement and routing pending; main PAM EP13 unresolved. DRC is not a fabrication pass.'}
(K/'support/reports/two-board-verification.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({k:v for k,v in out.items() if k!='boards'},ensure_ascii=False,indent=2))
