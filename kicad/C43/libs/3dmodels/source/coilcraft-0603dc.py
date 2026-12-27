from pathlib import Path
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
from OCP.gp import gp_Pnt
from OCP.STEPControl import STEPControl_Writer,STEPControl_AsIs,STEPControl_Reader
from OCP.IFSelect import IFSelect_RetDone
K=Path(__file__).resolve().parent.parent/'sailing_device_reference.3dshapes'
# Maximum package envelope per Coilcraft Doc1605-1; no fabricated terminal geometry.
s=BRepPrimAPI_MakeBox(gp_Pnt(-.85,-.495,0),1.7,.99,.89).Shape();w=STEPControl_Writer();w.Transfer(s,STEPControl_AsIs)
p=K/'L_Coilcraft_0603DC_1608.step';assert w.Write(str(p))==IFSelect_RetDone
r=STEPControl_Reader();assert r.ReadFile(str(p))==IFSelect_RetDone
