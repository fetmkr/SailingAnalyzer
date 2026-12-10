#!/usr/bin/env python3
"""Independent saved-file check after the manufacturer drawing audit.

Uses KiCad pcbnew; expected dimensions transcribed from the cited drawings,
not imported from a footprint generator. Keeps unresolved matters explicit.
"""
from pathlib import Path
from project_paths import current_path, relocation_preserved
import hashlib, json, re, xml.etree.ElementTree as ET
import pcbnew as p
from apply_manufacturer_lands import fpblocks, blocks
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'support/reports/manual-audit-2026-12-06'
checks=[]
def check(ok,label):
    if not ok:raise AssertionError(label)
    checks.append(label)
def mmxy(v):return [round(v.x/1e6,6),round(v.y/1e6,6)]
def connectivity(path):
    r=ET.parse(path).getroot()
    return {n.get('name'):{(x.get('ref'),x.get('pin')) for x in n.findall('node')} for n in r.findall('./nets/net')}
check(connectivity(OUT/'before/reports/netlist.xml')==connectivity(ROOT/'support/reports/netlist.xml'),'Complete schematic connectivity unchanged, including intentional unconnected nets')
before=(OUT/'before/telit_gvlb256_reference.kicad_pcb').read_text();after=(current_path('telit_gvlb256_reference.kicad_pcb')).read_text()
bb,ab=fpblocks(before),fpblocks(after);refs={'U2','U3','U4','U5','Q1'}
check(set(bb)==set(ab) and len(ab)==36,'All 36 existing board footprints retained')
for ref in set(bb)-refs:check(bb[ref][2]==ab[ref][2],ref+' complete footprint bytes preserved')
for ref in refs:
    for head in ['property','uuid','path','at','layer','attr']:
        check([t for _,_,t in blocks(bb[ref][2],head)]==[t for _,_,t in blocks(ab[ref][2],head)],ref+' original '+head+' preserved')
def remove_changed(s):
    for a,z,_ in sorted([v for k,v in fpblocks(s).items() if k in refs],reverse=True):s=s[:a]+s[z:]
    return s
check(remove_changed(before)==remove_changed(after),'All board content outside five changed footprints byte-identical')
baseline=json.loads((OUT/'before-sha256.json').read_text())
for rel,sha in baseline.items():
    if rel.startswith('libs/Sailing_GNSS.pretty/') or rel.endswith('reference.kicad_pro'):
        check(hashlib.sha256((current_path(rel)).read_bytes()).hexdigest()==sha,'Original generic/RF asset preserved: '+rel)
expected={
    'TI_DBV0005A_SOT-23-5_ManufacturerLand':([1.1,.6],.05,0,{1:(-1.3,-.95),2:(-1.3,0),3:(-1.3,.95),4:(1.3,.95),5:(1.3,-.95)}),
    'TI_DCK0006A_SC-70-6_ManufacturerLand':([.9,.4],.05,0,{1:(-1.1,-.65),2:(-1.1,0),3:(-1.1,.65),4:(1.1,.65),5:(1.1,0),6:(1.1,-.65)}),
    'Nexperia_SOT23_2N7002_Reflow':([.7,.6],0,-.05,{1:(-1,-.95),2:(-1,.95),3:(1,0)}),
}
fps={}
for name,(size,radius,paste,coords) in expected.items():
    f=p.FootprintLoad(str(ROOT/'libs/Sailing_GNSS.pretty'),name);check(f is not None,name+' loads')
    pads={int(x.GetNumber()):x for x in f.Pads()};check(set(pads)==set(coords),name+' pad numbering')
    for num,pad in pads.items():
        check(mmxy(pad.GetPosition())==list(coords[num]),name+f' pad{num} centre')
        check(mmxy(pad.GetSize())==size,name+f' pad{num} copper dimensions')
        check(round(pad.GetLocalSolderMaskMargin()/1e6,6)==.05,name+f' pad{num} explicit PROJECT mask +0.05mm')
        check(round(pad.GetLocalSolderPasteMargin()/1e6,6)==paste,name+f' pad{num} manufacturer stencil margin')
        if radius:check(abs(pad.GetRoundRectCornerRadius()/1e6-radius)<1e-5,name+f' pad{num} TI R0.05')
        else:check(pad.GetShape()==p.PAD_SHAPE_RECT,name+f' pad{num} Nexperia rectangular land')
    fps[name]=f
board=p.LoadBoard(str(current_path('telit_gvlb256_reference.kicad_pcb')))
for f in board.GetFootprints():
    if f.GetReference() not in refs:continue
    name=str(f.GetFPID().GetLibItemName());size,_,_,coords=expected[name]
    for pad in f.Pads():
        num=int(pad.GetNumber());x,y=coords[num]
        # Existing instances are angle 0, bottom copper: top/bottom flip in Y.
        local=mmxy(pad.GetPosition()-f.GetPosition())
        check(local==[x,-y] and mmxy(pad.GetSize())==size,f.GetReference()+f'.{num} bottom-side land orientation/dimensions')
        oldpad=next(t for _,_,t in blocks(bb[f.GetReference()][2],'pad') if re.match(r'\(pad\s+"'+str(num)+'"',t))
        check(pad.m_Uuid.AsString().strip('"')==re.search(r'\(uuid\s+"?([^"\)]+)',oldpad).group(1),f.GetReference()+f'.{num} UUID preserved')
models=json.loads((ROOT/'support/reports/device-model-verification.json').read_text())
before_models={
 'CEVA_BNO086_LGA-28_5.2x3.8mm_P0.5mm':[-2.6,-1.9,0,2.6,1.9,1.18],
 'Diodes_W-QFN2020-12_Type-US_2x2mm_P0.4mm':[-1,-1,0,1,1,.8],
 'RAKwireless_RAK3112_RF_15x23mm':[-7.5,-11.5,0,7.5,11.5,3],
 'RAKwireless_RAK3112_IPEX_15x23mm':[-7.5,-11.5,0,7.5,11.5,3],
 'Mallory_PT-2040PQ_D22mm_P10mm':[-6,-11,-4.5,16,11,8.5],
 'Battery_18650_Nominal_Envelope_Horizontal_NO_HOLDER':[-32.5,-9,0,32.5,9,18],
}
for name,bounds in before_models.items():
    d=models[name]
    check(d['roundtrip']=='passed' and max(abs(a-b) for a,b in zip(bounds,d['bounds_mm']))<1e-5,name+' source-dimension envelope after STEP roundtrip')
    check(d['solids_written']==(5 if name.startswith('Mallory') else 1),name+' no guessed decorative solids')
report={'date':'2026-12-06','status':'PASS','checks':len(checks),'details':checks,
 'scope':'Manufacturer lands, preserved connectivity/placement, source-dimension simplified models. Not fabrication approval.',
 'unresolved':['PAM8904EGPR exposed-pad electrical connection','Telit latest r17 authenticated guide','RAK raster land interpretation and selected order variant','PT-2040PQ finished-hole/pitch tolerance fit','Unselected cell/holder, Seeed exact MPN and generic passive/header MPNs'],
 'asset_sha256':{str(f.relative_to(ROOT)):hashlib.sha256(f.read_bytes()).hexdigest() for f in [current_path('telit_gvlb256_reference.kicad_sch'),current_path('telit_gvlb256_reference.kicad_pcb'),ROOT/'libs/symbols/Sailing_GNSS.kicad_sym',*[ROOT/'libs/Sailing_GNSS.pretty'/(n+'.kicad_mod') for n in expected]]}}
(OUT/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print('PASS:',len(checks),'manufacturer-audit and preservation checks')
