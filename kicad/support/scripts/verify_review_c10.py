"""Independent C10 netlist, placement, publication and purchase-list checks."""
from pathlib import Path
import json, hashlib, xml.etree.ElementTree as ET
from support_sexpr import *
from pypdf import PdfReader
from openpyxl import load_workbook

K=Path(__file__).resolve().parents[2]
O=K/'support/reports/review-c10'; B=O/'before/kicad'
checks=[]
def ck(name, value):
    checks.append({'check':name,'pass':bool(value)})
    assert value, name
def nm(p):
    return {(z.get('ref'),z.get('pin')):n.get('name') for n in ET.parse(p).findall('.//nets/net') for z in n.findall('node')}
removed={'U19','C65','R77','R78','R79','TP13','R59'}
added={'U20','D13','C67','C68','C69'}
old=nm(B/'support/reports/main-netlist.xml'); new=nm(K/'support/reports/main-netlist.xml')
expected={k:v for k,v in old.items() if k[0] not in removed}
expected.update({('U1','23'):'QWIIC_PWR_EN',('U15','19'):'unconnected-(U15-P16-Pad19)',('U15','20'):'unconnected-(U15-P17-Pad20)',('R48','1'):'QWIIC_3V3',('R49','1'):'QWIIC_3V3',('J13','3'):'UI_SDA',('J13','4'):'UI_SCL'})
extra={
 'U20':{'1':'/NMEA2000 CAN/N2K_GND','2':'/NMEA2000 CAN/N2K_VIN','3':'unconnected-(U20-REMOTE-Pad3)','5':'unconnected-(U20-NC-Pad5)','6':'NMEA_ISO_5V','7':'GND','8':'unconnected-(U20-NC-Pad8)'},
 'D13':{'1':'VEXT_CHG','2':'NMEA_ISO_5V'},
 'C67':{'1':'/NMEA2000 CAN/N2K_VIN','2':'/NMEA2000 CAN/N2K_GND'},
 'C68':{'1':'NMEA_ISO_5V','2':'GND'},'C69':{'1':'NMEA_ISO_5V','2':'GND'}}
expected.update({(r,p):v for r,pins in extra.items() for p,v in pins.items()})
ck('Entire netlist equals scoped Qwiic and isolated-power changes',new==expected)
tree=ET.parse(K/'support/reports/main-netlist.xml')
components={x.get('ref'):x for x in tree.findall('.//components/comp')}
ck('193 schematic component references',len(components)==193)
ck('Fixed-direction GNSS translators retained',all('AXC1T45' in components[r].findtext('value') for r in ['U12','U13','U14']))
pcb=parse((K/'sailing_device_main.kicad_pcb').read_text()); prev=parse((B/'sailing_device_main.kicad_pcb').read_text())
fp={getprop(f,'Reference'):f for f in children(pcb,'footprint')}; oldfp={getprop(f,'Reference'):f for f in children(prev,'footprint')}
ck('178 footprints; exactly seven removed and five added',len(fp)==178 and oldfp.keys()-fp.keys()==removed and fp.keys()-oldfp.keys()==added)
ck('Four copper layers, zero tracks/vias/fills',len([x for x in child(pcb,'layers')[1:] if x[1].endswith('.Cu')])==4 and not children(pcb,'segment') and not children(pcb,'via') and not list(walk(pcb,'filled_polygon')))
edges=[x for x in children(pcb,'gr_line') if child(x,'layer')[1]=='Edge.Cuts']
pts=[tuple(map(float,child(e,k)[1:])) for e in edges for k in ['start','end']]
ck('100 x 62 mm outline',max(x for x,y in pts)-min(x for x,y in pts)==100 and max(y for x,y in pts)-min(y for x,y in pts)==62)
for ref,f in fp.items():
    for pad in children(f,'pad'):
        if child(pad,'net') and (ref,pad[1]) in new:
            ck(ref+'.'+pad[1]+' PCB net matches schematic',child(pad,'net')[-1]==new[ref,pad[1]])
for ref in ['U1','U2','U10']:
    ck(ref+' core placement retained',child(fp[ref],'at')==child(oldfp[ref],'at') and child(fp[ref],'layer')==child(oldfp[ref],'layer'))
ck('Power/CAN/SD/buzzer follow sketch left to right',float(child(fp['U8'],'at')[1])<float(child(fp['U16'],'at')[1])<float(child(fp['J9'],'at')[1])<float(child(fp['BZ1'],'at')[1]))
pads={p[1]:p for p in children(fp['U20'],'pad')}
ck('TMR actual seven pins and normal drill/pads',set(pads)=={'1','2','3','5','6','7','8'} and all(list(map(float,child(p,'size')[1:]))==[1.7,1.7] and float(child(p,'drill')[1])==0.9 for p in pads.values()))
root=parse((K/'sailing_device_main.kicad_sch').read_text())
schematics=[K/'sailing_device_main.kicad_sch']+[K/getprop(s,'Sheetfile') for s in children(root,'sheet')]
ck('Eleven sheets with one-level hierarchy',len(schematics)==11 and all(not children(parse(p.read_text()),'sheet') for p in schematics[1:]))
for p in schematics:ck(p.name+' landscape A4',child(parse(p.read_text()),'paper')==[Atom('paper'),'A4'])
def erc(p):return [v for s in json.loads(p.read_text())['sheets'] for v in s['violations']]
ck('ERC only same pre-existing PAM EP13 issue',erc(K/'support/reports/main-erc.json')==erc(B/'support/reports/main-erc.json'))
dr=json.loads((O/'drc.json').read_text()); olddr=json.loads((K/'support/reports/review-c9/drc.json').read_text())
def sig(v):return (v['type'],v['description'],tuple(sorted(i.get('uuid','') for i in v.get('items',[]))))
ck('22 DRC findings all unchanged internal land clearances',len(dr['violations'])==22 and set(map(sig,dr['violations']))==set(map(sig,olddr['violations'])))
pdf=PdfReader(K/'support/preview/main-circuits.pdf')
ck('Export has eleven landscape A4 pages',len(pdf.pages)==11 and all(abs(float(p.mediabox.width)-841.89)<1 and abs(float(p.mediabox.height)-595.28)<1 for p in pdf.pages))
pl=json.loads((K/'support/reports/parts-list/pl-data.json').read_text())
refs={r['ref'] for r in pl['components']}
ck('PL exactly matches all 193 live schematic references',refs==components.keys())
ck('Compact PL has 80 non-overlapping groups',len(pl['boards']['main'])==80 and sum(len(r['members']) for r in pl['boards']['main'])==193 and set(r for g in pl['boards']['main'] for r in g['members'])==refs)
ck('TXS candidate excluded from live PL',not any('TXS0102' in r['value'] for r in pl['components']))
pinpath=K/'support/reports/module-pinmap.json'; pin=json.loads(pinpath.read_text())
cross=0
for row in pin['gpio_rows']:
    pad=row['rak_pad']
    if pad.isdigit() and row['net']!='NC':
        ck('GPIO'+str(row['gpio'])+' pin table matches netlist',new['U1',pad].lstrip('/')==row['net']);cross+=1
ck('22 connected GPIO rows checked',cross==22)
ck('Pinmap reference set current',set(pin['board_by_ref'])==refs)
pin['doc_sha256']=hashlib.sha256((K/'support/docs/module-pinmap.md').read_bytes()).hexdigest()
pinpath.write_text(json.dumps(pin,ensure_ascii=False,indent=2)+'\n')
wp=K.parent/'outputs/01a24af4-7313-7d73-ad4b-991217d8d4cc/경기정_통합보드_PL.xlsx'
w=load_workbook(wp)
ck('U20 package/purchase/JLC links current',w['통합 PL']['D90'].hyperlink.target=='https://www.tracopower.com/products/tmr6wi.pdf' and '9383642' in w['통합 PL']['G90'].hyperlink.target and 'C7401038' in w['통합 PL']['H90'].hyperlink.target)
ck('U20 stock honestly unknown',w['통합 PL']['H90'].value=='미확인')
out={'revision':'C10','date':'2026-12-09','checks_passed':len(checks),'checks':checks,'removed':sorted(removed),'added':sorted(added),'remaining':{'ERC':1,'DRC':22,'unrouted':len(dr['unconnected_items']),'parity':'Not run; no claim that earlier unrelated parity findings are resolved'},'limitations':['Nominal 12V prototype; NMEA connector 9V endpoint not guaranteed after D5 drop','1A system diode path including charging; peak/thermal/EMC testing pending','No firmware recovery implementation or hardware/RF validation','FigJam web source not edited','Antenna parts/keepouts not finalized; manufacturer-ready routing not completed']}
(O/'verification.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({k:v for k,v in out.items() if k!='checks'},ensure_ascii=False))
