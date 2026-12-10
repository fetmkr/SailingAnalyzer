#!/usr/bin/env python3
"""Independent footprint/3D catalogue, not a wiring or manufacturing design.

Run with KiCad's pcbnew Python. Original GNSS files are never opened for writing.
"""
from pathlib import Path
from library_catalog import LIBRARY, SYMBOL_FILE, FOOTPRINT_DIR, MODEL_DIR, symbol_tree, footprint_paths, model_paths, library_preserved
from project_paths import current_path, test_board_models
import argparse,json
import pcbnew as p
ROOT=Path(__file__).resolve().parents[2]
ap=argparse.ArgumentParser();ap.add_argument('--overwrite-generated',action='store_true');args=ap.parse_args()
out=current_path('selected_parts_footprint_review.kicad_pcb')
if out.exists() and not args.overwrite_generated:ap.error('Review board exists; use explicit overwrite for generated assets only.')
data=json.loads((ROOT/'support/scripts/device-library-data.json').read_text())
board=p.BOARD();board.SetCopperLayerCount(2)
def point(x,y):return p.VECTOR2I(p.FromMM(x),p.FromMM(y))
positions=[(120,119),(150,120),(185,120),(115,148),(135,148),(190,155)]
refs=['U1','U2','U3','U4','LS5','MECH6']
for (name,d),pos,ref in zip(data['footprints'].items(),positions,refs):
    fp=p.FootprintLoad(str(ROOT/'libs/sailing_device_reference.pretty'),name)
    assert fp is not None,name
    fp.SetFPID(p.LIB_ID(LIBRARY,name));fp.SetReference(ref);fp.SetPosition(point(*pos));fp.SetValue(name)
    fp.Value().SetVisible(False)
    board.Add(fp)
    label=p.PCB_TEXT(board)
    short={'CEVA':'BNO086 bare chip','RAKwireless':'RAK3112 '+('IPEX' if '_IPEX_' in name else 'RF'),'Diodes':'PAM8904EGPR','Mallory':'PT-2040PQ','Battery':'18650 envelope ONLY'}[name.split('_')[0]]
    label.SetText(short);label.SetPosition(point(pos[0]+(5 if name.startswith('Mallory') else 0),pos[1]+d['body'][1]/2+5));label.SetLayer(p.F_SilkS);label.SetTextSize(point(1,1));label.SetTextThickness(p.FromMM(.15));board.Add(label)
for a,b in [((100,100),(225,100)),((225,100),(225,180)),((225,180),(100,180)),((100,180),(100,100))]:
    edge=p.PCB_SHAPE(board);edge.SetShape(p.SHAPE_T_SEGMENT);edge.SetStart(point(*a));edge.SetEnd(point(*b));edge.SetLayer(p.Edge_Cuts);edge.SetWidth(p.FromMM(.05));board.Add(edge)
t=p.PCB_TEXT(board);t.SetText('LIBRARY / 3D REVIEW ONLY - NOT A CIRCUIT OR PRODUCTION PCB');t.SetPosition(point(162.5,105));t.SetLayer(p.F_SilkS);t.SetTextSize(point(1.1,1.1));t.SetTextThickness(p.FromMM(.15));board.Add(t)
test_board_models(board)
p.SaveBoard(str(out),board)
(current_path('selected_parts_footprint_review.kicad_dru')).write_text('''(version 1)
(rule "PAM Type US land spacing - catalogue only"
 (condition "A.memberOfFootprint('U4') && B.memberOfFootprint('U4')")
 (constraint clearance (min 0.15mm)))
''')
print('Created independent catalogue board with',len(data['footprints']),'footprints; no nets or tracks.')
