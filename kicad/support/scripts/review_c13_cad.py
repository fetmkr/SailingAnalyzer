"""C13 one-time migration from the captured C12. Never re-run over later edits."""
from pathlib import Path
import sys
if (Path(__file__).resolve().parents[2]/"support/reports/review-c13/verification.json").exists():
    raise SystemExit("C13 migration already applied; do not overwrite subsequent manual edits.")
from copy import deepcopy
import uuid,sys,json,shutil
from support_sexpr import *
K=Path(__file__).resolve().parents[2];O=K/'support/reports/review-c13';B=O/'before'
def uid():return str(uuid.uuid4())
def save(p,t):p.write_text('(\n'+'\n'.join(dump(x) for x in t)+'\n)\n')
def n(v):return Atom(str(v))
lib=parse((B/'libs/sailing_device_reference.kicad_sym').read_text())
old=next(s for s in children(lib,'symbol') if s[1]=='R-78HE5.0-0.3')
s=deepcopy(old);name='MCP1792-5002H_DB';s[1]=name
for u in children(s,'symbol'):u[1]=u[1].replace(old[1],name)
fp='Microchip_SOT223_DB_MCP1792_ManufacturerLand'
url='https://ww1.microchip.com/downloads/en/DeviceDoc/MCP1792-Family-Data-Sheet-DS20006229D.pdf'
for k,v in {'Value':'MCP1792-5002H/DB','Footprint':'sailing_device_reference:'+fp,'Datasheet':url,'Description':'55V input, 5V 100mA CAN-side LDO. SOT-223: 1 VIN, 2 GND, 3 VOUT, 4 GND tab. C13 thermal/protection review.','MPN':'MCP1792T-5002H/DB','Manufacturer':'Microchip Technology','ki_keywords':'LDO CAN high voltage 5V 100mA','ki_fp_filters':fp}.items():setprop(s,k,v)
pins=children(s,'symbol')[-1]
pins.append(parse('(pin power_in line (at 2.54 -7.62 90) (length 2.54) (name "TAB" (effects (font (size 1.27 1.27)))) (number "4" (effects (font (size 1.27 1.27)))))'))
lib.append(s);save(K/'libs/sailing_device_reference.kicad_sym',lib)
# Manufacturer land C04-2032A p21, rotated for pin1 at upper left.
f=parse(f'(footprint "{fp}" (version 20241229) (generator "sailing-c13") (layer "F.Cu") (descr "Microchip DS20006229D p20/21 C04-2032A. Normal manufacturer land, tab4=GND.") (attr smd))')
for key,val,y,layer in [('Reference','REF**',-4.5,'F.SilkS'),('Value',fp,4.5,'F.Fab')]:f.append(parse(f'(property "{key}" "{val}" (at 0 {y}) (layer "{layer}") (effects (font (size 1 1) (thickness .15))))'))
f.append(parse('(fp_poly (pts (xy -1.75 -2.75) (xy -1.25 -3.25) (xy 1.75 -3.25) (xy 1.75 3.25) (xy -1.75 3.25)) (stroke (width .1) (type solid)) (fill none) (layer "F.Fab"))'))
f.append(parse('(fp_rect (start -4.25 -3.6) (end 4.25 3.6) (stroke (width .05) (type solid)) (fill none) (layer "F.CrtYd"))'))
for y in [-3.45,3.45]:f.append(parse(f'(fp_line (start -1.9 {y}) (end 1.9 {y}) (stroke (width .12) (type solid)) (layer "F.SilkS"))'))
f.append(parse('(fp_line (start -4.12 -3.02) (end -4.12 -1.58) (stroke (width .12) (type solid)) (layer "F.SilkS"))'))
f.append(parse('(fp_text user "${REFERENCE}" (at 0 0 90) (layer "F.Fab") (effects (font (size 1 1) (thickness .15))))'))
for num,x,y,w,h in [(1,-3.05,-2.3,1.9,.95),(2,-3.05,0,1.9,.95),(3,-3.05,2.3,1.9,.95),(4,3.05,0,1.9,3.25)]:
 f.append(parse(f'(pad "{num}" smd roundrect (at {x} {y}) (size {w} {h}) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio .1))'))
f.append(parse(f'(model "${{KIPRJMOD}}/libs/3dmodels/sailing_device_reference.3dshapes/{fp}.step" (offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))'))
save(K/'libs/sailing_device_reference.pretty'/f'{fp}.kicad_mod',f)
# Project-local standard Normal capacitor patterns, with nominal body models.
for code,h in [('1206_3216',1.6),('1210_3225',2.5)]:
 fn='C_'+code+'Metric';src=Path('/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints/Capacitor_SMD.pretty')/(fn+'.kicad_mod')
 t=parse(src.read_text());child(t,'model')[1]='${KIPRJMOD}/libs/3dmodels/sailing_device_reference.3dshapes/'+fn+'.step';save(K/'libs/sailing_device_reference.pretty'/(fn+'.kicad_mod'),t)
# Update just the existing CAN page; wires and all other symbols remain untouched.
p=K/'sheets/main_can.kicad_sch';t=parse((B/'sheets/main_can.kicad_sch').read_text());parts={getprop(x,'Reference'):x for x in children(t,'symbol')}
u=parts['U17'];lid='sailing_device_reference:'+name;child(u,'lib_id')[1]=lid
cached=deepcopy(s);cached[1]=lid;child(t,'lib_symbols').append(cached)
for key in ['Value','Footprint','Datasheet','Description','Manufacturer','MPN']:setprop(u,key,getprop(s,key))
setprop(u,'Design_Note','C13: CAN only. 18V continuous-dominant design bound <=1.01W. Ta<=60C, board thetaJA<=79C/W; tab4 to N2K_GND copper. See review-c13.md.')
setprop(u,'Selection_Status','C13 selected; calculation complete, final assembled thermal/surge test required before manufacture release.')
u.append(parse(f'(pin "4" (uuid "{uid()}"))'))
# L2 is no longer needed. Remove its unique series-node flag and join IN to N2K_VIN.
t=[x for x in t if not(isinstance(x,list) and x[0]=='symbol' and getprop(x,'Reference') in ['L2','#FLG1103'])]
def wire(a,b):t.append(parse(f'(wire (pts (xy {a[0]} {a[1]}) (xy {b[0]} {b[1]})) (stroke (width 0) (type default)) (uuid "{uid()}"))'))
# L2 position83.82/83.82, original pins at +/-5.08 horizontally.
ll=next(x for x in children(child(t,'lib_symbols'),'symbol') if x[1].endswith(':RLS-126-R'))
ps=[child(z,'at') for z in walk(ll,'pin')];print('Removed L2 pin positions',ps)
# Existing L symbol ends are +/-5.08 after 90-degree rotation.
wire((80.01,83.82),(87.63,83.82))
wire((104.14,91.44),(104.14,95.25));wire((101.6,95.25),(104.14,95.25))
t.append(parse(f'(junction (at 101.6 95.25) (diameter 0) (color 0 0 0 0) (uuid "{uid()}"))'))
for ref,mpn,foot,url2 in [
 ('C53','GRM32ER71H106KA12L','C_1210_3225Metric','https://search.murata.co.jp/Ceramy/image/img/A01X/G101/ENG/GRM32ER71H106KA12-04A.pdf'),
 ('C67','GRM32ER71H106KA12L','C_1210_3225Metric','https://search.murata.co.jp/Ceramy/image/img/A01X/G101/ENG/GRM32ER71H106KA12-04A.pdf'),
 ('C54','C3216X7R1E106K160AB','C_1206_3216Metric','https://product.tdk.com/system/files/dam/doc/product/capacitor/ceramic/mlcc/charasheet/c3216x7r1e106k160ab_200122.pdf')]:
 c=parts[ref]
 for key,v in {'MPN':mpn,'Manufacturer':'TDK' if ref=='C54' else 'Murata','Footprint':'sailing_device_reference:'+foot,'Datasheet':url2,'Value':'10uF 25V X7R' if ref=='C54' else '10uF 50V X7R','Selection_Status':'C13 exact MPN; design selection, not purchased'}.items():setprop(c,key,v)
for x in children(t,'text'):
 if x[1].startswith('U17:'):x[1]='U17: CAN-only 5V / 100mA LDO\n55V input; SOT-223 ground tab.'
 if x[1].startswith('F1:'):x[1]='F1:1.6A time-lag; D6 shunts to N2K_GND before D5. D5:2A/100V reverse protection.\nC53/C67:10uF50V1210; C54:10uF25V1206. L2 removed. No preload resistor.\n18V maximum-load loss <=1.01W; Ta<=60C, effective thetaJA<=79C/W (layout/test requirement).\nTab4 and pin2 to N2K_GND copper only. R62=120R DNP. Final thermal/surge tests required.'
child(child(t,'title_block'),'rev')[1]='C13';save(p,t)
r=parse((B/'sailing_device_main.kicad_sch').read_text());child(child(r,'title_block'),'rev')[1]='C13';save(K/'sailing_device_main.kicad_sch',r)
# Clarify Qwiic recovery in existing notes without changing its connections.
p=K/'sheets/main_expansion.kicad_sch';e=parse(p.read_text())
for x in children(e,'text'):
 if 'recovery' in x[1].lower() or 'power cycle' in x[1].lower():print('Existing Qwiic note:',x[1])
print('C13 schematic migrated')
