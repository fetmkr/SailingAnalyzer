#!/usr/bin/env python3
"""One-time, scoped migration of U2..U5 and Q1 to audited manufacturer lands.

Run with KiCad pcbnew Python. Never rebuilds the existing schematic/board.
Requires the audit backup; refuses a second application or changed placements.
"""
if __name__ == '__main__':
    raise SystemExit('Historical one-time generator: current edited project is in sheets/ and tests/. Do not regenerate. See kicad/README.md.')

from pathlib import Path
import json, re, hashlib, tempfile
import pcbnew as p

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'support/reports/manual-audit-2026-12-06'
NAMES={'SOT-23-5':'TI_DBV0005A_SOT-23-5_ManufacturerLand',
       'SOT-363_SC-70-6':'TI_DCK0006A_SC-70-6_ManufacturerLand',
       'SOT-23':'Nexperia_SOT23_2N7002_Reflow'}
REFS={'U2':'SOT-23-5','U3':'SOT-363_SC-70-6','U4':'SOT-363_SC-70-6','U5':'SOT-363_SC-70-6','Q1':'SOT-23'}

def blocks(text,head,depth=1):
    stack=[];result=[]
    for m in re.finditer(r'"(?:\\.|[^"\\])*"|[()]|[^\s()]+',text):
        t=m.group()
        if t=='(':stack.append([m.start(),None])
        elif t==')':
            start,key=stack.pop()
            if len(stack)==depth and key==head:result.append((start,m.end(),text[start:m.end()]))
        elif stack and stack[-1][1] is None:stack[-1][1]=t
    return result

def fpblocks(text):
    return {re.search(r'\(property\s+"Reference"\s+"([^"]+)"',b).group(1):(a,z,b) for a,z,b in blocks(text,'footprint')}

if __name__=='__main__':
    assert (OUT/'before-sha256.json').exists()
    assert not (OUT/'migration.json').exists(), 'Migration already applied'
    path=ROOT/'telit_gvlb256_reference.kicad_pcb';original=path.read_text()
    board=p.LoadBoard(str(path));before=fpblocks(original);old_by_ref={f.GetReference():f for f in board.GetFootprints()}
    facts={}
    for ref,oldname in REFS.items():
        old=old_by_ref[ref]
        assert str(old.GetFPID().GetLibItemName())==oldname
        assert old.GetOrientationDegrees()==0 and old.GetLayer()==p.B_Cu
        fp=p.FootprintLoad(str(ROOT/'libs/Sailing_GNSS.pretty'),NAMES[oldname]);assert fp
        fp.SetFPID(p.LIB_ID('Sailing_GNSS',NAMES[oldname]));fp.SetReference(ref)
        fp.SetPosition(old.GetPosition());board.Add(fp)
        fp.Flip(fp.GetPosition(),p.FLIP_DIRECTION_TOP_BOTTOM)
        oldpads={q.GetNumber():q for q in old.Pads()}
        facts[ref]={'position_nm':[old.GetPosition().x,old.GetPosition().y],
                    'layer':old.GetLayerName(),'orientation':old.GetOrientationDegrees(),
                    'nets':{n:q.GetNetname() for n,q in oldpads.items()},
                    'old':oldname,'new':NAMES[oldname]}
        for q in fp.Pads():q.SetNet(oldpads[q.GetNumber()].GetNet())
        board.Remove(old)
    with tempfile.TemporaryDirectory() as tmp:
        temporary=Path(tmp)/'migrated.kicad_pcb';p.SaveBoard(str(temporary),board)
        generated=fpblocks(temporary.read_text())
    # Only replace geometry/description inside the five footprints. Retain all
    # original fields, schematic paths, attributes, UUIDs, positions and layers.
    edits=[]
    heads=['pad','fp_line','fp_rect','fp_poly','fp_circle','fp_arc','fp_text','descr','tags']
    for ref,oldname in REFS.items():
        a,z,b=before[ref];new=generated[ref][2]
        old_pad_uuids={re.match(r'\(pad\s+"([^"]+)"',t).group(1):re.search(r'\(uuid\s+([^\)]+)\)',t).group(1) for _,_,t in blocks(b,'pad')}
        for i,j,t in sorted(blocks(new,'pad'),reverse=True):
            num=re.match(r'\(pad\s+"([^"]+)"',t).group(1)
            fixed=re.sub(r'\(uuid\s+[^\)]+\)', '(uuid '+old_pad_uuids[num]+')',t)
            new=new[:i]+fixed+new[j:]
        cuts=[item for key in heads for item in blocks(b,key)]
        for i,j,_ in sorted(cuts,reverse=True):b=b[:i]+b[j:]
        b=b.replace('"Sailing_GNSS:'+oldname+'"','"Sailing_GNSS:'+NAMES[oldname]+'"',1)
        additions=[item for key in heads for item in blocks(new,key)]
        b=b[:-1]+'\n'+'\n'.join(t for _,_,t in sorted(additions))+ '\n)'
        edits.append((a,z,b))
    changed=original
    for a,z,b in sorted(edits,reverse=True):changed=changed[:a]+b+changed[z:]
    after=fpblocks(changed)
    assert set(after)==set(before)
    for ref in set(before)-set(REFS):assert before[ref][2]==after[ref][2],ref
    # Removing the edited footprints leaves byte-identical complete board text.
    def without_targets(s):
        for a,z,b in sorted([v for k,v in fpblocks(s).items() if k in REFS],reverse=True):s=s[:a]+s[z:]
        return s
    assert without_targets(original)==without_targets(changed)
    path.write_text(changed)
    for rel in ['libs/symbols/Sailing_GNSS.kicad_sym','telit_gvlb256_reference.kicad_sch']:
        f=ROOT/rel;s=f.read_text()
        for oldname,newname in NAMES.items():s=s.replace('"Sailing_GNSS:'+oldname+'"','"Sailing_GNSS:'+newname+'"')
        for old,new in [('OUT_1V8','OUT'),('A_1V8','A'),('B_3V3','B')]:s=s.replace('(name "'+old+'"','(name "'+new+'"')
        f.write_text(s)
    f=ROOT/'support/scripts/design-data.json';d=json.loads(f.read_text())
    for part in d['parts']:
        if part['ref'] in REFS:part['footprint']=NAMES[REFS[part['ref']]]
    f.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
    f=ROOT/'support/scripts/build_starter.py';s=f.read_text()
    for oldname,newname in NAMES.items():s=s.replace("),'"+oldname+"','https:","),'"+newname+"','https:")
    s=s.replace("],g,'SOT-23','https:","],g,'"+NAMES['SOT-23']+"','https:")
    for old,new in [('OUT_1V8','OUT'),('A_1V8','A'),('B_3V3','B')]:s=s.replace("'"+old+"'","'"+new+"'")
    f.write_text(s)
    reloaded=p.LoadBoard(str(path));rr={f.GetReference():f for f in reloaded.GetFootprints()}
    for ref,fact in facts.items():
        f=rr[ref];assert [f.GetPosition().x,f.GetPosition().y]==fact['position_nm']
        assert f.GetLayerName()==fact['layer'] and f.GetOrientationDegrees()==fact['orientation']
        assert {q.GetNumber():q.GetNetname() for q in f.Pads()}==fact['nets']
    report={'date':'2026-12-06','status':'PASS','changed_footprints':facts,
            'unmodified_footprints_byte_identical':len(before)-len(REFS),
            'board_outside_target_footprints_byte_identical':True,
            'target_properties_paths_UUIDs_and_net_assignments_preserved':True}
    (OUT/'migration.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print('Migrated 5 instances; other 31 footprints and board objects preserved byte-for-byte')
