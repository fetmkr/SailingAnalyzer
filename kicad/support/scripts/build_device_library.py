#!/usr/bin/env python3
"""Generate ONLY Sailing_Device assets and the separate library review sheet.

Never touches the original Telit schematic/PCB. After manual edits, use a copy.
Dimensions are manufacturer-derived; see docs/selected-parts-library.md.
"""
if __name__ == '__main__':
    raise SystemExit('Historical one-time generator: current edited project is in sheets/ and tests/. Do not regenerate. See kicad/README.md.')

from pathlib import Path
import argparse, json, uuid, re

ROOT = Path(__file__).resolve().parents[2]
LIB = 'Sailing_Device'
NS = uuid.UUID('64aa52b9-0867-4435-aa39-7d6c8fd68414')
def uid(s): return str(uuid.uuid5(NS, s))
def q(s): return json.dumps(str(s), ensure_ascii=False)
def n(x): return f'{x:.6f}'.rstrip('0').rstrip('.') if x else '0'
def effects(size=1.27, hide=False, thickness=None):
    stroke=f' (thickness {n(thickness)})' if thickness is not None else ''
    return f'(effects (font (size {n(size)} {n(size)}){stroke}){" hide" if hide else ""})'
def prop(k,v,x=0,y=0,hide=True):
    return f'(property {q(k)} {q(v)} (at {n(x)} {n(y)} 0) {effects(hide=hide)})'

BNO_DS='https://www.ceva-ip.com/wp-content/uploads/BNO080_085-Datasheet.pdf'
RAK_DS='https://docs.rakwireless.com/product-categories/wisduo/rak3112-module/datasheet/'
PAM_DS='https://www.diodes.com/_files/datasheets/PAM8904E.pdf'
BUZZ_DS='https://mspindy.com/spec-sheets/PT-2040PQ.pdf'
symbols={}; footprints={}

def symbol(name,ref,pins,fp,ds,desc,mpn='',manufacturer='',extra=None):
    """pins: (number, name, type, side); endpoint grid is exactly 2.54 mm."""
    groups={side:[p for p in pins if p[3]==side and p[2]!='no_connect'] for side in ['L','R','T','B']}
    h=max(4, max(len(groups['L']),len(groups['R']))+1)*2.54/2
    # Round to full pin grid, including when a side has an even pin count.
    h=(int(h/2.54)+1)*2.54
    w=17.78 if len(pins)>20 else 12.7
    positioned=[]
    for side,ps in groups.items():
        for i,(num,pname,typ,_) in enumerate(ps):
            if side in ['L','R']:
                x=(-1 if side=='L' else 1)*(w+2.54);y=h-2.54*(i+1);a=0 if side=='L' else 180
            else:
                x=(i-len(ps)//2)*2.54;y=(1 if side=='T' else -1)*(h+2.54);a=270 if side=='T' else 90
            positioned.append((str(num),pname,typ,x,y,a))
    nc=[p for p in pins if p[2]=='no_connect']
    positioned += [(str(num),pname,typ,-w+5.08+(i%10)*2.54,-(i//10)*2.54,0)
                   for i,(num,pname,typ,_) in enumerate(nc)]
    # S4.3/S4.6: separate hidden NC terminals inside the body, never stacked.
    filters=fp.replace('-','?').replace('_','?')+'*' if fp else ''
    if name=='BNO086':filters='CEVA?BNO086?LGA*5.2x3.8mm?P0.5mm*'
    desc=desc.replace(name+'; ','').replace(name+', ','').replace(name+' bare chip; ','Bare chip; ')
    s=f'(symbol {q(name)} (pin_names (offset 0.508)) (in_bom yes) (on_board yes)\n'
    s+=prop('Reference',ref,0,h+7.62,False)+prop('Value',name,0,h+5.08,False)
    for k,v in [('Footprint',f'{LIB}:{fp}' if fp else ''),('Datasheet',ds or '~'),('Description',desc),('Manufacturer',manufacturer),('MPN',mpn),('ki_keywords','sailing '+name),('ki_fp_filters',filters),*(extra or {}).items()]:s+=prop(k,v)
    s+=f'(symbol {q(name+"_0_1")} (rectangle (start {-w} {h}) (end {w} {-h}) (stroke (width 0.254) (type default)) (fill (type background))))'
    s+=f'(symbol {q(name+"_1_1")}'
    for num,pname,typ,x,y,a in positioned:
        alternates=''
        if name=='BNO086' and num in ['19','20']:
            if num=='19':pname='H_SCL';other=[('SCK','input'),('RX','input')]
            else:pname='H_SDA';other=[('H_MISO','output'),('TX','output')]
            alternates=''.join(f'(alternate {q(pn)} {pt} line)' for pn,pt in other)
        s+=f'(pin {typ} line (at {n(x)} {n(y)} {a}) (length 2.54){" hide" if typ=="no_connect" else ""} (name {q(pname)} {effects()}) (number {q(num)} {effects()}){alternates})'
    s+='))'
    symbols[name]={'text':s,'pins':positioned,'footprint':fp,'reference':ref,'height':h,'description':desc}

def create_symbols():
    bno=[(3,'VDD','power_in','T'),(28,'VDDIO','power_in','T'),(2,'GND','power_in','B'),(25,'GND','power_in','B')]
    for num,name,typ,side in [(4,'~{BOOTN}','input','L'),(5,'PS1','input','L'),(6,'PS0/WAKE','input','L'),(10,'CLKSEL0','input','L'),(11,'~{NRST}','input','L'),(27,'XIN32','input','L'),(26,'XOUT32/CLKSEL1','bidirectional','L'),(9,'CAP','passive','L'),(14,'~{H_INTN}','output','R'),(17,'SA0/H_MOSI','input','R'),(18,'~{H_CSN}','input','R'),(19,'H_SCL/SCK/RX','bidirectional','R'),(20,'H_SDA/H_MISO/TX','bidirectional','R'),(15,'ENV_SCL','bidirectional','R'),(16,'ENV_SDA','bidirectional','R')]:bno.append((num,name,typ,side))
    bno += [(p,'RESV_NC','no_connect','L') for p in [1,7,8,12,13,21,22,23,24]]
    symbol('BNO086','U',bno,'CEVA_BNO086_LGA-28_5.2x3.8mm_P0.5mm',BNO_DS,'BNO086 bare chip; CEVA 1000-3927 v1.17 pp10,53-54; no breakout board. XOUT32 is multiplexed clock-select/output.','BNO086','CEVA / Bosch Sensortec')
    raknames={1:'NC',2:'USB_D-',3:'USB_D+',4:'GPIO33',5:'GPIO34',6:'GPIO44',7:'GPIO43',8:'GPIO35',9:'GPIO36',10:'GPIO37',11:'GPIO38',12:'GPIO39',13:'GPIO40',14:'GND',15:'RF_WIFI',16:'GND',17:'RESET',18:'GPIO41',19:'GPIO42',20:'VDD',21:'VDD',22:'GND',23:'GPIO45',24:'GPIO0/BOOT',25:'GPIO46',26:'GPIO1',27:'GPIO2',28:'GPIO9',29:'NC_GPIO4',30:'GPIO10',31:'GPIO11',32:'GPIO12',33:'GPIO13',34:'GPIO14',35:'GND',36:'GND',37:'RF_LORA',38:'GND',39:'GPIO18',40:'GPIO17',41:'GPIO21',42:'GND',43:'NC',44:'NC'}
    for antenna in ['RF','IPEX']:
        # Official RAK3112: 16MB Flash + 8MB PSRAM. No verified 8MB Flash SKU.
        for mem in [16]:
            ps=[]
            for num,name in raknames.items():
                typ='bidirectional';side='R'
                if name=='VDD':typ='power_in';side='T'
                elif name=='GND':typ='power_in';side='B'
                elif num in [1,29,43,44] or (mem==16 and num in [4,5,8,9,10]) or (antenna=='IPEX' and num in [15,37]):typ='no_connect';side='L';name='NC' if name=='NC' else name+'/NC'
                elif num in [15,37]:typ='passive';side='L'
                elif num==17:typ='input';side='L';name='~{RESET}'
                ps.append((num,name,typ,side))
            symbol(f'RAK3112_{antenna}_{mem}MB','U',ps,f'RAKwireless_RAK3112_{antenna}_15x23mm',RAK_DS,f'RAK3112 module, {antenna} antenna connection, {mem}MB Flash and 8MB PSRAM. Verify ordered suffix and RF region; GPIO4 and GPIO33..37 unavailable.','', 'RAKwireless',{'Variant':f'{antenna}; {mem}MB Flash; 8MB PSRAM','Selection':'Antenna option, not an order MPN'})
    ps=[(12,'VIN','power_in','L'),(1,'EN1','input','L'),(2,'EN2','input','L'),(3,'DIN','input','L'),(4,'CN1','passive','L'),(9,'CP1','passive','L'),(8,'CN2','passive','L'),(11,'CP2','passive','L'),(5,'GND','power_in','B'),(10,'VOUT','power_out','R'),(6,'VO2','output','R'),(7,'VO1','output','R'),(13,'EP_VERIFY','passive','R')]
    symbol('PAM8904EGPR','U',ps,'Diodes_W-QFN2020-12_Type-US_2x2mm_P0.4mm',PAM_DS,'PAM8904EGPR, Type US only. EP is pad 13, electrically UNVERIFIED in public datasheet; do not auto-connect EP to GND or VOUT.','PAM8904EGPR','Diodes Incorporated',{'LCSC':'C510550','Review':'Confirm EP connection with manufacturer before wiring/fabrication'})
    symbol('PT-2040PQ','LS',[(1,'1','passive','L'),(2,'2','passive','R')],'Mallory_PT-2040PQ_D22mm_P10mm',BUZZ_DS,'Externally driven piezo transducer; 22mm body, 10mm lead pitch, 0.8mm leads. Pin numbers are project conventions; manufacturer drawing does not mark polarity.','PT-2040PQ','Mallory Sonalert')
    symbol('Battery_18650_LiIon','BT',[(1,'+','passive','T'),(2,'-','passive','B')],'','','18650 lithium-ion cell electrical symbol only; exact cell, count, topology and holder not selected. No default footprint; mechanical envelope is not a holder.','','',{'Selection':'18650 format only; do not infer voltage/capacity/cell count'})
    # Conventional cell plates; retain visible + and - pin names.
    cell=symbols['Battery_18650_LiIon'];h=cell['height']
    graphics=''
    for x1,y1,x2,y2 in [(-3.81,1.27,3.81,1.27),(-1.905,-1.27,1.905,-1.27),(0,h,0,1.27),(0,-h,0,-1.27)]:
        graphics+=f'(polyline (pts (xy {x1} {y1}) (xy {x2} {y2})) (stroke (width .254) (type default)) (fill (type none)))'
    cell['text']=re.sub(r'\(rectangle \(start [^)]+\) \(end [^)]+\) \(stroke \(width 0.254\) \(type default\)\) \(fill \(type background\)\)\)',graphics,cell['text'])

def line(a,b,layer='F.Fab',width=.1):return f'(fp_line (start {n(a[0])} {n(a[1])}) (end {n(b[0])} {n(b[1])}) (stroke (width {width}) (type solid)) (layer {q(layer)}))\n'
def rect(x0,y0,x1,y1,layer,width=.1):return f'(fp_rect (start {n(x0)} {n(y0)}) (end {n(x1)} {n(y1)}) (stroke (width {width}) (type solid)) (fill none) (layer {q(layer)}))\n'
def circle(x,y,r,layer,width=.1):return f'(fp_circle (center {n(x)} {n(y)}) (end {n(x+r)} {n(y)}) (stroke (width {width}) (type solid)) (fill none) (layer {q(layer)}))\n'
def footprint(name,body,pads,desc,kind='smd',origin=(0,0),height=1,shape='box'):
    w,h=body;cx,cy=origin
    source= BNO_DS if name.startswith('CEVA') else RAK_DS if name.startswith('RAK') else PAM_DS if name.startswith('Diodes') else BUZZ_DS if name.startswith('Mallory') else ''
    desc+=(' '+source) if source else ''
    s=f'(footprint {q(name)} (version 20241229) (generator "pcbnew") (layer "F.Cu") (descr {q(desc)}) (tags "sailing selected parts") (attr {kind})\n'
    s+=f'(property "Reference" "REF**" (at {n(cx)} {n(cy-h/2-2)} 0) (layer "F.SilkS") {effects(1,thickness=.15)})\n'
    s+=f'(property "Value" {q(name)} (at {n(cx)} {n(cy+h/2+2)} 0) (layer "F.Fab") {effects(1,thickness=.15)})\n'
    fabsize=max(.5,min(1,w/4))
    s+=f'(fp_text user "${{REFERENCE}}" (at {n(cx)} {n(cy)} 0) (layer "F.Fab") {effects(fabsize,thickness=fabsize*.15)})\n'
    if shape=='circle':
        s+=circle(cx,cy,w/2,'F.Fab')+circle(cx,cy,w/2+.2,'F.SilkS',.12)+circle(cx,cy,w/2+.5,'F.CrtYd',.05)
    else:
        x0,y0,x1,y1=cx-w/2,cy-h/2,cx+w/2,cy+h/2
        bevel=min(1,.25*min(w,h)) if pads else 0
        s+=line((x0+bevel,y0),(x1,y0))+line((x1,y0),(x1,y1))+line((x1,y1),(x0,y1))+line((x0,y1),(x0,y0+bevel))
        if bevel:s+=line((x0,y0+bevel),(x0+bevel,y0))
        # Silk outside all solder-mask openings, courtyard rounded to 0.05 mm.
        extra=.85 if name.startswith('RAK') else .45
        if kind.startswith('exclude'):extra=.5
        if pads:
            # Open upper-left silk corner leaves room for filled pin-1 chevron.
            s+=line((x0+.3,y0-extra),(x1+extra,y0-extra),'F.SilkS',.12)+line((x1+extra,y0-extra),(x1+extra,y1+extra),'F.SilkS',.12)+line((x1+extra,y1+extra),(x0-extra,y1+extra),'F.SilkS',.12)+line((x0-extra,y1+extra),(x0-extra,y0+.3),'F.SilkS',.12)
            mx,my=x0-extra,y0-extra
            s+=f'(fp_poly (pts (xy {n(mx-.1)} {n(my-.1)}) (xy {n(mx+.15)} {n(my-.1)}) (xy {n(mx-.1)} {n(my+.15)})) (stroke (width 0.12) (type solid)) (fill solid) (layer "F.SilkS"))\n'
        else:s+=rect(x0-extra,y0-extra,x1+extra,y1+extra,'F.SilkS',.12)
        s+=rect(x0-extra-.25,y0-extra-.25,x1+extra+.25,y1+extra+.25,'F.CrtYd',.05)
    for p in pads:
        num,x,y,sx,sy=p[:5]
        drill=p[5] if len(p)>5 else None
        if drill:
            s+=f'(pad {q(num)} thru_hole {"rect" if str(num)=="1" else "circle"} (at {n(x)} {n(y)}) (size {n(sx)} {n(sy)}) (drill {n(drill)}) (layers "*.Cu" "*.Mask"))\n'
        else:
            s+=f'(pad {q(num)} smd roundrect (at {n(x)} {n(y)}) (size {n(sx)} {n(sy)}) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.25))\n'
    if pads and shape=='circle':
        for layer in ['F.SilkS','F.Fab']:
            width=.1 if layer=='F.Fab' else .12
            s+=f'(fp_poly (pts (xy -1.6 0) (xy -1.9 -0.15) (xy -1.9 0.15)) (stroke (width {width}) (type solid)) (fill solid) (layer "{layer}"))\n'
    s+=f'(model "${{KIPRJMOD}}/libs/3dmodels/{LIB}.3dshapes/{name}.step" (offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))\n)\n'
    footprints[name]={'text':s,'body':body,'pads':pads,'origin':origin,'height':height,'shape':shape,'description':desc}

def create_footprints():
    # CEVA p54 top-view, rotated 90 degrees CCW on the PCB to put pin1 upper-left.
    raw=[]
    for i in range(10):
        raw.append((6+i,-1.5625,-2.25+.5*i,.675,.25))
        raw.append((1 if i==0 else 29-i,1.5625,-2.25+.5*i,.675,.25))
    for i in range(4):
        raw.append((5-i,-.75+.5*i,-2.3125,.25,.575))
        raw.append((16+i,-.75+.5*i,2.3125,.25,.575))
    pads=[(p,y,-x,sy,sx) for p,x,y,sx,sy in raw]
    footprint('CEVA_BNO086_LGA-28_5.2x3.8mm_P0.5mm',(5.2,3.8),pads,'CEVA 1000-3927 v1.17 p54 exact land pattern, 90deg CCW from p54 drawing. No exposed pad. Max body height 1.18mm.','smd',height=1.18)
    pads=[]
    for i in range(13):
        pads.append((13-i,5.3+1.2*i-11.5,-7.37,.9,1.3))
        pads.append((23+i,2.8+1.2*i-11.5,7.37,.9,1.3))
    for i,y in enumerate([2.09,3.29,5.69,6.89,8.09,9.29,10.49,11.69,12.89]):pads.append((14+i,-11.37,y-7.5,1.3,.9))
    for i,y in enumerate([2.15,3.35,4.55,5.75,6.95,8.15,9.35,11.75,12.95]):pads.append((44-i,11.37,y-7.5,1.3,.9))
    pads=[(num,y,-x,sy,sx) for num,x,y,sx,sy in pads]
    for variant in ['RF','IPEX']:
        footprint(f'RAKwireless_RAK3112_{variant}_15x23mm',(15,23),pads, f'RAK3112 manufacturer layout rotated 90deg CCW for KLC pin1 upper-left. {variant} antenna option. 0.52mm toe implies 0.13mm inward pad center. Review raster dimension interpretation before fabrication.','smd',height=3)
    pads=[]
    for i in range(3):
        pads.extend([(1+i,-.9,-.4+i*.4,.5,.25),(4+i,-.4+i*.4,.9,.25,.5),(7+i,.9,.4-i*.4,.5,.25),(10+i,.4-i*.4,-.9,.25,.5)])
    # Manufacturer X1/Y1 = outer span of three leads (1.05); X2/Y2 = EP (1.00).
    pads.append((13,0,0,1,1))
    footprint('Diodes_W-QFN2020-12_Type-US_2x2mm_P0.4mm',(2,2),pads,'PAM8904EGPR only. DS41667 Rev4-2 p9 Type US: 1.00mm EP, 0.50x0.25 lands, 0.4 pitch, 2.3 outer span. EP electrical connection unverified; pad13 must remain explicit.','smd',height=.8)
    footprint('Mallory_PT-2040PQ_D22mm_P10mm',(22,22),[(1,0,0,2.2,2.2,1.2),(2,10,0,2.2,2.2,1.2)],'Mallory RevF: diameter22, leadpitch10, leads0.8. Project drill1.2/pad2.2; check finished hole fit vs pitch tolerance. Body7 plus standoff1.5. No polarity marking.','through_hole',origin=(5,0),height=8.5,shape='circle')
    footprint('Battery_18650_Nominal_Envelope_Horizontal_NO_HOLDER',(65,18),[],'MECHANICAL ONLY: nominal 18x65 cell envelope, no pads, holder, tolerance or electrical connection. Exact cell and holder unselected.','exclude_from_pos_files exclude_from_bom',height=18,shape='battery')

def write_review():
    name='selected_parts_library_review';sid=uid(name)
    text=f'(kicad_sch (version 20250114) (generator "eeschema") (uuid {sid}) (paper "A2") (lib_symbols\n'
    for sym,data in symbols.items():text+=data['text'].replace(f'(symbol {q(sym)}',f'(symbol {q(LIB+":"+sym)}',1)+'\n'
    text+=')\n'
    text+=f'(text "LIBRARY REVIEW ONLY - all pins intentionally unconnected; not a circuit/BOM" (at 297 15 0) {effects(2)} (uuid {uid("notice")}))'
    for i,(sym,data) in enumerate(symbols.items()):
        x=63.5+(i%4)*139.7;y=81.28+(i//4)*167.64;ref=f'{data["reference"]}{i+1}';inst=uid(sym)
        text+=f'(symbol (lib_id {q(LIB+":"+sym)}) (at {n(x)} {n(y)} 0) (unit 1) (in_bom yes) (on_board yes) (dnp no) (uuid {inst})'
        text+=prop('Reference',ref,x,y-data['height']-7.62,False)+prop('Value',sym,x,y-data['height']-5.08,False)
        text+=prop('Footprint',f'{LIB}:{data["footprint"]}' if data['footprint'] else '',x,y)
        for p in data['pins']:text+=f'(pin {q(p[0])} (uuid {uid(sym+"-"+p[0])}))'
        text+=f'(instances (project {q(name)} (path {q("/"+sid)} (reference {q(ref)}) (unit 1)))))\n'
        for p in data['pins']:
            if p[2]!='no_connect':text+=f'(no_connect (at {n(x+p[3])} {n(y-p[4])}) (uuid {uid("nc-"+sym+"-"+p[0])}))\n'
    text+=')\n'
    (ROOT/(name+'.kicad_sch')).write_text(text)
    (ROOT/(name+'.kicad_pro')).write_text(json.dumps({'meta':{'filename':name+'.kicad_pro','version':1}},indent=2)+'\n')

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--overwrite-generated',action='store_true');args=ap.parse_args()
    target=ROOT/'libs/symbols'/f'{LIB}.kicad_sym'
    if target.exists() and not args.overwrite_generated:ap.error('Generated library exists; preserve manual edits. Use explicit overwrite only for generated assets.')
    create_symbols();create_footprints()
    target.write_text('(kicad_symbol_lib (version 20241209) (generator "kicad_symbol_editor")\n'+'\n'.join(v['text'] for v in symbols.values())+'\n)\n')
    folder=ROOT/'libs'/f'{LIB}.pretty';folder.mkdir(exist_ok=True)
    for name,fp in footprints.items():(folder/(name+'.kicad_mod')).write_text(fp['text'])
    data={'source_date':'2026-12-06','symbols':{k:{p:v for p,v in d.items() if p!='text'} for k,d in symbols.items()},'footprints':{k:{p:v for p,v in d.items() if p!='text'} for k,d in footprints.items()}}
    (ROOT/'support/scripts/device-library-data.json').write_text(json.dumps(data,indent=2)+'\n')
    write_review()
    for kind,uri,typ in [('sym','libs/symbols/Sailing_Device.kicad_sym','KiCad'),('fp','libs/Sailing_Device.pretty','KiCad')]:
        table=ROOT/f'{kind}-lib-table';s=table.read_text().rstrip()
        if f'(name "{LIB}")' not in s:
            s=s[:-1]+f'\n (lib (name "{LIB}") (type "{typ}") (uri "${{KIPRJMOD}}/{uri}") (options "") (descr "Selected sailing device parts; see docs/selected-parts-library.md")))\n'
            table.write_text(s)
    print(f'Created {len(symbols)} symbols, {len(footprints)} footprints, independent review sheet. Original GNSS project untouched.')

if __name__=='__main__':main()
