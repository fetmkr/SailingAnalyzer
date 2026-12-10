from review_c10_helpers import *
FP=K/'libs/footprints/sailing_device_reference.pretty'
if not FP.exists():FP=next((K/'libs').rglob('sailing_device_reference.pretty'))
def make(name,body,court,pads,url):
 t=parse(f'(footprint "{name}" (version 20241229) (generator "sailing-c10") (layer "F.Cu") (descr {json.dumps(url)}))')
 for key,val,y in [('Reference','REF**',court[1]-1),('Value',name,court[3]+1)]:t.append(parse(f'(property "{key}" "{val}" (at 0 {y} 0) (layer "F.SilkS") (effects (font (size 0.8 0.8) (thickness 0.12)){" hide" if key=="Value" else ""}))'))
 for rect,layer,width in [(body,'F.Fab',.1),(court,'F.CrtYd',.05)]:
  x1,y1,x2,y2=rect;t.append(parse(f'(fp_rect (start {x1} {y1}) (end {x2} {y2}) (stroke (width {width}) (type default)) (fill none) (layer "{layer}"))'))
 # Polarity marker outside pin1 pad.
 t.append(parse(f'(fp_circle (center {pads[0][1]} {court[1]+.4}) (end {pads[0][1]+.2} {court[1]+.4}) (stroke (width .12) (type default)) (fill none) (layer "F.SilkS"))'))
 tht=any(p[5] for p in pads);t.append(parse('(attr through_hole)' if tht else '(attr smd)'))
 for num,x,y,w,h,drill in pads:
  typ='thru_hole' if drill else 'smd';shape='rect' if drill and num==1 else 'circle' if drill else 'roundrect'
  t.append(parse(f'(pad "{num}" {typ} {shape} (at {x} {y}) (size {w} {h}) {f"(drill {drill})" if drill else ""} (layers {chr(34)+"*.Cu"+chr(34)+" "+chr(34)+"*.Mask"+chr(34) if drill else chr(34)+"F.Cu"+chr(34)+" "+chr(34)+"F.Paste"+chr(34)+" "+chr(34)+"F.Mask"+chr(34)}) {"(roundrect_rratio 0.125) (solder_mask_margin .05)" if not drill else ""})'))
 t.append(parse(f'(model "${{KIPRJMOD}}/libs/3dmodels/sailing_device_reference.3dshapes/{name}.step" (offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))'))
 save(FP/(name+'.kicad_mod'),t)
 return {'body':body,'height':11.2 if tht else 1.3,'source':url,'pads':pads}
a=make('TI_DCT0008A_SSOP-8_ManufacturerLand',[-1.5,-1.5,1.5,1.5],[-2.7,-1.8,2.7,1.8],[(i,-1.9,-.975+(i-1)*.65,1.1,.4,0) for i in range(1,5)]+[(i,1.9,-.975+(8-i)*.65,1.1,.4,0) for i in range(5,9)],'TI TXS0102 Rev L, DCT0008A 4220784/D Oct 2025: example land 1.1x0.4; pitch0.65; row3.8 mm')
b=make('TRACO_TMR6WI_SIP8_Normal',[-2,-3.5,19.8,5.6],[-2.75,-4.25,20.55,6.35],[(i,(i-1)*2.54,0,1.7,1.7,.9) for i in [1,2,3,5,6,7,8]],'TRACO TMR6WI drawing Feb7 2024 p4; bottom-view converted to top-view. Body21.8x9.1x11.2, row3.5 from edge, pin1 offset2.0. Normal project land1.7/drill0.9; manufacturer specifies pin0.5x0.25 +/-0.1, not land.')
(K/'libs/review-c10-provenance.json').write_text(json.dumps({'TI_DCT0008A_SSOP-8_ManufacturerLand':a,'TRACO_TMR6WI_SIP8_Normal':b},indent=2)+'\n')
print(FP)
