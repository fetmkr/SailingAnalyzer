#!/usr/bin/env python3
"""One-shot incremental RAK19007 charger migration; never replay over edited CAD."""
from pathlib import Path
import ast, copy, hashlib, json, math, shutil, uuid
from support_sexpr import Atom as A, parse, dump, child, children, walk, getprop, setprop

R=Path(__file__).resolve().parents[2]; P=R.parent
L='sailing_device_reference'; K=Path('/Applications/KiCad/KiCad.app/Contents/SharedSupport')
B=R/'support/reports/tp4054-before'; OUT=R/'support/reports/tp4054-migration.json'
assert not OUT.exists() and not B.exists(), 'Already run or interrupted: inspect backup, do not replay.'
B.mkdir()
for p in [*R.glob('*.kicad_*'),*R.glob('sheets/*.kicad_sch'),R/f'libs/{L}.kicad_sym',
          *R.glob('support/docs/*.md'),*R.glob('support/docs/diagrams/*'),
          R/'support/reports/support-netlist.xml',R/'support/reports/module-pinmap.json',
          R/'support/scripts/export_module_pinmap.py',R/'support/scripts/export_connector_table.py',
          P/'specs/README.md',P/'AGENTS.md',R/'AGENTS.md',R/'README.md',
          P/'outputs/01a24af4-7313-7d73-ad4b-991217d8d4cc/경기정_부품목록_ESP32_전체핀맵.xlsx']:
    if p.is_file():
        dest=B/p.relative_to(P);dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dest)

# Reuse only reviewed helper function definitions, never execute the old migration.
helpers=ast.parse((R/'support/scripts/add_selectable_expansion.py').read_text())
names={'n','pos','eff','prop','model','copyfp','block','cache','inst','wire','label','nc','text','sheetbox','new_sheet'}
exec(compile(ast.Module(body=[x for x in helpers.body if isinstance(x,ast.FunctionDef) and x.name in names],type_ignores=[]),'<helpers>','exec'))
def uid(s):return str(uuid.uuid5(uuid.NAMESPACE_URL,'sailing:tp4054:20261208:'+s))
libpath=R/f'libs/{L}.kicad_sym';lib=parse(libpath.read_text());symbols={x[1]:x for x in children(lib,'symbol')}
fpdir=R/f'libs/{L}.pretty';models=R/f'libs/3dmodels/{L}.3dshapes'
sources=R/'libs/3dmodels/source/tp4054-20261208';sources.mkdir();assets=[]
for family,src,name in [
 ('Package_TO_SOT_SMD','SOT-23-5','TP4054_SOT-23-5_Normal'),
 ('Package_TO_SOT_SMD','SOT-23','NCE40P05Y_SOT-23_Normal'),
 ('Diode_SMD','D_SOD-123F','MBR140SF_SOD-123FL_ManufacturerLand'),
 ('Diode_SMD','D_SOD-123','LBZT52B_SOD-123_ManufacturerLand')]:
    f=copyfp(family,src,name)
    if name.startswith('MBR') or name.startswith('LBZT'):
        sx,sy,cx=(1.25,1.22,1.475) if name.startswith('MBR') else (.91,1.22,1.64)
        for pad in children(f,'pad'):
            child(pad,'at')[1:3]=[n(-cx if pad[1]=='1' else cx),n(0)]
            child(pad,'size')[1:3]=[n(sx),n(sy)]
        # Courtyard = manufacturer copper envelope + 0.25mm, on 0.05mm grid.
        for z in children(f,'fp_line'):
            if child(z,'layer')[1]=='F.CrtYd':
                for end in ('start','end'):
                    a=child(z,end);a[1]=n(math.copysign(2.35,float(a[1])));a[2]=n(math.copysign(1.15,float(a[2])))
        for z in children(f,'fp_rect'):
            if child(z,'layer')[1]=='F.CrtYd':
                child(z,'start')[1:]=[n(-2.35),n(-1.15)];child(z,'end')[1:]=[n(2.35),n(1.15)]
        child(f,'descr')[1]=('onsemi MBR140SF case498 IssueE: 1.25x1.22mm lands, outer span4.20mm; ' if name.startswith('MBR') else 'LRC LBZT52B RevC p3: 0.91x1.22mm lands, outer span4.19mm; ')+'project courtyard clearance0.25mm minimum; official KiCad nominal STEP, not manufacturer CAD.'
    else:
        child(f,'descr')[1]+='; manufacturer package dimensions checked; no recommended land in TP4054 Rev2.1 / NCE40P05Y v5.1, official KiCad Normal land retained.'
    (fpdir/(name+'.kicad_mod')).write_text(dump(f)+'\n')

tpurl='https://www.toppwr.com/uploadfile/file/20240913/66e3d01d4c944.pdf'
block('TP4054_42_SOT235','U','TP4054_SOT-23-5_Normal','TP4054-42-SOT235',tpurl,
      [(1,'CHRG','open_collector',-13.97,5.08,0),(2,'GND','power_in',-13.97,0,0),(3,'BAT','passive',-13.97,-5.08,0),
       (4,'VCC','power_in',13.97,-5.08,180),(5,'PROG','passive',13.97,5.08,180)],w=10.16,h=7.62)
device=parse((K/'symbols/Device.kicad_sym').read_text())
for name,base,fp,mpn,url in [
 ('NCE40P05Y','BSS84','NCE40P05Y_SOT-23_Normal','NCE40P05Y','https://datasheet.lcsc.com/datasheet/pdf/ff5ed0486e5f3a30c4a33ebf7b671177.pdf'),
 ('MBR140SFT1G','SS14','MBR140SF_SOD-123FL_ManufacturerLand','MBR140SFT1G','https://www.onsemi.com/pdf/datasheet/mbr140sft1-d.pdf'),
 ('LBZT52B5V6T1G','D_Zener','LBZT52B_SOD-123_ManufacturerLand','LBZT52B5V6T1G','https://datasheet.lcsc.com/datasheet/pdf/ac30f188bb4295e1484496c67cb1b54d.pdf')]:
    s=copy.deepcopy(symbols[base] if base in symbols else next(x for x in children(device,'symbol') if x[1]==base))
    s[1]=name
    for z in children(s,'symbol'):z[1]=z[1].replace(base+'_',name+'_',1)
    for k,v in [('Value',name),('Footprint',L+':'+fp),('Datasheet',url),('MPN',mpn),('ki_fp_filters',fp+'*')]:setprop(s,k,v)
    lib.append(s);symbols[name]=s
libpath.write_text(dump(lib)+'\n')
root=parse((R/(L+'.kicad_sch')).read_text());rootid=child(root,'uuid')[1]
p=R/'sheets/support_power_1s.kicad_sch';sch=parse(p.read_text());powerid=child(sch,'uuid')[1]
removed=[]
for z in list(sch):
    if not isinstance(z,list):continue
    remove=False
    if z[0] in ('symbol','global_label','label','text','junction','no_connect'):
        a=child(z,'at');remove=a is not None and float(a[1])>208
    elif z[0]=='wire':remove=all(float(a[1])>208 for a in child(z,'pts')[1:])
    if remove:
        if z[0]=='symbol' and not getprop(z,'Reference').startswith('#'):removed.append(getprop(z,'Reference'))
        sch.remove(z)
# Remove unused cache definitions so BQ24074 is not offered as the active charger.
used={child(z,'lib_id')[1] for z in children(sch,'symbol')}
cachelist=child(sch,'lib_symbols');cachelist[:]=[cachelist[0],*[z for z in cachelist[1:] if z[1] in used]]
for z in children(sch,'text'):
    if 'BQ24074' in z[1]:z[1]='18650 1S1P - cell protection retained\nCELL_MINUS and system GND must remain separate. TP4054 charger on child sheet.'
child(sch,'title_block')[:] = parse('(title_block (title "18650 protection / TP4054 charger") (date "2026-12-08") (rev "TP4054 RAK19007"))')
filename='support_charger_tp4054.kicad_sch';subid=uid(filename);path='/'+rootid+'/'+powerid
sheetbox(sch,'RAK19007-style USB / solar / battery power','support_charger_tp4054.kicad_sch',228.6,88.9,149.86,50.8,subid,15,path)
text('USB / solar Schottky OR -> TP4054 + system diode\nBattery -> reverse-connected P-MOSFET -> SYS_RAW\nTPS63070 remains on the regulator sheet.\nCoach build: battery and charging parts not populated.',228.6,162.56,1.27)
p.write_text(dump(sch)+'\n')

sch=new_sheet(filename,'TP4054 / RAK19007 USB-solar-battery power');path='/'+rootid+'/'+powerid+'/'+subid;instances={}
child(child(sch,'title_block'),'rev')[1]='TP4054 RAK19007'
def point(ref,num):
    z=instances[ref];s=symbols[child(z,'lib_id')[1].split(':')[1]];pin=next(p for p in walk(s,'pin') if child(p,'number')[1]==str(num));a=child(z,'at');p=child(pin,'at');ang=math.radians(float(a[3]));px,py=float(p[1]),float(p[2]);return (round(float(a[1])+px*math.cos(ang)+py*math.sin(ang),4),round(float(a[2])-px*math.sin(ang)-py*math.cos(ang),4))
def orient(ref,angle):child(instances[ref],'at')[3]=n(angle)
def named(net,p,a=0):label(net,p,a)
def join(*pts):
    for a,b in zip(pts,pts[1:]):wire(a,b)
def connect(ref,pin,net,q=None):
    pt=point(ref,pin);q=q or (pt[0],pt[1]+5.08);wire(pt,q);label(net,q)
def junction(p):sch.append(parse(f'(junction (at {p[0]} {p[1]}) (diameter 0) (color 0 0 0 0) (uuid "{uid("j"+str(p))}"))'))
def propsat(ref,x,y):
    for i,k in enumerate(('Reference','Value')):
        z=next(p for p in children(instances[ref],'property') if p[1]==k);child(z,'at')[1:]=[n(x),n(y+2.54*i),n(0)]
def passive(name,ref,value,x,y):
    z=inst(name,ref,x,y,value)
    setprop(z,'Footprint',L+':'+('R_0603_1608Metric' if name.startswith('R_') else 'C_0805_2012Metric'))
    setprop(z,'MPN','');return z

text('RAK19007 POWER TOPOLOGY - ATHLETE BUILD / 18650 1S1P',20.32,17.78,1.524)
text('USB + solar input OR, separate system supply diode, battery P-MOSFET selection. No MPPT.',20.32,25.4,1.016)
for ref,y,net in [('D8',40.64,'VBUS_5V'),('D9',66.04,'SOLAR_5V')]:
    inst('MBR140SFT1G',ref,55.88,y);orient(ref,180);propsat(ref,55.88,y-7.62)
    connect(ref,2,net,(35.56,y));wire(point(ref,1),(83.82,y))
join((83.82,66.04),(83.82,40.64),(167.64,40.64));junction((83.82,40.64));named('VEXT_CHG',(91.44,40.64))
inst('MBR140SFT1G','D10',171.45,40.64);orient('D10',180);propsat('D10',171.45,33.02)
join(point('D10',1),(241.3,40.64),(261.62,40.64));named('SYS_RAW',(261.62,40.64))
passive('C_V','C23','10uF / 16V',106.68,60.96);propsat('C23',116.84,58.42)
wire(point('C23',1),(106.68,40.64));junction((106.68,40.64));connect('C23',2,'GND')
inst('LBZT52B5V6T1G','D11',139.7,66.04);orient('D11',270);propsat('D11',139.7,80.01)
wire(point('D11',1),(139.7,40.64));junction((139.7,40.64));connect('D11',2,'GND')
inst('NCE40P05Y','Q6',200.66,71.12);propsat('Q6',218.44,60.96)
connect('Q6',3,'VBAT_PROT',(203.2,55.88))
join(point('Q6',2),(241.3,76.2),(241.3,40.64));junction((241.3,40.64))
wire(point('Q6',1),(165.1,71.12));named('VEXT_CHG',(165.1,71.12),180)
passive('R_V','R29','4.7k',177.8,83.82);propsat('R29',187.96,81.28)
wire(point('R29',1),(177.8,71.12));junction((177.8,71.12));connect('R29',2,'GND')
inst('PWR_FLAG','#FLG504',261.62,40.64);inst('PWR_FLAG','#FLG505',91.44,40.64)
for ref in ('#FLG504','#FLG505'):
    for z in children(instances[ref],'property'):
        if z[1] in ('Reference','Value'):z[-1].append(A('hide'))

text('CHARGE INDICATOR / 4.2V CELL CHARGER',20.32,101.6,1.27)
inst('TP4054_42_SOT235','U7',111.76,121.92,'TP4054')
propsat('U7',111.76,137.16)
passive('R_H','R28','1k',78.74,116.84);propsat('R28',78.74,109.22)
inst('LED','D12',63.5,116.84,'RED CHARGE');orient('D12',180);propsat('D12',53.34,109.22)
setprop(instances['D12'],'Footprint','');setprop(instances['D12'],'MPN','')
setprop(instances['D12'],'Design_Note','Internal charger indicator, additional to four UI LEDs; exact LED/package not selected.')
wire(point('D12',1),point('R28',1));wire(point('R28',2),point('U7',1));connect('D12',2,'VEXT_CHG',(35.56,116.84))
connect('U7',2,'GND',(86.36,121.92));connect('U7',3,'VBAT_PROT',(86.36,127))
connect('U7',4,'VEXT_CHG',(142.24,127))
passive('R_V','R27','2.7k 1%',165.1,132.08);propsat('R27',177.8,132.08)
join(point('U7',5),(165.1,116.84),point('R27',1));connect('R27',2,'GND')
for ref,value,x,net in [('C24','10uF / 16V',210.82,'VBAT_PROT'),('C25','100nF / 16V',254,'SYS_RAW')]:
    passive('C_V',ref,value,x,123.19);propsat(ref,x,137.16);connect(ref,1,net,(x,111.76));connect(ref,2,'GND')
inst('JST_SM02B-GHS-TB','J6',55.88,162.56,'GH2 SOLAR');propsat('J6',58.42,167.64)
connect('J6',1,'SOLAR_5V',(30.48,157.48));connect('J6',2,'GND',(30.48,160.02))
text('Solar: 5V nominal / 5.5V maximum INCLUDING open-circuit voltage.\nR27=2.7k as RAK; TopPower Rev2.1 formula gives ~298mA, not a measured value.\nC23=10uF per current TP4054 manual (RAK drawing uses1uF). No NTC input.\nQ6: D=BAT / S=SYS_RAW / G=VEXT_CHG. Check low-VGS load/heat in hardware.\nSYS_RAW -> retained TPS63070. USB500mA input budget includes system + charging.',86.36,161.29,1.016)
(R/'sheets'/filename).write_text(dump(sch)+'\n')
(sources/'sources.json').write_text(json.dumps({'date':'2026-12-08','assets':assets,'license':'Official KiCad CC-BY-SA4.0 with exception; libs/KiCad-library-LICENSE.md','model_status':'Official KiCad nominal package envelopes; not manufacturer assembly CAD.','manuals':'support/sources/tp4054-rak19007-20261208'},indent=2)+'\n')
changed=[p,libpath,R/'sheets'/filename,*[fpdir/(a['name']+'.kicad_mod') for a in assets]]
OUT.write_text(json.dumps({'date':'2026-12-08','before':str(B.relative_to(R)),'removed_from_original_sheet':removed,'retired_refs':['R30','R31','R32','RT1'],'reused_refs':['U7','J6','C23','C24','C25','R27','R28','R29'],'new_refs':['D8','D9','D10','D11','D12','Q6'],'scope':'Charger schematic and library. PCB preserved; pending synchronization and placement. No GPIO changes.','after_sha256':{str(p.relative_to(R)):hashlib.sha256(p.read_bytes()).hexdigest() for p in changed}},indent=2)+'\n')
print('Applied TP4054 / RAK19007 power-path migration. Original protection objects retained.')
