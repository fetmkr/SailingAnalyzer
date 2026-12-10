#!/usr/bin/env python3
"""Run official KLC checks and retain raw diagnostics plus narrow explanations."""
from pathlib import Path
from library_catalog import LIBRARY, SYMBOL_FILE, FOOTPRINT_DIR, MODEL_DIR, symbol_tree, footprint_paths, model_paths, library_preserved
from support_sexpr import dump
import argparse,json,os,subprocess,tempfile,xml.etree.ElementTree as ET
root=Path(__file__).resolve().parents[2];ap=argparse.ArgumentParser();ap.add_argument('--utils',required=True,type=Path);args=ap.parse_args()
out=root/'support/reports/support-klc';out.mkdir(exist_ok=True);env=os.environ.copy();env['FONTCONFIG_FILE']='/private/tmp/sailing-support-fontconfig.xml'
def explain(kind,name,rule,details):
    if kind=='symbols':
        if name=='BQ29700DSE' and rule=='S4.6' and details==['NC pins are VISIBLE (should be INVISIBLE):','- Pin NC (1) @ (-600,-100) should be INVISIBLE']:
            return 'Explicit user instruction: show NC pin 1 number/name with schematic X; no_connect type retained. Project exception to KLC S4.6.'
        if name=='GND' and rule=='S6.1' and details==['Component Reference designator not in list of allowed designators']:
            return 'KLC S7.1 requires #PWR for power symbols; this checker S6.1 allowed-designator list omits #PWR. Local ground uses the required #PWR, a hidden GND power-input pin and no footprint.'
        if name=='OCVPB21-13F6' and rule=='S4.5' and details==['Pin D2 is missing.']:return 'DS13107 Rev3 p3 Figure3 physically omits C1 and D2 in its 13-bump array; no invented pins. All existing pins match footprint independently.'
        if name in ['BQ24074RGT','BQ29700DSE','TPS63070RNM','USBLC6-2SC6','OCVPB21-13F6'] and rule=='S6.2' and all('unexpected property with the name' in x and x.split()[-1] in ['MPN','Manufacturer'] for x in details):return 'Project BOM provenance fields retained.'
        if name.startswith('Conn_01x') and rule=='S6.2' and details==['Datasheet field must not be EMPTY']:return 'Project wire pads, no manufacturer connector selected; no invented datasheet.'
        if name=='CSD16301Q2' and rule=='S4.3' and all('legacy pin-stack' in x for x in details):return 'Original KiCad FET graphics/pin stacks retained; all eight CAD pin numbers independently verified.'
        if name in ['Crystal','Thermistor_NTC'] and rule=='S3.3':return 'Upstream small passive-symbol graphic convention; KLC explicitly allows small-symbol exceptions.'
        if name=='Thermistor_NTC' and rule=='S5.2' and details==['No footprint filters defined']:return 'Off-board cell-attached NTC; no PCB footprint assigned intentionally.'
        if name=='TPS63070RNM' and rule=='S4.4' and any('VOUT (8)' in x and 'passive' in x for x in details):return 'Pin8 is a duplicate common output terminal; pin7 is power_out. Both are explicitly tied to the same3.3V net and manufacturer shared land.'
    if kind=='footprints':
        if rule=='F9.3' and all(('${KIPRJMOD}' in x or 'Model path should start' in x) for x in details):
            assert (root/f'libs/3dmodels/sailing_device_reference.3dshapes/{name}.step').is_file()
            return 'User-required project-relative local STEP path, validated file exists.'
        if rule=='F6.3' and name in ['Abracon_ABS07_ManufacturerLand','ST_SOT23-6L_USBLC6_ManufacturerLand','L_Coilcraft_XxL4020'] and details[0]=='Rectangular SMD pad':return 'Manufacturer rectangular land retained; not rounded merely for a generic style rule.'
        if rule=='F6.3' and name.startswith(('TI_RGT','TI_RNM','Texas_DQK')) and details[0]=='Pad(s) potentially missing layers':return 'Separate manufacturer paste apertures/mask openings; explicit extra paste/mask primitives preserve copper geometry.'
        if name.startswith('WirePads_'):
            if rule=='F9.1' and details==['Description field does not contain a URL - add the URL to the datasheet']:return 'Project-defined manual solder pads, no manufacturer product/datasheet.'
            if rule=='F9.3' and details==['3D model file path missing from the 3D model settings of the footprint']:return 'Copper wire termination only; no invented connector body or 3D geometry.'
            if rule=='F6.3' and details[0]=='Pad(s) potentially missing layers':return 'Manual wire soldering; paste deliberately omitted.'
    return None
diagnostics=[];codes={};coverage={}
with tempfile.TemporaryDirectory(prefix='sailing-support-klc-') as tmp:
    normalized=Path(tmp)/(LIBRARY+'.kicad_sym')
    source_dir=Path(tmp)/'source';source_dir.mkdir()
    source=source_dir/(LIBRARY+'.kicad_sym');source.write_text(dump(symbol_tree('Sailing_Support'))+'\n')
    subprocess.run(['/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli','sym','upgrade','--force','-o',str(normalized),str(source)],env=env,check=True,capture_output=True)
    for kind,files,extra in [('symbols',[str(normalized)],['--footprints',str(root/'libs')]),('footprints',[str(x) for x in sorted(footprint_paths('Sailing_Support'))],[])]:
        xml=out/(kind+'.xml');xml.unlink(missing_ok=True)
        script=args.utils/'klc-check'/('check_symbol.py' if kind=='symbols' else 'check_footprint.py')
        run=subprocess.run([os.sys.executable,str(script),*files,'--nocolor','-vv','--junit',str(xml),*extra],env=env,capture_output=True,text=True)
        (out/(kind+'.txt')).write_text(run.stdout+run.stderr);codes[kind]=run.returncode;assert run.returncode in [0,3]
        seen=set()
        for case in ET.parse(xml).findall('.//testcase'):
            name=case.get('name').split(' - ')[0].removeprefix(LIBRARY+':');seen.add(name)
            for error in case.findall('failure'):
                rule=error.get('message').split(':')[0];details=[s.strip() for s in error.text.splitlines()[2:]]
                diagnostics.append({'kind':kind,'name':name,'rule':rule,'details':details,'explanation':explain(kind,name,rule,details)})
        coverage[kind]=len(seen)
unexpected=[x for x in diagnostics if x['explanation'] is None]
result={'status':'REVIEWED_WITH_DOCUMENTED_EXCEPTIONS' if not unexpected else 'UNRESOLVED_DIAGNOSTICS','coverage':coverage,'raw_exit_codes':codes,'unexpected':unexpected,'diagnostics':diagnostics,'checker_commit':subprocess.check_output(['git','-C',str(args.utils),'rev-parse','HEAD'],text=True).strip()}
(out/'review.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(result['status'],coverage,'unresolved',len(unexpected))
for x in unexpected:print(x)
raise SystemExit(bool(unexpected))
