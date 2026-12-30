"""RB01 placement envelopes in mm, 3.13 + cadquery-ocp-novtk 8.0.1.1.
U12: TI RSV0016A 4220314/C (02/2020), nominal footprint, maximum Z.
J5: CJT A2001 WR-S p.5. Nominal housing width, depth, height.
These are local review models, not exact contacts, markings or mating surfaces.
"""
from pathlib import Path
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox, BRepPrimAPI_MakeCylinder
from OCP.gp import gp_Pnt, gp_Ax2, gp_Dir
from OCP.TDocStd import TDocStd_Document
from OCP.TCollection import TCollection_ExtendedString
from OCP.XCAFDoc import XCAFDoc_DocumentTool, XCAFDoc_ColorType
from OCP.Quantity import Quantity_Color, Quantity_TypeOfColor
from OCP.STEPCAFControl import STEPCAFControl_Writer
from OCP.STEPControl import STEPControl_StepModelType, STEPControl_Reader
from OCP.IFSelect import IFSelect_ReturnStatus
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib

OUT=Path(__file__).resolve().parents[1]/'sailing_device_reference.3dshapes'
def box(x,y,z,w,d,h):
    return BRepPrimAPI_MakeBox(gp_Pnt(x,y,z),w,d,h).Shape()
def export(name,solids,expected):
    doc=TDocStd_Document(TCollection_ExtendedString(name))
    shapes=XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
    colors=XCAFDoc_DocumentTool.ColorTool_s(doc.Main())
    for shape,color in solids:
        label=shapes.AddShape(shape,False)
        colors.SetColor(label,Quantity_Color(*color,Quantity_TypeOfColor.Quantity_TOC_RGB),XCAFDoc_ColorType.XCAFDoc_ColorGen)
    writer=STEPCAFControl_Writer()
    writer.SetColorMode(True)
    assert writer.Transfer(doc,STEPControl_StepModelType.STEPControl_AsIs)
    path=OUT/(name+'.step')
    assert writer.Write(str(path))==IFSelect_ReturnStatus.IFSelect_RetDone
    reader=STEPControl_Reader()
    assert reader.ReadFile(str(path))==IFSelect_ReturnStatus.IFSelect_RetDone
    reader.TransferRoots()
    bb=Bnd_Box()
    BRepBndLib.Add_s(reader.OneShape(),bb)
    lo,hi=bb.CornerMin(),bb.CornerMax()
    limits=[lo.X(),lo.Y(),lo.Z(),hi.X(),hi.Y(),hi.Z()]
    assert all(abs(a-b)<1e-5 for a,b in zip(limits,expected)),limits
    print(name,len(solids),'bounds in mm',expected)

silver=(.56,.58,.61)
# Top view, positive STEP Y points toward pin 1. Dot marks its quadrant.
parts=[(box(-.9,-1.3,.05,1.8,2.6,.499),(.045,.05,.057)),
       (BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(-.57,.96,.549),gp_Dir(0,0,1)),.115,.001).Shape(),(.65,.65,.65))]
for u in (-.6,-.2,.2,.6):
    parts.extend([(box(-.9,u-.1,0,.5 if u==.6 else .4,.2,.05),silver),
                  (box(.5,u-.1,0,.4,.2,.05),silver),
                  (box(u-.1,.9,0,.2,.4,.05),silver),
                  (box(u-.1,-1.3,0,.2,.4,.05),silver)])
export('TI_RSV0016A_UQFN16_ManufacturerLand',parts,[-.9,-1.3,0,.9,1.3,.55])
# J5 faces the bottom edge, the mouth is represented by the full envelope.
# Align the front with the footprint Fab line at PCB local +4.4.
parts=[(box(-4,-4.4,0,8,6,5.5),(.91,.87,.74))]
for x in (-4,3.2):
    parts.append((box(x,1.6,0,.8,1.65,5.5),(.91,.87,.74)))
for x in (-1,1):
    parts.append((box(x-.25,1.6,0,.5,2.65,.5),silver))
export('CJT_A2001WR-S-2P_1x02_P2.00mm_Horizontal',parts,[-4,-4.4,0,4,4.25,5.5])
