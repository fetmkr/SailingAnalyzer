#!/usr/bin/env python3
"""Check exported connectivity and manufacturer-derived footprint invariants.

Run with KiCad's Python after exporting reports/netlist.xml from the schematic.
These checks do not establish RF performance, assembly compatibility or DRC pass.
"""
from pathlib import Path
from library_catalog import LIBRARY, SYMBOL_FILE, FOOTPRINT_DIR, MODEL_DIR, symbol_tree, footprint_paths, model_paths, library_preserved
from project_paths import current_path, relocation_preserved
import json, math, xml.etree.ElementTree as ET
import pcbnew as p

ROOT=Path(__file__).resolve().parents[2]
xml=ET.parse(ROOT/'support/reports/netlist.xml').getroot()
nets={};by_pin={}
for net in xml.findall('./nets/net'):
    name=net.get('name').lstrip('/');pins={(n.get('ref'),n.get('pin')) for n in net.findall('node')};nets[name]=pins
    for pin in pins:by_pin[pin]=name
checks=[]
def check(condition,label):
    if not condition:raise AssertionError(label)
    checks.append(label)
def pin(ref,num):return by_pin.get((ref,str(num)))
for num in [25,27,32]:check(pin('U1',num)=='+1V8_GNSS',f'U1.{num}: 1.8V standard supply')
for num in [1,4,7,9,21,31]:check(pin('U1',num)=='GND',f'U1.{num}: GND')
for num in [2,3,5,6,13,14,15,16,17,18,22,29,30]:
    name=pin('U1',num)
    check(name is None or (name.startswith('unconnected-') and len(nets[name])==1),f'U1.{num}: reserved/NC isolated')
for num in [19,20,26]:
    name=pin('U1',num)
    check(name is None or (name.startswith('unconnected-') and len(nets[name])==1),f'U1.{num}: intentionally unconnected')
for ref,a,b,d in [('U3','GNSS_TX_1V8','HOST_RX_3V3','+1V8_GNSS'),('U4','GNSS_RX_1V8','HOST_TX_3V3','GND'),('U5','GNSS_PPS_1V8','HOST_PPS_3V3','+1V8_GNSS')]:
    check([pin(ref,i) for i in [1,6,3,4,5,2]]==['+1V8_GNSS','+3V3',a,b,d,'GND'],f'{ref}: VCCA/VCCB, direction and signal mapping')
check([pin('J1',i) for i in range(1,7)]==['+3V3','GND','HOST_TX_3V3','HOST_RX_3V3','HOST_PPS_3V3','HOST_RESET_HIGH'],'Host header pin sequence')
check([pin('Q1',i) for i in [1,2,3]]==['HOST_RESET_HIGH','GND','GNSS_RESET_N'],'NMOS reset: gate/source/drain; no 3.3V on GNSS reset')
check(pin('AE1',1)==pin('R101',1)==pin('C101',1)=='RF_PATCH','Patch -> pi input')
check(pin('R101',2)==pin('C102',1)==pin('C103',1)=='RF_MATCH','Pi output -> DC-block input')
check(pin('C103',2)==pin('U1',8)=='RF_IN','DC-block output -> Telit RF_IN')
check(pin('C101',2)==pin('C102',2)=='GND','Pi shunt returns')
check(nets['+3V3'].isdisjoint({('U1',str(i)) for i in range(1,33)}),'No Telit pin directly connected to +3V3')

library=ROOT/'libs/sailing_device_reference.pretty'
fps={f.stem:p.FootprintLoad(str(library),f.stem) for f in footprint_paths('Sailing_GNSS')}
check(len(fps)==15 and all(f is not None for f in fps.values()),'All 15 local GNSS footprints parse in KiCad')
u=fps['Telit_SE868SY-D_LGA32_10.95x10.95mm_P1.0mm']
pads={int(v.GetNumber()):v for v in u.Pads()}
check(set(pads)==set(range(1,33)),'Telit has exactly pads 1..32')
def xy(pad):return tuple(round(v/1e6,5) for v in [pad.GetPosition().x,pad.GetPosition().y])
for num,expected in {1:(-4.7,-3.5),8:(-4.7,3.5),9:(-3.5,4.7),16:(3.5,4.7),17:(4.7,3.5),24:(4.7,-3.5),25:(3.5,-4.7),32:(-3.5,-4.7)}.items():check(xy(pads[num])==expected,f'Telit top-view corner pad {num} orientation')
for pad in pads.values():check(sorted([round(pad.GetSize().x/1e6,3),round(pad.GetSize().y/1e6,3)])==[.45,1.0],f'Telit pad {pad.GetNumber()}: 1.00 x 0.45mm')
aname='Taoglas_GVLB256.A_25x25mm_Pin1_Offset2.5mm'
for suffix,top,clearance in [('',1.2,.9),('_JLC_1.5mm_TopPad_CANDIDATE',1.5,.75)]:
    ap=list(fps[aname+suffix].Pads());check(len(ap)==2 and {x.GetNumber() for x in ap}=={'1'},'Antenna compound pad is ONE electrical pin '+suffix)
    through=next(x for x in ap if x.GetDrillSize().x);bottom=next(x for x in ap if not x.GetDrillSize().x)
    check(xy(through)==xy(bottom)==(0,2.5),'Antenna pin offset '+suffix)
    check(round(through.GetDrillSize().x/1e6,3)==1.0 and round(through.GetSize().x/1e6,3)==top and round(bottom.GetSize().x/1e6,3)==2.2,'Antenna drill/top/bottom copper sizes '+suffix)
    check(through.IsOnLayer(p.F_Cu) and through.IsOnLayer(p.In1_Cu) and bottom.IsOnLayer(p.B_Cu) and not bottom.IsOnLayer(p.F_Cu),'Antenna copper layer assignment '+suffix)
    check(not through.IsOnLayer(p.F_Paste) and not bottom.IsOnLayer(p.B_Paste),'Antenna has no stencil paste '+suffix)
    check(round(through.GetLocalClearance()/1e6,3)==clearance and round(bottom.GetLocalClearance()/1e6,3)==.65,'Antenna local copper clearances '+suffix)
    check(math.isclose(top+2*clearance,3.0) and math.isclose(2.2+2*.65,3.5),'Antenna top/inner and bottom ground exclusion diameters '+suffix)

board=p.LoadBoard(str(current_path('telit_gvlb256_reference.kicad_pcb')))
footprints=list(board.GetFootprints())
check(len(footprints)==36,'Board contains 36 physical footprints including test pads')
check(len(list(board.GetTracks()))==0,'Board explicitly unrouted')
for fp in footprints:
    ref=fp.GetReference()
    for pad in fp.Pads():
        schematic_net=pin(ref,pad.GetNumber())
        if schematic_net and not schematic_net.startswith('unconnected-'):
            check(pad.GetNetname().lstrip('/')==schematic_net,f'PCB {ref}.{pad.GetNumber()} matches exported schematic net')
report={'status':'PASS','checks':len(checks),'details':checks,'limitations':['Unrouted layout: not a fabrication-ready board.','Telit r17/latest EVK reference still requires authenticated access.','Manufacturer antenna top annulus0.10mm is below JLC advertised standard limits; alternate0.25mm candidate not RF-validated.','No 50-ohm geometry or antenna performance verified.']}
(ROOT/'support/reports/verification.json').write_text(json.dumps(report,indent=2)+'\n')
print(f'PASS: {len(checks)} connectivity, library geometry and PCB net checks.')
