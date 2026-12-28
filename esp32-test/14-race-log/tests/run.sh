#!/bin/bash
set -eu
cd "$(dirname "$0")/../.."
tmp=$(mktemp -d)
trap 'rm -f "$tmp/test" "$tmp/RC000001.CSV" "$tmp/RC000002.CSV"; rmdir "$tmp"' EXIT
cc -std=c11 -Wall -Wextra -Werror -Icommon/bringup -Icommon/recording \
    common/recording/log_file.c 14-race-log/tests/record_test.c -lm -o "$tmp/test"
cd "$tmp"
./test
python3 - <<'PY'
import csv
for path in ['RC000001.CSV','RC000002.CSV']:
    with open(path,newline='') as f:
        row, = csv.DictReader(f)
        assert None not in row and None not in row.values()
        assert row['buttons']=='2' and row['b1_presses']=='1' and row['b2_presses']=='3'
        assert row['battery_v']=='3.810' and row['rail_ma']=='179.500'
        assert row['bmp_c']=='22.610' and row['hpa']=='1024.000'
        assert row['hdg_mag_deg']=='359.000' and row['cog_true_deg']=='1.000'
        assert not any(row[k] for k in ('stw_kn','depth_m','offset_m','sea_c'))
print("PASS race record schema, power channels, heading, course and button markers")
PY
