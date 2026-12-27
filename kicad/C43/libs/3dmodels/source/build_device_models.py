#!/usr/bin/env python3
"""Editable, simplified mechanical STEP source; millimetres, Z=PCB top.

Requires cadquery-ocp (tested 8.0.1.1.0). No downloaded/global CAD dependency.
Geometry sources/limitations: ../../../docs/selected-parts-library.md.
Only documented envelope dimensions are modeled. No guessed connector,
sound-hole, pin-1 dot, terminal plating thickness or battery terminal geometry.
"""
from pathlib import Path
import json, math
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox, BRepPrimAPI_MakeCylinder
from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut
from OCP.gp import gp_Pnt, gp_Dir, gp_Ax2, gp_Ax1, gp_Trsf
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.TDocStd import TDocStd_Document
from OCP.TCollection import TCollection_ExtendedString
from OCP.XCAFDoc import XCAFDoc_DocumentTool, XCAFDoc_ColorType
from OCP.Quantity import Quantity_Color, Quantity_TypeOfColor
from OCP.STEPCAFControl import STEPCAFControl_Writer
from OCP.STEPControl import STEPControl_StepModelType, STEPControl_Reader
from OCP.IFSelect import IFSelect_ReturnStatus
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib

ROOT=Path(__file__).resolve().parents[3]
DATA=json.loads((ROOT/'support/scripts/device-library-data.json').read_text())
OUT=ROOT/'libs/3dmodels/sailing_device_reference.3dshapes';OUT.mkdir(parents=True,exist_ok=True)
GRAY=(.65,.67,.7);BLACK=(.09,.09,.1);GOLD=(.8,.6,.16);GREEN=(.06,.24,.15)
def box(x,y,z,dx,dy,dz):return BRepPrimAPI_MakeBox(gp_Pnt(x,y,z),dx,dy,dz).Shape()
def cyl(x,y,z,r,h,d=(0,0,1)):return BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(x,y,z),gp_Dir(*d)),r,h).Shape()
reports={}
for name,fp in DATA['footprints'].items():
    solids=[];w,h=fp['body']
    if name.startswith('CEVA'):
        # CEVA p53: nominal XY, maximum height; not a tolerance envelope.
        solids.append((box(-2.6,-1.9,0,5.2,3.8,1.18),BLACK))
    elif name.startswith('Diodes'):
        # DS41667 Type US: nominal XY, maximum A=0.8mm.
        solids.append((box(-1,-1,0,2,2,.8),BLACK))
    elif name.startswith('RAK'):
        # Official module envelope only; connector mating geometry unavailable.
        solids.append((box(-11.5,-7.5,0,23,15,3),GRAY))
        rotation=gp_Trsf();rotation.SetRotation(gp_Ax1(gp_Pnt(0,0,0),gp_Dir(0,0,1)),math.pi/2)
        solids=[(BRepBuilderAPI_Transform(s,rotation,True).Shape(),color) for s,color in solids]
    elif name.startswith('Mallory'):
        solids.append((cyl(5,0,1.5,11,7),BLACK))
        for x in [0,10]:
            solids.append((cyl(x,0,0,2,1.5),BLACK))
            solids.append((cyl(x,0,-4.5,.4,4.5),GRAY))
    elif name.startswith('Battery'):
        solids.append((cyl(-32.5,0,9,9,65,(1,0,0)),(.15,.35,.65)))
    doc=TDocStd_Document(TCollection_ExtendedString(name))
    shapes=XCAFDoc_DocumentTool.ShapeTool_s(doc.Main());colors=XCAFDoc_DocumentTool.ColorTool_s(doc.Main())
    for shape,color in solids:
        label=shapes.AddShape(shape,False)
        colors.SetColor(label,Quantity_Color(*color,Quantity_TypeOfColor.Quantity_TOC_RGB),XCAFDoc_ColorType.XCAFDoc_ColorGen)
    writer=STEPCAFControl_Writer();writer.SetColorMode(True)
    assert writer.Transfer(doc,STEPControl_StepModelType.STEPControl_AsIs)
    path=OUT/(name+'.step');assert writer.Write(str(path))==IFSelect_ReturnStatus.IFSelect_RetDone
    reader=STEPControl_Reader();assert reader.ReadFile(str(path))==IFSelect_ReturnStatus.IFSelect_RetDone
    reader.TransferRoots();bb=Bnd_Box();BRepBndLib.Add_s(reader.OneShape(),bb)
    lo,hi=bb.CornerMin(),bb.CornerMax()
    reports[name]={'bounds_mm':[lo.X(),lo.Y(),lo.Z(),hi.X(),hi.Y(),hi.Z()],'solids_written':len(solids),'roundtrip':'passed','model':'documented envelope only; no guessed details; not vendor CAD or a tolerance/fit model'}
(ROOT/'support/reports/device-model-verification.json').write_text(json.dumps(reports,indent=2)+'\n')
print('Generated and STEP-roundtrip checked',len(reports),'local models')
