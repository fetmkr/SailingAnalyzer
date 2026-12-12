from pathlib import Path
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
from OCP.gp import gp_Pnt
from OCP.STEPControl import STEPControl_Writer,STEPControl_AsIs,STEPControl_Reader
from OCP.IFSelect import IFSelect_RetDone
K=Path(__file__).resolve().parents[2]/'sailing_device_reference.3dshapes'
for name,x,y,z in [('Taoglas_GGBLA.125.A_Corner_10x3.2mm',10,3.2,1.5),('Johanson_2450AT18B0100001E_3.2x1.6mm',3.2,1.6,1.3)]:
 s=BRepPrimAPI_MakeBox(gp_Pnt(-x/2,-y/2,0),x,y,z).Shape();w=STEPControl_Writer();w.Transfer(s,STEPControl_AsIs)
 path=K/(name+'.step');assert w.Write(str(path))==IFSelect_RetDone
 r=STEPControl_Reader();assert r.ReadFile(str(path))==IFSelect_RetDone;print(name,'nominal envelope only',x,y,z)
