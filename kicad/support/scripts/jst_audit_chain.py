"""Narrow, hash-bound bridge through the independently verified J501 update."""
from pathlib import Path
import hashlib,json,xml.etree.ElementTree as ET
from connector_audit_chain import prior_digest as connector_digest, original_component as connector_component
R=Path(__file__).resolve().parents[2];B=R/'support/reports/jst-battery-before/kicad'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def record():
    f=R/'support/reports/jst-battery-verification.json'
    if not f.exists():return None
    r=json.loads(f.read_text())
    if r['status']!='PASS':return None
    if any(not (R/p).exists() or connector_digest(p,sha(R/p))!=h for p,h in r['after_sha256'].items()):return None
    if any(sha(B/p)!=h for p,h in r['before_sha256'].items()):return None
    return r
def preserved_file(rel,old_hash):
    r=record()
    return connector_digest(rel,sha(R/rel))==old_hash or bool(r and rel in {'libs/sailing_device_reference.kicad_sym','sheets/support_power_1s.kicad_sch','support/reports/support-netlist.xml'} and r['before_sha256'].get(rel)==old_hash)
def prior_digest(rel,current_hash):
    current_hash=connector_digest(rel,current_hash)
    r=record()
    if r and rel in {'libs/sailing_device_reference.kicad_sym','sheets/support_power_1s.kicad_sch','support/reports/support-netlist.xml'} and r['after_sha256'].get(rel)==current_hash:
        return r['before_sha256'][rel]
    return current_hash
def original_component(ref,current):
    if ref!='J501' or not record():return connector_component(ref,current)
    return next(c for c in ET.parse(B/'support/reports/support-netlist.xml').getroot().findall('components/comp') if c.get('ref')==ref)
