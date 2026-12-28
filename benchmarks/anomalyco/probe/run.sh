#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
if [ "$(uname -sm)" != 'Darwin arm64' ]; then
    echo "This probe requires Apple Silicon macOS." >&2
    exit 1
fi
binary=${1:-./study}
if [ ! -x "$binary" ]; then
    echo "Build study first or pass an absolute path to the executable." >&2
    exit 1
fi
mkdir -p local
dir=$(mktemp -d "$PWD/local/probe.XXXXXX")
echo "Diagnostic files in $dir" >&2
clang -arch arm64 -O2 -Wall -Werror -dynamiclib probe/sync.c -o "$dir/sync.dylib"
DYLD_INSERT_LIBRARIES="$dir/sync.dylib" "$binary" --files >"$dir/trace.csv" 2>&1
python3 probe/report.py "$dir/trace.csv"
