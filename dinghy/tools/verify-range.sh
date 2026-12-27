#!/usr/bin/env bash
set -euo pipefail
RANGE_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
RANGE_BUILD="$(mktemp -d "${TMPDIR:-/tmp}/lora-range-tests.XXXXXX")"
cd "$RANGE_ROOT"
c++ -std=c++17 -Wall -Wextra -Werror -O2 -Ifirmware-rak/include \
  firmware-idf/tests/range_packet_test.cpp -o "$RANGE_BUILD/range_packet_test"
"$RANGE_BUILD/range_packet_test"
python3 firmware-idf/tests/range_export_test.py
c++ -std=c++17 -Wall -Wextra -O2 -Ifirmware-rak/include \
  firmware-rak/tools/fw_logic_test.cpp -o "$RANGE_BUILD/fw_logic_test"
"$RANGE_BUILD/fw_logic_test" > "$RANGE_BUILD/fw_logic_test.log"
tail -2 "$RANGE_BUILD/fw_logic_test.log"
printf 'Host test results: %s\n' "$RANGE_BUILD"
