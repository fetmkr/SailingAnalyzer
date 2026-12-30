#!/bin/bash
set -eu
cd "$(dirname "$0")/../.."
tmp=$(mktemp -d)
trap 'rm -f "$tmp/can" "$tmp/packet" "$tmp/water" "$tmp/cue"; rmdir "$tmp"' EXIT
cc -std=c11 -Wall -Wextra -Werror -Icommon/modules -I12-coach-ble/main \
    12-coach-ble/main/water.c 12-coach-ble/tests/water_test.c -o "$tmp/water"
"$tmp/water"
cc -std=c11 -Wall -Wextra -Werror -Icommon/modules 11-coach/tests/can_test.c -o "$tmp/can"
"$tmp/can"
c++ -std=c++17 -Icommon/ble -Icommon/bringup -I../dinghy/firmware-rak/include \
    10-wireless/tests/packet_test.cpp common/ble/packet.cpp -o "$tmp/packet"
"$tmp/packet"
cc -std=c11 -Wall -Wextra -Werror -Icommon/bringup 12-coach-ble/tests/cue_test.c common/bringup/guide.c -lm -o "$tmp/cue"
"$tmp/cue"
