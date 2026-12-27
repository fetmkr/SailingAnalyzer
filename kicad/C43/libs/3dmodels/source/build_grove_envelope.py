#!/usr/bin/env python3
"""Nominal 10x5.1x8.1mm body envelope, Seeed3470130P1. No guessed latch/pins."""
from pathlib import Path
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
from OCP.gp import gp_Pnt
from OCP.STEPControl import STEPControl_Writer,STEPControl_AsIs,STEPControl_Reader
from OCP.IFSelect import IFSelect_RetDone
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
R=Path(__file__).resolve().parents[3]
# KiCad footprint body x=-2.9..2.2, y=-2..8, pin1 at0,0; STEP Y reversed.
shape=BRepPrimAPI_MakeBox(gp_Pnt(-2.9,-8,0),5.1,10,8.1).Shape()
f=R/'libs/3dmodels/sailing_device_reference.3dshapes/Grove_1x04_P2mm_ManufacturerDrill.step'
w=STEPControl_Writer();w.Transfer(shape,STEPControl_AsIs);assert w.Write(str(f))==IFSelect_RetDone
r=STEPControl_Reader();assert r.ReadFile(str(f))==IFSelect_RetDone;r.TransferRoots()
b=Bnd_Box();BRepBndLib.Add_s(r.OneShape(),b);lo,hi=b.CornerMin(),b.CornerMax();v=[lo.X(),lo.Y(),lo.Z(),hi.X(),hi.Y(),hi.Z()]
assert all(abs(a-c)<1e-5 for a,c in zip(v,[-2.9,-8,0,2.2,2,8.1]))
print('Grove nominal STEP bounds verified; not a mating/retention model.')
