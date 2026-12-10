#!/usr/bin/env python3
"""Initial UNROUTED evaluation board, using KiCad's bundled pcbnew Python.

Not an autorouter. This is a component-placement starting point with real net
assignments and schematic UUID links. It deliberately does not export Gerbers.
"""
if __name__ == '__main__':
    raise SystemExit('Historical one-time generator: current edited project is in sheets/ and tests/. Do not regenerate. See kicad/README.md.')

from pathlib import Path
import argparse, json, xml.etree.ElementTree as ET
import pcbnew as p

ROOT=Path(__file__).resolve().parents[2]
DATA=json.loads((ROOT/'support/scripts/design-data.json').read_text())
OUT=ROOT/(DATA['name']+'.kicad_pcb')
ap=argparse.ArgumentParser(); ap.add_argument('--overwrite-generated',action='store_true'); args=ap.parse_args()
if OUT.exists() and not args.overwrite_generated: ap.error('Board exists; do not overwrite manual routing/placement.')
mm=p.FromMM
def point(x,y):return p.VECTOR2I(mm(x),mm(y))
board=p.BOARD(); board.SetCopperLayerCount(4)
netobjs={}; pin_nets={}
netlist=ET.parse(ROOT/'support/reports/netlist.xml').getroot()
component_fields={c.get('ref'):{f.get('name'):f.text or '' for f in c.findall('./fields/field')} for c in netlist.findall('./components/comp')}
for net in netlist.findall('./nets/net'):
    name=net.get('name');ni=p.NETINFO_ITEM(board,name);board.Add(ni);netobjs[name.lstrip('/')]=ni
    for node in net.findall('node'):pin_nets[(node.get('ref'),node.get('pin'))]=name.lstrip('/')

# FRONT view coordinates. Only the ceramic antenna is on the front.
# 70mm is an evaluation ground-plane reference, NOT final product dimensions.
positions={
    'AE1':(135,135),'U1':(135,151),'U2':(111,124),
    'U3':(112,144),'U4':(112,151),'U5':(112,158),'Q1':(121,160),
    'J1':(105,130),'R101':(134,140),'C101':(138,139),'C102':(134,142),
    'C103':(130.5,142),'C1':(109,120),'C2':(115,120),'C3':(145,159),
    'C4':(131,159.5),'C5':(135,159.5),'C6':(139,159.5),
    'C7':(109,141),'C8':(115,141),'C9':(109,148),'C10':(115,148),
    'C11':(109,155),'C12':(115,155),'R1':(119,149),'R2':(119,143),
    'R3':(119,155),'R4':(125,162),
    'TP1':(119,120),'TP2':(123,120),'TP3':(125,166),'TP4':(118,137),
    'TP5':(121,137),'TP6':(124,137),'TP7':(148,147),'TP8':(148,151),
}
for comp in DATA['parts']:
    if not comp['on_board']:continue
    fp=p.FootprintLoad(str(ROOT/'libs/Sailing_GNSS.pretty'),comp['footprint'])
    if fp is None:raise RuntimeError('Cannot parse '+comp['footprint'])
    ref=comp['ref'];fp.SetReference(ref);fp.SetValue(comp['value'])
    fp.SetFPID(p.LIB_ID('Sailing_GNSS',comp['footprint']))
    for key,value in component_fields[ref].items():
        if key=='Footprint':continue
        fp.SetField(key,value)
        fp.GetField(key).SetVisible(False)
    path=p.KIID_PATH();path.push_back(p.KIID(DATA['sheet_uuid']));path.push_back(p.KIID(comp['uuid']));fp.SetPath(path)
    fp.SetPosition(point(*positions[ref]))
    board.Add(fp)
    if ref!='AE1':fp.Flip(fp.GetPosition(),p.FLIP_DIRECTION_TOP_BOTTOM)
    # Display values in fabrication layer only; reference marks remain on silk.
    fp.Value().SetVisible(False)
    fp.Reference().SetTextSize(point(.8,.8));fp.Reference().SetTextThickness(mm(.12))
    if ref=='U1':fp.Reference().SetPosition(point(135,151))
    if ref=='R101':fp.Reference().SetPosition(point(130.5,139.2))
    if comp['dnp']:fp.SetAttributes(fp.GetAttributes() | p.FP_DNP)
    if not comp['bom']:fp.SetAttributes(fp.GetAttributes() | p.FP_EXCLUDE_FROM_BOM | p.FP_EXCLUDE_FROM_POS_FILES)
    for pad in fp.Pads():
        net=pin_nets.get((ref,pad.GetNumber()))
        if net:pad.SetNet(netobjs[net])

for a,b in [((100,100),(170,100)),((170,100),(170,170)),((170,170),(100,170)),((100,170),(100,100))]:
    edge=p.PCB_SHAPE(board);edge.SetShape(p.SHAPE_T_SEGMENT);edge.SetStart(point(*a));edge.SetEnd(point(*b));edge.SetLayer(p.Edge_Cuts);edge.SetWidth(mm(.05));board.Add(edge)
for layer in [p.F_Cu,p.In1_Cu,p.In2_Cu,p.B_Cu]:
    zone=p.ZONE(board);zone.SetLayer(layer);zone.SetNet(netobjs['GND']);zone.SetLocalClearance(mm(.2));zone.SetThermalReliefGap(mm(.3));zone.SetThermalReliefSpokeWidth(mm(.3))
    poly=zone.Outline();poly.NewOutline()
    for x,y in [(100.5,100.5),(169.5,100.5),(169.5,169.5),(100.5,169.5)]:poly.Append(mm(x),mm(y))
    board.Add(zone)
for text,x,y in [('A0 DRAFT - UNROUTED / NOT FOR FABRICATION',135,107),('70 x 70mm antenna evaluation outline, not final enclosure',135,111),('RF width requires an agreed JLCPCB stackup',135,115)]:
    t=p.PCB_TEXT(board);t.SetText(text);t.SetPosition(point(x,y));t.SetLayer(p.Dwgs_User);t.SetTextSize(point(1,1));t.SetTextThickness(mm(.15));board.Add(t)
board.GetDesignSettings().SetAuxOrigin(point(100,170))
board.GetDesignSettings().SetGridOrigin(point(100,100))
p.SaveBoard(str(OUT),board)
loaded=p.LoadBoard(str(OUT))
assert len(list(loaded.GetFootprints()))==36
assert len(list(loaded.GetTracks()))==0
print('Saved UNROUTED 4-layer reference: 36 footprints, 0 tracks, unfilled GND zones.')

