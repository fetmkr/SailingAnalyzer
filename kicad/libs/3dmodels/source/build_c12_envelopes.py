"""Manufacturer dimensional envelopes; no invented terminal/internal detail."""
from pathlib import Path
import json
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
from OCP.gp import gp_Pnt
from OCP.STEPControl import STEPControl_Writer,STEPControl_Reader,STEPControl_AsIs
from OCP.IFSelect import IFSelect_RetDone
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
K=Path(__file__).resolve().parents[3]
d=json.loads((K/'libs/review-c12-provenance.json').read_text());out=K/'libs/3dmodels/sailing_device_reference.3dshapes';report={}
for name,row in d.items():
    x1,y1,x2,y2=row['body'];h=row['height']
    sh=BRepPrimAPI_MakeBox(gp_Pnt(x1,-y2,0),x2-x1,y2-y1,h).Shape()
    w=STEPControl_Writer();w.Transfer(sh,STEPControl_AsIs);p=out/(name+'.step');assert w.Write(str(p))==IFSelect_RetDone
    r=STEPControl_Reader();assert r.ReadFile(str(p))==IFSelect_RetDone;r.TransferRoots();bb=Bnd_Box();BRepBndLib.Add_s(r.OneShape(),bb)
    a,b=bb.CornerMin(),bb.CornerMax();bounds=[a.X(),a.Y(),a.Z(),b.X(),b.Y(),b.Z()]
    assert all(abs(v-u)<1e-5 for v,u in zip(bounds,[x1,-y2,0,x2,-y1,h]))
    report[name]={'bounds':bounds,'limitation':'Nominal package envelope (ST maximum Z); no terminals, not assembly-fit proof.'}
(K/'support/reports/review-c12/models.json').write_text(json.dumps(report,indent=2)+'\n')
print('Four STEP envelopes roundtrip verified')
