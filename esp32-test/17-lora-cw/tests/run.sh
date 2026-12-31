#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
work=$(mktemp -d)
trap 'rm -f "$work/control"; rmdir "$work"' EXIT
c++ -std=c++17 -O2 -Wall -Wextra -Werror control_test.cpp -o "$work/control"
"$work/control"
