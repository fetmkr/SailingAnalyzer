from pathlib import Path
from collections import Counter
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'tools'))
from compare import read_rows, straight_legs, summarize, center, wrap

path = Path('CB000002.CSV')
with path.open('ab') as f:
    f.write(b'123,4,5,6')
stats = Counter()
rows = list(read_rows(path, stats))
assert stats['damaged'] == 1 and len(rows) == 42
for row in [rows[0], rows[-1]]:
    assert row["fix"] == 0 and row['sog_kn'] is None and row['cog_true_deg'] is None
    assert row['hdg_mag_deg'] is None and row['mag_norm_ut'] is None
    assert row['stw_kn'] is None and row['hdop'] is None
assert rows[1]["depth_m"] == 12.34 and rows[1]["offset_m"] == -0.001
assert rows[1]["sea_c"] == 20 and abs(rows[1]["stw_kn"]-4.86)<0.001
assert rows[1]["mag_norm_ut"] == 5 and rows[1]["mag_quality"] == 3
assert rows[5]["cog_true_deg"] == 0 and rows[9]["utc_ms"] == 0
legs = list(straight_legs(rows, stats, 2))
assert len(legs) == 2 and list(map(len, legs)) == [5,5] and stats["moving"] == 10
for leg in legs:
    assert summarize(leg, -7)[1:] == (5,0,0)
    assert abs(summarize(leg, None)[2]-7) < 0.001
    assert abs(summarize(leg, 2)[2]-9) < 0.001
assert len(list(straight_legs(rows, Counter(), 4))) == 0
for row in rows:
    row['mag_quality'] = 0
assert summarize(legs[0], -7)[1:] == (0, None, None)
assert wrap(359) == -1 and wrap(-359) == 1 and center([0,180]) is None
print("PASS rollover, deduplication, outbound/return, low speed, quality, declination and torn tail")
