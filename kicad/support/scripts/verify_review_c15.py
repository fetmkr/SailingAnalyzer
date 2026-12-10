"""Read-only C15 electrical and physical regression checks against captured C14."""
from pathlib import Path
from collections import Counter
from copy import deepcopy
import json,hashlib,xml.etree.ElementTree as E
from pypdf import PdfReader
from support_sexpr import *
K=Path(__file__).resolve().parents[2];ROOT=K.parent;O=K/'support/reports/review-c15';B=O/'before'
checks={}
def ck(name,ok):
 checks[name]=bool(ok)
 if not ok:print('FAIL',name)
def netlist(path):
 x=E.parse(path);return ({c.get('ref'):c for c in x.findall('.//components/comp')},{n.get('name'):{(p.get('ref'),p.get('pin')) for p in n.findall('node')} for n in x.findall('.//nets/net')})
bc,bn=netlist(B/'netlist.xml');ac,an=netlist(O/'netlist.xml');pn={p:n for n,ns in an.items() for p in ns}
added={'R82','R83','R84'}
ck('only_three_bias_resistors_added',set(ac)==set(bc)|added)
changed={('U1','18'),('U1','27'),('U1','41'),('U15','1'),('U15','8'),('U15','9'),('U15','19'),('U15','20'),('R60','1'),('R60','2'),('R75','1')}
def unchanged(nets):
 return Counter(tuple(sorted(q for q in ns if q not in changed and q[0] not in added)) for ns in nets.values() if any(q not in changed and q[0] not in added for q in ns))
ck('all_other_connections_preserved',unchanged(bn)==unchanged(an))
expected={
 'PANEL_BUTTON_N':{('U1','27'),('R13','2'),('R14','2'),('C16','1')},
 'PANEL_BUTTON2_N':{('U1','41'),('R17','2'),('R18','2'),('C18','1')},
 'HOST_PPS_3V3':{('U1','18'),('U14','4'),('R75','1')},
 'PPS_MON':{('J12','3'),('R75','2')},
 'UI_SPARE_P04':{('U15','8'),('R60','1')},'UI_SPARE_P05':{('U15','9'),('R82','1')},
 'UI_SPARE_P16':{('U15','19'),('R83','1')},'UI_SPARE_P17':{('U15','20'),('R84','1')}}
for name,pins in expected.items():ck('net_'+name,an.get(name)==pins)
for r in ['R60','R82','R83','R84']:ck('pulldown_'+r,pn[r,'2']=='GND' and ac[r].findtext('value')=='10k')
ck('U15_INT_disconnected',an[pn['U15','1']]=={('U15','1')} and 'unconnected' in pn['U15','1'])
ck('button_pullups_always_on',pn['R13','1']==pn['R17','1']=='+3V3')
ck('USB_and_UART_preserved',pn['U1','2']=='USB_DM' and pn['U1','3']=='USB_DP' and pn['U1','7']=='HOST_TX_3V3' and pn['U1','6']=='HOST_RX_3V3')
for r in bc:ck('component_preserved_'+r,all(ac[r].findtext(k)==bc[r].findtext(k) for k in ['tstamps','value','footprint','datasheet']))
old=parse((B/'sailing_device_main.kicad_pcb').read_text());new=parse((K/'sailing_device_main.kicad_pcb').read_text())
af={getprop(f,'Reference'):f for f in children(old,'footprint')};bf={getprop(f,'Reference'):f for f in children(new,'footprint')}
ck('three_PCB_footprints_added',set(bf)==set(af)|added)
def geometry(f):
 f=deepcopy(f)
 for p in children(f,'pad'):p[:]=[v for v in p if not(isinstance(v,list) and v[0]=='net')]
 f[:]=[v for v in f if not(isinstance(v,list) and v[0]=='property' and v[1]=='Design_Note')]
 return f
for r in af:ck('existing_geometry_'+r,geometry(af[r])==geometry(bf[r]))
bad=[]
for r,f in bf.items():
 for p in children(f,'pad'):
  got=child(p,'net');got=got[-1] if got else None
  if got!=pn.get((r,str(p[1]))):bad.append([r,str(p[1]),got,pn.get((r,str(p[1])))])
ck('all_board_pads_match_schematic',not bad)
ck('four_layers_unrouted',len([l for l in child(new,'layers')[1:] if l[1].endswith('.Cu')])==4 and not children(new,'segment') and not children(new,'via') and not list(walk(new,'filled_polygon')))
ck('outline_isolation_unchanged',children(old,'gr_rect')==children(new,'gr_rect') and children(old,'zone')==children(new,'zone'))
for name in ['sailing_device_main.kicad_pro','sailing_device_main.kicad_dru']:ck(name+'_unchanged',(K/name).read_bytes()==(B/name).read_bytes())
pages=[K/'sailing_device_main.kicad_sch',*sorted((K/'sheets').glob('*.kicad_sch'))]
trees=[parse(p.read_text()) for p in pages]
ck('eleven_A4_C15_sheets',len(trees)==11 and all(child(t,'paper')==['paper','A4'] and child(child(t,'title_block'),'rev')[1]=='C15' for t in trees))
parts={getprop(s,'Reference'):s for t in trees for s in children(t,'symbol')}
ck('PPS_monitor_link_still_DNP',child(parts['R75'],'dnp')[1]=='yes')
ck('unused_INT_visible_NC',any(child(n,'at')[1:]==['45.72','60.96'] for t in trees for n in children(t,'no_connect')))
for r in added:ck('new_footprint_path_'+r,child(bf[r],'path')[1] in [v[1]+'/'+child(parts[r],'uuid')[1] for v in walk(child(parts[r],'instances'),'path')])
def errs(path):
 d=json.loads(path.read_text());return Counter((v['type'],v['severity'],tuple(sorted(i['uuid'] for i in v['items']))) for s in d['sheets'] for v in s['violations'])
erc=errs(O/'erc.json');drc=json.loads((O/'drc.json').read_text())
ck('ERC_only_existing_PAM_EP13',erc==errs(K/'support/reports/review-c14/erc.json') and sum(erc.values())==1)
ck('DRC_no_new_spacing_or_shorts',not drc['violations'])
for name,base in [('held-hashes',ROOT),('library-hashes',K),('firmware-hashes',ROOT)]:
 hashes=json.loads((O/(name+'.json')).read_text());ck(name+'_unchanged',all(hashlib.sha256((base/p).read_bytes()).hexdigest()==h for p,h in hashes.items()))
pdf=PdfReader(K/'support/preview/main-circuits.pdf')
ck('PDF_11_landscape_A4',len(pdf.pages)==11 and all(abs(float(p.mediabox.width)*25.4/72-297)<.1 and abs(float(p.mediabox.height)*25.4/72-210)<.1 for p in pdf.pages))
ck('PDF_direct_buttons','TO ESP32 GPIO2' in pdf.pages[2].extract_text() and 'TO ESP32 GPIO21' in pdf.pages[2].extract_text())
ck('PDF_PPS_monitor','PPS_MON' in pdf.pages[6].extract_text())
for a,b in [('support/preview/main-circuits.pdf','support/preview/support-circuits.pdf'),('support/reports/main-netlist.xml','support/reports/support-netlist.xml'),('support/reports/main-netlist.xml','support/reports/review-c15/netlist.xml')]:ck('same_'+b,(K/a).read_bytes()==(K/b).read_bytes())
pins=json.loads((K/'support/reports/module-pinmap.json').read_text())
for gpio,name in [(2,'PANEL_BUTTON_N'),(21,'PANEL_BUTTON2_N'),(41,'HOST_PPS_3V3')]:ck('pinmap_GPIO'+str(gpio),next(r for r in pins['gpio_rows'] if r['gpio']==gpio)['net']==name)
out={'revision':'C15','passed':all(checks.values()),'schematic_components':len(ac),'pcb_footprints':len(bf),'nets':len(an),'ERC_remaining':sum(erc.values()),'DRC_other':len(drc['violations']),'unconnected_items':len(drc['unconnected_items']),'checks':checks,'badpads':bad,'held_files':86,'note':'Static connectivity/placement review; firmware and physical wake/EMC/thermal tests pending.'}
(O/'verification.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({k:v for k,v in out.items() if k!='checks'},ensure_ascii=False));print('Checks',len(checks))
if not out['passed']:raise SystemExit(1)
