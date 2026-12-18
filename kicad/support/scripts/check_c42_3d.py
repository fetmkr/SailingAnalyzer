"""Read-only C42 library check. Run with Python 3.10+ and KiCad 10 on PATH.
Checks every board/library STEP link, evaluates the four schematic BOMs,
compares position lists and tests rendered GLB reference sets. C42 board
syntax only. No assembly files are produced. Nonzero exit for discrepancies.
"""
from pathlib import Path
import csv, json, re, shutil, struct, subprocess, tempfile
K=Path(__file__).resolve().parents[2]
board=K/'sailing_device_main.kicad_pcb'
schematic=board.with_suffix('.kicad_sch')
variants=('Race_I2C','Coach_I2C','Race_UART','Coach_UART')
blocks=re.compile(r'(?ms)^\t\(footprint "sailing_device_reference:([^"\n]+)"[ \t]*\n.*?^\t\)')
models=re.compile(r'(?ms)^\t\t\(model "([^"]+)".*?^\t\t\)\n')
reference=re.compile(r'\(property "Reference" "([^"]+)"')
prefix='$'+'{KIPRJMOD}/libs/3dmodels/sailing_device_reference.3dshapes/'
allowed={'LOGO1','J1','J12','J16',*(f'H{i}' for i in range(1,5)),*(f'TP{i}' for i in range(1,14))}
cli=shutil.which('kicad-cli') or '/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli'
def require(ok,detail):
    if not ok:raise ValueError(detail)
def read_csv(f):
    with f.open(encoding='utf-8-sig',newline='') as stream:return list(csv.DictReader(stream))
def glb_refs(f):
    with f.open('rb') as stream:
        require(stream.read(4)==b'glTF','Invalid GLB')
        stream.seek(12)
        n,kind=struct.unpack('<I4s',stream.read(8))
        require(kind==b'JSON','Missing GLB metadata')
        data=json.loads(stream.read(n))
    def mesh(i):
        o=data['nodes'][i]
        if 'mesh' in o and data['meshes'][o['mesh']]['primitives']:return True
        return any(mesh(j) for j in o.get('children',[]))
    return [o['name'] for i,o in enumerate(data['nodes']) if o.get('name') in footprint and mesh(i)]
raw=board.read_text()
footprint={}
for part in blocks.finditer(raw):
    ref=reference.search(part[0])[1]
    require(ref not in footprint,ref)
    links=models.findall(part[0])
    require(len(links)==len(re.findall(r'\(model\s',part[0])),ref+' model syntax')
    fp=K/'libs/sailing_device_reference.pretty'/(part[1]+'.kicad_mod')
    require(links==re.findall(r'\(model\s+"([^"]+)"',fp.read_text()),ref+' library mismatch')
    require(len(links)==(0 if ref in allowed else 1),ref+' missing or extra model')
    for path in links:
        require(path.startswith(prefix) and path.endswith('.step'),path)
        require((K/path.split('}/',1)[1]).is_file(),path)
    footprint[ref]=links
require(len(footprint)==raw.count('(footprint "')==249,'Not the expected C42 layout')
refs={r for r,x in footprint.items() if x}
print(len(refs),'board model links,',len(footprint)-len(refs),'pad/marker positions')
differences=[]
with tempfile.TemporaryDirectory() as temp:
    work=Path(temp)
    def run(*cmd):
        subprocess.run([cli,*cmd],cwd=work,check=True,stdout=subprocess.DEVNULL)
    def compare(label,want,source):
        result=work/'test.glb'
        run('pcb','export','glb','--force','-o',result,source)
        found=glb_refs(result)
        require(len(found)==len(want) and set(found)==want,(label,'meshes',set(found)^want))
        print(label,len(want),'visible references verified')
    compare('All sites',refs,board)
    for v in variants:
        fields='Reference,Value,MPN,Footprint,DNP'
        run('sch','export','bom','--variant',v,'--fields',fields,'--labels',fields,'-o',work/'bom.csv',schematic)
        def populated(f):return {r['Reference'] for r in read_csv(f) if r['Footprint'] and not r['DNP']}
        want=populated(work/'bom.csv')
        require(want==populated(K/'support/docs/C42'/('main-'+v+'.csv')),v+' BOM out of date')
        require(want<=refs,(v,want-refs))
        require(len(want&{'D13','Q6'})==1 and len(want&{'R127','R128'})==1 and len(want&{'R129','R130'})==1,v+' conflict')
        run('pcb','export','pos','--variant',v,'--exclude-dnp','--format','csv','-o',work/'pos.csv',board)
        pos={r['Ref'] for r in read_csv(work/'pos.csv')}&refs
        if pos!=want:differences.append((v,'POS vs schematic',sorted(pos^want)))
        # KiCad 10.0.8 GLB can include DNP even when --no-dnp is set.
        def visible(part):
            if reference.search(part[0])[1] not in want:return models.sub('',part[0])
            return part[0].replace(prefix,(K/'libs/3dmodels/sailing_device_reference.3dshapes').as_posix()+'/')
        tmp=work/(v+'.kicad_pcb')
        tmp.write_text(blocks.sub(visible,raw))
        compare(v,want,tmp)
if differences:raise SystemExit('Do not assemble from POS. '+str(differences))

