from pathlib import Path
import json
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
from OCP.gp import gp_Pnt
from OCP.STEPControl import STEPControl_Writer,STEPControl_AsIs
from OCP.IFSelect import IFSelect_RetDone
K=Path(__file__).resolve().parents[3]
for name,d in json.loads((K/'libs/review-c10-provenance.json').read_text()).items():
 x1,y1,x2,y2=d['body'];shape=BRepPrimAPI_MakeBox(gp_Pnt(x1,-y2,0),x2-x1,y2-y1,d['height']).Shape()
 w=STEPControl_Writer();w.Transfer(shape,STEPControl_AsIs);assert w.Write(str(K/'libs/3dmodels/sailing_device_reference.3dshapes'/f'{name}.step'))==IFSelect_RetDone
print('Nominal body/max-height envelopes only; no inferred leads')
