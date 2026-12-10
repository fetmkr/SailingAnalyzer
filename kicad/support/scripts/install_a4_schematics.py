#!/usr/bin/env python3
"""One-time installation of the reviewed A4 staging layout. Refuse later edits."""
from pathlib import Path
import sys,shutil,json,hashlib,xml.etree.ElementTree as E,copy
from support_sexpr import *
K=Path(__file__).resolve().parents[2];B=K/'support/reports/a4-consolidation-before';S=K/'support/reports/a4-staging';R=K/'support/reports/a4-consolidation-migration.json'
assert not R.exists(),'Already installed; do not overwrite later edits.'
oldhash=json.loads((B/'hashes.json').read_text())
for p,h in oldhash.items():
 if p.endswith(('.kicad_sch','.kicad_pcb')):assert hashlib.sha256((K/p).read_bytes()).hexdigest()==h,('Source edited since backup',p)
layout=json.loads((S/'layout.json').read_text())
prior=json.loads((K/'support/reports/two-board-migration.json').read_text())
rename={};boardchanges={}
for b in ['main','gnss']:
 old=E.parse(B/f'support/reports/{b}-netlist.xml').getroot();new=E.parse(S/f'{b}-netlist.xml').getroot()
 def ns(t):return {frozenset((q.get('ref'),q.get('pin')) for q in n.findall('node')):n.get('name') for n in t.findall('nets/net')}
 on,nn=ns(old),ns(new);assert on.keys()==nn.keys()
 rename[b]={on[k]:nn[k] for k in on if on[k]!=nn[k]}
 nodes={(q.get('ref'),q.get('pin')):net.get('name') for net in new.findall('nets/net') for q in net.findall('node')}
 pcb=parse((K/f'sailing_device_{b}.kicad_pcb').read_text());before=copy.deepcopy(pcb)
 old2new={}
 for f in children(pcb,'footprint'):
  ref=getprop(f,'Reference');path=child(f,'path');sid=path[1].rsplit('/',1)[-1]
  targets=[layout['symbol_mapping'][u] for u in sid.split()];target=targets[0]
  assert all(q['ref']==ref and q['path']==target['path'] for q in targets)
  path[1]=target['path']+'/'+sid
  for pad in children(f,'pad'):
   n=child(pad,'net');key=ref,str(pad[1])
   if n:
    assert key in nodes,key
    old2new[n[1]]=prior['boards'][b]['net_name_escaping'].get(nodes[key],nodes[key]);n[1]=old2new[n[1]]
 for n in walk(pcb,'net'):
  if n[1] in old2new:n[1]=old2new[n[1]]
 # Prove all PCB data except schematic paths and net names are identical.
 def shape(t):
  t=copy.deepcopy(t)
  for n in walk(t,'net'):n[1]='NET_NAME'
  for f in children(t,'footprint'):child(f,'path')[1]='SCHEMATIC_PATH'
  return t
 assert shape(before)==shape(pcb)
 (K/f'sailing_device_{b}.kicad_pcb').write_text(dump(pcb)+'\n')
 boardchanges[b]={'footprints':len(children(pcb,'footprint')),'geometry_preserved':True,'renamed_nets':len(rename[b]),'new_name_escaping':{}}
# Install the 11 active sheets and retire the old 16 from the active sheet folder.
for f in layout['pages']:shutil.copy2(S/f['file'],K/f['file'])
newfiles={f['file'] for f in layout['pages']}
for p in (K/'sheets').glob('*.kicad_sch'):
 if str(p.relative_to(K)) not in newfiles:
  assert (B/p.relative_to(K)).exists();p.unlink()
R.write_text(json.dumps({'date':'2026-12-08','status':'installed_pending_final_exports','before_pages':{'main':15,'gnss':3},'after_pages':{'main':9,'gnss':2},'paper':'A4 landscape 297x210mm in CAD and PDF','hierarchy':'root plus one child level; root contains real circuitry','backup':str(B.relative_to(K)),'pages':layout['pages'],'boards':boardchanges,'renamed_nets':rename,'scope':'Presentation only; preserve components, fields, pins, net partitions, PCB geometry and libraries.'},ensure_ascii=False,indent=2)+'\n')
print('Installed 9 main + 2 GNSS A4 pages; PCB geometry unchanged.')
