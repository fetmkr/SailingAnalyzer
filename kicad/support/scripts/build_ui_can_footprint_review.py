"""Create a separate, unrouted footprint inspection coupon; never product PCB."""
from pathlib import Path
from library_catalog import LIBRARY, SYMBOL_FILE, FOOTPRINT_DIR, MODEL_DIR, symbol_tree, footprint_paths, model_paths, library_preserved
from project_paths import current_path, test_board_models
import pcbnew as pcb
R=Path(__file__).resolve().parents[2];board=pcb.BOARD()
def v(x,y):return pcb.VECTOR2I(pcb.FromMM(x),pcb.FromMM(y))
for i,p in enumerate(sorted(footprint_paths('Sailing_UI_CAN'))):
 f=pcb.FootprintLoad(str(p.parent),p.stem);assert f
 f.SetReference('REF'+str(i+1));f.SetPosition(v(35+25*(i%4),40+25*(i//4)));board.Add(f)
 f.Value().SetVisible(False)
for a,b in [((20,25),(125,25)),((125,25),(125,80)),((125,80),(20,80)),((20,80),(20,25))]:
 s=pcb.PCB_SHAPE();s.SetShape(pcb.SHAPE_T_SEGMENT);s.SetStart(v(*a));s.SetEnd(v(*b));s.SetLayer(pcb.Edge_Cuts);s.SetWidth(pcb.FromMM(.05));board.Add(s)
test_board_models(board)
pcb.SaveBoard(str(current_path('ui_can_footprint_review.kicad_pcb')),board)
print('Seven local footprints loaded into separate inspection coupon.')
