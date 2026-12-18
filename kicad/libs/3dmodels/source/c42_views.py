"""Sailing Analyzer C42 component views. Generate into an empty directory.
Usage: python3 view_models.py <output>    Requires cadquery-ocp 8.
Sources and limits in support/docs/C42/3d/README.md. Units mm, STEP Y up.
These are visual proxies based on manufacturer drawings. Unspecified details
(e.g. rolled edges, apertures, contacts and colours) are illustrative.
Do not use the model for routing, case tooling, drilling, polarity or fit.
"""
import sys, math
from pathlib import Path
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox,BRepPrimAPI_MakeCylinder,BRepPrimAPI_MakePrism
from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakePolygon,BRepBuilderAPI_MakeFace
from OCP.gp import gp_Pnt,gp_Dir,gp_Ax2,gp_Vec
from OCP.TDocStd import TDocStd_Document
from OCP.TCollection import TCollection_ExtendedString
from OCP.XCAFDoc import XCAFDoc_DocumentTool,XCAFDoc_ColorType
from OCP.Quantity import Quantity_Color,Quantity_TypeOfColor
from OCP.STEPCAFControl import STEPCAFControl_Writer
from OCP.STEPControl import STEPControl_StepModelType
from OCP.IFSelect import IFSelect_ReturnStatus
from OCP.BRepCheck import BRepCheck_Analyzer

def cube(x,y,z,w,l,h):
 return BRepPrimAPI_MakeBox(gp_Pnt(x,y,z),w,l,h).Shape()
def cyl(x,y,z,r,h):
 return BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(x,y,z),gp_Dir(0,0,1)),r,h).Shape()
def prism(pts,z,h):
 p=BRepBuilderAPI_MakePolygon()
 for x,y in pts:p.Add(gp_Pnt(x,y,z))
 p.Close()
 return BRepPrimAPI_MakePrism(BRepBuilderAPI_MakeFace(p.Wire()).Face(),gp_Vec(0,0,h)).Shape()
def cut(a,b):return BRepAlgoAPI_Cut(a,b).Shape()
def add(obj,color):solids.append((obj,color))
def emit(name):
 doc=TDocStd_Document(TCollection_ExtendedString('SA C42 '+name))
 st=XCAFDoc_DocumentTool.ShapeTool_s(doc.Main());ct=XCAFDoc_DocumentTool.ColorTool_s(doc.Main())
 for shape,c in solids:
  assert BRepCheck_Analyzer(shape).IsValid(),name
  lab=st.AddShape(shape,False)
  ct.SetColor(lab,Quantity_Color(*c,Quantity_TypeOfColor.Quantity_TOC_RGB),XCAFDoc_ColorType.XCAFDoc_ColorGen)
 output=directory/(name+'.step')
 assert not output.exists(),output
 wr=STEPCAFControl_Writer();wr.SetColorMode(True)
 assert wr.Transfer(doc,STEPControl_StepModelType.STEPControl_AsIs)
 assert wr.Write(str(output))==IFSelect_ReturnStatus.IFSelect_RetDone
 solids.clear()

tin=(.42,.44,.47);steel=(.28,.30,.33);bright=(.52,.55,.58);dark=(.022,.026,.032)
gold=(.66,.39,.07);green=(.018,.105,.062);black=(.009,.010,.014);plastic=(.72,.71,.58)
# Silver display swatches for the two shields only. Linear RGB.
silver_lid=(.188,.212,.246)
silver_side=(.108,.126,.151)
solids=[]
if __name__=='__main__':
 directory=Path(sys.argv[1]);directory.mkdir(exist_ok=True,parents=True)
 # Telit 1VV0301705 r5 pp 28-29, top left pin 1, 8 lands on each side.
 add(cube(-5.475,-5.475,.045,10.95,10.95,.955),green)
 for i in range(8):
  for sign in (-1,1):
   add(cube(sign*4.7-.5,i-3.75,0,1,.5,.045),gold)
   add(cube(i-3.75,sign*4.7-.5,0,.5,1,.045),gold)
 add(cube(-5.09,-5.09,1,10.18,10.18,1.74),silver_side)
 add(cut(cube(-4.97,-4.97,2.74,9.94,9.94,.16),cyl(-3.9,3.9,2.76,.43,.18)),silver_lid)
 add(cyl(-3.9,3.9,2.76,.36,.035),dark)
 emit('Telit_SE868SY-D_LGA32_10.95x10.95mm_P1.0mm')
 # RAK3112-9-SM-NI. Layout is turned CCW 90 deg. Empty IPEX positions.
 sub=cube(-7.5,-11.5,0,15,23,1)
 for side in range(4):
  off=[8.2-1.2*i for i in range(13)] if side==0 else [-8.7+1.2*i for i in range(13)] if side==1 else [-5.41+1.2*i for i in range(10) if i!=2] if side==2 else [5.45-1.2*i for i in range(10) if i!=2]
  for d in off:
   x,y=[(-7.5,d),(7.5,d),(d,-11.5),(d,11.5)][side]
   w,l=(.41,.8) if side<2 else (.8,.41)
   x0,y0=x if side==0 else x-w if side==1 else x-w/2,y if side==2 else y-l if side==3 else y-l/2
   sub=cut(sub,cube(x0-.001,y0-.001,-.1,w+.002,l+.002,1.2))
   add(cut(cube(x0,y0,0,w,l,1),cyl(x,y,-.05,.2,1.1)),gold)
 add(sub,green)
 outline=[(-6.74,-10.63),(2.67,-10.63),(2.67,-6.45),(6.74,-6.45),(6.74,10.63),(-2.67,10.63),(-2.67,6.45),(-6.74,6.45)]
 outline=[(-x,y) for x,y in outline[::-1]]
 add(prism(outline,1,1.87),silver_side)
 add(cut(prism([(x*.976,y*.985) for x,y in outline],2.87,.13),cyl(-4.2,8.25,2.89,.67,.16)),silver_lid)
 for x,y in [(-5.44,-8.92),(5.45,8.96)]:
  for dx in [-1,1]:add(cube(x+dx*1.15-.27,y-.8,1,.54,1.6,.035),gold)
  add(cube(x-.32,y-.32,1,.64,.64,.035),gold)
 emit('RAKwireless_RAK3112_RF_15x23mm')
 # Phoenix 1751277 dimensional option only; wire side at negative STEP Y.
 t=cube(-2,-3.6,0,18,7.3,8.5)
 for i in range(5):
  x=3.5*i
  t=cut(t,cyl(x,0,6.35,1.41,2.2))
  t=cut(t,cube(x-1.26,-3.7,1.42,2.52,3.7,3.7))
  add(cut(cyl(x,0,6.35,1.19,1.45),cube(x-1.3,-.2,7.29,2.6,.4,.65)),bright)
  add(cut(cube(x-1.17,-2.86,1.52,2.34,2.86,3.47),cube(x-.84,-3,1.96,1.68,2.95,2.19)),steel)
  add(cube(x-.45,-.25,-3.5,.9,.5,3.5),tin)
 add(t,(.025,.30,.125))
 emit('NMEA2000_Wire_Terminal_1x05_P3.50mm')
 # TRACO TMR 6WI p4. 3.5 mm from rear to pin row. Pin 4 absent.
 add(cube(-2,-5.6,.5,21.8,9.1,10.7),(.13,.145,.16))
 add(cube(-1.75,-5.35,.25,21.30,8.6,.25),dark)
 for i in [0,1,2,4,5,6,7]:
  add(cube(i*2.54-.25,-.125,-4.1,.50,.25,4.35),tin)
 for x in [-1.6,18.5]:
  for y in [-5.15,2.35]:add(cube(x,y,0,.85,.75,.25),dark)
 emit('TRACO_TMR6WI_SIP8_Normal')
 # Mallory PT-2040PQ Rev F. Sound aperture shown schematically per top view.
 body=cut(cyl(5,0,1.5,11,7),cyl(5,0,8.24,2.98,.35))
 add(cut(body,cyl(5,0,5.7,1.96,3)),dark)
 add(cyl(5,0,5.7,1.95,.1),(.002,.002,.003))
 for x in [0,10]:
  add(cyl(x,0,0,2,1.5),dark);add(cyl(x,0,-4.5,.4,4.5),tin)
 emit('Mallory_PT-2040PQ_D22mm_P10mm')
 # JST ePH p4 side entry SMT. Front -Y. Contact & retention details illustrative.
 t=cube(-3.95,-4.4,.17,7.9,6,5.33)
 t=cut(t,cube(-2.82,-4.65,.85,5.64,5.02,3.95))
 t=cut(t,cube(-1.38,-4.6,4.7,2.76,2.08,1))
 add(t,plastic)
 for j in [-1,1]:
  add(cube(j*3.55-.4,-1.6,.17,.80,4.8,2.44),plastic)
  add(cube(j*3.35-.49,-4.2,0,.98,2.5,.17),tin)
  add(cube(j*1-.25,-3.25,2.71,.5,3.62,.50),tin)
  add(cube(j*1-.25,1.6,.15,.5,.4,3.06),tin)
  add(cube(j*1-.25,1.6,0,.5,2.6,.15),tin)
 emit('JST_PH_S2B-PH-SM4-TB_1x02-1MP_P2.00mm_Horizontal')

