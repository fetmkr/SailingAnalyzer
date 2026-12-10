#!/usr/bin/env python3
"""Manufacturer land-pattern examples, not generic IPC package substitutions.

Only writes the three named library footprints; never regenerates a board.
Sources and project process settings: docs/manufacturer-audit-2026-12-06.md.
"""
from pathlib import Path
from library_catalog import LIBRARY, SYMBOL_FILE, FOOTPRINT_DIR, MODEL_DIR, symbol_tree, footprint_paths, model_paths, library_preserved
import argparse, json, re

ROOT = Path(__file__).resolve().parents[2]
SPECS = {
    'TI_DBV0005A_SOT-23-5_ManufacturerLand': dict(
        body=(1.6, 2.9), court=(2.15, 1.8), size=(1.1, .6), radius=.05,
        pads=[(1,-1.3,-.95),(2,-1.3,0),(3,-1.3,.95),(4,1.3,.95),(5,1.3,-.95)],
        url='https://www.ti.com/lit/ds/symlink/tps7a20.pdf',
        source='TPS7A20 PDF pp56-58; DBV0005A 4214839/K 08/2024', paste=0),
    'TI_DCK0006A_SC-70-6_ManufacturerLand': dict(
        body=(1.25,2), court=(1.85,1.35), size=(.9,.4), radius=.05,
        pads=[(1,-1.1,-.65),(2,-1.1,0),(3,-1.1,.65),(4,1.1,.65),(5,1.1,0),(6,1.1,-.65)],
        url='https://www.ti.com/lit/ds/symlink/sn74axc1t45.pdf',
        source='SN74AXC1T45 PDF pp30-32; DCK0006A 4214835/D 11/2024', paste=0),
    'Nexperia_SOT23_2N7002_Reflow': dict(
        body=(1.3,2.9), court=(1.65,1.8), size=(.7,.6), radius=0,
        pads=[(1,-1,-.95),(2,-1,.95),(3,1,0)],
        url='https://assets.nexperia.com/documents/data-sheet/2N7002.pdf',
        source='2N7002 Rev7 pp1,8-9 Fig14 sot023_fr; reflow, not wave', paste=-.05),
}

def build(name, d):
    q=json.dumps
    def line(a,b,layer,width):
        return f'(fp_line (start {a[0]:g} {a[1]:g}) (end {b[0]:g} {b[1]:g}) (stroke (width {width:g}) (type solid)) (layer "{layer}"))\n'
    w,h=d['body'];cx,cy=d['court'];sx,sy=d['size']
    desc=f"{d['source']}; manufacturer copper/paste; project NSMD mask +0.05mm (TI max +0.07mm); see audit. {d['url']}"
    s=f'(footprint {q(name)} (version 20241229) (generator "pcbnew") (layer "F.Cu")\n(descr {q(desc)}) (tags "manufacturer reflow SOT") (attr smd)\n'
    for key,value,y,layer in [('Reference','REF**',-cy-1,'F.SilkS'),('Value',name,cy+1,'F.Fab')]:
        s+=f'(property {q(key)} {q(value)} (at 0 {y:g}) (layer "{layer}") (effects (font (size 1 1) (thickness .15))))\n'
    # Body outline with explicit pin-1 chamfer; package nominal dimensions.
    points=[(-w/2,-h/2+.3),(-w/2+.3,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)]
    for a,b in zip(points,points[1:]+points[:1]):s+=line(a,b,'F.Fab',.1)
    for y in [-h/2-.11,h/2+.11]:s+=line((-w/2,y),(w/2,y),'F.SilkS',.12)
    # Small pin-1 indicator outside the mask; courtyard includes it as well.
    s+=line((-cx+.1,-cy+.1),(-cx+.4,-cy+.1),'F.SilkS',.12)
    s+=f'(fp_rect (start {-cx:g} {-cy:g}) (end {cx:g} {cy:g}) (stroke (width .05) (type solid)) (fill none) (layer "F.CrtYd"))\n'
    s+='(fp_text user "${REFERENCE}" (at 0 0 90) (layer "F.Fab") (effects (font (size .5 .5) (thickness .075))))\n'
    for num,x,y in d['pads']:
        shape='roundrect' if d['radius'] else 'rect'
        ratio=f' (roundrect_rratio {d["radius"]/min(sx,sy):.9f})' if d['radius'] else ''
        # TI stencil example matches the copper; Nexperia paste is 0.6 x 0.5.
        s+=f'(pad "{num}" smd {shape} (at {x:g} {y:g}) (size {sx:g} {sy:g}) (layers "F.Cu" "F.Paste" "F.Mask"){ratio} (solder_mask_margin .05) (solder_paste_margin {d["paste"]:g}))\n'
    return re.sub(r'(?<=[ (])\.(\d)',r'0.\1',s+')\n')

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--overwrite-generated',action='store_true');args=ap.parse_args()
    out=ROOT/'libs/sailing_device_reference.pretty'
    for name,d in SPECS.items():
        path=out/(name+'.kicad_mod')
        if path.exists() and not args.overwrite_generated:ap.error(f'{path} exists; preserve hand edits')
        path.write_text(build(name,d))
    print('Wrote 3 manufacturer-specific land patterns')
