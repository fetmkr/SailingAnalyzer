#!/usr/bin/env python3
"""Independent netlist, pin/land and preservation checks after charger replacement."""
from pathlib import Path
import collections, hashlib, json, xml.etree.ElementTree as ET
from support_sexpr import parse, dump, children, child, walk, getprop
R=Path(__file__).resolve().parents[2];B=R/'support/reports/tp4054-before/kicad'
L='sailing_device_reference';checks=[]
def ck(name,truth):
    checks.append({'check':name,'pass':bool(truth)})
    assert truth,name
def readnet(p):
    t=ET.parse(p).getroot();cs=t.findall('components/comp');count=collections.Counter(c.get('ref') for c in cs)
    ck(str(p.name)+': unique components',all(v==1 for v in count.values()))
    nets={};groups={}
    for n in t.findall('nets/net'):
        nodes=frozenset((p.get('ref'),p.get('pin')) for p in n.findall('node'))
        for node in nodes:nets[node]=n.get('name');groups[node]=nodes
    return {c.get('ref'):c for c in cs},nets,groups
before,bn,bg=readnet(B/'support/reports/support-netlist.xml');after,an,ag=readnet(R/'support/reports/support-netlist.xml')
retired={'R30','R31','R32','RT1'};changed={'U7','J6','C23','C24','C25','R27','R28','R29'};added={'D8','D9','D10','D11','D12','Q6'}
ck('removed BQ24074 support parts',set(before)-set(after)==retired)
ck('added RAK source selection parts',set(after)-set(before)==added)
ck('component count 213',len(after)==213)
unchanged=set(before)-retired-changed
for ref in sorted(unchanged):
    for prop in ('value','footprint'):ck(ref+' preserved '+prop,before[ref].findtext(prop)==after[ref].findtext(prop))
for node in bn:
    if node[0] not in unchanged:continue
    ck(str(node)+' unaffected connection graph',frozenset(n for n in bg[node] if n[0] in unchanged)==frozenset(n for n in ag[node] if n[0] in unchanged))
expected={
 'U7':{2:'GND',3:'VBAT_PROT',4:'VEXT_CHG'},
 'D8':{1:'VEXT_CHG',2:'VBUS_5V'},'D9':{1:'VEXT_CHG',2:'SOLAR_5V'},
 'D10':{1:'SYS_RAW',2:'VEXT_CHG'},'D11':{1:'VEXT_CHG',2:'GND'},'D12':{2:'VEXT_CHG'},
 'Q6':{1:'VEXT_CHG',2:'SYS_RAW',3:'VBAT_PROT'},
 'R27':{2:'GND'},'R29':{1:'VEXT_CHG',2:'GND'},
 'C23':{1:'VEXT_CHG',2:'GND'},'C24':{1:'VBAT_PROT',2:'GND'},'C25':{1:'SYS_RAW',2:'GND'},'J6':{1:'SOLAR_5V',2:'GND'}}
for ref,pins in expected.items():
    for pin,net in pins.items():ck(f'{ref}.{pin}={net}',an[(ref,str(pin))]==net)
for a,b in [(('D12','1'),('R28','1')),(('R28','2'),('U7','1')),(('U7','5'),('R27','1'))]:ck(str(a)+' connected '+str(b),an[a]==an[b])
ck('battery negative remains protected',an[('J5','2')]=='CELL_MINUS' and an[('J5','2')]!=an[('U7','2')])
for ref,value in {'U7':'TP4054','R27':'2.7k 1%','R28':'1k','R29':'4.7k','C23':'10uF / 16V','C24':'10uF / 16V','C25':'100nF / 16V','Q6':'NCE40P05Y'}.items():ck(ref+' value',after[ref].findtext('value')==value)
ck('old charger absent',not any('BQ24074' in c.findtext('value','') for c in after.values()))
lib=parse((R/f'libs/{L}.kicad_sym').read_text());defs={s[1]:s for s in children(lib,'symbol')}
old=parse((B/f'libs/{L}.kicad_sym').read_text())
for s in children(old,'symbol'):ck('preserved existing library '+s[1],s==defs[s[1]])
sch=parse((R/'sheets/support_charger_tp4054.kicad_sch').read_text());cached={s[1].split(':')[-1]:s for s in children(child(sch,'lib_symbols'),'symbol')}
pins={'TP4054_42_SOT235':{'1':'CHRG','2':'GND','3':'BAT','4':'VCC','5':'PROG'},'NCE40P05Y':{'1':'G','2':'S','3':'D'},'MBR140SFT1G':{'1':'K','2':'A'},'LBZT52B5V6T1G':{'1':'K','2':'A'}}
dimensions={'TP4054_42_SOT235':(1.325,.6,1.1375),'NCE40P05Y':(1.475,.6,.9375),'MBR140SFT1G':(1.25,1.22,1.475),'LBZT52B5V6T1G':(.91,1.22,1.64)}
for name,pinmap in pins.items():
    s=defs[name];ck(name+' manufacturer pin table',{child(p,'number')[1]:child(p,'name')[1] for p in walk(s,'pin')}==pinmap)
    cache=list(cached[name]);cache[1]=name;ck(name+' library/cache match',cache==s)
    f=R/('libs/'+getprop(s,'Footprint').replace(':','.pretty/')+'.kicad_mod');fp=parse(f.read_text());pads=[p for p in children(fp,'pad') if p[1]]
    ck(name+' all physical pins have pads',{p[1] for p in pads}==set(pinmap))
    sx,sy,cx=dimensions[name]
    for p in pads:
        ck(name+' pad'+p[1]+' land dimensions',all(abs(float(v)-e)<1e-6 for v,e in zip(child(p,'size')[1:3],(sx,sy))) and abs(abs(float(child(p,'at')[1]))-cx)<1e-6)
    for m in children(fp,'model'):
        ck(name+' local STEP',m[1].startswith('${KIPRJMOD}/') and (R/m[1].replace('${KIPRJMOD}/','')).is_file())
ck('PCB preserved / explicitly pending synchronization',(R/(L+'.kicad_pcb')).read_bytes()==(B/(L+'.kicad_pcb')).read_bytes())
erc=(R/'support/reports/support-erc.rpt').read_text();ck('ERC only existing PAM EP13','ERC messages: 1  Errors 1  Warnings 0' in erc and 'U3 Pin 13' in erc)
pdf=json.loads((R/'support/reports/support-pdf-a4.json').read_text());ck('15 uniform landscape A4 pages',pdf['status']=='PASS' and pdf['page_count']==15 and pdf['page_size_mm']==[297,210])
report={'date':'2026-12-08','status':'PASS','checks':len(checks),'details':checks,'component_count':len(after),'calculated_charge_current_A':1200/(2700+4000/3),'limits':['Static connectivity and nominal lands only; no hardware thermal/current/EMI verification.','PCB is the prior placement and is not synchronized.','PAM8904E EP13 remains unresolved; coach power and USB-C front-end conversion remain pending.']}
(R/'support/reports/tp4054-verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print('PASS',len(checks),'checks;213 components;15 A4 pages; GPIO and protection preserved.')
