#!/usr/bin/env python3
"""Simplified documented package envelopes, not vendor CAD or fit models.

Nominal XY / documented maximum Z only. No guessed terminal, lead or mark
details. Dimensions and original manufacturer page citations are in
scripts/support-footprint-data.json. Needs cadquery-ocp; no CAD dependency
outside the project remains in the generated STEP references.
"""
from pathlib import Path
import json,argparse
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
from OCP.gp import gp_Pnt
from OCP.STEPControl import STEPControl_Writer,STEPControl_Reader,STEPControl_AsIs
from OCP.IFSelect import IFSelect_RetDone
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
root=Path(__file__).resolve().parents[3]
data=json.loads((root/'support/scripts/support-footprint-data.json').read_text())
data['L_Coilcraft_XxL4020']={'body':[4,4],'height':2.1,'source':'Coilcraft745-3 rev2026-03-10 p3; body4x4 nominal,maxheight2.1.'}
out=root/'libs/3dmodels/sailing_device_reference.3dshapes';out.mkdir(exist_ok=True,parents=True)
ap=argparse.ArgumentParser();ap.add_argument('--only');args=ap.parse_args()
report=root/'support/reports/support-model-verification.json'
result=json.loads(report.read_text()) if args.only and report.exists() else {}
for name,spec in data.items():
    if args.only and name!=args.only:continue
    if not spec['height']:continue # wire pads have no physical component
    w,h=spec['body'];z=spec['height']
    solid=BRepPrimAPI_MakeBox(gp_Pnt(-w/2,-h/2,0),w,h,z).Shape()
    writer=STEPControl_Writer();writer.Transfer(solid,STEPControl_AsIs)
    path=out/(name+'.step');assert writer.Write(str(path))==IFSelect_RetDone
    reader=STEPControl_Reader();assert reader.ReadFile(str(path))==IFSelect_RetDone
    reader.TransferRoots();bb=Bnd_Box();BRepBndLib.Add_s(reader.OneShape(),bb)
    lo,hi=bb.CornerMin(),bb.CornerMax()
    result[name]={'bounds_mm':[lo.X(),lo.Y(),lo.Z(),hi.X(),hi.Y(),hi.Z()],'source':spec['source'],'limitation':'Nominal-body envelope only; no physical-fit certification.'}
(root/'support/reports/support-model-verification.json').write_text(json.dumps(result,indent=2)+'\n')
print('STEP roundtrip verified:',len(result))
