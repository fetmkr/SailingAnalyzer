#!/usr/bin/env python3
"""Conservative nominal package envelope, NOT manufacturer CAD or mating model.
XY follows the official KiCad Fab outline; nominal Z 5.5mm from
JST ePH SMT header page4. No guessed contacts, mouth, latch or internal detail.
STEP Y is opposite KiCad's screen Y. Source and limits: jst-battery.md.
"""
from pathlib import Path
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakePolygon,BRepBuilderAPI_MakeFace
from OCP.BRepPrimAPI import BRepPrimAPI_MakePrism
from OCP.gp import gp_Pnt,gp_Vec
from OCP.STEPControl import STEPControl_Writer,STEPControl_AsIs,STEPControl_Reader
from OCP.IFSelect import IFSelect_RetDone
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
import json
R=Path(__file__).resolve().parents[3];name='JST_PH_S2B-PH-SM4-TB_1x02-1MP_P2.00mm_Horizontal'
points=[(-3.95,-3.2),(-3.15,-3.2),(-3.15,-1.6),(3.15,-1.6),(3.15,-3.2),(3.95,-3.2),(3.95,4.4),(-3.95,4.4)]
poly=BRepBuilderAPI_MakePolygon()
for x,y in points:poly.Add(gp_Pnt(x,-y,0))
poly.Close();solid=BRepPrimAPI_MakePrism(BRepBuilderAPI_MakeFace(poly.Wire()).Face(),gp_Vec(0,0,5.5)).Shape()
out=R/'libs/3dmodels/sailing_device_reference.3dshapes'/(name+'.step')
w=STEPControl_Writer();w.Transfer(solid,STEPControl_AsIs);assert w.Write(str(out))==IFSelect_RetDone
r=STEPControl_Reader();assert r.ReadFile(str(out))==IFSelect_RetDone;r.TransferRoots();box=Bnd_Box();BRepBndLib.Add_s(r.OneShape(),box);lo,hi=box.CornerMin(),box.CornerMax();bounds=[lo.X(),lo.Y(),lo.Z(),hi.X(),hi.Y(),hi.Z()]
assert all(abs(a-b)<1e-5 for a,b in zip(bounds,[-3.95,-4.4,0,3.95,3.2,5.5]))
(R/'support/reports/jst-model.json').write_text(json.dumps({'bounds_mm':bounds,'source':'JST ePH p4 side entry, 5.5mm height; KiCad official Fab outline','limitation':'Conservative nominal body envelope; no internal/mating details or cable. Not manufacturer CAD or exact fit model.'},indent=2)+'\n')
print('STEP envelope round-trip bounds verified')
