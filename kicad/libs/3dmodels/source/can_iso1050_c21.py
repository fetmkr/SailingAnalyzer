from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
from OCP.gp import gp_Pnt
from OCP.TopoDS import TopoDS_Compound
from OCP.BRep import BRep_Builder
from OCP.STEPControl import STEPControl_Writer, STEPControl_AsIs
from OCP.IFSelect import IFSelect_RetDone
from pathlib import Path
import json
K=Path(__file__).resolve().parents[3]
# Simplified manufacturer nominal body/lead envelopes, not exact molded bevels or bent leads.
models={'TI_ISO1050_DUB8_Normal':[(-3.31,-4.6425,.38,6.62,9.285,4.0)]+[(x,y-.3,.1,1.89,.6,.25) for x in [-5.2,3.31] for y in [-3.81,-1.27,1.27,3.81]],'TI_TPS7B69_DCY4_Normal':[(-1.75,-3.25,.1,3.5,6.5,1.7)]+[(-3.5,y-.35,0,1.75,.7,.25) for y in [-2.3,0,2.3]]+[(1.75,-1.5,0,1.75,3,.25)],'Semtech_SM712_SOT23_Normal':[(-.65,-1.45,.1,1.3,2.9,.95),(-1.185,-1.15,0,.535,.4,.15),(-1.185,.75,0,.535,.4,.15),(.65,-.2,0,.535,.4,.15)]}
for name,boxes in models.items():
 c=TopoDS_Compound();b=BRep_Builder();b.MakeCompound(c)
 for x,y,z,dx,dy,dz in boxes:b.Add(c,BRepPrimAPI_MakeBox(gp_Pnt(x,y,z),dx,dy,dz).Shape())
 w=STEPControl_Writer();w.Transfer(c,STEPControl_AsIs);assert w.Write(str(K/'libs/3dmodels/sailing_device_reference.3dshapes'/f'{name}.step'))==IFSelect_RetDone
