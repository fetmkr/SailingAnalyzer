#!/usr/bin/env python3
"""Audit saved KiCad library artifacts against manufacturer pin/geometry facts.

Run using KiCad pcbnew Python. Checks saved files, not generator data structures.
This is a library audit, not RF, manufacturing, or complete circuit validation.
"""
from pathlib import Path
from library_catalog import LIBRARY, SYMBOL_FILE, FOOTPRINT_DIR, MODEL_DIR, symbol_tree, footprint_paths, model_paths, library_preserved
import json,re,hashlib
from html.parser import HTMLParser
import pcbnew as pcb
ROOT=Path(__file__).resolve().parents[2];checks=[]
def check(ok,msg):
    if not ok:raise AssertionError(msg)
    checks.append(msg)
def parse(path):
    tokens=re.findall(r'"(?:\\.|[^"\\])*"|[()]|[^\s()]+',path.read_text());stack=[];root=None
    for t in tokens:
        if t=='(':
            v=[]
            if stack:stack[-1].append(v)
            stack.append(v)
        elif t==')':
            root=stack.pop()
        else:stack[-1].append(json.loads(t) if t.startswith('"') else t)
    assert not stack
    return root
def children(a,key):return [x for x in a if isinstance(x,list) and x and x[0]==key]
def child(a,key):return children(a,key)[0]
def walk(a,key):
    for x in a:
        if isinstance(x,list):
            if x and x[0]==key:yield x
            yield from walk(x,key)
lib=symbol_tree('Sailing_Device')
syms={x[1]:x for x in children(lib,'symbol')}
pins={name:{child(p,'number')[1]:{'name':child(p,'name')[1],'type':p[1],'at':child(p,'at')[1:]} for p in walk(s,'pin')} for name,s in syms.items()}
for p in walk(syms['BNO086'],'pin'):
    num=child(p,'number')[1]
    if num in ['19','20']:
        pins['BNO086'][num]['name']+='/'+ '/'.join(a[1] for a in children(p,'alternate'))
check(len(syms)==6 and all(not s.startswith('RAK') or s.endswith('_16MB') for s in syms),'6 independently parsed symbols; only documented 16MB Flash RAK3112 variants')
# CEVA 1000-3927 v1.17 p10; captured independently of generator.
bno={1:'RESV_NC',2:'GND',3:'VDD',4:'BOOTN',5:'PS1',6:'PS0/WAKE',7:'RESV_NC',8:'RESV_NC',9:'CAP',10:'CLKSEL0',11:'NRST',12:'RESV_NC',13:'RESV_NC',14:'H_INTN',15:'ENV_SCL',16:'ENV_SDA',17:'SA0/H_MOSI',18:'H_CSN',19:'H_SCL/SCK/RX',20:'H_SDA/H_MISO/TX',21:'RESV_NC',22:'RESV_NC',23:'RESV_NC',24:'RESV_NC',25:'GND',26:'XOUT32/CLKSEL1',27:'XIN32',28:'VDDIO'}
def plain(s):return s.replace('~{','').replace('}','')
check({int(k):plain(v['name']) for k,v in pins['BNO086'].items()}==bno,'BNO086 complete pin names match CEVA p10')
for num,name in bno.items():
    if name=='RESV_NC':check(pins['BNO086'][str(num)]['type']=='no_connect',f'BNO086 reserved pin {num} is no-connect')
for num in [2,3,25,28]:check(pins['BNO086'][str(num)]['type']=='power_in',f'BNO086 power pin {num}')
# Parse actual downloaded manufacturer HTML tables for RAK pin names.
class Tables(HTMLParser):
    def __init__(self):super().__init__();self.rows=[];self.row=None;self.cell=None
    def handle_starttag(self,tag,attrs):
        if tag=='tr':self.row=[]
        if tag in ['td','th'] and self.row is not None:self.cell=''
    def handle_data(self,s):
        if self.cell is not None:self.cell+=s
    def handle_endtag(self,tag):
        if tag in ['td','th'] and self.cell is not None:self.row.append(self.cell.strip());self.cell=None
        if tag=='tr' and self.row is not None:self.rows.append(self.row);self.row=None
t=Tables();t.feed((ROOT/'support/sources/selected-parts-2026-12-06/RAK3112-datasheet.html').read_text())
rak={int(r[0]):r[1] for r in t.rows if len(r)>=4 and r[0].isdigit() and 1<=int(r[0])<=44}
check(len(rak)==44,'44 RAK pin rows found in saved manufacturer HTML')
def rakplain(s):return plain(s).upper().replace(' ','').replace('*','').replace('/NC','').replace('NC_GPIO4','GPIO4')
for name in [s for s in syms if s.startswith('RAK')]:
    check({int(k):rakplain(v['name']) for k,v in pins[name].items()}=={k:rakplain(v) for k,v in rak.items()},name+' names match official RAK table')
    for n in [4,5,8,9,10]:check(pins[name][str(n)]['type']==('no_connect' if '16MB' in name else 'bidirectional'),name+f' memory restriction pin {n}')
    for n in [15,37]:check(pins[name][str(n)]['type']==('no_connect' if 'IPEX' in name else 'passive'),name+f' RF option pin {n}')
    check(pins[name]['25']['type']=='bidirectional',name+' GPIO46 I/O, as RAK and Espressif S3 document')
    check(pins[name]['29']['type']=='no_connect',name+' internal GPIO4 unavailable')
    check(pins[name]['42']['type']=='power_in',name+' pin42 is GND, despite table type typo')
pam={1:'EN1',2:'EN2',3:'DIN',4:'CN1',5:'GND',6:'VO2',7:'VO1',8:'CN2',9:'CP1',10:'VOUT',11:'CP2',12:'VIN'}
check({n:pins['PAM8904EGPR'][str(n)]['name'] for n in pam}==pam,'PAM8904EGPR pins1..12 match DS41667 p2')
check(pins['PAM8904EGPR']['13']=={'name':'EP_VERIFY','type':'passive','at':pins['PAM8904EGPR']['13']['at']},'PAM exposed pad retained as explicit unverified passive pin, no ground/VOUT assumption')
fps={f.stem:pcb.FootprintLoad(str(f.parent),f.stem) for f in footprint_paths('Sailing_Device')}
check(len(fps)==6 and all(fps.values()),'All 6 footprints load in native KiCad parser')
def pads(fp):return {int(p.GetNumber()):p for p in fp.Pads()}
def xy(p):return tuple(round(v/1e6,6) for v in [p.GetPosition().x,p.GetPosition().y])
def size(p):return tuple(round(v/1e6,6) for v in [p.GetSize().x,p.GetSize().y])
for name,s in syms.items():
    properties={x[1]:x[2] for x in children(s,'property')};fp=properties['Footprint']
    if not fp:
        check(name=='Battery_18650_LiIon','Only battery without selected holder has no default footprint');continue
    fname=fp.split(':')[1]
    check(set(pins[name])=={str(n) for n in pads(fps[fname])},name+' exact symbol-pin/footprint-pad number match')
    for pin in pins[name].values():check(all(abs(float(v)/2.54-round(float(v)/2.54))<1e-6 for v in pin['at'][:2]),name+' pin grid '+pin['name'])
b=pads(fps['CEVA_BNO086_LGA-28_5.2x3.8mm_P0.5mm'])
for num,coord in {1:(-2.25,-1.5625),6:(-2.25,1.5625),15:(2.25,1.5625),20:(2.25,-1.5625),2:(-2.3125,-.75),5:(-2.3125,.75),16:(2.3125,.75),19:(2.3125,-.75)}.items():check(xy(b[num])==coord,f'BNO top-view corner/short-edge orientation pin{num}')
for num in b:check(size(b[num])==((.575,.25) if num in [2,3,4,5,16,17,18,19] else (.25,.675)),f'BNO manufacturer land size pin{num}')
for suffix in ['RF','IPEX']:
    r=pads(fps[f'RAKwireless_RAK3112_{suffix}_15x23mm'])
    for num,coord in {1:(8.2,-7.37),13:(-6.2,-7.37),14:(-11.37,-5.41),15:(-11.37,-4.21),16:(-11.37,-1.81),22:(-11.37,5.39),23:(-8.7,7.37),35:(5.7,7.37),36:(11.37,5.45),37:(11.37,4.25),38:(11.37,1.85),44:(11.37,-5.35)}.items():check(xy(r[num])==(coord[1],-coord[0]),f'RAK {suffix} 90deg CCW manufacturer layout anchor{num}')
qfn=fps['Diodes_W-QFN2020-12_Type-US_2x2mm_P0.4mm'];qp=pads(qfn)
check(xy(qp[1])==(-.9,-.4) and xy(qp[4])==(-.4,.9) and xy(qp[7])==(.9,.4) and xy(qp[10])==(.4,-.9),'PAM pin1 and counterclockwise numbering')
check(size(qp[13])==(1,1),'PAM EP is X2/Y2 1.00mm, not X1/Y1 1.05mm lead-group span')
check(not children(parse(ROOT/'libs/sailing_device_reference.pretty/Diodes_W-QFN2020-12_Type-US_2x2mm_P0.4mm.kicad_mod'),'clearance'),'PAM footprint leaves clearance unset per KLC; catalogue spacing is a board rule')
bz=pads(fps['Mallory_PT-2040PQ_D22mm_P10mm'])
check(xy(bz[1])==(0,0) and xy(bz[2])==(10,0),'Buzzer pin1 origin and 10mm pitch')
check(all(round(p.GetDrillSize().x/1e6,5)==1.2 for p in bz.values()),'Buzzer project-selected 1.2mm finished drill for 0.8mm nominal leads')
check(not pads(fps['Battery_18650_Nominal_Envelope_Horizontal_NO_HOLDER']),'Battery envelope has no electrical pads')
for f in footprint_paths('Sailing_Device'):
    model=child(parse(f),'model');path=model[1]
    check(path.startswith('${KIPRJMOD}/') and (ROOT/path.replace('${KIPRJMOD}/','')).is_file(),f.stem+' STEP resolves locally')
    for key,expected in [('scale',['1','1','1']),('offset',['0','0','0']),('rotate',['0','0','0'])]:check(child(child(model,key),'xyz')[1:]==expected,f.stem+' '+key)
    check('${REFERENCE}' in f.read_text(),f.stem+' Fab reference exists')
models=json.loads((ROOT/'support/reports/device-model-verification.json').read_text())
check(len(models)==6 and all(v['roundtrip']=='passed' for v in models.values()),'6 STEP files independently reopened in OpenCascade')
# Subsequent, user-requested GNSS manufacturer-land migration has a separate
# before/after audit. Never claim its schematic/PCB are still byte-identical.
migration=json.loads((ROOT/'support/reports/manual-audit-2026-12-06/migration.json').read_text())
check(migration['status']=='PASS' and migration['unmodified_footprints_byte_identical']==31,'GNSS scoped migration recorded; separate audit verifies changed geometry and preservation')
preserved={}
erc=json.loads((ROOT/'support/reports/device-library-erc.json').read_text());check(not any(s['violations'] for s in erc['sheets']),'Review-sheet ERC zero violations (deliberate no-connect catalogue, not circuit validation)')
drc=json.loads((ROOT/'support/reports/device-footprints-drc.json').read_text());check(not drc['violations'],'Review-board DRC zero violations with documented Type-US board rule')
report={'status':'PASS','checks':len(checks),'details':checks,'original_project_sha256':preserved,'limitations':['Library catalogue only; no complete device circuit or routed PCB.','PAM8904E exposed pad electrical connection remains unverified.','RAK raster footprint interpretation requires manufacturing signoff.','18650 nominal envelope is not a holder/tolerance model.','Simplified STEP models; no mating/antenna/RF validation.']}
(ROOT/'support/reports/device-library-verification.json').write_text(json.dumps(report,indent=2)+'\n')
print('PASS:',len(checks),'Sailing_Device library checks; GNSS has a separate migration audit.')
