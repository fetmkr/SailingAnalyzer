"""Physical paths for auxiliary assets; archived evidence retains old path keys."""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[2]
AUX_DIRS={'docs','reports','preview','sources','scripts','tests'}
def physical_path(relative):
    p=Path(relative)
    if p.is_absolute():return p
    return ROOT/'support'/p if p.parts and p.parts[0] in AUX_DIRS else ROOT/p

def digest_before_support_move(relative):
    p=physical_path(relative);actual=hashlib.sha256(p.read_bytes()).hexdigest()
    from jst_audit_chain import prior_digest
    actual=prior_digest(str(p.relative_to(ROOT)),actual)
    report=ROOT/'support/reports/support-folder-migration.json'
    if report.exists():
        d=json.loads(report.read_text());item=d.get('changed_assets',{}).get(str(relative))
        if d.get('status')=='PASS' and item and actual==item['after_sha256']:
            return item['before_sha256']
    return actual
