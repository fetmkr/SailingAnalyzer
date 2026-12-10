#!/usr/bin/env python3
"""Rebuild the INITIAL reference design. Do not run over subsequent manual edits.

Only Python's standard library is used. Manufacturer-derived dimensions and pin
assignments are explicit below; see docs/design-notes.md and sources/manifest.json.
"""
if __name__ == '__main__':
    raise SystemExit('Historical one-time generator: current edited project is in sheets/ and tests/. Do not regenerate. See kicad/README.md.')

from pathlib import Path
import json, re, shutil, uuid, argparse

ROOT = Path(__file__).resolve().parents[2]
NAME = 'telit_gvlb256_reference'
LIB = 'Sailing_GNSS'
NS = uuid.UUID('e7df2352-3e90-4b3f-baf6-a3aa11d8bd88')
def uid(s): return str(uuid.uuid5(NS, s))
def q(s): return json.dumps(str(s), ensure_ascii=False)
def n(x): return f'{x:.5f}'.rstrip('0').rstrip('.') if x else '0'
def eff(size=1.27, hide=False, justify=''):
    return f'(effects (font (size {n(size)} {n(size)})){" (justify " + justify + ")" if justify else ""}{" hide" if hide else ""})'
def prop(key, value, x=0, y=0, hide=True,justify=''):
    return f'(property {q(key)} {q(value)} (at {n(x)} {n(y)} 0) {eff(hide=hide,justify=justify)})'
def line(x1,y1,x2,y2,width=.254):
    return f'(polyline (pts (xy {n(x1)} {n(y1)}) (xy {n(x2)} {n(y2)})) (stroke (width {width}) (type default)) (fill (type none)))'
def rect(x1,y1,x2,y2):
    return f'(rectangle (start {n(x1)} {n(y1)}) (end {n(x2)} {n(y2)}) (stroke (width .254) (type default)) (fill (type background)))'

symbols={}
def symbol(name, ref, pins, graphics, footprint='', ds='', desc='', manufacturer='', mpn='', lcsc='', bom=True, pin_names=True):
    # pins: number, name, type, x, y, angle, length
    body = f'(symbol {q(name)} (pin_names (offset .508){" hide" if not pin_names else ""}) (in_bom {"yes" if bom else "no"}) (on_board {"yes" if bom else "no"})\n'
    top=max(p[4] for p in pins)
    body += prop('Reference',ref,0,top+7.62,not bom)+'\n'+prop('Value',name,0,top+5.08,not bom)+'\n'
    body += '\n'.join(prop(k,v) for k,v in [('Footprint',f'{LIB}:{footprint}' if footprint else ''),('Datasheet',ds),('Description',desc),('Manufacturer',manufacturer),('MPN',mpn),('LCSC',lcsc)])
    body += f'\n(symbol {q(name+"_0_1")} {graphics})\n(symbol {q(name+"_1_1")}\n'
    for num,pname,typ,x,y,a,l in pins:
        body += f'(pin {typ} line (at {n(x)} {n(y)} {a}) (length {n(l)}) (name {q(pname)} {eff(1.016)}) (number {q(num)} {eff(1.016)}))\n'
    body += '))'
    symbols[name]={'s':body,'pins':{str(p[0]):p for p in pins},'ref':ref,'fp':footprint,'ds':ds,'manufacturer':manufacturer,'mpn':mpn,'lcsc':lcsc,'bom':bom}

def create_symbols():
    ps=[(25,'VDD18','power_in',-7.62,53.34,270,5.08),(27,'VDD18_STD','power_in',0,53.34,270,5.08),(32,'VDD18','power_in',7.62,53.34,270,5.08),
        (8,'RF_IN_L1_L5','passive',-22.86,40.64,0,5.08),(12,'~{RESET}','input',-22.86,33.02,0,5.08),
        (19,'HOST_SEL_0','input',-22.86,25.4,0,5.08),(20,'HOST_SEL_1','input',-22.86,17.78,0,5.08)]
    reserved=[2,3,5,6,13,14,15,16,17,18,22,29,30]
    for i,p in enumerate(reserved): ps.append((p,'NC' if p==13 else 'RFU','no_connect',-22.86,10.16-i*3.81,0,5.08))
    for p,s,t,y in [(10,'UART_TX','output',40.64),(11,'UART_RX','input',33.02),(28,'PPS','output',25.4),(23,'UART_CTS','input',17.78),(24,'UART_RTS','output',10.16),(26,'LNA_EN','output',2.54)]:
        ps.append((p,s,t,22.86,y,180,5.08))
    for p,x in zip([1,4,7,9,21,31],[-12.7,-7.62,-2.54,2.54,7.62,12.7]): ps.append((p,'GND','power_in',x,-53.34,90,5.08))
    symbol('SE868SY-D_Standard','U',ps,rect(-17.78,48.26,17.78,-48.26),'Telit_SE868SY-D_LGA32_10.95x10.95mm_P1.0mm','https://www.telit.com/se868sy-d-download-zone/','STANDARD 1.8V variant only; pin 5 RFU; verify latest r17 before fabrication. Pin table r5 pp11-13.','Telit Cinterion','SE868SYD160T001000','C52738900')
    symbol('TPS7A2018PDBVR','U',[(1,'IN','power_in',-10.16,5.08,0,5.08),(3,'EN','input',-10.16,0,0,5.08),(5,'OUT','power_out',10.16,5.08,180,5.08),(2,'GND','power_in',0,-10.16,90,5.08),(4,'NC','no_connect',10.16,-2.54,180,5.08)],rect(-5.08,7.62,5.08,-5.08),'TI_DBV0005A_SOT-23-5_ManufacturerLand','https://www.ti.com/lit/ds/symlink/tps7a20.pdf','1.8V fixed, 300mA low noise LDO, DBV pinout.','Texas Instruments','TPS7A2018PDBVR')
    symbol('SN74AXC1T45DCKR','U',[(1,'VCCA','power_in',-5.08,12.7,270,5.08),(6,'VCCB','power_in',5.08,12.7,270,5.08),(3,'A','bidirectional',-12.7,2.54,0,5.08),(4,'B','bidirectional',12.7,2.54,180,5.08),(5,'DIR','input',-12.7,-2.54,0,5.08),(2,'GND','power_in',0,-12.7,90,5.08)],rect(-7.62,7.62,7.62,-7.62),'TI_DCK0006A_SC-70-6_ManufacturerLand','https://www.ti.com/lit/ds/symlink/sn74axc1t45.pdf','DIR referenced to VCCA: high A to B, low B to A.','Texas Instruments','SN74AXC1T45DCKR')
    antenna=line(0,0,0,5.08)+line(-3.81,8.89,0,5.08)+line(3.81,8.89,0,5.08)+line(-3.81,8.89,3.81,8.89)
    symbol('GVLB256.A','AE',[(1,'RF','passive',0,-5.08,90,5.08)],antenna,'Taoglas_GVLB256.A_25x25mm_Pin1_Offset2.5mm','https://www.taoglas.com/datasheets/GVLB256.A.pdf','Passive L1/L5 single-feed patch; 70x70mm reference ground; no DC antenna bias.','Taoglas','GVLB256.A')
    for axis in ['V','H']:
        if axis=='V':
            pins=[(1,'~','passive',0,3.81,270,2.794),(2,'~','passive',0,-3.81,90,2.794)]
            g=line(-2.54,1.016,2.54,1.016)+line(-2.54,-1.016,2.54,-1.016)
            rp=[(1,'~','passive',0,5.08,270,2.54),(2,'~','passive',0,-5.08,90,2.54)]
            rg=rect(-1.016,2.54,1.016,-2.54)
        else:
            pins=[(1,'~','passive',-3.81,0,0,2.794),(2,'~','passive',3.81,0,180,2.794)]
            g=line(-1.016,-2.54,-1.016,2.54)+line(1.016,-2.54,1.016,2.54)
            rp=[(1,'~','passive',-5.08,0,0,2.54),(2,'~','passive',5.08,0,180,2.54)]
            rg=rect(-2.54,1.016,2.54,-1.016)
        symbol('C_'+axis,'C',pins,g,'C_0402_1005Metric',desc='Generic capacitor; select exact MPN and voltage/DC-bias rating before assembly.',pin_names=False)
        symbol('R_'+axis,'R',rp,rg,'R_0402_1005Metric',desc='Generic resistor; select exact MPN before assembly.',pin_names=False)
    # Conventional NMOS graphic, G=1 S=2 D=3. Internal diode omitted from drawing.
    g=line(-2.54,2.54,-2.54,-2.54)+line(-1.27,2.54,-1.27,-2.54)+line(-1.27,2.54,2.54,2.54)+line(2.54,2.54,2.54,5.08)+line(-1.27,-2.54,2.54,-2.54)+line(2.54,-2.54,2.54,-5.08)
    g+=line(1.27,0,-1.27,0)+line(-1.27,0,0,1.016)+line(-1.27,0,0,-1.016)+line(1.27,0,1.27,-2.54)
    symbol('2N7002','Q',[(1,'G','input',-7.62,0,0,5.08),(2,'S','passive',2.54,-7.62,90,2.54),(3,'D','passive',2.54,7.62,270,2.54)],g,'Nexperia_SOT23_2N7002_Reflow','https://assets.nexperia.com/documents/data-sheet/2N7002.pdf','Open-drain reset level interface; gate high asserts reset.','Nexperia','2N7002,215')
    symbol('Host_3V3_1x06','J',[(i,str(i),'passive',-7.62,7.62-(i-1)*3.81,0,5.08) for i in range(1,7)],rect(-2.54,10.16,2.54,-13.97),'PinHeader_1x06_P2.54mm_Vertical',desc='Bench header, pin 1 3.3V; NOT battery or USB 5V.')
    symbol('TestPoint','TP',[(1,'~','passive',0,-3.81,90,3.81)],'(circle (center 0 1.27) (radius 1.27) (stroke (width .254) (type default)) (fill (type none)))','TestPoint_Pad_D1.0mm',desc='1mm bare copper test pad',bom=False,pin_names=False)
    # Test points still belong on the PCB, but are not purchased components.
    symbols['TestPoint']['s']=symbols['TestPoint']['s'].replace('(on_board no)','(on_board yes)')
    symbol('PWR_FLAG',' #FLG'.strip(),[(1,'pwr','power_out',0,0,90,0)],line(-1.27,1.27,1.27,1.27)+line(0,0,0,1.27),bom=False,pin_names=False)

def fp_header(name, desc, attr='smd'):
    return f'(footprint {q(name)} (version 20241229) (generator "pcbnew") (layer "F.Cu") (descr {q(desc)}) (attr {attr})\n(property "Reference" "REF**" (at 0 -8 0) (layer "F.SilkS") {eff(1)})\n(property "Value" {q(name)} (at 0 8 0) (layer "F.Fab") {eff(.8)})\n'
def fp_rect(x1,y1,x2,y2,layer,width=.1):
    return f'(fp_rect (start {n(x1)} {n(y1)}) (end {n(x2)} {n(y2)}) (stroke (width {width}) (type solid)) (fill none) (layer {q(layer)}))\n'

def create_footprints(support=None):
    out=ROOT/'libs'/f'{LIB}.pretty'
    # Later manufacturer audit: create missing dedicated lands only. Keep any
    # existing local edits; this still is not permission to rebuild the circuit.
    from build_manufacturer_lands import SPECS, build
    for name, specification in SPECS.items():
        local=out/(name+'.kicad_mod')
        if not local.exists():local.write_text(build(name,specification))
    files=['Package_TO_SOT_SMD.pretty/SOT-23-5.kicad_mod','Package_TO_SOT_SMD.pretty/SOT-363_SC-70-6.kicad_mod','Package_TO_SOT_SMD.pretty/SOT-23.kicad_mod','Capacitor_SMD.pretty/C_0402_1005Metric.kicad_mod','Capacitor_SMD.pretty/C_0603_1608Metric.kicad_mod','Capacitor_SMD.pretty/C_0805_2012Metric.kicad_mod','Resistor_SMD.pretty/R_0402_1005Metric.kicad_mod','Connector_PinHeader_2.54mm.pretty/PinHeader_1x06_P2.54mm_Vertical.kicad_mod','TestPoint.pretty/TestPoint_Pad_D1.0mm.kicad_mod']
    for f in files:
        local=out/Path(f).name
        if local.exists():
            # The project copy is authoritative; do not overwrite local edits
            # with the library installed on this particular workstation.
            continue
        if support is None:
            raise FileNotFoundError(f'Missing project-local footprint: {local}. Restore it or explicitly import with --kicad-share PATH.')
        # Keep upstream footprint geometry; omit unresolved global 3D paths.
        s=(support/'footprints'/f).read_text()
        pos=s.find('\n\t(model ')
        if pos>=0: s=s[:pos]+'\n)\n'
        (out/Path(f).name).write_text(s)
    name='Telit_SE868SY-D_LGA32_10.95x10.95mm_P1.0mm'
    s=fp_header(name,'Telit r5 p29: 32 NSMD pads 1.00x0.45, 1mm pitch, 10.4mm outer pad span; top-view pin 1 upper left. Verify r17 before fab.')
    s+=fp_rect(-5.475,-5.475,5.475,5.475,'F.Fab')+fp_rect(-7.5,-7.5,7.5,7.5,'F.CrtYd',.05)
    s+=fp_rect(-5.65,-5.65,5.65,5.65,'F.SilkS',.12)
    s+='(fp_circle (center -6.1 -3.5) (end -5.85 -3.5) (stroke (width .12) (type solid)) (fill solid) (layer "F.SilkS"))\n'
    for i in range(8):
        # Row outer length 7.45 = 7*1.00 + 0.45; normal center = (10.4-1)/2.
        for num,x,y,sx,sy in [(1+i,-4.7,-3.5+i,1,.45),(9+i,-3.5+i,4.7,.45,1),(17+i,4.7,3.5-i,1,.45),(25+i,3.5-i,-4.7,.45,1)]:
            s+=f'(pad "{num}" smd rect (at {n(x)} {n(y)}) (size {sx} {sy}) (layers "F.Cu" "F.Paste" "F.Mask") (solder_mask_margin .05))\n'
    (out/(name+'.kicad_mod')).write_text(s+')\n')
    name='Taoglas_GVLB256.A_25x25mm_Pin1_Offset2.5mm'
    s=fp_header(name,'GVLB256.A revC pp6,9-11. Body center origin. RF pin x=0,y=+2.5 top view. PTH drill1.0, top/inner pad1.2, bottom pad2.2. GND clearance diameters3.0/3.5.','through_hole')
    s+=fp_rect(-12.5,-12.5,12.5,12.5,'F.Fab')+fp_rect(-12.9,-12.9,12.9,12.9,'F.CrtYd',.05)+fp_rect(-12.7,-12.7,12.7,12.7,'F.SilkS',.12)
    s+=fp_rect(-9,-9,9,9,'F.Fab')
    # Two coincident pads on ONE electrical pin implement asymmetric layer copper.
    # F/inner copper diameter 1.2; B copper diameter 2.2. No solder paste.
    s+='(pad "1" thru_hole circle (at 0 2.5) (size 1.2 1.2) (drill 1) (layers "*.Cu" "F.Mask") (clearance .9) (solder_mask_margin .05))\n'
    s+='(pad "1" smd circle (at 0 2.5) (size 2.2 2.2) (layers "B.Cu" "B.Mask") (clearance .65) (solder_mask_margin .05))\n'
    for d,layer in [(3,'Dwgs.User'),(3.5,'Cmts.User')]:
        s+=f'(fp_circle (center 0 2.5) (end {d/2} 2.5) (stroke (width .05) (type solid)) (fill none) (layer "{layer}"))\n'
    s+='(fp_text user "F/inner GND gap dia3.0; B dia3.5" (at 0 14.5) (layer "Cmts.User") (effects (font (size .8 .8) (thickness .12))))\n'
    (out/(name+'.kicad_mod')).write_text(s+')\n')
    jlc_name=name+'_JLC_1.5mm_TopPad_CANDIDATE'
    candidate=s.replace(q(name),q(jlc_name)).replace('(size 1.2 1.2) (drill 1)','(size 1.5 1.5) (drill 1)').replace('(clearance .9)','(clearance .75)')
    candidate=candidate.replace('GVLB256.A revC pp6,9-11.', 'UNVALIDATED JLC DFM CANDIDATE: top/inner pad enlarged to1.5mm, annulus0.25mm. RF tuning required. Based on GVLB256.A revC pp6,9-11.').replace('top/inner pad1.2','top/inner pad1.5')
    (out/(jlc_name+'.kicad_mod')).write_text(candidate+')\n')
    (ROOT/'libs/upstream-footprints.json').write_text(json.dumps({'source':'KiCad 10.0.1 bundled official footprint libraries','license':'CC-BY-SA-4.0 with KiCad libraries exception','files':files,'modification':'Removed global 3D model paths; copper and pads unchanged.'},indent=2)+'\n')

parts=[]; items=[]; pin_connections={}
def wire(x1,y1,x2,y2,key):
    items.append(f'(wire (pts (xy {n(x1)} {n(y1)}) (xy {n(x2)} {n(y2)})) (stroke (width 0) (type default)) (uuid {uid("wire"+key)}))')
def label(net,x,y,key,angle=0,justify='left bottom'):
    items.append(f'(label {q(net)} (at {n(x)} {n(y)} {angle}) {eff(1.016,justify=justify)} (uuid {uid("label"+key)}))')
def text_at(txt,x,y,size=1.27):
    items.append(f'(text {q(txt)} (at {n(x)} {n(y)} 0) {eff(size,justify="left")} (uuid {uid("text"+txt)}))')
def part(name,ref,x,y,nets,value=None,fp=None,dnp=False,note='',field_offset=(0,-5.08),autoconnect=True):
    sy=symbols[name]; ident=uid('part'+ref); val=value or name; foot=fp or sy['fp']; nonboard=name=='PWR_FLAG'
    body=f'(symbol (lib_id {q(LIB+":"+name)}) (at {n(x)} {n(y)} 0) (unit 1) (in_bom {"yes" if sy["bom"] else "no"}) (on_board {"no" if nonboard else "yes"}) (dnp {"yes" if dnp else "no"}) (uuid {ident})\n'
    px,py=field_offset
    justify=('left' if px>0 else 'right') if name in ['C_V','R_V'] else ''
    body+=prop('Reference',ref,x+px,y+py,nonboard,justify)+'\n'+prop('Value',val,x+px,y+py+2.54,nonboard,justify)+'\n'
    for k,v in [('Footprint',LIB+':'+foot if foot else ''),('Datasheet',sy['ds']),('Manufacturer',sy['manufacturer']),('MPN',sy['mpn']),('LCSC',sy['lcsc']),('DesignNote',note)]: body+=prop(k,v,x,y)+'\n'
    for num in sy['pins']: body+=f'(pin {q(num)} (uuid {uid(ref+"pin"+num)}))\n'
    body+=f'(instances (project {q(NAME)} (path "/{uid("sheet")}" (reference {q(ref)}) (unit 1))))\n)'
    items.append(body)
    for num,p in sy['pins'].items():
        _,_,_,dx,dy,a,_=p; xx=x+dx; yy=y-dy; net=nets.get(int(num))
        pin_connections[ref+'.'+num]=net
        if not autoconnect: continue
        if net is None:
            items.append(f'(no_connect (at {n(xx)} {n(yy)}) (uuid {uid("nc"+ref+num)}))')
        else:
            vx,vy={0:(-5.08,0),180:(5.08,0),90:(0,5.08),270:(0,-5.08)}[a]
            if nonboard: vx,vy=0,2.54
            wire(xx,yy,xx+vx,yy+vy,ref+num)
            label(net,xx+vx,yy+vy,ref+num,angle=90 if a==270 and ref=='U1' else 0,justify='right bottom' if a==0 else 'left bottom')
    parts.append({'ref':ref,'symbol':name,'uuid':ident,'value':val,'footprint':foot,'dnp':dnp,'bom':sy['bom'],'on_board':not nonboard,'nets':nets,'note':note,'mpn':sy['mpn'],'lcsc':sy['lcsc']})

def create_schematic():
    text_at('01  CLEAN 1.8V SUPPLY / STANDARD MODULE ONLY',15.24,20.32,1.778)
    part('TPS7A2018PDBVR','U2',60.96,48.26,{1:'+3V3',2:'GND',3:'+3V3',5:'+1V8_GNSS'},field_offset=(0,-15.24))
    part('C_V','C1',22.86,53.34,{1:'+3V3',2:'GND'},'2.2uF / 10V X7R',fp='C_0603_1608Metric',field_offset=(10.16,0))
    part('C_V','C2',99.06,53.34,{1:'+1V8_GNSS',2:'GND'},'2.2uF / 10V X7R',fp='C_0603_1608Metric',field_offset=(13.97,0))
    text_at('3.3V regulated input. EN tied high. No battery/USB 5V input.\nC2: >=1uF effective at bias; C3 provides local module bulk.',15.24,78.74,1.27)
    text_at('02  PASSIVE L1/L5 ANTENNA / 50 OHM RF',15.24,104.14,1.778)
    part('GVLB256.A','AE1',25.4,123.19,{1:'RF_PATCH'},field_offset=(0,-15.24),autoconnect=False)
    part('R_H','R101',71.12,135.89,{1:'RF_PATCH',2:'RF_MATCH'},'0R / tune',note='Pi series element: initial 0 ohm; tune in final enclosure.',field_offset=(0,-7.62),autoconnect=False)
    part('C_H','C103',127,135.89,{1:'RF_MATCH',2:'RF_IN'},'27pF C0G',note='Telit r5 p24 passive reference DC block; verify RF part SRF.',field_offset=(0,-7.62),autoconnect=False)
    part('C_V','C101',48.26,153.67,{1:'RF_PATCH',2:'GND'},'DNP / tune',dnp=True,field_offset=(-10.16,0),autoconnect=False)
    part('C_V','C102',96.52,153.67,{1:'RF_MATCH',2:'GND'},'DNP / tune',dnp=True,field_offset=(12.7,0),autoconnect=False)
    for i,coords in enumerate([(25.4,128.27,25.4,135.89),(25.4,135.89,48.26,135.89),(48.26,135.89,66.04,135.89),(76.2,135.89,96.52,135.89),(96.52,135.89,123.19,135.89),(130.81,135.89,144.78,135.89)]):wire(*coords,'rf'+str(i))
    for x in [48.26,96.52]:
        wire(x,135.89,x,149.86,'rfshunt'+str(x));wire(x,157.48,x,162.56,'rfground'+str(x));label('GND',x,162.56,'rfground'+str(x))
        items.append(f'(junction (at {x} 135.89) (diameter 0) (color 0 0 0 0) (uuid {uid("rfjunction"+str(x))}))')
    label('RF_PATCH',25.4,135.89,'rfpatch');label('RF_MATCH',96.52,135.89,'rfmatch');label('RF_IN',144.78,135.89,'rfout')
    text_at('Initial fit: R101=0R, C101/C102 absent, C103=27pF.\nNo antenna DC bias. No external LNA in this baseline.\n70 x 70mm reference GND; keep RF short on bottom layer.\nFinal impedance/match depends on PCB stackup and enclosure.',15.24,179.07)
    text_at('03  TELIT SE868SY-D / UART MODE',157.48,20.32,1.778)
    mn={25:'+1V8_GNSS',27:'+1V8_GNSS',32:'+1V8_GNSS',8:'RF_IN',12:'GNSS_RESET_N',10:'GNSS_TX_1V8',11:'GNSS_RX_1V8',28:'GNSS_PPS_1V8',23:'GNSS_CTS_1V8',24:'GNSS_RTS_1V8'}
    mn.update({p:'GND' for p in [1,4,7,9,21,31]})
    part('SE868SY-D_Standard','U1',198.12,101.6,mn,field_offset=(0,-7.62),note='r5 reference; latest r17 must be checked. UART flow control disabled for baseline. RFU must remain NC.')
    text_at('Pins 19/20: internal 47k pull-down selects UART.\nPin 12: internal 10k pull-up to 1.8V.\nPin 5 RFU: STANDARD module only.\nCTS/RTS test pads are 1.8V, not host 3.3V.',157.48,175.26)
    text_at('04  1.8V <-> 3.3V UART + PPS',279.4,20.32,1.778)
    for ref,y,a,b,dr,caption in [('U3',50.8,'GNSS_TX_1V8','HOST_RX_3V3','+1V8_GNSS','TX: GNSS -> HOST'),('U4',104.14,'GNSS_RX_1V8','HOST_TX_3V3','GND','RX: HOST -> GNSS'),('U5',157.48,'GNSS_PPS_1V8','HOST_PPS_3V3','+1V8_GNSS','PPS: GNSS -> HOST')]:
        part('SN74AXC1T45DCKR',ref,320.04,y,{1:'+1V8_GNSS',6:'+3V3',3:a,4:b,5:dr,2:'GND'},field_offset=(0,-25.4))
        text_at(caption,279.4,y+21.59)
    text_at('05  HOST / RESET / DEFAULT INPUT STATES',15.24,205.74,1.778)
    part('Host_3V3_1x06','J1',55.88,237.49,{1:'+3V3',2:'GND',3:'HOST_TX_3V3',4:'HOST_RX_3V3',5:'HOST_PPS_3V3',6:'HOST_RESET_HIGH'},field_offset=(0,-17.78))
    part('2N7002','Q1',106.68,236.22,{1:'HOST_RESET_HIGH',2:'GND',3:'GNSS_RESET_N'},field_offset=(12.7,-5.08))
    part('R_V','R4',144.78,236.22,{1:'HOST_RESET_HIGH',2:'GND'},'100k',field_offset=(7.62,0))
    text_at('HOST_RESET_HIGH=1 asserts reset.\nDo not connect a 3.3V push-pull GPIO directly to nRESET.',15.24,264.16)
    for ref,x,y,up,down in [('R1',182.88,226.06,'+3V3','HOST_TX_3V3'),('R2',223.52,226.06,'+1V8_GNSS','GNSS_TX_1V8'),('R3',264.16,226.06,'GNSS_PPS_1V8','GND')]:
        part('R_V',ref,x,y,{1:up,2:down},'100k',field_offset=(7.62,-1.27))
    text_at('06  DECOUPLING / TEST ACCESS',279.4,205.74,1.778)
    # Separate compact capacitor bank beneath module and translators.
    capdefs=[('C3',175.26,260.35,'+1V8_GNSS','10uF / 10V X7R','C_0805_2012Metric')]
    for i,x in zip(range(4,7),[215.9,238.76,261.62]): capdefs.append((f'C{i}',x,260.35,'+1V8_GNSS','100nF','C_0402_1005Metric'))
    for i,x,y,net in [(7,294.64,218.44,'+1V8_GNSS'),(8,317.5,218.44,'+3V3'),(9,340.36,218.44,'+1V8_GNSS'),(10,363.22,218.44,'+3V3'),(11,294.64,241.3,'+1V8_GNSS'),(12,317.5,241.3,'+3V3')]: capdefs.append((f'C{i}',x,y,net,'100nF','C_0402_1005Metric'))
    for ref,x,y,net,val,foot in capdefs: part('C_V',ref,x,y,{1:net,2:'GND'},val,fp=foot,field_offset=(7.62,0))
    for ref,x,y,net in [('TP1',378.46,35.56,'+1V8_GNSS'),('TP2',396.24,35.56,'GND'),('TP3',378.46,76.2,'GNSS_RESET_N'),('TP4',378.46,111.76,'GNSS_TX_1V8'),('TP5',378.46,147.32,'GNSS_RX_1V8'),('TP6',378.46,182.88,'GNSS_PPS_1V8'),('TP7',350.52,238.76,'GNSS_CTS_1V8'),('TP8',383.54,238.76,'GNSS_RTS_1V8')]:
        part('TestPoint',ref,x,y,{1:net},value='TP',field_offset=(0,-5.08))
    part('PWR_FLAG','#FLG01',20.32,33.02,{1:'+3V3'})
    part('PWR_FLAG','#FLG02',121.92,66.04,{1:'GND'})
    text_at('DRAFT A0 - electrical starter, not a released PCB. See docs/design-notes.md.',15.24,279.4,1.524)
    cache='\n'.join(v['s'].replace('(symbol '+q(k),'(symbol '+q(LIB+':'+k),1) for k,v in symbols.items())
    s=f'(kicad_sch (version 20250114) (generator "eeschema") (uuid {uid("sheet")}) (paper "A3")\n(title_block (title "SE868SY-D + GVLB256.A reference design") (date "2026-11-30") (rev "A0 DRAFT") (company "Sailing Analyzer") (comment 1 "STANDARD 1.8V module / passive antenna / verify r17 before fabrication"))\n(lib_symbols {cache})\n'+'\n'.join(items)+f'\n(sheet_instances (path "/" (page "1")))\n)\n'
    (ROOT/(NAME+'.kicad_sch')).write_text(s)
    (ROOT/'support/scripts/design-data.json').write_text(json.dumps({'name':NAME,'sheet_uuid':uid('sheet'),'parts':parts},indent=2)+'\n')

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--overwrite-generated',action='store_true');ap.add_argument('--kicad-share',type=Path,default=None,help='Explicit import source for missing standard footprints; existing local copies are kept.');args=ap.parse_args()
    if (ROOT/(NAME+'.kicad_sch')).exists() and not args.overwrite_generated: ap.error('Starter already exists. This generator overwrites the draft; preserve GUI edits first.')
    create_symbols();create_footprints(args.kicad_share);create_schematic()
    (ROOT/'libs/symbols/Sailing_GNSS.kicad_sym').write_text('(kicad_symbol_lib (version 20231120) (generator "kicad_symbol_editor")\n'+'\n'.join(v['s'] for v in symbols.values())+'\n)\n')
    (ROOT/'sym-lib-table').write_text('(sym_lib_table (version 7) (lib (name "Sailing_GNSS") (type "KiCad") (uri "${KIPRJMOD}/libs/symbols/Sailing_GNSS.kicad_sym") (options "") (descr "Project local GNSS reference symbols")))\n')
    (ROOT/'fp-lib-table').write_text('(fp_lib_table (version 7) (lib (name "Sailing_GNSS") (type "KiCad") (uri "${KIPRJMOD}/libs/Sailing_GNSS.pretty") (options "") (descr "Project local footprints")))\n')
    if not (ROOT/(NAME+'.kicad_pro')).exists():
        (ROOT/(NAME+'.kicad_pro')).write_text(json.dumps({'meta':{'filename':NAME+'.kicad_pro','version':1},'text_variables':{'DESIGN_STATUS':'A0_REFERENCE_NOT_FOR_FABRICATION'},'net_settings':{'classes':[{'name':'Default','clearance':.2,'track_width':.25,'via_diameter':.6,'via_drill':.3,'diff_pair_width':.2,'diff_pair_gap':.25,'diff_pair_via_gap':.25}],'meta':{'version':3}}},indent=2)+'\n')
    print(f'Created {len(symbols)} symbols, 12 footprints and {len(parts)} schematic instances in {ROOT}')

if __name__=='__main__':main()
