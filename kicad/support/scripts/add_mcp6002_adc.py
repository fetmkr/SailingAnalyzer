#!/usr/bin/env python3
"""Scoped MCP6002 migration. Back up once; refuse untracked edits on replay."""
from pathlib import Path
import copy, hashlib, json, math, shutil, uuid
from support_sexpr import Atom as A, parse, dump, child, children, walk, getprop, setprop
from build_manufacturer_lands import build as land

R=Path(__file__).resolve().parents[2]; P=R.parent
B=R/'support/reports/mcp6002-before'; M=R/'support/reports/mcp6002-migration.json'
K=Path('/Applications/KiCad/KiCad.app/Contents/SharedSupport')
LIB='sailing_device_reference'; DS='https://ww1.microchip.com/downloads/aemDocuments/documents/MSLD/ProductDocuments/DataSheets/MCP6001-1R-1U-2-4-1-MHz-Low-Power-Op-Amp-DS20001733L.pdf'
FP='Microchip_SOIC-8_SN_ManufacturerLand'; FETFP='Nexperia_SOT23_ADC_Reflow'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
targets=[R/f'libs/{LIB}.kicad_sym',R/'sheets/support_interfaces.kicad_sch']
if M.exists():
    prev=json.loads(M.read_text())
    for p in targets:
        assert sha(p)==prev['after_sha256'][str(p.relative_to(R))],f'Edited since migration: {p}'
elif B.exists():raise SystemExit('Backup exists without completed migration. Inspect before continuing.')
else:
    B.mkdir(parents=True)
    backup=[*R.glob('*.kicad_*'),*R.glob('sheets/*.kicad_sch'),*R.glob('libs/*.kicad_sym'),
        *R.glob('libs/**/*.kicad_mod'),*R.glob('libs/**/*.step'),
        R/'support/reports/support-netlist.xml',R/'support/reports/support-bom-review.csv',R/'support/preview/support-circuits.pdf',
        R/'support/reports/module-pinmap.json',R/'support/scripts/export_module_pinmap.py',
        P/'outputs/01a24af4-7313-7d73-ad4b-991217d8d4cc/경기정_부품목록_ESP32_전체핀맵.xlsx',
        P/'AGENTS.md',R/'AGENTS.md',P/'specs/README.md',*R.glob('support/docs/*.md'),*R.glob('support/docs/diagrams/*')]
    for p in backup:
        if p.is_file():
            dst=B/p.relative_to(P);dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dst)
def old(p):return B/p.relative_to(P)
def uid(s):return str(uuid.uuid5(uuid.NAMESPACE_URL,'sailing:mcp6002:20261207:'+s))
def n(v):return A(f'{v:.5f}'.rstrip('0').rstrip('.') if isinstance(v,float) else str(v))
def symfile(name):return {x[1]:x for x in children(parse((K/'symbols'/name).read_text()),'symbol')}
def flatten(name,bank):
    src=copy.deepcopy(bank[name]);parent=child(src,'extends')
    if parent:
        base=flatten(parent[1],bank)
        src=[x for x in src if not(isinstance(x,list) and x[0]=='extends')]
        src.extend(copy.deepcopy(children(base,'symbol')))
    for sub in children(src,'symbol'):
        suffix=sub[1].rsplit('_',2)[-2:];sub[1]=name+'_'+'_'.join(suffix)
    return src
def prepare(src,name,fp,mpn,description,url):
    src=copy.deepcopy(src);src[1]=name
    for sub in children(src,'symbol'):sub[1]=name+'_'+'_'.join(sub[1].rsplit('_',2)[-2:])
    setprop(src,'Value',name);setprop(src,'Footprint',LIB+':'+fp);setprop(src,'MPN',mpn)
    setprop(src,'Datasheet',url);setprop(src,'Description',description)
    setprop(src,'ki_fp_filters',fp.replace('_','?'))
    return src
tree=parse(old(targets[0]).read_text()); original_names={x[1] for x in children(tree,'symbol')}
op=prepare(flatten('MCP6002-xSN',symfile('Amplifier_Operational.kicad_sym')),'MCP6002-I_SN',FP,'MCP6002T-I/SN','Dual 1 MHz RRIO op amp, unity-gain stable, SOIC-8, -40..85C',DS)
setprop(op,'Manufacturer','Microchip Technology')
setprop(op,'ki_keywords','operational-amplifier dual RRIO 1MHz')
setprop(op,'ki_fp_filters','Microchip?SOIC?*?SN?ManufacturerLand*')
for sub in children(op,'symbol'):
    for pin in children(sub,'pin'):
        number=child(pin,'number')[1]
        if number in ('1','7'):child(pin,'name')[1]='OUTA' if number=='1' else 'OUTB'
        if sub[1].endswith('_3_1'):child(pin,'at')[1]=A('0')
pm=prepare(flatten('BSS84',symfile('Transistor_FET.kicad_sym')),'BSS84',FETFP,'BSS84,215','P-channel MOSFET; battery measurement high-side disconnect','https://assets.nexperia.com/documents/data-sheet/BSS84.pdf')
setprop(pm,'Manufacturer','Nexperia')
setprop(pm,'ki_fp_filters','Nexperia?SOT23?ADC?Reflow*')
# Preserve visible manufacturer pin identities, including the three power units.
for s in (op,pm):
    assert s[1] not in original_names
    tree.append(s)
targets[0].write_text(dump(tree)+'\n')
symbols={s[1]:s for s in children(tree,'symbol')}

# Microchip C04-2057-SN Rev E, DS20001733L p33, rotated to KLC pin1 upper left.
pads=[(i,-2.7,-1.905+(i-1)*1.27) for i in range(1,5)]+[(i,2.7,1.905-(i-5)*1.27) for i in range(5,9)]
f=parse(land(FP,dict(body=(3.9,4.9),court=(3.75,2.95),size=(1.55,.60),radius=.05,pads=pads,url=DS,source='Microchip C04-2057-SN Rev E / DS20001733L p33; manufacturer land, not IPC density extrapolation',paste=0)))
child(f,'descr')[1]='Microchip DS20001733L p33 C04-2057-SN Rev E: copper 1.55x0.60, row 5.40, pitch 1.27 mm; project mask +0.05; 1:1 paste. '+DS
def model_node(filename):return parse(f'(model "${{KIPRJMOD}}/libs/3dmodels/{LIB}.3dshapes/{filename}.step" (offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))')
f.append(model_node(FP));(R/f'libs/{LIB}.pretty/{FP}.kicad_mod').write_text(dump(f)+'\n')
f=parse((R/f'libs/{LIB}.pretty/Nexperia_SOT23_2N7002_Reflow.kicad_mod').read_text());f[1]=FETFP
for z in children(f,'property'):
    if z[1]=='Value':z[2]=FETFP
child(f,'descr')[1]='Nexperia SOT23 shared package: G1 S2 D3 for BSS84/2N7002; copper 0.7x0.6, paste 0.6x0.5 per 2N7002 Fig14; mask +0.05; nominal SOT23 STEP. https://assets.nexperia.com/documents/data-sheet/2N7002.pdf'
f.append(model_node(FETFP));(R/f'libs/{LIB}.pretty/{FETFP}.kicad_mod').write_text(dump(f)+'\n')
sources=R/'libs/3dmodels/source/mcp6002-adc';sources.mkdir(exist_ok=True)
for src,dest in [(K/'3dmodels/Package_SO.3dshapes/SOIC-8_3.9x4.9mm_P1.27mm.step',FP),(K/'3dmodels/Package_TO_SOT_SMD.3dshapes/SOT-23.step',FETFP)]:
    shutil.copy2(src,sources/src.name);shutil.copy2(src,R/f'libs/3dmodels/{LIB}.3dshapes/{dest}.step')
(sources/'sources.json').write_text(json.dumps({'origin':'Installed official KiCad 10.0.8 3D library; unmodified STEP sources retained here','license':'KiCad library CC-BY-SA 4.0 with exception; see libs/KiCad-library-LICENSE.md','models':{'SOIC-8_3.9x4.9mm_P1.27mm.step':FP,'SOT-23.step':FETFP},'orientation':'same top-view pin1 as footprint; scale1 offset0 rotation0','scope':'Nominal package envelope, not manufacturer-certified STEP'},indent=2)+'\n')

sch=parse(old(targets[1]).read_text());cache=child(sch,'lib_symbols')
for s in (op,pm,symbols['2N7002'],symbols['R_H']):
    c=copy.deepcopy(s);c[1]=LIB+':'+s[1]
    if not any(x[1]==c[1] for x in children(cache,'symbol')):cache.append(c)
oldsyms={getprop(s,'Reference'):s for s in children(sch,'symbol')}
project_path=child(child(child(oldsyms['R403'],'instances'),'project'),'path')[1]
# Remove only the former isolated divider drawing and its two ground symbols.
old_area=lambda x,y:265<=x<=310 and 60<=y<=125
ret=[]
for v in sch:
    if not isinstance(v,list):ret.append(v);continue
    typ=v[0]
    if typ=='symbol' and getprop(v,'Reference') in {'R403','R404','C402','#PWR0504','#PWR0505'}:continue
    if typ=='wire':
        xy=children(child(v,'pts'),'xy')
        if all(old_area(float(p[1]),float(p[2])) for p in xy):continue
    if typ in {'junction','label','global_label'}:
        at=child(v,'at')
        if at and old_area(float(at[1]),float(at[2])):continue
    ret.append(v)
sch=ret
def pos(x,y,rot=0):return [A('at'),n(x),n(y),n(rot)]
def effects(size=1.016):return [A('effects'),[A('font'),[A('size'),n(size),n(size)]]]
def prop(key,value,x,y,hide=False):
    p=[A('property'),key,value,pos(x,y),effects(1.27)]
    if hide:p[-1].append(A('hide'))
    return p
instances={}
def inst(name,ref,x,y,rot=0,unit=1,value=None,fp=None,note='',mpn=None):
    lib=symbols[name];v=[A('symbol'),[A('lib_id'),LIB+':'+name],pos(x,y,rot),[A('unit'),n(unit)],
        [A('in_bom'),A('yes')],[A('on_board'),A('yes')],[A('dnp'),A('no')],[A('uuid'),uid(ref+':'+str(unit))]]
    v += [prop('Reference',ref,x,y-9),prop('Value',value or name,x,y-6.5),
        prop('Footprint',fp or getprop(lib,'Footprint'),x,y,True),prop('Datasheet',getprop(lib,'Datasheet'),x,y,True),
        prop('MPN',mpn if mpn is not None else getprop(lib,'MPN'),x,y,True),
        prop('Design_Note',note,x,y,True),prop('Selection_Status','MCP6002 selected by user; package and passive values engineering selection',x,y,True)]
    for sub in children(lib,'symbol'):
        u=int(sub[1].rsplit('_',2)[1])
        if u not in (0,unit):continue
        for pin in children(sub,'pin'):v.append([A('pin'),child(pin,'number')[1],[A('uuid'),uid(ref+':pin:'+child(pin,'number')[1])]])
    v.append([A('instances'),[A('project'),'sailing_device_reference',[A('path'),project_path,[A('reference'),ref],[A('unit'),n(unit)]]]])
    if name in ('R_V','C_V') and rot==0:
        child(children(v,'property')[0],'at')[1:3]=[n(x+8.89),n(y-1.27)]
        child(children(v,'property')[1],'at')[1:3]=[n(x+8.89),n(y+1.27)]
    if ref in ('Q401','Q402'):
        tx,ty=(229.87,40.64) if ref=='Q401' else (269.24,49.53)
        child(children(v,'property')[0],'at')[1:3]=[n(tx),n(ty-1.27)]
        child(children(v,'property')[1],'at')[1:3]=[n(tx),n(ty+1.27)]
    if name=='MCP6002-I_SN' and unit==3:
        child(children(v,'property')[0],'at')[1:3]=[n(x-15.24),n(y-1.27)]
        child(children(v,'property')[1],'at')[1:3]=[n(x-15.24),n(y+1.27)]
    sch.append(v);instances[(ref,unit)]=v;return v
def wire(a,b):
    if a==b:return
    assert a[0]==b[0] or a[1]==b[1],(a,b)
    sch.append([A('wire'),[A('pts'),[A('xy'),n(a[0]),n(a[1])],[A('xy'),n(b[0]),n(b[1])]],[A('stroke'),[A('width'),A('0')],[A('type'),A('default')]],[A('uuid'),uid('wire:'+str(a)+str(b))]])
def route(*points):
    for a,b in zip(points,points[1:]):wire(a,b)
def label(name,p,global_=False):
    kind='global_label' if global_ else 'label'
    z=[A(kind),name]
    if global_:z.append([A('shape'),A('passive')])
    z += [pos(*p),[A('effects'),[A('font'),[A('size'),A('1.016'),A('1.016')]],[A('justify'),A('left')]],[A('uuid'),uid(kind+name+str(p))]]
    if global_:z.append(prop('Intersheetrefs','${INTERSHEET_REFS}',*p,True))
    sch.append(z)
def junction(p):sch.append([A('junction'),pos(*p)[:3],[A('diameter'),A('0')],[A('color'),A('0'),A('0'),A('0'),A('0')],[A('uuid'),uid('junction'+str(p))]])
def note(text,x,y,size=1.27):sch.append([A('text'),text,pos(x,y),[A('effects'),[A('font'),[A('size'),n(size),n(size)]],[A('justify'),A('left')]],[A('uuid'),uid('text'+text)]])
def r(ref,value,x,y,rot=0,note_=''):
    return inst('R_H' if rot==90 else 'R_V',ref,x,y,0,value=value,fp=LIB+':R_0603_1608Metric',note=note_)
def c(ref,value,x,y):return inst('C_V',ref,x,y,value=value,fp=LIB+':C_0603_1608Metric')
inst('BSS84','Q401',241.3,40.64,180,fp=LIB+':'+FETFP,note='S=VBAT_PROT, D=switched divider. OFF blocks battery-to-opamp input path; ordinary single MOSFET, not reverse-battery protection.')
inst('2N7002','Q402',255.27,48.26,fp=LIB+':'+FETFP,note='Gate from +3V3; turns measurement PMOS on only while system rail is present.')
r('R407','1M',273.05,27.94,note_='PMOS gate-source pull-up; default measurement off.')
r('R408','1M',220.98,59.69,note_='Measurement control rail discharge/pull-down.')
r('R403','330k 0.1%',238.76,62.23,note_='Divider top; ADC/battery ratio 100/(330+100)=0.232558. Read calibrated ADC and multiply by4.3.')
r('R404','100k 0.1%',238.76,97.79,note_='Divider bottom to protected system GND, never CELL_MINUS.')
c('C404','10nF',292.1,97.79)
inst('MCP6002-I_SN','U402',325.12,80.01,unit=1,value='MCP6002T-I/SN',note='A: unity battery buffer. Feedback before R409, not at capacitive ADC load.')
r('R409','1k',350.52,80.01,90,note_='Output isolation resistor; 100nF ADC reservoir, tau0.1ms. Conservative initial design value; stability and ADC settling require bench verification.')
c('C402','100nF',370.84,100.33)
# High-side disconnect and divider.
route((238.76,20.32),(238.76,35.56));label('VBAT_PROT',(238.76,20.32),True)
route((273.05,22.86),(273.05,20.32),(238.76,20.32))
route((273.05,33.02),(273.05,40.64),(257.81,40.64),(246.38,40.64));junction((257.81,40.64))
route((257.81,55.88),(257.81,71.12));label('GND',(257.81,71.12),True)
route((247.65,48.26),(220.98,48.26),(220.98,54.61));label('+3V3',(220.98,48.26),True)
route((220.98,64.77),(220.98,71.12));label('GND',(220.98,71.12),True)
route((238.76,45.72),(238.76,57.15))
route((238.76,67.31),(238.76,77.47),(238.76,92.71));junction((238.76,77.47))
route((238.76,77.47),(292.1,77.47),(317.5,77.47));junction((292.1,77.47));label('BAT_DIV',(292.1,77.47))
route((292.1,77.47),(292.1,93.98))
route((238.76,102.87),(238.76,110.49));label('GND',(238.76,110.49),True)
route((292.1,101.6),(292.1,110.49));label('GND',(292.1,110.49),True)
# Feedback loop and isolated ADC capacitor.
route((332.74,80.01),(337.82,80.01),(345.44,80.01));junction((337.82,80.01))
route((337.82,80.01),(337.82,95.25),(309.88,95.25),(309.88,82.55),(317.5,82.55))
route((355.6,80.01),(370.84,80.01),(386.08,80.01));junction((370.84,80.01));label('VBAT_ADC',(386.08,80.01),True)
route((370.84,80.01),(370.84,96.52));route((370.84,104.14),(370.84,110.49));label('GND',(370.84,110.49),True)
# Spare B remains closed-loop and observable; GPIO9 stays genuinely NC.
inst('MCP6002-I_SN','U402',335.28,220.98,unit=2,value='MCP6002T-I/SN',note='B: spare follower. R411 feeds BAT_DIV temporarily; rework link for future analog use. GPIO9 remains NC.')
r('R411','0R',312.42,218.44,90,note_='Defined input for unused B. Remove/rework before repurposing B.')
route((299.72,218.44),(307.34,218.44));label('BAT_DIV',(299.72,218.44))
route((317.5,218.44),(327.66,218.44))
route((342.9,220.98),(350.52,220.98),(365.76,220.98));junction((350.52,220.98))
route((350.52,220.98),(350.52,236.22),(320.04,236.22),(320.04,223.52),(327.66,223.52))
inst('TestPoint','TP401',365.76,217.17,value='ADC_BUFFER_B',note='Spare B test pad; no MCU GPIO assignment.')
inst('MCP6002-I_SN','U402',264.16,233.68,unit=3,value='MCP6002T-I/SN',note='VDD=3V3; 100nF local bypass and1uF bulk. Both channels remain powered.')
c('C405','100nF',279.4,233.68);c('C406','1uF',307.34,233.68)
route((264.16,226.06),(264.16,220.98),(279.4,220.98),(307.34,220.98));label('+3V3',(264.16,220.98),True)
route((279.4,220.98),(279.4,229.87));junction((279.4,220.98));route((307.34,220.98),(307.34,229.87))
route((264.16,241.3),(264.16,248.92),(279.4,248.92),(307.34,248.92));label('GND',(264.16,248.92),True)
route((279.4,237.49),(279.4,248.92));junction((279.4,248.92));route((307.34,237.49),(307.34,248.92))
note('BATTERY ADC: athlete variant only',218.44,16.51)
note('4.2V battery -> 0.977V ADC; Vbat = 4.3 x Vadc\nWait >=10ms after measurement power settles; calibrate and average.\nStartup / shutdown / ADC kickback require hardware validation.',238.76,119.38,1.016)
note('MCP6002 B spare / defined follower\nR411 rework input; GPIO9 is still free.',309.88,198.12,1.016)
child(child(sch,'title_block'),'date')[1]='2026-12-07';child(child(sch,'title_block'),'rev')[1]='A5-ADC-buffer'
# Add TestPoint library cache if absent (it already exists in the unified library).
if not any(x[1]==LIB+':TestPoint' for x in children(cache,'symbol')):
    t=copy.deepcopy(symbols['TestPoint']);t[1]=LIB+':TestPoint';cache.append(t)
targets[1].write_text(dump(sch)+'\n')
record={'date':'2026-12-07','status':'APPLIED_PENDING_VERIFICATION','source_schematic_backup':str(old(targets[1]).relative_to(R)),
    'after_sha256':{str(p.relative_to(R)):sha(p) for p in targets},
    'new_symbols':['MCP6002-I_SN','BSS84'],'new_footprints':[FP,FETFP],
    'new_components':['U402','Q401','Q402','R407','R408','R409','R411','C404','C405','C406','TP401'],
    'changed_components':{'R403':'330k 0.1%','R404':'100k 0.1%','C402':'retained100nF after1k'},
    'pin_policy':'GPIO1 unchanged; GPIO9 NC; no other GPIO/net reassignment',
    'manufacturer_sources':{'MCP6002':DS,'BSS84':'https://assets.nexperia.com/documents/data-sheet/BSS84.pdf','2N7002':'https://assets.nexperia.com/documents/data-sheet/2N7002.pdf'}}
M.write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
print('Applied MCP6002 + gated battery divider; original files backed up. Run export and independent checks.')
