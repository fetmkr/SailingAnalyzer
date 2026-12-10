#!/usr/bin/env python3
"""Check the A4 presentation change against the immutable pre-change snapshot."""
from pathlib import Path
import copy, json, xml.etree.ElementTree as ET
from pypdf import PdfReader
from support_sexpr import parse, child, children, walk, getprop

K = Path(__file__).resolve().parents[2]
B = K / 'support/reports/a4-consolidation-before'
R = K / 'support/reports'
migration = json.loads((R / 'a4-consolidation-migration.json').read_text())

def sheets(base, name, depth=0):
    tree = parse((base / name).read_text())
    result = [(name, tree, depth)]
    for sheet in children(tree, 'sheet'):
        filename = str(Path(name).parent / getprop(sheet, 'Sheetfile'))
        result.extend(sheets(base, filename, depth + 1))
    return result

def component_data(tree):
    def xml_data(node):
        if node is None:
            return None
        return (node.tag, sorted(node.attrib.items()), (node.text or '').strip(),
                [xml_data(c) for c in node])
    result = {}
    for comp in tree.findall('components/comp'):
        comp = copy.deepcopy(comp)
        for node in list(comp):
            if node.tag == 'sheetpath' or (node.tag == 'property' and node.get('name') in ('Sheetfile', 'Sheetname')):
                comp.remove(node)
        result[comp.get('ref')] = xml_data(comp)
    return result

def partitions(tree):
    return {frozenset((n.get('ref'), n.get('pin')) for n in net.findall('node'))
            for net in tree.findall('nets/net')}

def symbols(pages):
    result = {}
    for _, tree, _ in pages:
        for symbol in children(tree, 'symbol'):
            uid = child(symbol, 'uuid')[1]
            assert uid not in result
            result[uid] = {
                'identity': [child(symbol, key) for key in ('lib_id', 'unit', 'in_bom', 'on_board', 'dnp')],
                'properties': sorted((p[1], p[2]) for p in children(symbol, 'property')),
                'pins': sorted((p[1], child(p, 'uuid')[1]) for p in children(symbol, 'pin')),
            }
    return result

def pcb_geometry(tree):
    tree = copy.deepcopy(tree)
    for net in walk(tree, 'net'):
        net[1] = 'NET_NAME'
    for footprint in children(tree, 'footprint'):
        child(footprint, 'path')[1] = 'SCHEMATIC_PATH'
    return tree

results = {}
for board, expected_pages in [('main', 9), ('gnss', 2)]:
    rootfile = f'sailing_device_{board}.kicad_sch'
    before_pages, after_pages = sheets(B, rootfile), sheets(K, rootfile)
    assert len(after_pages) == expected_pages
    assert max(depth for _, _, depth in after_pages) == 1
    assert all(child(t, 'paper') == ['paper', 'A4'] for _, t, _ in after_pages)
    assert children(after_pages[0][1], 'symbol'), 'Root must contain actual circuitry'
    before_symbols, after_symbols = symbols(before_pages), symbols(after_pages)
    assert before_symbols == after_symbols, 'Symbol identities, pins or fields changed'
    before = ET.parse(B / f'support/reports/{board}-netlist.xml').getroot()
    after = ET.parse(R / f'{board}-netlist.xml').getroot()
    assert component_data(before) == component_data(after), 'Component data changed'
    assert partitions(before) == partitions(after), 'Pin-to-pin connectivity changed'
    oldpcb = parse((B / f'sailing_device_{board}.kicad_pcb').read_text())
    pcb = parse((K / f'sailing_device_{board}.kicad_pcb').read_text())
    assert pcb_geometry(oldpcb) == pcb_geometry(pcb), 'PCB geometry changed'
    comps = {c.get('ref'): c for c in after.findall('components/comp')}
    root_uuid = child(after_pages[0][1], 'uuid')[1]
    for f in children(pcb, 'footprint'):
        c = comps[getprop(f, 'Reference')]
        expected_path = '/' + root_uuid + c.find('sheetpath').get('tstamps') + c.findtext('tstamps')
        assert child(f, 'path')[1] == expected_path, getprop(f, 'Reference')
    def erc_types(path):
        data = json.loads(path.read_text())
        return sorted(v['type'] for s in data['sheets'] for v in s['violations'])
    assert erc_types(R / f'{board}-erc.json') == erc_types(B / f'support/reports/{board}-erc.json')
    results[board] = {'pages_before': len(before_pages), 'pages_after': len(after_pages),
        'native_paper': 'A4 landscape', 'maximum_child_depth': 1,
        'components_preserved': len(comps), 'symbol_instances_preserved': len(after_symbols),
        'net_partitions_preserved': len(partitions(after)), 'pcb_geometry_preserved': True,
        'pcb_schematic_paths_match': True, 'erc_unchanged': True}

pdf_pages = {}
for board, expected in [('main', 9), ('gnss', 2), ('support', 11)]:
    pages = PdfReader(K / f'support/preview/{board}-circuits.pdf').pages
    assert len(pages) == expected
    for p in pages:
        assert abs(float(p.mediabox.width) - 841.89) < 1 and abs(float(p.mediabox.height) - 595.276) < 1
    pdf_pages[board] = len(pages)

out = {'status': 'PASS', 'date': '2026-12-08', 'boards': results, 'pdf_a4_pages': pdf_pages,
       'limits': 'Presentation-only verification. Existing PAM U3 EP13 issue and unrouted PCB remain.'}
(R / 'a4-consolidation-verification.json').write_text(json.dumps(out, ensure_ascii=False, indent=2) + '\n')
print(json.dumps(out, ensure_ascii=False, indent=2))
