"""One-time reference-only migration. Never regenerate or move CAD objects."""
from pathlib import Path
import json,re,hashlib
from support_sexpr import parse,dump,Atom
ROOT=Path(__file__).resolve().parents[3]
K=ROOT/'kicad'; B=K/'support/reports/sequential-before'
M=json.loads((K/'support/reports/reference-renumber-map.json').read_text())['mapping']
PAT=re.compile(r'(?<![A-Za-z0-9])('+ '|'.join(sorted(M,key=len,reverse=True))+r')(?=[A-Z]?(?![A-Za-z0-9]))')
def translate(s):return PAT.sub(lambda m:M[m[0]],s)
def change(tree):
    if isinstance(tree,list):
        if tree and tree[0]=='lib_symbols':return tree
        return [change(v) for v in tree]
    return translate(tree) if isinstance(tree,str) and not isinstance(tree,Atom) else tree
if __name__=='__main__':
    hashes=json.loads((B/'hashes.json').read_text())
    files=[K/'sailing_device_reference.kicad_sch',K/'sailing_device_reference.kicad_pcb',*sorted((K/'sheets').glob('*.kicad_sch'))]
    # Check ALL inputs before making any changes. A rerun must not overwrite edits.
    for f in files:assert hashlib.sha256(f.read_bytes()).hexdigest()==hashes[str(f.relative_to(ROOT))],f
    for f in files:
        before=parse(f.read_text());after=change(before)
        f.write_text(dump(after)+'\n')
    for rel in ['export_module_pinmap.py','export_connector_table.py','export_connector_preview.py']:
        p=K/'support/scripts'/rel;p.write_text(translate(p.read_text()))
    p=K/'support/reports/connectors-definition.json';p.write_text(translate(p.read_text()))
    # Current living documentation. Historic reports and independent test projects stay intact.
    for name in ['module-pinmap.md','connectors.md','support-circuits.md','ui-can.md','jst-battery.md']:
        p=K/'support/docs'/name
        if p.exists():p.write_text(translate(p.read_text()))
    for p in (K/'support/docs').glob('*.mmd'):p.write_text(translate(p.read_text()))
    print('Renumbered',len(M),'references in',len(files),'CAD files; no coordinate, pin or library edits.')
