#!/usr/bin/env bash
# Compile one test at a time. Never connect to or program a device.
set -eo pipefail
cd "$(dirname "$0")"
test_name="${1:-01-boot}"
if [[ $# -gt 1 || ! "$test_name" =~ ^[0-9][0-9]-[a-z0-9-]+$ || ! -f "$test_name/CMakeLists.txt" ]]; then
    echo "Usage: $0 [test-directory]" >&2
    exit 2
fi
source "${IDF_PATH:-$HOME/esp/esp-idf}/export.sh" >/dev/null
cd "$test_name"
idf.py -B build build
