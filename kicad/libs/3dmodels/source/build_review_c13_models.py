from pathlib import Path
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
from OCP.gp import gp_Pnt
from OCP.STEPControl import STEPControl_Writer,STEPControl_AsIs
from OCP.IFSelect import IFSelect_RetDone
K=Path(__file__).resolve().parents[3]
for name,x,y,z in [('Microchip_SOT223_DB_MCP1792_ManufacturerLand',3.5,6.5,1.8),('C_1206_3216Metric',3.2,1.6,1.6),('C_1210_3225Metric',3.2,2.5,2.5)]:
 shape=BRepPrimAPI_MakeBox(gp_Pnt(-x/2,-y/2,0),x,y,z).Shape()
 w=STEPControl_Writer();w.Transfer(shape,STEPControl_AsIs);assert w.Write(str(K/'libs/3dmodels/sailing_device_reference.3dshapes'/f'{name}.step'))==IFSelect_RetDone
print('C13 nominal package envelopes; not complete lead geometry or tolerance certification')
