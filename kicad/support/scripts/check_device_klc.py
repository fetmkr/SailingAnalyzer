#!/usr/bin/env python3
"""Run unmodified official KLC checkers; retain and classify every diagnostic.

Requires a checkout of https://gitlab.com/kicad/libraries/kicad-library-utils.
Only documented project-specific diagnostics are accepted; not KLC certification.
"""
from pathlib import Path
from library_catalog import LIBRARY, SYMBOL_FILE, FOOTPRINT_DIR, MODEL_DIR, symbol_tree, footprint_paths, model_paths, library_preserved
from support_sexpr import dump
from project_paths import current_path, relocation_preserved
import argparse, hashlib, json, os, shutil, subprocess, sys, tempfile
import re
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT/'support/reports/klc'
ap = argparse.ArgumentParser(description=__doc__)
ap.add_argument('--utils', required=True, type=Path)
ap.add_argument('--cli', default=shutil.which('kicad-cli') or '/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli')
args = ap.parse_args()
utils = args.utils.resolve()
OUT.mkdir(parents=True, exist_ok=True)
metadata = {
    'BNO086': ['Manufacturer', 'MPN'],
    'PT-2040PQ': ['Manufacturer', 'MPN'],
    'Battery_18650_LiIon': ['Manufacturer', 'MPN', 'Selection'],
    'PAM8904EGPR': ['Manufacturer', 'MPN', 'LCSC', 'Review'],
}
for antenna in ['RF', 'IPEX']:
    for memory in [16]:
        metadata[f'RAK3112_{antenna}_{memory}MB'] = ['Manufacturer', 'MPN', 'Variant', 'Selection']

def exception(kind, obj, rule, details):
    if kind == 'symbols':
        visible_nc={'BNO086':{'1','7','8','12','13','21','22','23','24'},'RAK3112_RF_16MB':{'1','4','5','8','9','10','29','43','44'},'RAK3112_IPEX_16MB':{'1','4','5','8','9','10','15','29','37','43','44'}}
        if obj in visible_nc and rule=='S4.6' and details and details[0]=='NC pins are VISIBLE (should be INVISIBLE):':
            lines=[re.fullmatch(r'- Pin .+ \((\d+)\) @ \(-?\d+,-?\d+\) should be INVISIBLE',d) for d in details[1:]]
            if all(lines) and {m.group(1) for m in lines}==visible_nc[obj] and len(lines)==len(visible_nc[obj]):
                return 'Explicit user instruction: show every NC pin number/name for physical inspection. Keep no_connect electrical type and explicit schematic X; project exception to KLC S4.6.'
        if rule == 'S6.2' and details == [f'Found a unexpected property with the name {k}' for k in metadata.get(obj, [])]:
            return 'Project BOM and explicit unresolved-selection metadata'
        if obj == 'Battery_18650_LiIon':
            if (rule, details) == ('S6.2', ['Datasheet field must not be EMPTY']):
                return 'Generic cell format; exact cell SKU/datasheet unselected'
            if (rule, details) == ('S5.2', ['No footprint filters defined']):
                return 'No selected cell termination or holder; no electrical footprint assigned'
    else:
        if obj == 'Battery_18650_Nominal_Envelope_Horizontal_NO_HOLDER' and (rule, details) == ('F9.1', ['Description field does not contain a URL - add the URL to the datasheet']):
            return 'Nominal mechanical envelope, not a manufacturer product'
        if rule == 'F9.3':
            local = '${KIPRJMOD}/libs/3dmodels/sailing_device_reference.3dshapes'
            expected = [f"3D model directory is different from footprint directory (found '{local}', should be 'sailing_device_reference.3dshapes')", f'- 3D model path: {local}/{obj}.step']
            if details == expected or details == ["Model path should start with '${KICAD10_3DMODEL_DIR}/'"]:
                assert (ROOT / f'libs/3dmodels/sailing_device_reference.3dshapes/{obj}.step').is_file()
                return 'User-required portable project-relative 3D model path'
    return None

diagnostics = []
returncodes = {}
with tempfile.TemporaryDirectory(prefix='sailing-klc-') as tmp:
    normalized=Path(tmp)/(LIBRARY+'.kicad_sym')
    source_dir=Path(tmp)/'source';source_dir.mkdir()
    source=source_dir/(LIBRARY+'.kicad_sym');source.write_text(dump(symbol_tree('Sailing_Device'))+'\n')
    # Official checker requires KiCad 10 serialization; never rewrite the library.
    subprocess.run([args.cli, 'sym', 'upgrade', '--force', '-o', str(normalized), str(source)], check=True)
    targets = [('symbols', 'check_symbol.py', [normalized], ['--footprints', str(ROOT/'libs')], set(metadata)),
               ('footprints', 'check_footprint.py', sorted(footprint_paths('Sailing_Device')), [], {p.stem for p in footprint_paths('Sailing_Device')})]
    for kind, script, paths, extra, expected_objects in targets:
        xml = OUT / f'Sailing_Device-{kind}-after.xml'
        xml.unlink(missing_ok=True)  # Upstream JUnit writer otherwise appends.
        run = subprocess.run([sys.executable, str(utils/'klc-check'/script), *map(str, paths), '--nocolor', '-vv', '--junit', str(xml), *extra], capture_output=True, text=True)
        (OUT/f'Sailing_Device-{kind}-after.txt').write_text(run.stdout + run.stderr)
        returncodes[kind] = run.returncode
        assert run.returncode in (0, 3), (kind, run.returncode, run.stderr)
        cases = ET.parse(xml).getroot().findall('.//testcase')
        seen = set()
        for case in cases:
            obj = case.attrib['name'].split(' - ')[0].removeprefix(LIBRARY+':')
            seen.add(obj)
            for failure in case.findall('failure'):
                rule = failure.attrib['message'].split(':')[0]
                details = [s.strip() for s in failure.text.splitlines()[2:]]
                diagnostics.append({'kind': kind, 'object': obj, 'rule': rule, 'severity': failure.attrib['type'], 'details': details, 'project_exception': exception(kind, obj, rule, details)})
        assert seen == expected_objects, f'Incomplete checker coverage: {kind}: {seen}'

unexpected = [d for d in diagnostics if d['project_exception'] is None]
baseline = OUT/'before-sha256.json'
preserved = {}
if baseline.exists():
    for path, digest in json.loads(baseline.read_text()).items():
        if 'Sailing_GNSS' in path or 'telit_gvlb256_reference.' in path:
            if path in ['kicad/libs/symbols/Sailing_GNSS.kicad_sym', 'kicad/telit_gvlb256_reference.kicad_sch', 'kicad/telit_gvlb256_reference.kicad_pcb']:
                # Authorized later change; independently audited in the named
                # migration report, not waived as an unspecified hash mismatch.
                continue
            assert hashlib.sha256(current_path(Path(path).relative_to('kicad')).read_bytes()).hexdigest() == digest or library_preserved(str(Path(path).relative_to('kicad')),digest), path
            preserved[path] = digest
assets = [SYMBOL_FILE, *sorted(footprint_paths('Sailing_Device')), *sorted(model_paths('Sailing_Device'))]
report = {'date': '2026-12-06', 'status': 'UNEXPECTED_DIAGNOSTICS' if unexpected else 'PASS_WITH_DOCUMENTED_PROJECT_EXCEPTIONS',
          'scope': 'Sailing_Device only; not complete KLC certification or manufacturing approval',
          'kicad_version': subprocess.check_output([args.cli, '--version'], text=True).strip(),
          'checker_repository': 'https://gitlab.com/kicad/libraries/kicad-library-utils',
          'checker_commit': subprocess.check_output(['git', '-C', str(utils), 'rev-parse', 'HEAD'], text=True).strip(),
          'raw_checker_exit_codes': returncodes, 'unexpected_diagnostics': len(unexpected), 'diagnostics': diagnostics,
          'asset_sha256': {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in assets},
          'preserved_original_sha256': preserved,
          'later_GNSS_change_audit': 'reports/manual-audit-2026-12-06/verification.json'}
(OUT/'device-klc-verification.json').write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n')
print(report['status'], f"{len(diagnostics)} reported rule/severity groups; {len(unexpected)} unexpected")
raise SystemExit(bool(unexpected))
