#!/bin/bash
set -eu
cd "$(dirname "$0")/../.."
root=$PWD
tmp=$(mktemp -d)
trap 'rm -f "$tmp/log_test" "$tmp/CB000001.CSV" "$tmp/CB000002.CSV"; rmdir "$tmp"' EXIT
cc -std=c11 -Wall -Wextra -Werror -Icommon/modules -Icommon/bringup \
    -I12-coach-ble/main -I13-coach-log/main -Icommon/recording 12-coach-ble/main/water.c \
    common/recording/log_file.c 13-coach-log/tests/log_test.c -lm -o "$tmp/log_test"
cd "$tmp"
echo preserve > CB000001.CSV
./log_test
test "$(cat CB000001.CSV)" = preserve
python3 -B "$root/13-coach-log/tests/compare_test.py"
python3 -B "$root/13-coach-log/tools/compare.py" CB000002.CSV --declination -7
