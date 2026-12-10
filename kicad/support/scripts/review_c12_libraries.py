"""C12 selected parts; manufacturer pinout/land patterns, project-local assets."""
from review_c12_helpers import *
import shutil
FP=K/'libs/sailing_device_reference.pretty';MODELS=K/'libs/3dmodels/sailing_device_reference.3dshapes'
lib=parse((B/'libs/sailing_device_reference.kicad_sym').read_text())
by={x[1]:x for x in children(lib,'symbol')}
selected={}
def clone(old,name,fp,url,manufacturer,mpn,description):
    t=deepcopy(by[old]);t[1]=name
    for s in children(t,'symbol'):s[1]=s[1].replace(old,name)
    for key,value in [('Value',name),('Footprint','sailing_device_reference:'+fp),('Datasheet',url),('Manufacturer',manufacturer),('MPN',mpn),('Description',description),('ki_fp_filters',fp.replace('_','?')+'*')]:setprop(t,key,value)
    lib.append(t);selected[name]=t;return t
clone('R-78E5.0-0.5','R-78HE5.0-0.3','RECOM_R-78HE-0.3_THT_Normal','https://recom-power.com/pdf/Innoline/R-78HE-0.3.pdf','RECOM','R-78HE5.0-0.3','Non-isolated CAN-side 5V/300mA, 6.5-72V input, zero minimum load. Body11.5x8.5x12.5mm; pins1=IN,2=GND,3=OUT.')
clone('SMBJ16CA','SMBJ26CA','Vishay_SMB_SMBJ_ManufacturerLand','https://www.vishay.com/docs/88392/smbj.pdf','Vishay','SMBJ26CA-E3/52','26V bidirectional TVS; VBR28.9-31.9V; VC42.1V@14.3A,10/1000us,25C. 600W pulse rating, not continuous.')
clone('SS14','STPS2H100A','ST_SMA_STPS2H100A_ManufacturerLand','https://www.st.com/resource/en/datasheet/stps2h100.pdf','STMicroelectronics','STPS2H100A','2A100V Schottky, SMA; pin1 cathode,2 anode. DS1452 Rev10 Fig23 manufacturer land.')
t=clone('L','RLS-126-R','RECOM_RLS-126_ManufacturerLand','https://recom-power.com/pdf/Accessories/RLS-126.pdf','RECOM','RLS-126-R','12uH20% CAN-branch input filter,800mA,420mOhm max; RECOM R-78HE input-filter reference.')
t=clone('R_H','UMT250_T1.6A','Fuse_Schurter_UMT250','https://www.schurter.com/en/datasheet/typ_UMT_250.pdf','SCHURTER','3403.0168.24','Time-lag 1.6A125VDC SMT fuse; manufacturer TMR6WI 1.6A slow-blow input recommendation.')
setprop(t,'Reference','F')
g=child(t,'symbol');g[:]=parse('(symbol "UMT250_T1.6A_0_1" (rectangle (start -2.54 1.27) (end 2.54 -1.27) (stroke (width 0.254) (type default)) (fill (type none))))')
g.append(parse('(polyline (pts (xy -2.54 0) (xy 2.54 0)) (stroke (width 0) (type default)) (fill (type none)))'))
save(K/'libs/sailing_device_reference.kicad_sym',lib)

geometry={}
def footprint(name,body,height,pads,url,tht=False):
    x1,y1,x2,y2=body
    # 0.5mm package tolerance plus project courtyard; pads included.
    cx1=min(x1-.5,min(p[1]-p[3]/2 for p in pads))-.25;cx2=max(x2+.5,max(p[1]+p[3]/2 for p in pads))+.25
    cy1=min(y1-.5,min(p[2]-p[4]/2 for p in pads))-.25;cy2=max(y2+.5,max(p[2]+p[4]/2 for p in pads))+.25
    t=parse(f'(footprint "{name}" (version 20241229) (generator "sailing-c12") (layer "F.Cu") (descr {json.dumps(url)}) (attr {"through_hole" if tht else "smd"}))')
    for key,val,y,layer in [('Reference','REF**',cy1-1,'F.SilkS'),('Value',name,cy2+1,'F.Fab')]:
        t.append(parse(f'(property "{key}" {json.dumps(val)} (at 0 {y} 0) (layer "{layer}") (effects (font (size 1 1) (thickness .15))))'))
    for rect,layer,width in [(body,'F.Fab',.1),([cx1,cy1,cx2,cy2],'F.CrtYd',.05)]:
        a,b,c,d=rect;t.append(parse(f'(fp_rect (start {a} {b}) (end {c} {d}) (stroke (width {width}) (type solid)) (fill none) (layer "{layer}"))'))
    t.append(parse(f'(fp_text user "${{REFERENCE}}" (at {(x1+x2)/2} {(y1+y2)/2} 0) (layer "F.Fab") (effects (font (size 1 1) (thickness .15))))'))
    for yy in [cy1-.15,cy2+.15]:t.append(parse(f'(fp_line (start {x1} {yy}) (end {x2} {yy}) (stroke (width .12) (type solid)) (layer "F.SilkS"))'))
    if name.startswith(('ST_','RECOM_R-78HE')):
        t.append(parse(f'(fp_line (start {cx1-.15} {cy1-.15}) (end {cx1-.15} {cy2+.15}) (stroke (width .12) (type solid)) (layer "F.SilkS"))'))
    for num,x,y,w,h,drill in pads:
        typ='thru_hole' if drill else 'smd';shape='rect' if drill and num==1 else 'oval' if drill else 'roundrect'
        layers='"*.Cu" "*.Mask"' if drill else '"F.Cu" "F.Paste" "F.Mask"'
        t.append(parse(f'(pad "{num}" {typ} {shape} (at {x} {y}) (size {w} {h}) {f"(drill {drill})" if drill else ""} (layers {layers}) {"(roundrect_rratio .125)" if not drill else ""})'))
    t.append(parse(f'(model "${{KIPRJMOD}}/libs/3dmodels/sailing_device_reference.3dshapes/{name}.step" (offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))'))
    save(FP/(name+'.kicad_mod'),t);geometry[name]={'body':body,'height':height,'pads':pads,'source':url}
footprint('RECOM_R-78HE-0.3_THT_Normal',[-3.21,-7,8.29,1.5],12.5,[(i,(i-1)*2.54,0,1.7,2.3,1.1) for i in [1,2,3]],'RECOM R-78HE Rev1/2023 p4: body11.5x8.5; pin row1.5 from lower edge in top view, pin1 x3.21; project normal1.1mm drill/1.7x2.3mm pad.',True)
footprint('ST_SMA_STPS2H100A_ManufacturerLand',[-2.15,-1.3,2.15,1.3],2.45,[(1,-2.015,0,1.4,1.64,0),(2,2.015,0,1.4,1.64,0)],'ST DS1452 Rev10 p11-12: SMA body nominal4.3x2.6,maxZ2.45; land1.4x1.64,innergap2.63,outer5.43.')
footprint('RECOM_RLS-126_ManufacturerLand',[-2.25,-1.6,2.25,1.6],2.6,[(1,-1.4,0,2.0,3.5,0),(2,1.4,0,2.0,3.5,0)],'RECOM RLS-126 Rev2/2024 p2: body4.5x3.2x2.6; land2.0x3.5,outer4.8 gives0.8 gap. Drawing0.7REF ancillary dimension differs0.1; do not interpret2.0 as pad gap.')
up=Path('/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints/Fuse.pretty/Fuse_Schurter_UMT250.kicad_mod')
f=parse(up.read_text());child(f,'model')[1]='${KIPRJMOD}/libs/3dmodels/sailing_device_reference.3dshapes/Fuse_Schurter_UMT250.step';save(FP/'Fuse_Schurter_UMT250.kicad_mod',f)
geometry['Fuse_Schurter_UMT250']={'body':[-5.05,-1.5,5.05,1.5],'height':3.0,'pads':[(1,-4.25,0,2,3.75,0),(2,4.25,0,2,3.75,0)],'source':'KiCad10 installed official footprint; SCHURTER UMT250 manufacturer pad2x3.75,innergap6.5; body10.1x3x3. No hand-solder enlargement.'}
(K/'libs/review-c12-provenance.json').write_text(json.dumps(geometry,indent=2)+'\n')
print('Added 5 specific symbols / 4 footprints; legacy library entries retained')
