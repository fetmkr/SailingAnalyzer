"""RB01 W70 R2. Generate review sets from the board, position data and fitted lists.
Python 3.9+, KiCad 10, Shapely 2. Run with a NEW output directory as the argument.
No changes to copper, mask, drilling, libraries or production source files.
"""
from pathlib import Path
import csv, hashlib, json, os, re, shutil, subprocess, sys, tempfile
from collections import Counter
from check_cam import audit, mark_gap, apertures, holes, require, single, STRtree, union_all

ROOT = Path(__file__).resolve().parent
BOARD = ROOT / 'raceboat.kicad_pcb'
KC = os.getenv('KICAD_CLI') or shutil.which('kicad-cli') or '/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli'
DNP = set('C42 C43 C45 C54 C55 R28 R29 R42 R46 R64'.split())
MODES = {'Race_I2C': (1, DNP | {'R15'}), 'Race_UART': (3, DNP | {'R12','R13','R14','R16'})}
def run(*args):
    subprocess.run([KC, *args], check=True, stdout=subprocess.DEVNULL)

def rows(path):
    with path.open(encoding='utf-8-sig',newline='') as f:
        header, *data = csv.reader(f)
    items = {r[0]:r for r in data}
    require(len(items)==len(data) and '' not in items, f'Duplicate or empty ref in {path}')
    return items

def lists(mode, pos, out):
    idx, skip = MODES[mode]
    master = rows(ROOT / 'placement.csv')
    bom = rows(ROOT / (mode+'.csv'))
    pick = rows(pos)
    require(len(master)==182 and set(bom)==set(master)|{'BT1'}, 'Check changed footprint list')
    require(bom['BT1'][1]=='외장 팩' and master['BZ1'][5]=='뒤', 'Check external and hand-fit parts')
    for k,r in master.items():
        src = bom[k]
        require(src[1:3]==r[idx:idx+2] and src[4:8]==r[9:13], 'BOM / placement mismatch '+k)
        require(src[1] in ('실장','미실장','기판 패드'), 'Unexpected part status '+k)
        if src[1]!='실장':
            require(src[2].strip(), 'Missing exclusion reason '+k)
    require({k for k,r in bom.items() if r[1]=='미실장'}==skip, 'Wrong DNP list '+mode)
    require({k for k,r in bom.items() if r[1]=='실장'}==set(pick)|{'BZ1'} and 'BZ1' not in pick, 'Check SMT vs hand-fit')
    require(len(pick)==169-len(skip) and {'R27','R30','R41','R68','R69','J7'}<=pick.keys(), 'Check options')
    for a,b in [('R14','R15'),('R27','R28'),('R29','R30'),('R41','R42')]:
        require((a in pick) != (b in pick), 'Exclusive pair '+a+' / '+b)
    for k,row in pick.items():
        ref, value, package, x, y, angle, side = row
        m = master[k]
        require(m[10].strip() and value==m[9] and package==m[12] and m[5]=='앞' and side=='top', 'Part mismatch '+k)
        require(abs(float(m[6])+100-float(x))<1e-5 and abs(float(m[7])+100+float(y))<1e-5
                and (float(angle)-float(m[8]))%360==0, 'Position mismatch '+k)
    makers = {'U1':'RAKwireless','U2':'CEVA','Y1':'Abracon','U3':'STMicroelectronics',
              'U5':'Diodes Incorporated','D4':'onsemi','D5':'onsemi','D6':'onsemi',
              'U8':'Texas Instruments','J5':'JST','BZ1':'Mallory Sonalert'}
    for selected,label in [(True,'SMT'),(False,'non-SMT')]:
        with (out/f'{mode}-{label}.csv').open('w',encoding='utf-8-sig',newline='') as f:
            w = csv.writer(f,lineterminator='\n')
            w.writerow(['참조','작업','조건 또는 제외 사유','값','품번','제조사','풋프린트'])
            for k,r in bom.items():
                if (k in pick)!=selected: continue
                status, why = r[1:3]
                if k=='BZ1':
                    status, why = '손납땜','윗면 리플로 후 뒷면에서 끼우고 윗면에서 납땜한다.'
                if k=='J5': why='1번 외부 5 V 양극, 2번 접지. 외부 입력 한 종류만 연결한다.'
                if k=='J7': why='커넥터 실장. J8에 안테나를 납땜하면 J7에는 안테나를 꽂지 않는다.'
                if k=='J3': why='도금 장공 네 곳은 셸 고정용이다. 조립사와 관통부 납량을 확정한다.'
                if k=='J6': why='1번 GND, 2번 3.3 V, 3번 SDA, 4번 SCL. 외부 전원 입력 금지.'
                maker=r[6] or makers.get(k,'')
                require(not selected or maker, 'Missing maker '+k)
                w.writerow([k,'윗면 SMT' if selected else status,why,r[4],r[5],maker,r[7]])
    return set(pick),skip

def stencil(source, dest, pick, skip):
    """Only drop paired flashes with X2 refs. Keep every aperture selection and all U8 regions."""
    text = source.read_text()
    require('%TF.FileFunction,Paste,Top*%' in text, 'Wrong side')
    result, ref, removed, active = [], None, Counter(), set()
    for line in text.splitlines():
        tag = re.fullmatch(r'%TO\.C,([^*]+)\*%',line)
        if tag:
            require(ref is None, 'Unexpected nested X2 attributes')
            ref = tag[1]
            require(ref in pick or ref in skip,'Unknown paste ref '+ref)
            if ref in skip: continue
        elif line=='%TD*%':
            drop,ref = ref in skip,None
            if drop: continue
        elif ref in skip:
            if re.fullmatch(r'X-?\d+Y-?\d+D03\*',line):
                removed[ref]+=1
                continue
            require(re.fullmatch(r'D[1-9]\d+\*',line), 'Unexpected omitted geometry '+line)
        elif line.startswith(('X','G36')):
            require(ref in pick, 'Unattributed paste')
            active.add(ref)
        result.append(line)
    require(ref is None and active==pick, 'Missing or unexpected paste ref')
    require(removed==Counter({k:2 for k in skip}) or not removed, 'Expected exactly two pads per omitted R/C')
    dest.write_text('\n'.join(result)+'\n')
    require(set(re.findall(r'%TO\.C,([^*]+)\*%',dest.read_text()))==pick, 'Paste / pick mismatch')

def validate(directory, dest, pick, skip):
    pads=apertures(single(directory,'*.gtp'))
    artwork=apertures(dest)
    # Independently locate DNP pads using placement centres. Each must have two
    # flashes. No other component is allowed to lose or gain any opening.
    master=rows(ROOT/'placement.csv')
    def decompose(shapes):
        return [p for p in union_all(shapes).geoms]
    expected, removed = [], Counter()
    for pad in pads:
        x,y=pad.centroid.coords[0]
        nearby=[k for k in skip if (x-100-float(master[k][6]))**2+(y-100-float(master[k][7]))**2 < 1.05**2]
        require(len(nearby)<=1,'Ambiguous DNP location')
        if nearby: removed[nearby[0]]+=1
        else: expected.append(pad)
    require(removed==Counter({k:2 for k in skip}), 'DNP geometry mismatch')
    require(union_all(expected).symmetric_difference(union_all(artwork)).area<1e-8, 'Unexpected stencil edit')
    printed=decompose(artwork)
    mask=apertures(single(directory,'*.gts'))
    openings=union_all(mask)
    require(union_all(printed).difference(openings).area<1e-8,'Paste outside mask')
    x,y=map(float,master['U5'][6:8])
    def centre(items):
        rect=[g for g in items if (g.centroid.x-100-x)**2+(g.centroid.y-100-y)**2 < .01]
        require(len(rect)==1,'Check U5 exposed pad')
        return rect[0]
    ep=centre(printed).area/centre(mask).area
    require(.50<=ep<=.70,'U5 solder paste coverage changed')
    ratios={str(t):round(min(g.area/(g.length*t) for g in printed),6) for t in (.10,.125)}
    require(ratios['0.1']>=.66,'Check stencil release')
    require(len(printed)==554-2*len(skip), 'Unexpected stencil count')
    holes_via=[(p,w) for p,w,v in holes(single(directory,'*-PTH.drl')) if v]
    tree=STRtree(printed)
    gap=min(p.distance(printed[tree.nearest(p)])-w/2 for p,w in holes_via)
    require(gap>=.15-1e-6,'Via to printed opening')
    return {'top_smt':len(pick),'back_hand':['BZ1'],'unpopulated':sorted(skip),
            'paste_omitted':sum(removed.values()), 'physical_paste_openings':len(printed),
            'U5_EP_ratio': round(ep,6), 'min_area_ratio_by_foil_mm':ratios,
            'min_drill_to_paste_mm':round(gap,6)}

def main(dest):
    require(not dest.exists(),'Use a new output directory')
    with tempfile.TemporaryDirectory() as tmp:
        cam = Path(tmp)
        out = cam/'review'
        out.mkdir()
        run('pcb','drc','--schematic-parity','--refill-zones','--all-track-errors','--format','json','-o',cam/'drc.json',BOARD)
        drc=json.loads((cam/'drc.json').read_text())
        require(not any(drc[k] for k in ('unconnected_items','violations','schematic_parity')),'Resolve DRC and parity first')
        run('sch','erc','--format','json','-o',cam/'erc.json',ROOT/'raceboat.kicad_sch')
        require(all(not sh['violations'] for sh in json.loads((cam/'erc.json').read_text())['sheets']),'Resolve ERC first')
        run('pcb','export','drill','--excellon-separate-th','-o',str(cam)+os.sep,BOARD)
        run('pcb','export','gerbers','--layers','F.Mask,B.Mask,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen','--subtract-soldermask','-o',cam,BOARD)
        require(not audit(cam,.12,None),'Check holes, dam or stencil')
        require(not re.search(r'(?m)^X|G36\*',single(cam,'*.gbp').read_text()),'Unexpected bottom paste')
        info={'pcb_sha256':hashlib.sha256(BOARD.read_bytes()).hexdigest(), 'release':False,'marking_to_mask_min_mm':round(mark_gap(cam),6)}
        for mode in MODES:
            target=out/mode
            target.mkdir()
            pos=target/f'{mode}-pos.csv'
            run('pcb','export','pos','--side','front','--format','csv','--units','mm','--smd-only','--exclude-dnp',
                '--variant',mode,'-o',pos,BOARD)
            pick,skip=lists(mode,pos,target)
            paste=target/f'{mode}-F_Paste.gtp'
            stencil(single(cam,'*.gtp'),paste,pick,skip)
            info[mode]=validate(cam,paste,pick,skip)
            print(mode,info[mode])
        info['files_sha256']={str(p.relative_to(out)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(out.glob('*/*'))}
        (out/'review.json').write_text(json.dumps(info,indent=2)+'\n')
        shutil.copytree(out,dest)
if __name__=='__main__':
    require(len(sys.argv)==2,'Usage: python3 prepare-assembly.py NEW_DIRECTORY')
    main(Path(sys.argv[1]))
