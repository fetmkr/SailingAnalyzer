#!/usr/bin/env python3
"""Build the NEW integrated reference only; hash guard protects subsequent edits.

No original GNSS/Device library or circuit is regenerated. Datasheet/EVM
reconciliation and unresolved release gates: docs/support-circuits.md.
"""
if __name__ == '__main__':
    raise SystemExit('Historical one-time generator: current edited project is in sheets/ and tests/. Do not regenerate. See kicad/README.md.')

from pathlib import Path
import copy,json,hashlib,math,shutil,uuid,sys
from support_sexpr import *
import build_device_library as ds
ROOT=Path(__file__).resolve().parents[2]
SHARE=Path('/Applications/KiCad/KiCad.app/Contents/SharedSupport')
NAME='sailing_device_reference'; LIB='Sailing_Support'
NS=uuid.UUID('f0dce6b7-9d00-423b-bba7-0c7e513b8f00')
def uid(s):return str(uuid.uuid5(NS,s))
def q(s):return json.dumps(str(s),ensure_ascii=False)
def n(x):return f'{float(x):.6f}'.rstrip('0').rstrip('.') if float(x) else '0'
def eff(size=1.27,hide=False,justify=''):
    return f'(effects (font (size {size} {size})){" (justify "+justify+")" if justify else ""}{" hide" if hide else ""})'
def prop(k,v,x=0,y=0,hide=True,justify=''):return f'(property {q(k)} {q(v)} (at {n(x)} {n(y)} 0) {eff(hide=hide,justify=justify)})'
manifest_path=ROOT/'support/scripts/support-generated-files.json'
old=json.loads(manifest_path.read_text()) if manifest_path.exists() else {}
generated={}
def write(rel,text):
    p=ROOT/rel;data=text.encode() if isinstance(text,str) else text
    if p.exists() and p.read_bytes()!=data and (rel not in old or hashlib.sha256(p.read_bytes()).hexdigest()!=old[rel]):
        raise RuntimeError(f'Preserving manually edited file: {rel}. Review/merge instead of regenerating.')
    p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data);generated[rel]=hashlib.sha256(data).hexdigest()
symbols={}
for lib in ['Sailing_GNSS','Sailing_Device']:
    for s in children(parse((ROOT/f'libs/symbols/{lib}.kicad_sym').read_text()),'symbol'):
        symbols[lib+':'+s[1]]=s

ds.LIB=LIB
def ic(name,pins,fp,description,url):
    if name in ['BQ24074RGT','TPS63070RNM']:
        pins=[(a,b,c,'L' if b in ['IN','VIN'] else d) for a,b,c,d in pins]
    ds.symbol(name,'U',pins,fp,url,description,name,'Texas Instruments' if name.startswith(('BQ','TPS')) else 'STMicroelectronics')
    symbols[LIB+':'+name]=parse(ds.symbols[name]['text'])
    setprop(symbols[LIB+':'+name],'MPN',{'BQ24074RGT':'BQ24074RGTR','BQ29700DSE':'BQ29700DSER','TPS63070RNM':'TPS63070RNMR'}.get(name,name))
ic('BQ24074RGT',[(13,'IN','power_in','T'),(2,'BAT','passive','L'),(3,'BAT','passive','L'),(1,'TS','input','L'),(4,'~{CE}','input','L'),(5,'EN2','input','L'),(6,'EN1','input','L'),(12,'ILIM','passive','L'),(16,'ISET','passive','L'),(15,'ITERM','passive','L'),(14,'TMR','passive','L'),(10,'OUT','power_out','R'),(11,'OUT','passive','R'),(7,'~{PGOOD}','open_collector','R'),(9,'~{CHG}','open_collector','R'),(8,'VSS','power_in','B'),(17,'EP','power_in','B')], 'TI_RGT0016C_3x3mm_ManufacturerLand','1S 4.2V PowerPath charger; SLUS810N pp7-9,33-35; latest appended RGT0016C land.','https://www.ti.com/lit/ds/symlink/bq24074.pdf')
ic('BQ29700DSE',[(5,'BAT','power_in','T'),(6,'V-','input','L'),(2,'COUT','output','R'),(3,'DOUT','output','R'),(4,'VSS','power_in','B'),(1,'NC','no_connect','L')],'TI_DSE0006A_1.5x1.5mm_ManufacturerLand','1S protector; BQ29700 thresholds 4.275V OV,2.8V UV; SLUSBU9I and SLUUAZ3.','https://www.ti.com/lit/ds/symlink/bq2970.pdf')
ic('TPS63070RNM',[(12,'VIN','power_in','T'),(13,'VIN','power_in','T'),(14,'EN','input','L'),(1,'PS/SYNC','input','L'),(15,'VSEL','input','L'),(11,'L1','passive','L'),(9,'L2','passive','R'),(7,'VOUT','power_out','R'),(8,'VOUT','passive','R'),(5,'FB','input','R'),(6,'FB2','passive','R'),(2,'PG','open_collector','R'),(3,'VAUX','passive','L'),(4,'GND','power_in','B'),(10,'PGND','power_in','B')],'TI_RNM0015A_2.5x3mm_ManufacturerLand','Adjustable buck-boost; SLVSC58B pp3,16-19,39-41; EVM VAUX 0.1pF typo corrected to datasheet 100nF.','https://www.ti.com/lit/ds/symlink/tps63070.pdf')
ic('USBLC6-2SC6',[(1,'IO1','passive','L'),(3,'IO2','passive','L'),(6,'IO1','passive','R'),(4,'IO2','passive','R'),(5,'VBUS','passive','T'),(2,'GND','power_in','B')],'ST_SOT23-6L_USBLC6_ManufacturerLand','USB two-line ESD; DS4260 Rev7 pp1,8,13.','https://www.st.com/resource/en/datasheet/usblc6-2.pdf')
OCVP_FP='ST_WLCSP-13_2.1x1.322mm_P0.4mm_OCVPB21'
ic('OCVPB21-13F6',[
    ('D1','IN_A','passive','L'),('D3','IN_B','passive','L'),
    ('B3','USB_INC','passive','L'),('A2','USB_IND','passive','L'),
    ('E1','RLIM','passive','L'),('B2','OUT_5V','power_out','R'),
    ('A1','USB_DP','passive','R'),('B1','USB_DM','passive','R'),
    ('E3','~{FLAG}','open_collector','R'),('C2','RECTIF','power_out','R'),
    ('A3','GND_DATA','power_in','B'),('C3','GND_ESD','power_in','B'),
    ('E2','GND_BRIDGE','power_in','B')],OCVP_FP,
    'USB reversible charging interface, rectification bridge and data MUX with ESD/OVP/OCP; DS13107 Rev3 pp2-4. RECTIF is a bridge output, not ground.',
    'https://www.st.com/resource/en/datasheet/ocvpb21-13f6.pdf')
provenance_path=ROOT/'libs/support-import-provenance.json'
imports=json.loads(provenance_path.read_text())['imports'] if provenance_path.exists() else []
local_support_path=ROOT/f'libs/symbols/{LIB}.kicad_sym'
local_support={s[1]:s for s in children(parse(local_support_path.read_text()),'symbol')} if local_support_path.exists() else {}
def import_symbol(lib,name,new=None,fp=None):
    source=SHARE/f'symbols/{lib}.kicad_sym'
    if (new or name) in local_support:base=local_support[new or name]
    else:
        tree=parse(source.read_text());base=next(s for s in children(tree,'symbol') if s[1]==name)
        imports.append({'kind':'symbol','source':str(source.relative_to(SHARE)),'name':name,'sha256':hashlib.sha256(source.read_bytes()).hexdigest()})
    assert child(base,'extends') is None, f'Flatten inherited symbol before import: {name}'
    s=copy.deepcopy(base);new=new or name;s[1]=new
    for nested in children(s,'symbol'):nested[1]=nested[1].replace(name+'_',new+'_',1)
    setprop(s,'Value',new)
    if fp is not None:setprop(s,'Footprint',LIB+':'+fp if fp else '')
    symbols[LIB+':'+new]=s
import_symbol('Transistor_FET','CSD16301Q2',fp='Texas_DQK')
import_symbol('Device','Crystal',fp='Abracon_ABS07_ManufacturerLand')
import_symbol('Device','L',fp='L_Coilcraft_XxL4020')
import_symbol('Device','Thermistor_NTC',fp='')
for name,url,flt in [('Crystal','https://abracon.com/Resonators/ABS07.pdf','Abracon?ABS07?ManufacturerLand*'),('L','https://www.coilcraft.com/pdfs/xfl4020.pdf','L?Coilcraft?XxL4020*'),('Thermistor_NTC','https://www.semitec-global.com/uploads/2022/01/P12-13-AT-Thermistor.pdf','')]:
    s=symbols[LIB+':'+name];setprop(s,'Datasheet',url);setprop(s,'ki_fp_filters',flt)
    if name=='Crystal':setprop(s,'Description','32.768kHz two-terminal resonator, ABS07 land')
    if name=='Thermistor_NTC':
        setprop(s,'Reference','RT')
        for pin in walk(s,'pin'):child(pin,'name')[1]=child(pin,'number')[1]
for count in [2,4,6]:
    name=f'Conn_01x{count:02}'
    ds.symbol(name,'J',[(i,f'Pin_{i}','passive','L') for i in range(1,count+1)],f'WirePads_1x{count:02}_P2.54mm','~','Project-defined wire solder interface; no selected physical connector MPN.')
    s=parse(ds.symbols[name]['text']);s[:]=[x for x in s if not (isinstance(x,list) and x[0]=='property' and x[1] in ['Manufacturer','MPN'])];symbols[LIB+':'+name]=s
write(f'libs/symbols/{LIB}.kicad_sym','(kicad_symbol_lib (version 20241209) (generator "sailing_support")\n'+'\n'.join(dump(s) for key,s in symbols.items() if key.startswith(LIB+':'))+'\n)\n')

# Local footprint import, preserving original copper and recording provenance.
def import_fp(path):
    source=SHARE/'footprints'/path;local=ROOT/f'libs/{LIB}.pretty/{Path(path).name}'
    reuse=local.exists();s=parse((local if reuse else source).read_text());name=s[1]
    for model in ([] if reuse else children(s,'model')):
        original=model[1];relative=original.split('}/')[-1];mp=SHARE/'3dmodels'/relative
        if mp.exists():
            dest=f'libs/3dmodels/{LIB}.3dshapes/{mp.name}';write(dest,mp.read_bytes());model[1]='${KIPRJMOD}/'+dest
            # Keep editable upstream WRL if installed alongside STEP, without claiming vendor source.
            imports.append({'kind':'3d','source':str(mp.relative_to(SHARE)),'sha256':hashlib.sha256(mp.read_bytes()).hexdigest()})
        else:s.remove(model)
    if name=='L_Coilcraft_XxL4020' and not children(s,'model'):s.append(parse('(model "${KIPRJMOD}/libs/3dmodels/Sailing_Support.3dshapes/L_Coilcraft_XxL4020.step" (offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))'))
    if name=='R_0603_1608Metric':
        for item in children(s,'fp_text'):
            if item[1]=='user':
                child(child(child(item,'effects'),'font'),'size')[1:]=[Atom('0.5'),Atom('0.5')]
    if name=='Texas_DQK':
        ref=next(x for x in children(s,'property') if x[1]=='Reference');child(ref,'at')[2]=Atom('-2.4')
    write(f'libs/{LIB}.pretty/{name}.kicad_mod',dump(s)+'\n')
    if not reuse:imports.append({'kind':'footprint','source':str(source.relative_to(SHARE)),'sha256':hashlib.sha256(source.read_bytes()).hexdigest()})
for fp in ['Package_SON.pretty/Texas_DQK.kicad_mod','Inductor_SMD.pretty/L_Coilcraft_XxL4020.kicad_mod','Resistor_SMD.pretty/R_0603_1608Metric.kicad_mod','Capacitor_SMD.pretty/C_0805_2012Metric.kicad_mod']:
    import_fp(fp)

fpdata={}
def makefp(name,body,pads,source,rectangular=False,extra='',height=None):
    w,h=body
    url=next((u for prefix,u in [('TI_RGT','https://www.ti.com/lit/ds/symlink/bq24074.pdf'),('TI_DSE','https://www.ti.com/lit/ds/symlink/bq2970.pdf'),('TI_RNM','https://www.ti.com/lit/ds/symlink/tps63070.pdf'),('Abracon','https://abracon.com/Resonators/ABS07.pdf'),('ST_WLCSP','https://www.st.com/resource/en/datasheet/ocvpb21-13f6.pdf'),('ST_','https://www.st.com/resource/en/datasheet/usblc6-2.pdf')] if name.startswith(prefix)), '')
    if url:source+=' '+url
    s=f'(footprint {q(name)} (version 20241229) (generator "sailing_support") (layer "F.Cu") (descr {q(source)}) (attr smd)\n'
    s+=f'(tags {q(name.replace("_"," "))})\n'
    if name.startswith('WirePads'):s=s.replace('(attr smd)','(attr board_only exclude_from_pos_files)')
    s+=f'(property "Reference" "REF**" (at 0 {n(-h/2-1.3)} 0) (layer "F.SilkS") {eff(1)})\n(property "Value" {q(name)} (at 0 {n(h/2+1.3)} 0) (layer "F.Fab") {eff(1)})\n'
    # Chamfer top-left indicates pin 1; SMD body-centered origin.
    points=[(-w/2+.25,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2),(-w/2,-h/2+.25),(-w/2+.25,-h/2)]
    for (x,y),(xx,yy) in zip(points,points[1:]):s+=f'(fp_line (start {n(x)} {n(y)}) (end {n(xx)} {n(yy)}) (stroke (width .1) (type solid)) (layer "F.Fab"))\n'
    s+=f'(fp_text user "${{REFERENCE}}" (at 0 0 0) (layer "F.Fab") {eff(min(1,w/3))})\n'
    limx=max([w/2]+[abs(p[1])+p[3]/2 for p in pads])+.25;limy=max([h/2]+[abs(p[2])+p[4]/2 for p in pads])+.25
    limx=math.ceil(limx*20)/20;limy=math.ceil(limy*20)/20
    s+=f'(fp_rect (start {-limx} {-limy}) (end {limx} {limy}) (stroke (width .05) (type solid)) (fill none) (layer "F.CrtYd"))\n'
    s+=f'(fp_line (start {n(-limx)} {n(-limy+.4)}) (end {n(-limx)} {n(-limy)}) (stroke (width .12) (type solid)) (layer "F.SilkS"))\n'
    s+=f'(fp_line (start {n(-limx)} {n(-limy)}) (end {n(-limx+.4)} {n(-limy)}) (stroke (width .12) (type solid)) (layer "F.SilkS"))\n'
    for p in pads:
        num,x,y,sx,sy,*opts=p; opt=opts[0] if opts else {}; layers=opt.get('layers','"F.Cu" "F.Paste" "F.Mask"');mask=opt.get('mask',.05)
        shape='rect' if rectangular else 'roundrect';radius='' if rectangular else f' (roundrect_rratio {n(min(.25,.05/min(sx,sy)))})'
        s+=f'(pad {q(num)} smd {shape} (at {n(x)} {n(y)}) (size {n(sx)} {n(sy)}) (layers {layers}){radius} (solder_mask_margin {n(mask)}))\n'
    s+=extra
    if height:s+=f'(model "${{KIPRJMOD}}/libs/3dmodels/{LIB}.3dshapes/{name}.step" (offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))\n'
    import re
    s=re.sub(r'(?<=\s)\.(\d)',r'0.\1',s)
    s=re.sub(r'(\(font \(size [^()]+\))\)',r'\1 (thickness 0.15))',s)
    write(f'libs/{LIB}.pretty/{name}.kicad_mod',s+')\n');fpdata[name]={'body':body,'height':height,'pads':pads,'source':source}

pads=[]
for i in range(4):
    pads += [(1+i,-1.4,-.75+.5*i,.6,.24),(5+i,-.75+.5*i,1.4,.24,.6),(9+i,1.4,.75-.5*i,.6,.24),(13+i,.75-.5*i,-1.4,.24,.6)]
pads += [(17,0,0,1.68,1.68,{'layers':'"F.Cu" "F.Mask"'}),('',0,0,1.55,1.55,{'layers':'"F.Paste"'})]
makefp('TI_RGT0016C_3x3mm_ManufacturerLand',(3,3),pads,'BQ24074 SLUS810N appended pp53-54; RGT0016C 4222419/E; EP paste1.55, copper1.68; mask+0.05 project.',height=1)
# DSE has asymmetric pin1; left copper is SMD, right NSMD per 4220552/B.
pads=[]
for i in range(3):
    pads.append((i+1,-.6+(.05 if i==0 else 0),-.5+.5*i,.9 if i==0 else .8,.35,{'mask':-.05}))
    pads.append((6-i,.6,-.5+.5*i,.7,.25,{'mask':.05}))
makefp('TI_DSE0006A_1.5x1.5mm_ManufacturerLand',(1.5,1.5),pads,'BQ2970 SLUSBU9I p33 DSE0006A; pin1 inner extension; left SMD -0.05 / right NSMD +0.05.',height=.8)
# RNM manufacturer signal lands; power lands use individually numbered touching
# copper rectangles, with mask/paste polygons reproducing the shared notches.
pads=[(i+1,-1.15,-.75+.5*i,.6,.25) for i in range(4)]
pads += [(15,-.725,-1.4,.25,.6),(14,-.225,-1.4,.25,.6),(5,-.725,1.4,.25,.6),(6,-.225,1.4,.25,.6)]
for a,b,y in [(13,12,-1.4),(7,8,1.4)]:
    # Datasheet land joins each pair. One full shared land plus an overlapping
    # second-pin anchor keeps both netlist pin numbers without a copper seam.
    pads.append((a,.525,y,.85,.7,{'layers':'"F.Cu"','mask':0}))
    pads.append((b,.775,y,.25,.6,{'layers':'"F.Cu"','mask':0}))
for num,x,y,sx in [(11,.775,-.5,1.35),(10,.6,0,1.7),(9,.775,.5,1.35)]:
    pads.append((num,x,y,sx+.1,.35,{'layers':'"F.Cu"','mask':0}))
    pads.append(('',x,y,sx,.25,{'layers':'"F.Mask"','mask':0}))
    for xx,sw in ([(.3875,.575),(1.1625,.575)] if num!=10 else [(.14,.72),(1.06,.72)]):
        pads.append(('',xx,y,sw,.25,{'layers':'"F.Paste"','mask':0}))
extra=''
# Power pair opening = outer0.75x0.6 minus central0.25x0.25 notch.
for y,sgn in [(-1.4,-1),(1.4,1)]:
    pts=[(.15,y-.3*sgn),(.9,y-.3*sgn),(.9,y+.3*sgn),(.65,y+.3*sgn),(.65,y+.05*sgn),(.4,y+.05*sgn),(.4,y+.3*sgn),(.15,y+.3*sgn)]
    for layer in ['F.Mask','F.Paste']:
        # Manufacturer requires SMD overlap on power lands. Mask reduced0.05
        # from copper outer edges, with notched opening retained; paste matches
        # manufacturer drawing (not mask, no extra paste on overlap).
        p=pts
        extra+=f'(fp_poly (pts '+ ' '.join(f'(xy {n(x)} {n(yy)})' for x,yy in p)+f') (stroke (width 0) (type solid)) (fill solid) (layer "{layer}"))\n'
makefp('TI_RNM0015A_2.5x3mm_ManufacturerLand',(2.5,3),pads,'TPS63070 SLVSC58B pp39-41 RNM0015A 4222000/B; power-pad mask/paste separate, no generic QFN substitution.',extra=extra,height=1)
makefp('Abracon_ABS07_ManufacturerLand',(3.2,1.5),[(1,-1.25,0,1.1,1.9),(2,1.25,0,1.1,1.9)],'Abracon ABS07 rev2022-08-10 p4 recommended land; gap1.4mm, pads1.1x1.9mm.',rectangular=True,height=.9)
makefp('ST_SOT23-6L_USBLC6_ManufacturerLand',(1.6,2.9),[(i+1,-1.15,-.95+.95*i,1.2,.6) for i in range(3)]+[(6-i,1.15,-.95+.95*i,1.2,.6) for i in range(3)],'ST DS4260 Rev7 p13; manufacturer land rotated90deg to KiCad pin1 upper-left. Body nominal1.6x2.9, maxheight1.45.',rectangular=True,height=1.45)
for count in [2,4,6]:
    # Explicit project wire pads, NOT an invented connector/holder/pogo MPN.
    name=f'WirePads_1x{count:02}_P2.54mm'
    pads=[(i+1,0,2.54*(i-(count-1)/2),1.6,1.6,{'layers':'"F.Cu" "F.Mask"'}) for i in range(count)]
    makefp(name,(2,2.54*count),pads,'Project-defined wire solder pads; no connector, holder, switch or pogo mechanical claim.')

# DS13107 Rev3 Figure3 is explicitly BUMP-SIDE: mirror X for PCB top view.
# Letters become columns A..E left-to-right; digits1..3 top-to-bottom.
# C1 and D2 are absent. Never mirror both axes or fill in the missing balls.
ocvp_pads=[(letter+str(row),round((col-2)*.4,6),round((row-2)*.4,6),.2,.2)
           for col,letter in enumerate('ABCDE') for row in [1,2,3]
           if letter+str(row) not in ['C1','D2']]
ocvp_source='ST DS13107 Rev3 pp3,11,13; top view mirrored from bump side; copper diameter0.200, mask0.275, paste0.250; stencil80um. https://www.st.com/resource/en/datasheet/ocvpb21-13f6.pdf'
makefp(OCVP_FP,(2.1,1.322),ocvp_pads,ocvp_source,height=.660)
# The dedicated datasheet overrides generic AN2348 lands. Circular solder
# apertures are 0.250mm, not equal to the 0.200mm copper pad.
ocvp_tree=parse((ROOT/f'libs/{LIB}.pretty/{OCVP_FP}.kicad_mod').read_text())
for pad in children(ocvp_tree,'pad'):
    pad[3]=Atom('circle')
    pad[:]=[x for x in pad if not (isinstance(x,list) and x[0] in ['roundrect_rratio','solder_mask_margin'])]
    pad.append(parse('(solder_mask_margin 0.0375)'))
    pad.append(parse('(solder_paste_margin 0.025)'))
    pad.append(parse('(solder_paste_margin_ratio 0)'))
for field in children(ocvp_tree,'fp_text'):
    if field[1]=='user':
        font=child(child(field,'effects'),'font');child(font,'size')[1:]=[Atom('0.5'),Atom('0.5')]
        child(font,'thickness')[1]=Atom('0.075')
# This file was just generated in this invocation; update it without bypassing
# the guard for any pre-existing edits (makefp above checked those first).
ocvp_path=ROOT/f'libs/{LIB}.pretty/{OCVP_FP}.kicad_mod'
ocvp_path.write_text(dump(ocvp_tree)+'\n')
generated[str(ocvp_path.relative_to(ROOT))]=hashlib.sha256(ocvp_path.read_bytes()).hexdigest()
fpdata[OCVP_FP].update({'pad_shape':'circle','mask_diameter':.275,'paste_diameter':.250,'stencil_thickness':.080,'orientation':'PCB top view; X mirror of manufacturer bump-side Figure3; A1 upper-left','missing_balls':['C1','D2']})
write('scripts/support-footprint-data.json',json.dumps(fpdata,indent=2)+'\n')
write('libs/support-import-provenance.json',json.dumps({'date':'2026-12-06','license':'KiCad library CC-BY-SA-4.0 with exception; see KiCad-library-LICENSE.md','imports':imports},indent=2)+'\n')
for table,typ,uri in [('sym-lib-table','KiCad','libs/symbols/Sailing_Support.kicad_sym'),('fp-lib-table','KiCad','libs/Sailing_Support.pretty')]:
    p=ROOT/table;t=parse(p.read_text())
    if not any(child(x,'name')[1]==LIB for x in children(t,'lib')):
        t.append(parse(f'(lib (name "{LIB}") (type "{typ}") (uri "${{KIPRJMOD}}/{uri}") (options "") (descr "Manufacturer/EVM support circuits"))'));p.write_text(dump(t)+'\n')

ROOT_ID=uid('root');sheets=[];allparts=[]
class Sheet:
    def __init__(self,slug,title,number):
        self.slug=slug;self.title=title;self.number=number;self.id=uid('sheet/'+slug);self.items=[];self.used={};self.parts=[];sheets.append(self)
    def text(self,text,x,y,size=1.5):
        self.items.append(f'(text {q(text)} (at {n(x)} {n(y)} 0) {eff(size,justify="left")} (uuid {q(uid(self.slug+text+str(x)+str(y)))}))')
    def part(self,libid,ref,x,y,nets,value=None,fp=None,note='',mpn='',dnp=False,offboard=False,openpins=()):
        x=round(x/1.27)*1.27;y=round(y/1.27)*1.27
        s=symbols[libid];self.used[libid]=s;pins=list(walk(s,'pin'));value=value or getprop(s,'Value');fp=getprop(s,'Footprint') if fp is None else fp
        if fp and ':' not in fp:fp=LIB+':'+fp
        suid=uid('part/'+ref);top=max([float(child(p,'at')[2]) for p in pins]+[0]);bodytop=top
        item=f'(symbol (lib_id {q(libid)}) (at {n(x)} {n(y)} 0) (unit 1) (in_bom {"no" if ref.startswith(("TP","#")) else "yes"}) (on_board {"no" if offboard or ref.startswith("#") else "yes"}) (dnp {"yes" if dnp else "no"}) (uuid {q(suid)})\n'
        # IC reference/value above the body; passive fields to the right.
        small=ref.startswith(('R','C','L','TH'));px=x+5.08 if small else x+30.48 if ref.startswith('U') else x+15.24 if ref.startswith(('BT','Q')) else x;py=y-1.27 if small else y-bodytop-8.89
        item+=prop('Reference',ref,px,py,False,'left' if small else '')+prop('Value',value,px,py+2.54,False,'left' if small else '')
        for k,v in [('Footprint',fp),('Datasheet',getprop(s,'Datasheet')),('Description',getprop(s,'Description')),('MPN',mpn or getprop(s,'MPN')),('Design_Note',note),('Selection_Status','design proposal' if libid.startswith(LIB) else 'existing project selection / generic support')]:item+=prop(k,v,x,y)
        coordinates={}
        for p in pins:
            num=child(p,'number')[1];a=child(p,'at');xx=x+float(a[1]);yy=y-float(a[2]);ang=float(a[3]);coordinates[num]=(xx,yy,ang)
            item+=f'(pin {q(num)} (uuid {q(uid(ref+"/"+num))}))'
        item+=f'(instances (project {q(NAME)} (path {q("/"+ROOT_ID+"/"+self.id)} (reference {q(ref)}) (unit 1)))))'
        self.items.append(item)
        seen=set()
        for num,(xx,yy,ang) in coordinates.items():
            if (xx,yy) in seen:continue
            seen.add((xx,yy));net=nets.get(int(num),nets.get(num)) if num.isdigit() else nets.get(num)
            if net:
                rad=math.radians(ang);xe=round(xx-5.08*math.cos(rad),6);ye=round(yy+5.08*math.sin(rad),6)
                self.items.append(f'(wire (pts (xy {n(xx)} {n(yy)}) (xy {n(xe)} {n(ye)})) (stroke (width 0) (type default)) (uuid {q(uid(ref+"w"+num))}))')
                # Global labels provide explicit sheet-to-sheet connectivity.
                la=180 if ang==0 else 0 if ang==180 else 90
                if self.slug=='pogo_usb' and ang in [90,270] and ref.startswith(('R','C','TP')):la=0
                self.items.append(f'(global_label {q(net)} (shape passive) (at {n(xe)} {n(ye)} {la}) {eff(1.016,justify="left" if la==0 else "right" if la==180 else "left")} (uuid {q(uid(ref+"l"+num))}) '+prop('Intersheetrefs','${INTERSHEET_REFS}',xe,ye)+')')
            elif num not in {str(z) for z in openpins}:
                self.items.append(f'(no_connect (at {n(xx)} {n(yy)}) (uuid {q(uid(ref+"nc"+num))}))')
        part={'sheet':self.slug,'reference':ref,'symbol':libid,'value':value,'footprint':fp,'nets':{str(k):v for k,v in nets.items()},'mpn':mpn,'note':note,'dnp':dnp,'offboard':offboard}
        self.parts.append(part);allparts.append(part)
    def passive(self,kind,ref,x,y,a,b,value,note='',fp=None,mpn='',dnp=False):
        if fp is None:fp='Sailing_GNSS:C_0603_1608Metric' if kind=='C' else LIB+':R_0603_1608Metric'
        self.part('Sailing_GNSS:'+kind+'_V',ref,x,y,{1:a,2:b},value,fp,note,mpn,dnp)
    def save(self):
        cache=[]
        for lid,s in self.used.items():
            t=copy.deepcopy(s);t[1]=lid;cache.append(dump(t))
        out=f'(kicad_sch (version 20250114) (generator "eeschema") (uuid {q(self.id)}) (paper "A3") (title_block (title {q(self.title)}) (date "2026-12-06") (rev "A1-reference") (company "Sailing analyzer") (comment 1 "REFERENCE CIRCUIT - review release gates in support/docs/support-circuits.md"))\n(lib_symbols '+ '\n'.join(cache)+')\n'+'\n'.join(self.items)+'\n)\n'
        write('support_'+self.slug+'.kicad_sch',out)

S='Sailing_Support:';D='Sailing_Device:'
b=Sheet('bno086','BNO086 bare chip - SPI and external 32.768kHz clock',3)
b.text('CEVA BNO08X v1.17, SPI figure / EVB 1000-4675 Rev1\nDefault: 3.3V VDD/VDDIO, PS1=1 and PS0/WAKE=1 at reset.\nBOOTN pulled high; ground BOOT test pad only for DFU.\nCLKSEL0=0 selects external crystal. NC/RESV pins remain unconnected.',20,20)
b.part(D+'BNO086','U201',85,95,{3:'+3V3',28:'+3V3',2:'GND',25:'GND',4:'BNO_BOOT_N',5:'+3V3',6:'BNO_WAKE',10:'GND',11:'BNO_RST_N',27:'BNO_XIN',26:'BNO_XOUT',9:'BNO_CAP',14:'BNO_INT_N',17:'BNO_MOSI',18:'BNO_CS_N',19:'BNO_SCK',20:'BNO_MISO',15:'BNO_ENV_SCL',16:'BNO_ENV_SDA'})
for ref,x,y,a,z,v in [('C201',175,60,'+3V3','GND','100nF'),('C202',225,60,'+3V3','GND','10uF'),('C203',285,60,'+3V3','GND','100nF'),('C204',335,60,'+3V3','GND','10uF'),('C205',175,105,'BNO_CAP','GND','100nF'),('C206',285,200,'BNO_XIN','GND','22pF C0G'),('C207',345,200,'BNO_XOUT','GND','22pF C0G')]:
    b.passive('C',ref,x,y,a,z,v,'VDD/VDDIO: each 100nF plus EVB10uF. Crystal loads: datasheet initial22pF; tune for CL12.5pF and PCB stray.')
for ref,x,y,net,value in [('R201',175,150,'BNO_BOOT_N','10k'),('R202',225,150,'BNO_WAKE','10k'),('R203',285,150,'BNO_RST_N','10k'),('R204',335,105,'BNO_ENV_SDA','2.2k'),('R205',285,105,'BNO_ENV_SCL','2.2k')]:b.passive('R',ref,x,y,'+3V3',net,value,'ENV pullups required even without external environmental sensors.')
b.part(S+'Crystal','Y201',220,200,{1:'BNO_XIN',2:'BNO_XOUT'},'ABS07 32.768kHz',note='CL12.5pF,20ppm nominal; validate startup/temperature/drive; Abracon p1,p4.',mpn='ABS07-32.768KHZ-T')
b.part('Sailing_GNSS:TestPoint','TP201',175,210,{1:'BNO_BOOT_N'})
b.text('Place C201/C202 at VDD pin3; C203/C204 at VDDIO pin28.\nC205 at CAP pin9; crystal/load loop short, no switching-node routing nearby.\nHost must retain SPI straps until first H_INTN; service interrupt promptly.',20,248)

m=Sheet('rak3112','RAK3112 module - host GPIO, reset, boot and USB',2)
m.text('Working option: RAK3112 RF-pad /16MB flash/8MB PSRAM. Seeed exact MPN remains unspecified.\nNo external MCU/LoRa chip circuit or duplicate LoRa crystal added. GPIO33-37 and GPIO4 unavailable.\nGPIO45/46 left unused; GPIO0 boot strap accessed by test pad. GPIO43/44 retained for UART0.',20,18)
rak=next(k for k in symbols if k.startswith(D+'RAK3112') and '_RF_' in k)
nets={2:'USB_DM',3:'USB_DP',6:'UART0_RX',7:'UART0_TX',11:'HOST_RESET_HIGH',12:'BUZZ_PWM',13:'BUZZ_EN1',15:'WIFI_RF',17:'MCU_RESET_N',18:'BUZZ_EN2',19:'BNO_RST_N',20:'+3V3',21:'+3V3',24:'MCU_BOOT_N',26:'VBAT_ADC',27:'PANEL_BUTTON_N',28:'BNO_WAKE',30:'BNO_CS_N',31:'BNO_MOSI',32:'BNO_SCK',33:'BNO_MISO',34:'BNO_INT_N',37:'LORA_RF',39:'HOST_RX_3V3',40:'HOST_TX_3V3',41:'HOST_PPS_3V3'}
for pin in [14,16,22,35,36,38,42]:nets[pin]='GND'
m.part(rak,'U101',90,112,nets)
for ref,x,y,a,z,v in [('C101',190,65,'+3V3','GND','4.7uF'),('C102',245,65,'+3V3','GND','100nF'),('C103',300,65,'+3V3','GND','100nF'),('C104',245,110,'MCU_RESET_N','GND','1uF')]:m.passive('C',ref,x,y,a,z,v,'RAK3112 minimum application schematic.')
for ref,x,y,a,z,v in [('R101',190,110,'+3V3','MCU_RESET_N','10k'),('R102',300,110,'+3V3','MCU_BOOT_N','10k')]:m.passive('R',ref,x,y,a,z,v)
m.part(S+'Conn_01x06','J101',235,170,{1:'+3V3',2:'GND',3:'UART0_TX',4:'UART0_RX',5:'MCU_BOOT_N',6:'MCU_RESET_N'},'DEBUG_WIRE_PADS',note='3.3V UART0 only. Reset/boot can be grounded by external bench controls.')
m.text('USB_DM/USB_DP come from OCVPB21 U701 on the reversible-pogo sheet.\nIts integrated cable-side ESD replaces U102; do not ground either raw power contact.\nRAK minimum circuit uses direct USB data (no assumed extra series resistor).\nRF pads need50ohm layout; USB pair90ohm differential.\n3.3V supply only: never connect the4.2V cell directly to RAK.',20,225)

pg=Sheet('pogo_usb','OCVPB21 reversible USB input',9)
pg.text('ST OCVPB21-13F6 / DS13107 Rev3,2024-12-10; user500mA-class input requirement.\nJ102 is a numbered ELECTRICAL wire interface, not a qualified pogo footprint.\nHead contact order in normal orientation:1=5V,2=D-,3=D+,4=GND; reverse:4,3,2,1.\nUSB-C CC termination is in the head. Physical mating/partial-contact/wet operation need validation.',20,18)
pg.part(S+'Conn_01x04','J102',65,95,{1:'POGO_PWR_A',2:'POGO_DATA_2',3:'POGO_DATA_3',4:'POGO_PWR_B'},'REVERSIBLE_HEAD_4_WIRES',note='Updated logical order1=5V,2=D-,3=D+,4=GND in normal orientation. Reverse all4 contacts together. POGO_PWR_A/B must float relative to GND before bridge. Wire pads are not physical pogo lands.')
pg.part(S+'OCVPB21-13F6','U701',180,110,{'D1':'POGO_PWR_A','D3':'POGO_PWR_B','B3':'POGO_DATA_3','A2':'POGO_DATA_2','E1':'POGO_RLIM','B2':'VBUS_5V','A1':'USB_DP','B1':'USB_DM','E3':'POGO_FLAG_N','A3':'GND','C3':'GND','E2':'GND'},note='Manufacturer p2 Table1: IN_A=VCC -> INC=D+,IND=D-. C2 RECTIF is bridge output before OVP, left externally unused per Figure1; never tie it to GND or OUT_5V. User-approved implementation basis.',mpn='OCVPB21-13F6')
pg.passive('R','R701',85,175,'POGO_RLIM','GND','56R 1%','ST pp6,8 500mA setting: OCP524/586/637mA min/typ/max. Protection threshold is not an exact500mA current source.')
pg.passive('C','C701',285,85,'VBUS_5V','GND','22uF 16V','Project nominal22uF: selected final MPN must retain>=10uF effective at5.55V including tolerance/temperature/DC bias. ST p2,p8 requires>=10uF low ESR; place next to B2. C502 retained at charger.',fp='Sailing_GNSS:C_0805_2012Metric')
pg.passive('R','R702',285,150,'VBUS_5V','POGO_FLAG_N','100k','ST RFLAG100k; project pullup to protected5V to avoid battery-powered pullup when unplugged. Test-point-only5V status, not connected directly to3.3V MCU.')
pg.part('Sailing_GNSS:TestPoint','TP701',355,150,{1:'POGO_FLAG_N'},note='FLAG up to5.55V; scope/test point only. LOW means startup or protection fault, not wet sensing.')
pg.text('PATH: J102 -> U701 OUT_5V -> BQ24074 IN; U701 USB_DP/DM -> RAK3112 USB.\nC2 RECTIF: external no-connect; internal bridge/OVP path remains inside U701.\nGround A3/C3/E2 on system GND. Do not bond raw head ground or shield around the bridge.\nRLIM/COUT close to IC; USB90ohm pair, short ESD return. Datasheet p14 layout rules.\nBQ24074 keeps its existing USB100mA default /500mA strap option; host grant not implemented.\nNo wet-sensing drive is attached to these raw contacts in this circuit.',20,235)

io=Sheet('interfaces','Panel button, battery measurement and RF interfaces',4)
io.text('Panel button: external plastic/rubber panel type, IP68 required; detailed MPN unselected.\nWire pads describe electrical interfaces only, not a selected switch/connector/antenna.',20,20)
io.part(S+'Conn_01x02','J401',70,70,{1:'BUTTON_CABLE',2:'GND'},'IP68_BUTTON_WIRES')
io.passive('R','R401',150,65,'+3V3','PANEL_BUTTON_N','10k','Project pullup; momentary normally-open button to GND.')
io.passive('R','R402',220,65,'BUTTON_CABLE','PANEL_BUTTON_N','1k','Project series protection/debounce, with100nF ~1ms.')
io.passive('C','C401',285,65,'PANEL_BUTTON_N','GND','100nF')
io.part(S+'USBLC6-2SC6','U401',100,145,{1:'BUTTON_CABLE',6:'BUTTON_CABLE',5:'+3V3',2:'GND'},note='One ESD channel used for button cable; unused IO2 pins NC.')
io.passive('R','R403',200,140,'VBAT_PROT','VBAT_ADC','100k 1%','Project divider4.2V ->2.1V. Continuous21uA at4.2V; firmware ADC attenuation/calibration required.')
io.passive('R','R404',260,140,'VBAT_ADC','GND','100k 1%')
io.passive('C','C402',320,140,'VBAT_ADC','GND','100nF')
for row,(rf,num) in enumerate([('LORA_RF',410),('WIFI_RF',420)]):
    y=195+row*40
    io.passive('R',f'R{num}',180,y,rf,rf+'_ANT','0R','Initial RF series link; replace after VNA tuning.',fp='Sailing_GNSS:R_0402_1005Metric')
    for nr,xx,net in [(num,125,rf),(num+1,240,rf+'_ANT')]:io.passive('C',f'C{nr}',xx,y,net,'GND','DNP_RF_SHUNT','No guessed RF tuning value.',fp='Sailing_GNSS:C_0402_1005Metric',dnp=True)
    io.part(S+'Conn_01x02',f'J{num}',310,y,{1:rf+'_ANT',2:'GND'},rf+'_FEED',note='Solder feed interface pending antenna/mechanical specification; not a rated RF connector.')

z=Sheet('buzzer','PAM8904E charge pump and PT-2040PQ piezo',5)
z.text('Diodes PAM8904E EVB March2025 + DS41667 Rev4-2. Mallory PT-2040PQ revF.\n3.3V input; MCU PWM nominal4kHz. EN1/EN2 select shutdown/1x/2x/3x.\nEP pin13 electrical connection is NOT specified by available pin table: release blocker.',20,20)
z.part(D+'PAM8904EGPR','U301',85,100,{1:'BUZZ_EN1',2:'BUZZ_EN2',3:'BUZZ_PWM',4:'PAM_CN1',5:'GND',6:'PIEZO_MINUS',7:'PIEZO_PLUS',8:'PAM_CN2',9:'PAM_CP1',10:'PAM_VOUT',11:'PAM_CP2',12:'+3V3'},openpins=[13],note='EP13 deliberately open pending manufacturer confirmation. Not silently tied to GND or NC marker.')
for ref,x,y,a,c,v in [('C301',175,65,'+3V3','GND','2.2uF 16V'),('C302',240,65,'PAM_CP1','PAM_CN1','1uF 25V'),('C303',310,65,'PAM_CP2','PAM_CN2','1uF 25V'),('C304',175,120,'PAM_VOUT','GND','2.2uF 25V')]:z.passive('C',ref,x,y,a,c,v,'EVB schematic values; exact MPN pending DC-bias review. EVB BOM voltage/MPN discrepancies not copied.',fp='Sailing_GNSS:C_0805_2012Metric')
z.part(D+'PT-2040PQ','BZ301',280,140,{1:'PIEZO_PLUS',2:'PIEZO_MINUS'},note='Differential bridge output; neither terminal is GND. 3x3.3V ideal19.8Vpp; PT maximum30Vpp.')
for i,net in enumerate(['BUZZ_PWM','BUZZ_EN1','BUZZ_EN2']):z.passive('R',f'R30{i+1}',175+i*65,205,net,'GND','100k','Project default-low startup/shutdown.')
z.text('Place flying capacitors next to CP/CN pairs; VOUT capacitor next to pin10.\nDo not add a flyback diode or ground either piezo terminal.\nEP unknown is retained as an ERC error and assembly release gate.\nAcoustic membrane, enclosure resonance and wet loudness require measurement.',20,258)

p=Sheet('power_1s','18650 1S1P - protection and BQ24074 PowerPath charging',6)
p.text('USER CONFIRMED 2026-12-06: one18650 cell,1S1P. Cell MPN/capacity still unspecified.\nWorking design proposal: standard4.2V Li-ion / BQ24074 + BQ29700 + twoCSD16301Q2.\nCELL_MINUS is isolated from GND (PACK-); never bypass the protection MOSFETs.\nDefault USB input100mA; 500mA option only for a head/source that grants it.',20,17)
p.part(S+'Conn_01x02','J501',60,65,{1:'VBAT_PROT',2:'CELL_MINUS'},'18650_CELL_WIRES',note='One unprotected4.2V-charge cell for this protection circuit; cell and polarity verification required.')
p.part(D+'Battery_18650_LiIon','BT501',140,65,{1:'VBAT_PROT',2:'CELL_MINUS'},'18650 1S1P',fp='',offboard=True,note='User-confirmed single18650; cell manufacturer/capacity not selected.4.2V-charge chemistry is design assumption.')
p.part(S+'BQ29700DSE','U501',95,130,{5:'PROTECT_BAT',6:'PROTECT_VMINUS',2:'PROTECT_COUT',3:'PROTECT_DOUT',4:'CELL_MINUS'})
p.passive('R','R501',40,110,'VBAT_PROT','PROTECT_BAT','330R','SLUUAZ3 EVM R1')
p.passive('C','C501',40,155,'PROTECT_BAT','CELL_MINUS','100nF','SLUUAZ3 EVM C1')
p.passive('R','R502',95,205,'GND','PROTECT_VMINUS','2.2k','SLUUAZ3 EVM R2')
for num,x,g,s in [(501,170,'PROTECT_DOUT','CELL_MINUS'),(502,240,'PROTECT_COUT','GND')]:
    p.part(S+'CSD16301Q2',f'Q{num}',x,115,{1:'PROTECT_MID',2:'PROTECT_MID',5:'PROTECT_MID',6:'PROTECT_MID',8:'PROTECT_MID',3:g,4:s,7:s},note='Drain common; virtual exposed pads7=source,8=drain follow KiCad DQK and TI geometry. EVM8-pin drawing not used as package pinout.')
    p.passive('R',f'R{num+2}',x,170,g,s,'5.1M','EVM gate-to-source discharge resistor.')
p.part(S+'BQ24074RGT','U502',320,135,{13:'VBUS_5V',2:'VBAT_PROT',3:'VBAT_PROT',1:'CELL_NTC',4:'GND',5:'GND',6:'CHG_EN1',12:'CHG_ILIM',16:'CHG_ISET',10:'SYS_RAW',11:'SYS_RAW',7:'CHG_PGOOD_N',9:'CHG_STATUS_N',8:'GND',17:'GND'},note='ITERM open(default10%); TMR open(default timers). OUT4.4V with adapter, battery passthrough otherwise. CE low. EN2 low.')
for ref,x,y,a,c,v in [('C502',40,245,'VBUS_5V','GND','10uF 16V'),('C503',100,245,'VBAT_PROT','GND','10uF 16V'),('C504',160,245,'SYS_RAW','GND','10uF 16V')]:p.passive('C',ref,x,y,a,c,v,'BQ24074 input/output/battery bypass requirements.',fp='Sailing_GNSS:C_0805_2012Metric')
p.passive('R','R505',225,245,'CHG_ISET','GND','1.78k 1%','890/1780=0.500A nominal fast charge; actual limited by input/load/thermal. Confirm cell rating before assembly.')
p.passive('R','R506',285,245,'CHG_ILIM','GND','3.24k 1%','ILIM must be populated even with USB100/500 strap; ~0.5A if EN2 later high.')
p.passive('R','R507',375,75,'CHG_EN1','GND','0R','DEFAULT100mA input; mutually exclusive R508.')
p.passive('R','R508',375,120,'SYS_RAW','CHG_EN1','0R','DNP500mA input option; removeR507 before fitting; source approval required.',dnp=True)
for nr,x,net in [(509,345,'CHG_PGOOD_N'),(510,385,'CHG_STATUS_N')]:p.passive('R',f'R{nr}',x,225,'+3V3',net,'100k','Open-drain status; test pad observation.')
p.part(S+'Thermistor_NTC','RT501',230,60,{1:'CELL_NTC',2:'GND'},'103AT-2 10k NTC',fp='',mpn='103AT-2',offboard=True,note='Cell-attached external10k NTC; no fixed resistor bypass. Return to protected PACK-GND, not CELL_MINUS. Verify contact/isolation.')
p.part(S+'Conn_01x02','J502',315,60,{1:'CELL_NTC',2:'GND'},'CELL_NTC_WIRES')
for i,net in enumerate(['GND','CELL_MINUS','VBAT_PROT','PROTECT_BAT']):p.part('Sailing_GNSS:PWR_FLAG',f'#FLG50{i}',25+i*40,275,{1:net},fp='')

v=Sheet('buckboost','TPS63070 3.3V buck-boost supply',7)
v.text('TI TPS63070 datasheet SLVSC58B pp16-19; EVM SLVUAO5A pp6-7.\nVIN=SYS_RAW: protected1S battery path / charger4.4V output. VSEL=0, FB2 unconnected.\nRtop470k/Rbottom150k gives3.3067V nominal. Forced PWM(PS/SYNC low) for RF-noise trial.\nInput-dependent output current, ripple and sealed-enclosure thermal limits need measurement.',20,20)
v.part(S+'TPS63070RNM','U601',90,110,{12:'SYS_RAW',13:'SYS_RAW',14:'DCDC_EN',1:'GND',15:'GND',11:'DCDC_L1',9:'DCDC_L2',7:'+3V3',8:'+3V3',5:'DCDC_FB',2:'DCDC_PG',3:'DCDC_VAUX',4:'GND',10:'GND'})
v.part(S+'L','L601',90,65,{1:'DCDC_L1',2:'DCDC_L2'},'1.5uH XFL4020',note='EVM XFL4020-152MEB; Coilcraft745 rev2026-03-10 changes packaging suffixB toC. Land0.98x3.4,2.37mm centers verified.',mpn='XFL4020-152MEC')
v.passive('R','R601',40,195,'SYS_RAW','DCDC_EN','10k','TI requires10k series if logic tied to VIN.')
v.passive('R','R602',165,155,'+3V3','DCDC_FB','470k 1%','Vref0.8*(1+470/150)=3.3067V')
v.passive('R','R603',225,155,'DCDC_FB','GND','150k 1%')
v.passive('R','R604',285,155,'+3V3','DCDC_PG','100k')
v.passive('C','C601',165,65,'SYS_RAW','GND','10uF 25V','EVM close0603 input cap; verify DC bias.',fp='Sailing_GNSS:C_0603_1608Metric',mpn='GRM188R61E106MA73')
for i,x in enumerate([225,285]):v.passive('C',f'C60{i+2}',x,65,'SYS_RAW','GND','10uF 25V','EVM input reservoir2x10uF X7S0805.',fp='Sailing_GNSS:C_0805_2012Metric',mpn='GRM21BC71E106ME11L')
v.passive('C','C604',165,225,'+3V3','GND','10uF 25V','EVM close0603 output capacitor.',fp='Sailing_GNSS:C_0603_1608Metric',mpn='GRM188R61E106MA73')
for i,x in enumerate([225,285,345]):v.passive('C',f'C60{i+5}',x,225,'+3V3','GND','22uF 16V','EVM output reservoir3x22uF X6S0805.',fp='Sailing_GNSS:C_0805_2012Metric',mpn='GRM21BC81C226ME44L')
v.passive('C','C608',345,100,'DCDC_VAUX','GND','100nF 25V','Datasheet100nF overrides erroneous EVM schematic0.1pF; EVM BOM description/MPN also100nF.')
v.text('Keep VIN/VOUT ceramic caps tight to IC; shortest L1/L2-inductor loop.\nQuiet GND for feedback; join PGND/GND by TI layout guidance.\nNo TPS63070 EP pad exists: RNM is a HotRod package, not a standard QFN.\nBoard thermal/EMI layout remains to be completed; this is a connected reference schematic.',20,268)
for sheet in sheets:sheet.save()

# Preserve the current GNSS source verbatim in place. Integrate a derived copy by
# changing instance path and ONLY the shared rail/host labels to global scope.
g=parse((ROOT/'telit_gvlb256_reference.kicad_sch').read_text());gid=uid('sheet/gnss');child(g,'uuid')[1]=gid
shared={'+3V3','GND','HOST_TX_3V3','HOST_RX_3V3','HOST_PPS_3V3','HOST_RESET_HIGH'}
for el in children(g,'label'):
    if el[1] in shared:
        el[0]=Atom('global_label');el.insert(2,[Atom('shape'),Atom('passive')]);at=child(el,'at')
        xy=tuple(float(z) for z in at[1:3])
        for wire in children(g,'wire'):
            ends=[tuple(float(z) for z in a[1:3]) for a in children(child(wire,'pts'),'xy')]
            if xy in ends:
                other=ends[1] if ends[0]==xy else ends[0]
                at[3]=Atom('180' if other[0]>xy[0] else '0' if other[0]<xy[0] else '90' if other[1]>xy[1] else '270');break
        if el[1] in ['GND','+3V3'] and xy[0]>290 and xy[1]>200:
            at[3]=Atom('0')  # Compact decoupling rows: clear the next row's rail label.
        el.remove(child(el,'effects'));el.append(parse(eff(1.016,justify='right' if at[3] in ['180','270'] else 'left')));el.append(parse(prop('Intersheetrefs','${INTERSHEET_REFS}',float(at[1]),float(at[2]))))
refmap={}
for el in children(g,'symbol'):
    ref=getprop(el,'Reference')
    if ref.startswith('#FLG'):
        at=child(el,'at');pos=tuple(at[1:3])
        for wire in list(children(g,'wire')):
            ends=[tuple(x[1:3]) for x in children(child(wire,'pts'),'xy')]
            if pos in ends:
                for label in list(children(g,'global_label'))+list(children(g,'label')):
                    if tuple(child(label,'at')[1:3]) in ends:g.remove(label)
                g.remove(wire)
        g.remove(el);continue
    import re
    match=re.fullmatch(r'([A-Z]+)(\d+)',ref);newref=match[1]+str(int(match[2])+800) if match else ref
    refmap[ref]=newref;setprop(el,'Reference',newref)
    if ref in ['U3','U4','U5']:
        # Global supply labels extend above the translator; keep fields clear.
        for field in children(el,'property'):
            if field[1] in ['Reference','Value']:
                at=child(field,'at');at[2]=Atom(n(float(at[2])-2.54))
    inst=child(el,'instances')
    if inst:
        project=child(inst,'project');project[1]=NAME;path=child(project,'path');path[1]='/'+ROOT_ID+'/'+gid;child(path,'reference')[1]=newref
for text in children(g,'text'):
    text[1]=re.sub(r'\b(?:'+ '|'.join(sorted(refmap,key=len,reverse=True))+r')\b',lambda m:refmap[m[0]],text[1])
    if str(text[1]).startswith('06  DECOUPLING') or str(text[1]).startswith('06 DECOUPLING'):
        at=child(text,'at');at[2]=Atom(n(float(at[2])-5.08))
write('support_gnss.kicad_sch',dump(g)+'\n')
write('reports/support-gnss-reference-map.json',json.dumps(refmap,indent=2)+'\n')

root=f'(kicad_sch (version 20250114) (generator "eeschema") (uuid {q(ROOT_ID)}) (paper "A3") (title_block (title "Sailing device - integrated manufacturer reference circuits") (date "2026-12-06") (rev "A1-reference")) (lib_symbols)\n'
root+=f'(text "18650 1S1P / RAK3112 module / BNO086 bare chip / Telit SE868SY-D / PT-2040PQ + PAM8904E\\nConnected reference circuits. Read docs/support-circuits.md before layout or assembly.\\nPAM exposed-pad net remains unresolved; no fabrication release implied." (at 20 20 0) {eff(2,justify="left")} (uuid {q(uid("rootnote"))}))\n'
entries=[('gnss','GNSS - existing Telit reference',gid,8)]+[(s.slug,s.title,s.id,s.number) for s in sheets]
for i,(slug,title,sid,page) in enumerate(entries):
    x=25+(i%2)*190;y=60+(i//2)*49
    root+=f'(sheet (at {x} {y}) (size 165 28) (stroke (width .254) (type default)) (fill (color 0 0 0 0)) (uuid {q(sid)}) '+prop('Sheetname',title,x+82.5,y-2,False)+prop('Sheetfile','support_'+slug+'.kicad_sch',x+82.5,y+30,False)+f'(instances (project {q(NAME)} (path {q("/"+ROOT_ID)} (page {q(page)})))))\n'
root+='(sheet_instances (path "/" (page "1"))))\n';write(NAME+'.kicad_sch',root)
project=json.loads((ROOT/'telit_gvlb256_reference.kicad_pro').read_text())
project['meta']={'filename':NAME+'.kicad_pro','version':1}
project.setdefault('erc',{})['erc_exclusions']=[]
write(NAME+'.kicad_pro',json.dumps(project,indent=2)+'\n')
write('reports/support-circuit-design.json',json.dumps({'date':'2026-12-06','battery_user_decision':'18650 1S1P','parts':allparts},indent=2)+'\n')
manifest_path.write_text(json.dumps(generated,indent=2)+'\n')
print(f'Generated {len(sheets)+2} sheets, {len(allparts)} new instances; original GNSS/Device files preserved.')
