"""One-time, backed-up C15: direct RTC buttons, PPS relocation and unused-port bias.

Reads current CAD. Does not regenerate historical circuits or touch held workbooks.
"""
from pathlib import Path
from copy import deepcopy
import hashlib, json, shutil, uuid, subprocess, os
from support_sexpr import *

K = Path(__file__).resolve().parents[2]
O = K / 'support/reports/review-c15'
B = O / 'before'
assert not B.exists(), 'C15 already started; inspect current files rather than rerunning'
B.mkdir(parents=True)
files = [K/'sailing_device_main.kicad_sch', K/'sailing_device_main.kicad_pcb',
         K/'sailing_device_main.kicad_pro', K/'sailing_device_main.kicad_dru',
         *sorted((K/'sheets').glob('*.kicad_sch'))]
for p in files:
    dst=B/p.relative_to(K); dst.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(p,dst)
shutil.copy2(K/'support/reports/main-netlist.xml',B/'netlist.xml')
shutil.copy2(K/'support/preview/main-circuits.pdf',B/'main-circuits.pdf')
held=json.loads((K/'support/reports/review-c14/held-hashes.json').read_text())
hashes={p:hashlib.sha256((K.parent/p).read_bytes()).hexdigest() for p in held}
(O/'held-hashes.json').write_text(json.dumps(hashes,indent=2)+'\n')
for p in [K.parent/'AGENTS.md',K/'AGENTS.md',K.parent/'specs/README.md',K/'README.md',
          K/'support/README.md',*sorted((K/'support/docs').glob('*.md')),
          K/'support/reports/module-pinmap.json',K/'support/reports/connector-pinmap.json',
          K/'support/reports/connector-pinmap.csv']:
    if p.exists():
        dst=B/'docs'/p.relative_to(K.parent);dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dst)
(O/'library-hashes.json').write_text(json.dumps({str(p.relative_to(K)):hashlib.sha256(p.read_bytes()).hexdigest() for p in (K/'libs').rglob('*') if p.is_file()},indent=2)+'\n')
(O/'firmware-hashes.json').write_text(json.dumps({str(p.relative_to(K.parent)):hashlib.sha256(p.read_bytes()).hexdigest() for base in ['firmware-idf/main','firmware-idf/sdkconfig.defaults','firmware-rak/include','firmware-rak/src','firmware-rak/rakwireless/boards'] for p in ((K.parent/'lora-range-test'/base).rglob('*') if (K.parent/'lora-range-test'/base).is_dir() else [K.parent/'lora-range-test'/base]) if p.is_file()},indent=2)+'\n')

def uid():return str(uuid.uuid4())
def n(v):return Atom(str(round(float(v),6)))
def xy(v):return tuple(round(float(x),5) for x in child(v,'at')[1:3])
def save(path,t):path.write_text('(\n'+'\n'.join(dump(x) for x in t)+'\n)\n')
def wire(t,a,b):
    assert a[0]==b[0] or a[1]==b[1]
    t.append(parse(f'(wire (pts (xy {a[0]} {a[1]}) (xy {b[0]} {b[1]})) (stroke (width 0) (type default)) (uuid "{uid()}"))'))
def label(t,name,x,y):
    t.append(parse(f'(global_label "{name}" (shape passive) (at {x} {y} 0) (effects (font (size 1.016 1.016)) (justify left)) (uuid "{uid()}"))'))
def text(t,s,x,y,size=1.016):
    t.append(parse(f'(text {json.dumps(s)} (at {x} {y} 0) (effects (font (size {size} {size})) (justify left)) (uuid "{uid()}"))'))
def nc(t,x,y):t.append(parse(f'(no_connect (at {x} {y}) (uuid "{uid()}"))'))
def remove_wire(t,a,b):
    found=[w for w in children(t,'wire') if {tuple(round(float(v),5) for v in p[1:]) for p in child(w,'pts')[1:]}=={a,b}]
    assert len(found)==1,(a,b,len(found))
    t.remove(found[0])

rootpath=K/'sailing_device_main.kicad_sch'
root=parse(rootpath.read_text())
rename={'UI_INT_N':'PANEL_BUTTON_N','HOST_PPS_3V3':'PANEL_BUTTON2_N','DISP_SCK_HOST':'HOST_PPS_3V3'}
for l in children(root,'global_label'):
    if l[1] in rename:l[1]=rename[l[1]]
for s in children(root,'symbol'):
    if getprop(s,'Reference')=='J1':
        setprop(s,'Design_Note','USB J2/GPIO19/20 is the development/programming console. J1.3/4 are GNSS-shared TX43/RX44 observation pads, not an independent UART. Do not attach a second TX to RX44 while GNSS drives it. 1=3V3,2=GND,5=BOOT_N,6=RESET_N.')
for t in children(root,'text'):
    t[1]=t[1].replace('PPS21','PPS41').replace('USB19/20; LoRa SPI is internal. Existing GPIO assignments preserved.','USB19/20: development console. Buttons: GPIO2/21 direct wake. GNSS PPS: GPIO41.')
text(root,'J1 TX43/RX44: shared GNSS probe pads.\nUse J2 USB for firmware and console; no second UART TX here.',165.1,151.13)
save(rootpath,root)

path=K/'sheets/main_ui.kicad_sch';t=parse(path.read_text())
parts={getprop(s,'Reference'):s for s in children(t,'symbol')}
template=deepcopy(parts['R60'])
# Remove only the two expander-to-button branches; retain all harness protection/filter parts.
for a,b in [((81.28,66.04),(110.49,66.04)),((110.49,66.04),(110.49,81.28)),((110.49,81.28),(154.94,81.28)),
            ((81.28,68.58),(107.95,68.58)),((107.95,68.58),(107.95,127.0)),((107.95,127.0),(154.94,127.0))]:
    remove_wire(t,a,b)
wire(t,(118.11,81.28),(154.94,81.28));wire(t,(118.11,127.0),(154.94,127.0))
# INT is no longer required: disconnect it, reuse its pull-up resistor as P04 pull-down.
for a,b in [((45.72,60.96),(40.64,60.96)),((20.32,74.93),(20.32,69.85)),((20.32,85.09),(20.32,90.17))]:remove_wire(t,a,b)
for l in list(children(t,'global_label')):
    if l[1]=='UI_INT_N' or xy(l)==(20.32,69.85):t.remove(l)
nc(t,45.72,60.96)
for c in list(children(t,'no_connect')):
    if xy(c) in [(81.28,93.98),(81.28,96.52)]:t.remove(c)
for pin,y,name in [(8,66.04,'UI_SPARE_P04'),(9,68.58,'UI_SPARE_P05'),(19,93.98,'UI_SPARE_P16'),(20,96.52,'UI_SPARE_P17')]:
    wire(t,(81.28,y),(86.36,y));label(t,name,86.36,y)
for ref,x,name in [('R60',20.32,'UI_SPARE_P04'),('R82',48.26,'UI_SPARE_P05'),('R83',76.2,'UI_SPARE_P16'),('R84',104.14,'UI_SPARE_P17')]:
    s=parts['R60'] if ref=='R60' else deepcopy(template)
    ox,oy=xy(s);y=123.19
    for a in walk(s,'at'):a[1]=n(float(a[1])+x-ox);a[2]=n(float(a[2])+y-oy)
    if ref!='R60':
        for u in walk(s,'uuid'):u[1]=uid()
        for r in walk(child(s,'instances'),'reference'):r[1]=ref
        setprop(s,'Reference',ref);t.append(s)
    setprop(s,'Design_Note',f'C15: 10k pull-down for unused TCA9535 {name[-3:]}; defined at POR and sleep. TI TCA9535 RevF pin-table note.')
    wire(t,(x,118.11),(x,113.03));label(t,name,x,113.03)
    wire(t,(x,128.27),(x,133.35));label(t,'GND',x,133.35)
for s in children(t,'text'):
    if s[1].startswith('LED:'):
        s[1]='LED: HIGH = ON, LOW = OFF. Write output latch LOW before enabling outputs.\nButtons: direct ESP32 GPIO2/21, active LOW; both support EXT1 ANY_LOW wake.\nU15 INT is NC. P04/P05/P16/P17 have 10k pull-downs; no I2C read needed for buttons.'
    elif s[1].startswith('UI pull-ups'):
        s[1]='UI pull-ups still follow QWIIC_3V3; GPIO45 controls its supply.\nButtons remain readable when Qwiic is OFF or the UI bus is stuck.'
text(t,'TO ESP32 GPIO2',118.11,72.39)
text(t,'TO ESP32 GPIO21',118.11,118.11)
save(path,t)

path=K/'sheets/main_expansion.kicad_sch';t=parse(path.read_text())
for l in children(t,'global_label'):
    if l[1]=='DISP_SCK_HOST':l[1]='HOST_PPS_3V3'
    elif l[1]=='DISP_SCK':l[1]='PPS_MON'
for s in children(t,'symbol'):
    ref=getprop(s,'Reference')
    if ref=='R75':setprop(s,'Design_Note','C15: optional 33R link from GNSS PPS/GPIO41 to J12.3 PPS_MON. Default DNP. Input/observation only; GPIO41 is no longer a display clock.')
    if ref=='J12':setprop(s,'Design_Note','1=3V3 via R76;2=GND;3=PPS_MON via DNP R75;4=GPIO38 via R73;5=GPIO42 via R74;6=EXP P12;7=EXP P13;8=EXP P14. No fitted connector. Pin3 is observation only, not SPI SCK.')
for s in children(t,'text'):
    s[1]=s[1].replace('3V3 via R76; GPIO41/38/42 via R75/R73/R74; EXP P12/P13/P14.','3V3 via R76; PPS monitor via R75; GPIO38/42 via R73/R74; EXP P12/P13/P14.').replace('TCA4307 removed. U15 P16/P17 are not used for recovery.','GPIO41 is GNSS PPS input, not display SCK. J12.3 is observation only.')
save(path,t)
# Keep all active sheets at one release stamp; retain every symbol/position outside the explicit edits.
for path in [rootpath,*sorted((K/'sheets').glob('*.kicad_sch'))]:
    t=parse(path.read_text());title=child(t,'title_block')
    child(title,'rev')[1]='C15';child(title,'date')[1]='2026-12-09'
    for s in children(t,'text'):s[1]=s[1].replace('PPS21','PPS41')
    assert child(t,'paper')==['paper','A4']
    save(path,t)
env=os.environ.copy();env['FONTCONFIG_FILE']='/private/tmp/sailing-support-fontconfig.xml'
subprocess.run(['/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli','sch','export','netlist','--format','kicadxml','-o',str(O/'netlist.xml'),str(rootpath)],env=env,check=True)
print('C15 schematic saved: buttons GPIO2/21; PPS41; R60 reused, R82-R84 added.')
