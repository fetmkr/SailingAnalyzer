#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/.."
src=managed_components/jgromes__radiolib/src
tmp=$(mktemp -d)
trap 'rm -f "$tmp/pa"; rmdir "$tmp"' EXIT
c++ -std=c++20 -I"$src" -Imain -I../common/lora tests/pa_test.cpp "$src"/{Hal,Module}.cpp \
  "$src"/modules/SX126x/*.cpp "$src"/protocols/PhysicalLayer/*.cpp "$src"/utils/*.cpp -o "$tmp/pa"
"$tmp/pa"
