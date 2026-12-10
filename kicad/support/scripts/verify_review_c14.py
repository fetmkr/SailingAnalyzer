"""Read-only electrical/PCB regression audit against the captured C13 files."""
from pathlib import Path
from collections import Counter
import json,hashlib,xml.etree.ElementTree as E
from pypdf import PdfReader
from support_sexpr import *
K=Path(__file__).resolve().parents[2];O=K/'support/reports/review-c14';B=O/'before';ROOT=K.parent
checks={}
def ck(name,value):
    checks[name]=bool(value)
    if not value:print('FAIL:',name)
def xml(path):
    x=E.parse(path)
    return ({c.get('ref'):c for c in x.findall('.//components/comp')},
            {n.get('name'):set((p.get('ref'),p.get('pin')) for p in n.findall('node')) for n in x.findall('.//nets/net')})
bc,bn=xml(B/'netlist.xml');ac,an=xml(O/'netlist.xml')
added={'U21','C70'}
ck('only_U21_C70_added',set(ac)==set(bc)|added and len(ac)==195)
def reduced(nets):return Counter(tuple(sorted(p for p in ns if p[0] not in added)) for ns in nets.values() if any(p[0] not in added for p in ns))
ck('all_existing_electrical_connections_preserved',reduced(bn)==reduced(an))
for r in bc:
    ck('existing_component_'+r,all(ac[r].findtext(k)==bc[r].findtext(k) for k in ['tstamps','value','footprint','datasheet']))
def net(name):return next(v for k,v in an.items() if k==name or k.endswith('/'+name))
pin_net={p:n for n,ps in an.items() for p in ps}
for pin,name in [('1','USB_DM'),('6','USB_DM'),('3','USB_DP'),('4','USB_DP'),('5','VBUS_5V'),('2','GND')]:
    ck('USBLC6_pin_'+pin,pin_net['U21',pin]==name)
ck('C70_VBUS_before_OR',pin_net['C70','1']==pin_net['U21','5']==pin_net['J2','1']=='VBUS_5V' and pin_net['C70','2']=='GND')
ck('U20_6W_confirmed',ac['U20'].findtext('value')=='TMR 6-2411WI')
ck('NMEA_to_SYS_RAW_not_charger',pin_net['D13','1']==pin_net['U8','12']=='SYS_RAW' and pin_net['U7','4']=='VEXT_CHG')
ck('isolated_grounds_separate',pin_net['U16','4']==pin_net['U20','7']=='GND' and pin_net['U16','5']==pin_net['U20','1']!= 'GND')
ck('CAN_LDO_bus_side_only',net('N2K_5V')=={('C52','1'),('C54','1'),('U16','8'),('U17','3')})
ck('CAN_LDO_tab_bus_GND',pin_net['U17','2']==pin_net['U17','4']==pin_net['U20','1'])
ck('BNO_bus_separate',pin_net['U2','20']==pin_net['U1','40']=='BNO_SDA' and pin_net['U2','19']==pin_net['U1','39']=='BNO_SCL')
ck('Qwiic_direct_GPIO45',pin_net['U1','23']==pin_net['U18','3']==pin_net['R58','1']=='QWIIC_PWR_EN' and pin_net['R58','2']=='GND')
ck('Qwiic_pullups_switched',pin_net['R48','1']==pin_net['R49','1']==pin_net['J13','2']=='QWIIC_3V3')
ck('Qwiic_UI_bus_9_40',pin_net['J13','3']==pin_net['U1','28']==pin_net['U15','23']=='UI_SDA' and pin_net['J13','4']==pin_net['U1','13']==pin_net['U15','22']=='UI_SCL')
ck('UI_wake_always_powered',pin_net['U15','24']=='+3V3' and pin_net['U15','1']==pin_net['U1','27']=='UI_INT_N')
ck('removed_parts_remain_removed',not {'U6','U19','Q3','Q4','L2'}&set(ac))
for r in ['U12','U13','U14']:
    ck('AXC_1V8_3V3_'+r,ac[r].findtext('value')=='SN74AXC1T45DCKR' and pin_net[r,'1']=='+1V8_GNSS' and pin_net[r,'6']=='+3V3')
ck('AXC_directions',pin_net['U12','5']==pin_net['U14','5']=='+1V8_GNSS' and pin_net['U13','5']=='GND')
for i in range(1,5):
    r='R'+str(43+i);d='D'+str(i)
    ck('LED_HIGH_ON_'+d,pin_net[d,'1']=='GND' and pin_net[d,'2'] in {pin_net[r,'1'],pin_net[r,'2']} and ac[r].findtext('value')=='1k')
old=parse((B/'sailing_device_main.kicad_pcb').read_text());new=parse((K/'sailing_device_main.kicad_pcb').read_text())
def fps(t):return {getprop(f,'Reference'):f for f in children(t,'footprint')}
a,b=fps(old),fps(new)
ck('only_two_PCB_parts_added',set(b)==set(a)|added and len(b)==180)
for r in a:
    ck('existing_footprint_'+r,a[r]==b[r])
ck('PCB_U20_6W',getprop(b['U20'],'Value')=='TMR 6-2411WI')
badpads=[]
for r,f in b.items():
    for pad in children(f,'pad'):
        got=child(pad,'net'); got=got[-1] if got else None
        if got!=pin_net.get((r,str(pad[1]))):badpads.append([r,str(pad[1]),got,pin_net.get((r,str(pad[1])))])
ck('all_PCB_pads_match_schematic',not badpads)
ck('outline_and_isolation_unchanged',children(new,'gr_rect')==children(old,'gr_rect') and children(new,'zone')==children(old,'zone'))
ck('four_copper_layers',len([l for l in child(new,'layers')[1:] if l[1].endswith('.Cu')])==4)
ck('unrouted',not children(new,'segment') and not children(new,'via') and not list(walk(new,'filled_polygon')))
root=parse((K/'sailing_device_main.kicad_sch').read_text())
paths=[K/'sailing_device_main.kicad_sch']+[K/getprop(s,'Sheetfile') for s in children(root,'sheet')]
pages=[parse(p.read_text()) for p in paths]
ck('eleven_A4_sheets',len(pages)==11 and all(child(p,'paper')==['paper','A4'] for p in pages))
parts={getprop(s,'Reference'):s for page in pages for s in children(page,'symbol')}
for r in ['Q6','U7','J5','BT1']:ck('coachboat_omits_'+r,'omit in NMEA wired build' in getprop(parts[r],'Assembly_Variant'))
for r in added:
    s=parts[r];ck('new_PCB_path_'+r,child(b[r],'path')[1] in [v[1]+'/'+child(s,'uuid')[1] for v in walk(child(s,'instances'),'path')])
    ck('new_part_values_and_lands_'+r,getprop(b[r],'Value')==ac[r].findtext('value') and b[r][1]==ac[r].findtext('footprint'))
lib=parse((K/'libs/sailing_device_reference.kicad_sym').read_text())
ls={s[1]:s for s in children(lib,'symbol')}
for r in added:
    lid=child(parts[r],'lib_id')[1];name=lid.split(':')[-1]
    cache=next(s for page in pages for s in children(child(page,'lib_symbols'),'symbol') if s[1]==lid)
    ck('cache_'+r,[name if i==1 else v for i,v in enumerate(cache)]==ls[name])
    ck('pad_pin_numbers_'+r,{str(p[1]) for p in children(b[r],'pad')}=={child(p,'number')[1] for p in walk(ls[name],'pin')})
libhash=json.loads((O/'library-hashes.json').read_text())
ck('all_library_files_unchanged',all(hashlib.sha256((K/p).read_bytes()).hexdigest()==h for p,h in libhash.items()))
ck('project_settings_unchanged',(K/'sailing_device_main.kicad_pro').read_bytes()==(B/'sailing_device_main.kicad_pro').read_bytes())
rules=(K/'sailing_device_main.kicad_dru').read_text()
ck('only_two_local_clearance_rules',rules.count('(rule ')==2 and rules.count('(min 0.15mm)')==2 and all(f"A.memberOfFootprint('{r}') && B.memberOfFootprint('{r}')" in rules for r in ['U3','U8']))
def erc_vios(path):
    d=json.loads(path.read_text());return Counter((v['type'],v['severity'],v['description'],tuple(sorted(i['uuid'] for i in v['items']))) for s in d['sheets'] for v in s['violations'])
erc=erc_vios(O/'erc.json');drc=json.loads((O/'drc.json').read_text())
ck('ERC_original_EP13_only',erc==erc_vios(K/'support/reports/review-c13/erc.json') and sum(erc.values())==1)
ck('no_spacing_short_courtyard_or_other_DRC',not drc['violations'])
held=json.loads((O/'held-hashes.json').read_text())
changed=[p for p,h in held.items() if hashlib.sha256((ROOT/p).read_bytes()).hexdigest()!=h]
ck('86_held_files_unchanged',not changed and len(held)==86)
pdf=PdfReader(K/'support/preview/main-circuits.pdf')
ck('PDF_eleven_A4',len(pdf.pages)==11 and all(abs(float(p.mediabox.width)*25.4/72-297)<.1 and abs(float(p.mediabox.height)*25.4/72-210)<.1 for p in pdf.pages))
ck('PDF_USB_ESD_present','U21' in pdf.pages[4].extract_text() and 'USBLC6-2SC6' in pdf.pages[4].extract_text())
out={'revision':'C14','passed':all(checks.values()),'checks':checks,'schematic_components':len(ac),'pcb_footprints':len(b),'nets':len(an),'ERC_remaining':sum(erc.values()),'DRC_other':len(drc['violations']),'unconnected_items':len(drc['unconnected_items']),'held_files':len(held),'changed_held_files':changed,'badpads':badpads,'sha256':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths+[K/'sailing_device_main.kicad_pcb',K/'sailing_device_main.kicad_dru',O/'netlist.xml',K/'support/preview/main-circuits.pdf']}}
(O/'verification.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({k:v for k,v in out.items() if k not in {'checks','sha256'}},ensure_ascii=False));print('Checks:',len(checks))
if not out['passed']:raise SystemExit(1)
