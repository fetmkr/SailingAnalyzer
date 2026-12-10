#!/usr/bin/env python3
"""KiCad pcbnew load/pad/DRC review, NOT the device layout or production board."""
from pathlib import Path
from library_catalog import LIBRARY, SYMBOL_FILE, FOOTPRINT_DIR, MODEL_DIR, symbol_tree, footprint_paths, model_paths, library_preserved
from project_paths import current_path, test_board_models
import json,hashlib
import pcbnew as p
root=Path(__file__).resolve().parents[2];out=current_path('support_footprint_review.kicad_pcb')
guard=root/'support/reports/support-review-board.sha256'
if out.exists():
    assert guard.exists() and hashlib.sha256(out.read_bytes()).hexdigest()==guard.read_text().strip(),'Review board has manual edits; preserve them.'
board=p.BOARD();board.SetCopperLayerCount(2)
def pt(x,y):return p.VECTOR2I(p.FromMM(x),p.FromMM(y))
names=sorted(x.stem for x in footprint_paths('Sailing_Support'))
report={}
for i,name in enumerate(names):
    f=p.FootprintLoad(str(root/'libs/sailing_device_reference.pretty'),name);assert f,name
    f.SetFPID(p.LIB_ID(LIBRARY,name));f.SetReference('REF'+str(i+1));f.SetValue(name);f.Value().SetVisible(False)
    x=40+(i%4)*40;y=50+(i//4)*35;f.SetPosition(pt(x,y));board.Add(f)
    # Electrically common RNM pin pairs share a review net; other pads stay
    # unassigned to avoid creating a fictitious circuit or unrouted demands.
    if name.startswith('TI_RNM'):
        for suffix,pins in [('VIN',['12','13']),('VOUT',['7','8'])]:
            net=p.NETINFO_ITEM(board,'REVIEW_'+suffix);board.Add(net)
            for pad in f.Pads():
                if pad.GetNumber() in pins:pad.SetNet(net)
    report[name]={'pads':sorted(set(pad.GetNumber() for pad in f.Pads())-set([''])),'loaded':True}
    label=p.PCB_TEXT(board);label.SetText(name.replace('_ManufacturerLand',''));label.SetPosition(pt(x,y+12));label.SetLayer(p.F_Fab);label.SetTextSize(pt(.8,.8));label.SetTextThickness(p.FromMM(.12));board.Add(label)
for a,b in [((15,20),(180,20)),((180,20),(180,145)),((180,145),(15,145)),((15,145),(15,20))]:
    e=p.PCB_SHAPE(board);e.SetShape(p.SHAPE_T_SEGMENT);e.SetStart(pt(*a));e.SetEnd(pt(*b));e.SetLayer(p.Edge_Cuts);e.SetWidth(p.FromMM(.05));board.Add(e)
label=p.PCB_TEXT(board);label.SetText('SUPPORT FOOTPRINT REVIEW ONLY - NOT DEVICE PCB');label.SetPosition(pt(97.5,30));label.SetLayer(p.F_SilkS);label.SetTextSize(pt(1.2,1.2));label.SetTextThickness(p.FromMM(.15));board.Add(label)
test_board_models(board)
p.SaveBoard(str(out),board);guard.write_text(hashlib.sha256(out.read_bytes()).hexdigest()+'\n')
rules='(version 1)\n'
for i,name in enumerate(names):
    if name.startswith(('TI_DSE','TI_RNM')):
        ref='REF'+str(i+1)
        rules+=f'(rule "{name} review only" (condition "A.memberOfFootprint(\'{ref}\') && B.memberOfFootprint(\'{ref}\')") (constraint clearance (min 0.10mm)))\n'
(current_path('support_footprint_review.kicad_dru')).write_text(rules)
(root/'support/reports/support-footprint-load.json').write_text(json.dumps(report,indent=2)+'\n')
print('KiCad loaded',len(names),'footprints; review-only board saved.')
