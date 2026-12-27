from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
from OCP.gp import gp_Pnt
from OCP.TopoDS import TopoDS_Compound
from OCP.BRep import BRep_Builder
from OCP.STEPControl import STEPControl_Writer, STEPControl_AsIs
from OCP.IFSelect import IFSelect_RetDone
from pathlib import Path
# Nominal body and simplified lead envelopes. Not detailed lead bends or maximum tolerance envelope.
c=TopoDS_Compound();b=BRep_Builder();b.MakeCompound(c)
for x,y,z,dx,dy,dz in [(-.8,-1.45,.1,1.6,2.9,1.05),(-1.4,-1.15,0,.6,.4,.13),(-1.4,.75,0,.6,.4,.13),(.8,-.2,0,.6,.4,.13)]:b.Add(c,BRepPrimAPI_MakeBox(gp_Pnt(x,y,z),dx,dy,dz).Shape())
w=STEPControl_Writer();w.Transfer(c,STEPControl_AsIs)
p=Path(__file__).resolve().parent.parent/'sailing_device_reference.3dshapes/AOS_AO3401A_SOT-23_ManufacturerLand.step';assert w.Write(str(p))==IFSelect_RetDone
