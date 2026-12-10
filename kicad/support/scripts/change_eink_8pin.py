"""One-time C7 migration: J12 to an eight-wire e-paper driver interface."""
from pathlib import Path
from copy import deepcopy
import shutil, json, hashlib, uuid
from support_sexpr import *

K=Path(__file__).resolve().parents[2]
ROOT=K.parent
O=K/'support/reports/eink-8pin'
B=O/'before'
LIB='sailing_device_reference'
SID='JST_SM08B-GHS-TB_EINK'
NAME='JST_GH_SM08B-GHS-TB_1x08-1MP_P1.25mm_Horizontal'
SHARE=Path('/Applications/KiCad/KiCad.app/Contents/SharedSupport')
assert not B.exists(), 'Migration already started; inspect saved evidence instead of rerunning'
B.mkdir(parents=True)
files=[K/'sailing_device_main.kicad_pcb',K/'sailing_device_main.kicad_sch',K/'sailing_device_main.kicad_pro',*sorted((K/'sheets').glob('*.kicad_sch')),K/f'libs/{LIB}.kicad_sym',K/'libs/upstream-footprints.json',K/'support/reports/main-netlist.xml',K/'support/reports/main-erc.json',K/'support/reports/j1-service-pads/drc.json',*sorted((K/'support/docs').glob('*.md')),*sorted((K/'support/docs/diagrams').glob('*')),K/'support/reports/module-pinmap.json',K/'support/reports/connector-pinmap.json']
files += [p for p in (ROOT/'outputs/01a24af4-7313-7d73-ad4b-991217d8d4cc').glob('*.xlsx') if not p.name.endswith(' 2.xlsx')]
for p in files:
    if p.is_file():
        q=B/p.relative_to(ROOT); q.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,q)

def replace_node(text, old, new):
    depth=0;start=None;quoted=False;escape=False
    for i,c in enumerate(text):
        if quoted:
            if escape:escape=False
            elif c=='\\':escape=True
            elif c=='"':quoted=False
            continue
        if c=='"':quoted=True;continue
        if c=='(':
            if depth==1:start=i
            depth+=1
        elif c==')':
            depth-=1
            if depth==1 and start is not None and parse(text[start:i+1])==old:
                return text[:start]+('' if new is None else dump(new))+text[i+1:]
    raise AssertionError('Exact top-level object not found')

original=SHARE/f'footprints/Connector_JST.pretty/{NAME}.kicad_mod'
step=SHARE/f'3dmodels/Connector_JST.3dshapes/{NAME}.step'
fp_path=K/f'libs/{LIB}.pretty/{NAME}.kicad_mod'
fp_path.write_text(original.read_text().replace('${KICAD10_3DMODEL_DIR}/Connector_JST.3dshapes/',f'${{KIPRJMOD}}/libs/3dmodels/{LIB}.3dshapes/'))
shutil.copy2(step,K/f'libs/3dmodels/{LIB}.3dshapes/{NAME}.step')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
prov=K/'libs/upstream-footprints.json';data=json.loads(prov.read_text())
data['additions'].append({'date':'2026-12-09','source':str(original),'local_name':NAME,'license':'CC-BY-SA-4.0 with KiCad libraries exception','modification':'Only STEP path changed. Official KiCad normal geometry retained. Signal land 0.6 x 1.7 mm vs JST reference 0.6 x 1.35 mm; additional toe length is KiCad library choice, not a manufacturer dimension.','original_sha256':sha(original),'step_original_sha256':sha(step)})
prov.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')

path=K/'sheets/main_expansion.kicad_sch';text=path.read_text();tree=parse(text)
inst=next(s for s in children(tree,'symbol') if getprop(s,'Reference')=='J12');old_inst=deepcopy(inst)
cache=child(tree,'lib_symbols');old_cache=deepcopy(cache)
old_id=child(inst,'lib_id')[1];src=next(s for s in children(cache,'symbol') if s[1]==old_id)
sym=deepcopy(src);sym[1]=LIB+':'+SID
for sub in children(sym,'symbol'):
    sub[1]=sub[1].replace(old_id.split(':')[-1],SID)
    sub[:]=[v for v in sub if not(isinstance(v,list) and v[0]=='pin' and int(child(v,'number')[1])>8)]
for pin in walk(sym,'pin'):child(pin,'at')[2]=Atom(f'{float(child(pin,"at")[2])-5.08:g}')
for rect in walk(sym,'rectangle'):
    child(rect,'start')[2]=Atom('11.43');child(rect,'end')[2]=Atom('-11.43')
for size in walk(sym,'size'):size[1:]=[Atom('1.27'),Atom('1.27')]
fields={'Footprint':LIB+':'+NAME,'Datasheet':'https://www.jst.com/wp-content/uploads/2025/06/eGH.pdf','MPN':'SM08B-GHS-TB(LF)(SN)','Manufacturer':'JST','Mating_Part':'GHR-08V-S / SSHL-002T-P0.2','Description':'3.3V e-paper driver interface; power, GND, SCK, MOSI, CS, DC, RESET_N, BUSY','Design_Note':'Project pin order: 1=3V3 2=GND 3=SCK 4=MOSI 5=CS 6=DC 7=RESET_N 8=BUSY. Connect a driver board, not bare FPC. CAN and SPI display are assembly alternatives.'}
for key,value in fields.items():setprop(sym,key,value);setprop(inst,key,value)
setprop(sym,'Value',SID);setprop(sym,'ki_keywords','JST GH e-paper driver SPI 8 pin');setprop(sym,'ki_fp_filters','JST?GH?SM08B-GHS-TB?1x08*')
setprop(inst,'Value','GH8 EINK DRIVER');child(inst,'lib_id')[1]=LIB+':'+SID
child(inst,'at')[2]=Atom('125.73')
inst[:]=[v for v in inst if not(isinstance(v,list) and v[0]=='pin' and int(v[1])>8)]
cache[cache.index(src)]=sym
text=replace_node(text,old_cache,cache);text=replace_node(text,old_inst,inst)
removed=[]
ys={137.16,139.7,142.24,144.78}
for q in tree[1:]:
    if not isinstance(q,list):continue
    take=False
    if q[0]=='global_label':
        a=child(q,'at');take=abs(float(a[1])-25.4)<1e-6 and round(float(a[2]),2) in ys
    if q[0]=='wire':
        xy=children(child(q,'pts'),'xy');take=len(xy)==2 and all(round(float(a[2]),2) in ys for a in xy) and {round(float(a[1]),2) for a in xy}=={25.4,30.48}
    if take:text=replace_node(text,q,None);removed.append(q[0])
assert sorted(removed)==['global_label']*4+['wire']*4,removed
text=text.replace('DISPLAY OPTIONS AND QWIIC SENSOR EXPANSION','E-PAPER DRIVER AND QWIIC SENSOR EXPANSION')
text=text.replace('DISPLAY: DNP links select CAN38/42 or software SPI38/42/41. Never fit both.','E-PAPER: 8-pin driver board, 3.3V only. Fit R73/R74/R75/R76 for SPI.\\nCAN R71/R72 and SPI R73/R74 are mutually exclusive. No bare FPC connection.')
path.write_text(text)
libpath=K/f'libs/{LIB}.kicad_sym';standalone=deepcopy(sym);standalone[1]=SID
assert not any(s[1]==SID for s in children(parse(libpath.read_text()),'symbol'))
libpath.write_text(libpath.read_text().rstrip()[:-1]+'\n'+dump(standalone)+'\n)\n')
# Leave the former EN pull-down in place as a defined spare expander port.
ui=K/'sheets/main_ui.kicad_sch';ui.write_text(ui.read_text().replace('DISP_EN','UI_SPARE_P15'))

pcb=K/'sailing_device_main.kicad_pcb';text=pcb.read_text();board=parse(text)
old=next(f for f in children(board,'footprint') if getprop(f,'Reference')=='J12')
fresh=parse(fp_path.read_text());new=[Atom('footprint'),LIB+':'+NAME]+[deepcopy(v) for v in old[2:] if isinstance(v,list) and v[0] in ['layer','uuid','at','property','path']]
for key,value in fields.items():
    if key!='Footprint':setprop(new,key,value)
setprop(new,'Value','GH8 EINK DRIVER')
for q in fresh[2:]:
    if not isinstance(q,list) or q[0] not in ['descr','tags','attr','fp_line','fp_rect','fp_text','pad','model']:continue
    q=deepcopy(q)
    if q[0]=='pad' and q[1].isdigit():
        prev=next(p for p in children(old,'pad') if p[1]==q[1])
        for k in ['net','uuid']:
            if child(prev,k):q.append(deepcopy(child(prev,k)))
    elif q[0] in ['fp_line','fp_rect','fp_text','pad']:q.append([Atom('uuid'),str(uuid.uuid4())])
    new.append(q)
text=replace_node(text,old,new).replace('DISP_EN','UI_SPARE_P15')
tb=child(parse(text),'title_block')
if tb:
    nt=deepcopy(tb)
    if child(nt,'rev'):child(nt,'rev')[1]='C7'
    text=replace_node(text,tb,nt)
pcb.write_text(text)
(O/'change.json').write_text(json.dumps({'revision':'C7','date':'2026-12-09','connector':'J12','mpn':fields['MPN'],'mate':'GHR-08V-S','pin_order':['DISP_3V3','GND','DISP_SCK','DISP_MOSI','DISP_CS','DISP_DC','DISP_RST_N','DISP_BUSY'],'removed_pins':[9,10,11,12],'spare_port':'U15 P15 / pin18 -> R57 10k pull-down; net UI_SPARE_P15','position_mm':[34.5,46],'side':'F','orientation_degrees':0,'no_routing':True,'board_sha256':sha(pcb)},ensure_ascii=False,indent=2)+'\n')
print('C7 applied: J12 GH8 e-paper driver; other placements preserved; no routing.')
