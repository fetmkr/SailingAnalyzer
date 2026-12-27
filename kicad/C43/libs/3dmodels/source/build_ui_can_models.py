"""Documented nominal package envelopes only, no guessed leads or internal parts.
Requires cadquery-ocp. Coordinates use PCB x and reversed PCB y for STEP.
"""
from pathlib import Path
import json
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
from OCP.gp import gp_Pnt
from OCP.STEPControl import STEPControl_Writer, STEPControl_Reader, STEPControl_AsIs
from OCP.IFSelect import IFSelect_RetDone
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
r=Path(__file__).resolve().parents[3]
data=json.loads((r/'support/scripts/ui-can-footprint-data.json').read_text())
out=r/'libs/3dmodels/sailing_device_reference.3dshapes';out.mkdir(exist_ok=True,parents=True)
report={}
for name,d in data.items():
 w,h=d['body'];z=d['height'];x,y=d['origin']
 shape=BRepPrimAPI_MakeBox(gp_Pnt(x-w/2,y-h/2,0),w,h,z).Shape()
 wr=STEPControl_Writer();wr.Transfer(shape,STEPControl_AsIs);p=out/(name+'.step');assert wr.Write(str(p))==IFSelect_RetDone
 rd=STEPControl_Reader();assert rd.ReadFile(str(p))==IFSelect_RetDone;rd.TransferRoots();bb=Bnd_Box();BRepBndLib.Add_s(rd.OneShape(),bb)
 a,b=bb.CornerMin(),bb.CornerMax();bounds=[a.X(),a.Y(),a.Z(),b.X(),b.Y(),b.Z()]
 assert all(abs(v-u)<1e-5 for v,u in zip(bounds,[x-w/2,y-h/2,0,x+w/2,y+h/2,z]))
 report[name]={'bounds_mm':bounds,'source':d['source'],'limitation':'Nominal XY and maximum Z envelope; not a physical-fit model. No terminals represented.'}
(r/'support/reports/ui-can-models.json').write_text(json.dumps(report,indent=2)+'\n')
print('STEP roundtrip verified',len(report))
