#!/usr/bin/env python3
"""Export two actual projects and a read-only system netlist joined by the GH6 cable."""
from pathlib import Path
import os,subprocess,copy,csv,json,xml.etree.ElementTree as ET
from normalize_pdf_a4 import normalize_a4
from support_sexpr import parse, child, children, getprop
K=Path(__file__).resolve().parents[2]
CLI='/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli'
env=os.environ.copy();env['FONTCONFIG_FILE']='/private/tmp/sailing-support-fontconfig.xml'
Path(env['FONTCONFIG_FILE']).write_text('<?xml version="1.0"?><!DOCTYPE fontconfig SYSTEM "fonts.dtd"><fontconfig><dir>/System/Library/Fonts</dir><dir>/Library/Fonts</dir><cachedir>/private/tmp/sailing-support-fontcache</cachedir></fontconfig>')
def run(args):
    r=subprocess.run([CLI,*map(str,args)],env=env,capture_output=True,text=True)
    if r.returncode:raise RuntimeError(r.stdout+r.stderr)
    return r.stdout.strip()
def bom(t,board):
    rows=[]
    for c in t.findall('components/comp'):
        props={x.get('name'):x.get('value') for x in c.findall('property')}
        if 'exclude_from_bom' in props:continue
        fields={x.get('name'):x.text or '' for x in c.findall('fields/field')}
        rows.append(dict(Board=board,Reference=c.get('ref'),Value=c.findtext('value'),MPN=fields.get('MPN',''),Footprint=c.findtext('footprint',''),DNP='yes' if 'dnp' in props else 'no',Note=fields.get('Design_Note',fields.get('DesignNote','')),Status='REVIEW; unrouted, placement and release checks pending'))
    return rows
def writecsv(path,rows):
    with path.open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
trees={};allrows=[]
def require_native_a4(path):
    tree=parse(path.read_text())
    if child(tree,'paper')!=['paper','A4']:
        raise ValueError(f'Native schematic must be landscape A4: {path}')
    for sheet in children(tree,'sheet'):
        require_native_a4(path.parent/getprop(sheet,'Sheetfile'))
for board in ('main','gnss'):
    require_native_a4(K/f'sailing_device_{board}.kicad_sch')
for board in ('main','gnss'):
    sch=K/f'sailing_device_{board}.kicad_sch'
    for args in [('sch','export','netlist','--format','kicadxml','-o',K/f'support/reports/{board}-netlist.xml'),('sch','erc','--format','json','-o',K/f'support/reports/{board}-erc.json'),('sch','export','pdf','-o',K/f'support/preview/{board}-circuits.pdf')]:run([*args,sch])
    normalize_a4(K/f'support/preview/{board}-circuits.pdf',K/f'support/reports/{board}-pdf-a4.json')
    trees[board]=ET.parse(K/f'support/reports/{board}-netlist.xml').getroot()
    rows=bom(trees[board],board);writecsv(K/f'support/reports/{board}-bom-review.csv',rows);allrows+=rows
    run(['pcb','drc','--format','json','--schematic-parity','-o',K/f'support/reports/{board}-drc.json',K/f'sailing_device_{board}.kicad_pcb'])
    print(board,len(trees[board].findall('components/comp')),'components',len(rows),'BOM rows')
writecsv(K/'support/reports/support-bom-review.csv',allrows)

# Connect only the documented six cable pins, not similarly named arbitrary nets.
parent={}
def find(x):
    parent.setdefault(x,x)
    if parent[x]!=x:parent[x]=find(parent[x])
    return parent[x]
def union(a,b):parent[find(a)]=find(b)
netnodes={};port={}
for b,t in trees.items():
    for i,net in enumerate(t.findall('nets/net')):
        key=(b,i);find(key);netnodes[key]=net
        for q in net.findall('node'):
            if q.get('ref')==('J15' if b=='main' else 'J7'):port[(b,q.get('pin'))]=key
for pin in map(str,range(1,7)):union(port['main',pin],port['gnss',pin])
groups={}
for key,net in netnodes.items():groups.setdefault(find(key),[]).append((key,net))
baseline=ET.parse(K/'support/reports/two-board-before/kicad/support/reports/support-netlist.xml').getroot()
def endpointset(net):return frozenset((q.get('ref'),q.get('pin')) for q in net.findall('node') if q.get('ref')!='J15')
oldnames={endpointset(net):net.get('name') for net in baseline.findall('nets/net')}
merged=copy.deepcopy(trees['main'])
design=merged.find('design');design.find('source').text='SYSTEM REVIEW ONLY - main J15 <-> GNSS J7 pin-number cable'
cs=merged.find('components');cs.clear()
for b,t in trees.items():
    for c in t.findall('components/comp'):
        c=copy.deepcopy(c);ET.SubElement(c,'property',{'name':'Board','value':b});cs.append(c)
for container,attr in [('libparts',('lib','part')),('libraries',('logical',))]:
    dest=merged.find(container);seen={tuple(v.get(a) for a in attr) for v in dest}
    for v in trees['gnss'].find(container):
        key=tuple(v.get(a) for a in attr)
        if key not in seen:dest.append(copy.deepcopy(v));seen.add(key)
ns=merged.find('nets');ns.clear()
for i,parts in enumerate(groups.values(),1):
    points=frozenset(p for _,net in parts for p in endpointset(net))
    name=oldnames.get(points,parts[0][1].get('name'))
    net=ET.SubElement(ns,'net',{'code':str(i),'name':name})
    for _,old in parts:
        for q in old.findall('node'):net.append(copy.deepcopy(q))
ET.indent(merged);ET.ElementTree(merged).write(K/'support/reports/support-netlist.xml',encoding='utf-8',xml_declaration=True)
from pypdf import PdfReader,PdfWriter
w=PdfWriter()
for b in ('main','gnss'):
    for page in PdfReader(K/f'support/preview/{b}-circuits.pdf').pages:w.add_page(page)
with (K/'support/preview/support-circuits.pdf').open('wb') as f:w.write(f)
normalize_a4(K/'support/preview/support-circuits.pdf',K/'support/reports/support-pdf-a4.json')
print('Combined review PDF and explicitly cable-connected system netlist updated.')
