"""Unified library identity and explicitly audited compatibility with old evidence."""
from pathlib import Path
from functools import lru_cache
import copy, hashlib, json
from project_layout import physical_path, digest_before_support_move
from support_sexpr import parse, children, Atom
ROOT = Path(__file__).resolve().parents[2]
LIBRARY = 'sailing_device_reference'
OLD_LIBRARIES = ('Sailing_GNSS', 'Sailing_Device', 'Sailing_Support', 'Sailing_UI_CAN')
SYMBOL_FILE = ROOT / f'libs/{LIBRARY}.kicad_sym'
FOOTPRINT_DIR = ROOT / f'libs/{LIBRARY}.pretty'
MODEL_DIR = ROOT / f'libs/3dmodels/{LIBRARY}.3dshapes'

@lru_cache(maxsize=1)
def merge_record():
    return json.loads((ROOT/'support/reports/library-merge.json').read_text())

def normalize_id(value):
    if not isinstance(value, str):
        return value
    if value in OLD_LIBRARIES:
        return LIBRARY
    for old in OLD_LIBRARIES:
        value = value.replace(old+':', LIBRARY+':')
        value = value.replace('libs/symbols/'+old+'.kicad_sym', 'libs/'+LIBRARY+'.kicad_sym')
        value = value.replace('libs/'+old+'.pretty', 'libs/'+LIBRARY+'.pretty')
        value = value.replace('libs/3dmodels/'+old+'.3dshapes', 'libs/3dmodels/'+LIBRARY+'.3dshapes')
    return value

def normalize_tree(tree):
    if isinstance(tree, list):
        return [normalize_tree(x) for x in tree]
    if isinstance(tree, Atom):
        return tree
    return normalize_id(tree)

def symbol_tree(origin=None):
    tree = parse(SYMBOL_FILE.read_text())
    if origin is None:
        return tree
    names = set(merge_record()['groups'][origin]['symbols'])
    return [x for x in tree if not isinstance(x,list) or x[0]!='symbol' or x[1] in names]

def footprint_paths(origin):
    return [FOOTPRINT_DIR/(n+'.kicad_mod') for n in merge_record()['groups'][origin]['footprints']]

def model_paths(origin):
    return [MODEL_DIR/(n+'.step') for n in merge_record()['groups'][origin]['footprints'] if (MODEL_DIR/(n+'.step')).exists()]

def library_preserved(relative, digest):
    """Accept only the exact verified rename, optionally chained after folder move."""
    rec=merge_record()
    if rec.get('status')!='PASS':
        return False
    relative=str(relative)
    folder=json.loads((ROOT/'support/reports/folder-layout-migration.json').read_text())
    move=folder['files'].get(relative)
    location=move['path'] if move else relative
    item=rec['files'].get(location)
    if not item:
        return False
    exact=item['before_sha256']==digest
    chained=move and move['before_sha256']==digest and move['after_sha256']==item['before_sha256'] and folder.get('status')=='PASS'
    actual_preserved=digest_before_support_move(item['path'])==item['after_sha256']
    if not actual_preserved and item['path']=='libs/sailing_device_reference.kicad_sym':
        from adc_audit_chain import library_append_preserved,B,sha
        actual_preserved=library_append_preserved() and sha(B/'libs/sailing_device_reference.kicad_sym')==item['after_sha256']
    return bool((exact or chained) and actual_preserved)


def current_rak_variant(reference, value):
    """Exact approved U101 RF-pad → MHF4 change (user, 2026-12-07).

    Historical snapshots remain unchanged. This maps only the selected component's
    known variant strings; all other preservation comparisons remain exact.
    """
    if reference != 'U101' or not isinstance(value, str):
        return value
    return (value.replace('RAK3112_RF_16MB', 'RAK3112_IPEX_16MB')
            .replace('RAKwireless_RAK3112_RF_15x23mm', 'RAKwireless_RAK3112_IPEX_15x23mm')
            .replace('RAK3112 module, RF antenna connection,', 'RAK3112 module, IPEX antenna connection,'))
