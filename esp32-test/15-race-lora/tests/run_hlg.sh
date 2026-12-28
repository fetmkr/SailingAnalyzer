#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/../.."
testdir="$PWD/15-race-lora/tests"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
inc=(-Icommon/bringup -I15-race-lora/main -I../dinghy/firmware-rak/include -Wall -Wextra -Werror)
cc "${inc[@]}" -std=c11 "$testdir/capture_test.c" -o "$tmp/capture"
"$tmp/capture"
cc "${inc[@]}" -std=c11 -c "$testdir/race_test.c" -o "$tmp/test.o"
cc "${inc[@]}" -std=c11 -c 15-race-lora/main/race_store.c -o "$tmp/store.o"
c++ "${inc[@]}" -std=c++17 15-race-lora/main/race_file.cpp "$tmp/test.o" "$tmp/store.o" -o "$tmp/test"
cc "${inc[@]}" -std=c11 -c "$testdir/ring_test.c" -o "$tmp/ring.o"
c++ "${inc[@]}" -std=c++17 15-race-lora/main/race_file.cpp "$tmp/ring.o" -o "$tmp/ring"
cc "${inc[@]}" -std=c11 -Wno-unused-parameter -Icommon/ble -Icommon/recording -Icommon/modules -Icommon/lora -c "$testdir/intent_test.c" -o "$tmp/intent.o"
c++ "${inc[@]}" -std=c++17 15-race-lora/main/race_file.cpp "$tmp/intent.o" "$tmp/store.o" -o "$tmp/intent"
cc "${inc[@]}" -std=c11 -Wno-unused-parameter -Icommon/ble "$testdir/download_test.c" -o "$tmp/download"
cd "$tmp"
./intent
./ring
./test > report.bin
./download
cmp LOGS/S00001.HLG copy.hlg
python3 -c 'import json; files=json.load(open("test-list.json"))["files"]; assert {f["session"] for f in files} == {1,2,3,4,5}'
if [[ -n "${DESKTOP_HLOG:-}" ]]; then
    node --experimental-strip-types "$testdir/check_hlg.mjs" "$DESKTOP_HLOG"
fi
if [[ -n "${SD_DECODER:-}" ]]; then
    "$SD_DECODER" report.bin
fi
