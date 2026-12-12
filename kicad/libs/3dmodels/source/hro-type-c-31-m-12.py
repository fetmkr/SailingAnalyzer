from pathlib import Path
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
from OCP.gp import gp_Pnt
from OCP.STEPControl import STEPControl_Writer,STEPControl_AsIs,STEPControl_Reader
from OCP.IFSelect import IFSelect_RetDone
p=Path(__file__).resolve().parent.parent/'sailing_device_reference.3dshapes/USB_C_Receptacle_HRO_TYPE-C-31-M-12_20201208.step'
# Dimensioned envelope only; detailed shell/contact geometry is deliberately not invented.
s=BRepPrimAPI_MakeBox(gp_Pnt(-4.47,-3.675,0),8.94,7.35,3.26).Shape();w=STEPControl_Writer();w.Transfer(s,STEPControl_AsIs);assert w.Write(str(p))==IFSelect_RetDone
r=STEPControl_Reader();assert r.ReadFile(str(p))==IFSelect_RetDone
