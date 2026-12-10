"""Hash-bound projection through the independently audited connector migration."""
from pathlib import Path
import hashlib,json,xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[2];B=R/'support/reports/connectors-before/kicad'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def record():
 f=R/'support/reports/connectors-verification.json'
 if not f.exists():return None
 r=json.loads(f.read_text())
 if r['status']!='PASS':return None
 if any(not (R/p).exists() or sha(R/p)!=h for p,h in r['after_sha256'].items()):return None
 if any(not (B/p).exists() or sha(B/p)!=h for p,h in r['before_sha256'].items()):return None
 return r
def prior_digest(rel,current_hash):
 r=record()
 if r and r['after_sha256'].get(rel)==current_hash:return r['before_sha256'].get(rel,current_hash)
 return current_hash
def original_component(ref,current):
 r=record()
 if r and ref in r['changed_references']:return next(c for c in ET.parse(B/'support/reports/support-netlist.xml').getroot().findall('components/comp') if c.get('ref')==ref)
 return current
def prior_netlist(current):
 return ET.parse(B/'support/reports/support-netlist.xml').getroot() if record() else current
def added_symbols():
 r=record();return set(r['added_symbols']) if r else set()
