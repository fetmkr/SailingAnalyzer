#!/usr/bin/env python3
"""Documented nominal envelope only, NOT vendor STEP/tolerance model.
TE datasheet p2: 25.1 square, 18 square, 4+4 high, pin diameter0.9,
pin extension1.6, offset2.5, adhesive OD23/ID11/thickness0.12.
Pin1 origin. KiCad footprint Y is inverted in STEP; body center Y=+2.5.
No invented fillets/metallization. Customer drawing RevA differs (8.3 high),
so case clearance is separately reserved at >=8.5mm, not fit-certified.
"""
from pathlib import Path
import json
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox,BRepPrimAPI_MakeCylinder
from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut
from OCP.gp import gp_Pnt,gp_Dir,gp_Ax2
from OCP.TDocStd import TDocStd_Document
from OCP.TCollection import TCollection_ExtendedString
from OCP.XCAFDoc import XCAFDoc_DocumentTool,XCAFDoc_ColorType
from OCP.Quantity import Quantity_Color,Quantity_TypeOfColor
from OCP.STEPCAFControl import STEPCAFControl_Writer
from OCP.STEPControl import STEPControl_StepModelType,STEPControl_Reader
from OCP.IFSelect import IFSelect_ReturnStatus
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
K=Path(__file__).resolve().parents[3];name='TE_Linx_ANT-GNCP-TH258L15_25.1x25.1mm'
def cyl(x,y,z,r,h):return BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(x,y,z),gp_Dir(0,0,1)),r,h).Shape()
doc=TDocStd_Document(TCollection_ExtendedString(name));shapes=XCAFDoc_DocumentTool.ShapeTool_s(doc.Main());colors=XCAFDoc_DocumentTool.ColorTool_s(doc.Main())
solids=[(BRepPrimAPI_MakeBox(gp_Pnt(-12.55,-10.05,.12),25.1,25.1,4).Shape(),(.6,.4,.33)),(BRepPrimAPI_MakeBox(gp_Pnt(-9,-6.5,4.12),18,18,4).Shape(),(.68,.5,.42)),(cyl(0,0,-1.48,.45,1.6),(.7,.7,.7)),(BRepAlgoAPI_Cut(cyl(0,2.5,0,11.5,.12),cyl(0,2.5,0,5.5,.12)).Shape(),(.2,.2,.2))]
for shape,color in solids:
 label=shapes.AddShape(shape,False);colors.SetColor(label,Quantity_Color(*color,Quantity_TypeOfColor.Quantity_TOC_RGB),XCAFDoc_ColorType.XCAFDoc_ColorGen)
out=K/'libs/3dmodels/sailing_device_reference.3dshapes'/f'{name}.step'
w=STEPCAFControl_Writer();w.SetColorMode(True);assert w.Transfer(doc,STEPControl_StepModelType.STEPControl_AsIs);assert w.Write(str(out))==IFSelect_ReturnStatus.IFSelect_RetDone
r=STEPControl_Reader();assert r.ReadFile(str(out))==IFSelect_ReturnStatus.IFSelect_RetDone;r.TransferRoots();bb=Bnd_Box();BRepBndLib.Add_s(r.OneShape(),bb)
a,b=bb.CornerMin(),bb.CornerMax();report={'bounds_mm':[a.X(),a.Y(),a.Z(),b.X(),b.Y(),b.Z()],'type':'datasheet nominal envelope, not vendor CAD or guaranteed fit','pin_origin':[0,0],'body_center_xy_step':[0,2.5],'case_height_reservation_mm':8.5,'roundtrip':'PASS'}
(K/'support/reports/antenna-th258l15-model.json').write_text(json.dumps(report,indent=2)+'\n');print(report)
