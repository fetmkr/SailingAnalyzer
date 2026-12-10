#!/usr/bin/env python3
"""Finish the backed-up two-board migration; do not replay after hand layout."""
from pathlib import Path
import copy, json, uuid, os, subprocess, xml.etree.ElementTree as ET
from support_sexpr import Atom as A, parse, dump, child, children, walk, getprop, setprop
K=Path(__file__).resolve().parents[2]; B=K/'support/reports/two-board-before/kicad'
M=K/'support/reports/two-board-migration.json'; meta=json.loads(M.read_text())
assert meta['phase']=='schematics_split_pending_validation', 'One-shot migration already completed.'
def uid(v):return str(uuid.uuid5(uuid.NAMESPACE_URL,'sailing:split-finish:20261208:'+v))
def n(v):return A(f'{float(v):g}')
def save(p,s):p.write_text(dump(s)+'\n')
def shift(z,dx,dy):
    if isinstance(z,list):
        if z and z[0] in ('at','xy'):z[1]=n(float(z[1])+dx);z[2]=n(float(z[2])+dy)
        else:
            for q in z:shift(q,dx,dy)
rfp=K/'sheets/support_gnss_rf.kicad_sch';s=parse(rfp.read_text())
for z in s:
    if isinstance(z,list) and (z[0] in ('symbol','wire','global_label','junction','label') or (z[0]=='text' and z[1].startswith('RF port'))):shift(z,.78,-1.36)
src=parse((K/'sheets/support_charger_tp4054.kicad_sch').read_text())
template=next(z for z in children(src,'symbol') if getprop(z,'Value')=='PWR_FLAG')
lid=child(template,'lib_id')[1]
child(s,'lib_symbols').append(copy.deepcopy(next(z for z in children(child(src,'lib_symbols'),'symbol') if z[1]==lid)))
for i,(net,x,y) in enumerate([('+3V3',215.9,66.04),('GND',215.9,93.98)],901):
    z=copy.deepcopy(template);at=child(z,'at');shift(z,x-float(at[1]),y-float(at[2]))
    for u in walk(z,'uuid'):u[1]=uid(str(i)+str(u[1]))
    ref='#FLG'+str(i);setprop(z,'Reference',ref);child(z,'in_bom')[1]=A('no');child(z,'on_board')[1]=A('no')
    pr=child(child(z,'instances'),'project');pr[1]='sailing_device_gnss';p=child(pr,'path');p[1]='/'+meta['gnss_root_uuid']+'/'+child(s,'uuid')[1];child(p,'reference')[1]=ref
    s.append(z)
    s.append(parse(f'(global_label "{net}" (shape passive) (at {x} {y} 0) (effects (font (size 1.016 1.016)) (justify left)) (uuid "{uid(net)}") (property "Intersheetrefs" "${{INTERSHEET_REFS}}" (at {x} {y} 0) (effects (font (size 1.016 1.016)) hide)))'))
s.append(parse(f'(text "3.3V and GND are supplied by main J15 through J7.\\nFlags declare the external supply; no local source added." (at 182.88 116.84 0) (effects (font (size 1.016 1.016)) (justify left)) (uuid "{uid("power-note")}"))'))
save(rfp,s)
env=os.environ.copy();env['FONTCONFIG_FILE']='/private/tmp/sailing-support-fontconfig.xml'
cli='/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli'
for board in ('main','gnss'):
    for args in [('sch','export','netlist','--format','kicadxml','-o',str(K/f'support/reports/{board}-netlist.xml')),('sch','erc','--format','json','-o',str(K/f'support/reports/{board}-erc.json'))]:
        r=subprocess.run([cli,*args,str(K/f'sailing_device_{board}.kicad_sch')],env=env,capture_output=True,text=True)
        assert r.returncode==0,r.stdout+r.stderr
        print(board,r.stdout.strip())

original=parse((B/'sailing_device_reference.kicad_pcb').read_text())
oldfps={getprop(f,'Reference'):f for f in children(original,'footprint')}
summary={}
for board in ('main','gnss'):
    xml=ET.parse(K/f'support/reports/{board}-netlist.xml').getroot()
    cs={c.get('ref'):c for c in xml.findall('components/comp')}
    nodes={(q.get('ref'),q.get('pin')):net.get('name') for net in xml.findall('nets/net') for q in net.findall('node')}
    pcb=copy.deepcopy(original)
    pcb[:]=[z for z in pcb if not(isinstance(z,list) and z[0] in ('footprint','gr_text','zone','segment','via'))]
    if board=='gnss':
        # Only board outline is retained; main LED reservations and CAN isolation belong to main.
        pcb[:]=[z for z in pcb if not(isinstance(z,list) and z[0].startswith('gr_') and (not child(z,'layer') or child(z,'layer')[1]!='Edge.Cuts'))]
    else:
        pcb.extend(copy.deepcopy(children(original,'zone')))
    title=child(pcb,'title_block');child(title,'title')[1]=f'Sailing device {board.upper()} - split placement draft, UNROUTED'
    child(title,'date')[1]='2026-12-08';child(title,'rev')[1]='B1 - split projects'
    for c in children(title,'comment'):c[2]='Transferred placement only; heading-first re-layout and routing pending'
    kept=[];parked=[];replaced=[];no_fp=[]
    rootid=meta[board+'_root_uuid']
    for ref,c in cs.items():
        fpname=c.findtext('footprint','')
        if not fpname:no_fp.append(ref);continue
        previous=oldfps.get(ref)
        reuse=previous is not None and previous[1]==fpname
        if reuse:
            f=copy.deepcopy(previous);kept.append(ref)
        else:
            f=parse((K/'libs'/('sailing_device_reference.pretty')/(fpname.split(':',1)[1]+'.kicad_mod')).read_text())
            f[1]=fpname
            f[:]=[z for z in f if not(isinstance(z,list) and z[0] in ('version','generator','generator_version','at','uuid'))]
            # Unplaced items are intentionally parked outside the temporary outline.
            idx=len(parked);f.insert(2,[A('at'),n(190+(idx%5)*23),n(108+(idx//5)*17)])
            f.append([A('uuid'),uid('footprint:'+ref)])
            for u in walk(f,'uuid'):u[1]=uid(ref+str(u[1]))
            if previous is not None:replaced.append(ref)
            parked.append(ref)
        setprop(f,'Reference',ref);setprop(f,'Value',c.findtext('value',''))
        for key in ['Datasheet','MPN','Manufacturer']:
            val=c.findtext('datasheet','') if key=='Datasheet' else next((v.text or '' for v in c.findall('fields/field') if v.get('name')==key),'')
            setprop(f,key,val)
        # Hide value and non-reference metadata consistently with the existing board.
        for prop in children(f,'property'):
            if prop[1]!='Reference' and not child(prop,'hide') and A('hide') not in prop:prop.append([A('hide'),A('yes')])
        path='/'+rootid+c.find('sheetpath').get('tstamps','/')+c.findtext('tstamps')
        pp=child(f,'path')
        if pp:pp[1]=path
        else:f.append([A('path'),path])
        attr=child(f,'attr')
        if attr is None:attr=[A('attr')];f.append(attr)
        flags={v.get('name') for v in c.findall('property')}
        for k in ['dnp','exclude_from_bom','exclude_from_pos_files']:
            if A(k) in attr:attr.remove(A(k))
            if k in flags:attr.append(A(k))
        for pad in children(f,'pad'):
            pad[:]=[v for v in pad if not(isinstance(v,list) and v[0]=='net')]
            if (ref,str(pad[1])) in nodes:pad.append([A('net'),nodes[(ref,str(pad[1]))]])
        pcb.append(f)
    # Retain original main annotations except references to the removed GNSS layout.
    for msg,x,y,size in [
        (f'{board.upper()} | 70 x 70 mm TEMPORARY | 4 Cu layers | NO ROUTING',135,96,1),
        ('L1 signals / L2 GND / L3 power + local RF GND / L4 signals',135,174,.8),
        ('Transferred positions are NOT the final two-board layout.',135,178,.8),
        ('UNPLACED / CHANGED FOOTPRINTS - placement required',236,98,.8)]:
        pcb.append(parse(f'(gr_text "{msg}" (at {x} {y} 0) (layer "Dwgs.User") (uuid "{uid(board+msg)}") (effects (font (size {size} {size}) (thickness .12))))'))
    save(K/f'sailing_device_{board}.kicad_pcb',pcb)
    summary[board]={'components':len(cs),'footprints':len(kept)+len(parked),'preserved_positions':kept,'parked_unplaced':parked,'changed_footprints':replaced,'no_footprint':no_fp}
meta['boards']=summary;meta['phase']='boards_split_pending_final_verification';M.write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({k:{a:(len(v) if isinstance(v,list) else v) for a,v in x.items()} for k,x in summary.items()},indent=2))
