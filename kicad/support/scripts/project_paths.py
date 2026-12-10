"""Paths for current assets after the 2026-12-07 folder-only migration.
Historical snapshot/report keys intentionally keep their original filenames.
"""
from pathlib import Path
import hashlib, json
from project_layout import physical_path, digest_before_support_move
ROOT = Path(__file__).resolve().parents[2]

def current_path(relative):
    relative = Path(relative)
    record = json.loads((ROOT/'support/reports/folder-layout-migration.json').read_text())
    location = str(record['files'].get(relative.as_posix(), {}).get('path', relative))
    merged = json.loads((ROOT/'support/reports/library-merge.json').read_text())
    return physical_path(merged['files'].get(location, {}).get('path', location))

def relocation_preserved(relative, original_digest):
    from library_catalog import library_preserved
    if library_preserved(relative, original_digest):
        return True
    record = json.loads((ROOT/'support/reports/folder-layout-migration.json').read_text())
    item = record['files'].get(str(relative))
    if not item or item['before_sha256'] != original_digest:
        return False
    actual = digest_before_support_move(item['path'])
    return actual == item['after_sha256'] and record.get('status') == 'PASS'

def test_board_models(board):
    """Reuse root libraries; make cached review-board STEP paths test-relative."""
    for footprint in board.GetFootprints():
        for model in footprint.Models():
            model.m_Filename = model.m_Filename.replace('${KIPRJMOD}/libs/', '${KIPRJMOD}/../../libs/')
