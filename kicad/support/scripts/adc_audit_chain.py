"""Chain old migration audits through the independently checked ADC addition.

The ADC audit checks every old component, old net partition outside the three
explicit divider endpoints, all old symbols and all other CAD files. Historical
audits can therefore test their original baseline without silently accepting
new netlist edits. Reports continue to identify the current netlist hash.
"""
from pathlib import Path
import hashlib,json,xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[2]
B=R/'support/reports/mcp6002-before/kicad'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def record():
    path=R/'support/reports/mcp6002-verification.json'
    if not path.exists():return None
    rec=json.loads(path.read_text())
    if rec['status']!='PASS':return None
    if any(sha(R/p)!=h for p,h in rec['after_sha256'].items()):return None
    if sha(B/'support/reports/support-netlist.xml')!=rec['before_netlist_sha256']:return None
    return rec
def prior_netlist(current):
    if not (R/'support/reports/mcp6002-migration.json').exists():return current
    assert record(), 'Run verify_mcp6002_adc.py against the current export first'
    return ET.parse(B/'support/reports/support-netlist.xml').getroot()
def library_append_preserved():
    rec=record()
    rel='libs/sailing_device_reference.kicad_sym'
    return bool(rec and rec['before_sha256'].get(rel)==sha(B/rel))
