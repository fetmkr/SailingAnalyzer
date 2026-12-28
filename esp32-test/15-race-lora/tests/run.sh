#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/../.."
tmp=$(mktemp -d)
trap 'rm -f "$tmp/field"; rmdir "$tmp"' EXIT
cc -std=c11 -Wall -Wextra -Werror -Icommon/bringup -Icommon/lora -Icommon/recording \
    15-race-lora/tests/field_test.c -lm -o "$tmp/field"
"$tmp/field"
