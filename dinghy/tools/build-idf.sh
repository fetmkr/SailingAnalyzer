#!/usr/bin/env bash
# Rebuild the previous ESP32-S3 range-test project. Does not access a board.
set -e
cd "$(dirname "$0")/../firmware-idf"
source "${IDF_PATH:-$HOME/esp/esp-idf}/export.sh" >/dev/null
if [[ -z "${SSL_CERT_FILE:-}" ]]; then
    export SSL_CERT_FILE="$(python -m certifi)"
fi
# Keep the checked-in configuration authoritative and build artifacts local.
idf.py -B build -DSDKCONFIG="$PWD/sdkconfig" build
