#!/bin/sh
# Export the compiler without the CLI workspace entry point.
set -eu
if [ "$#" -ne 1 ]; then
    echo "usage: sh package-library.sh NEW_DIRECTORY" >&2
    exit 1
fi
root=$(CDPATH= cd "$(dirname "$0")" && pwd)
mkdir -- "$1"
cd -- "$1"
cp "$root/LICENSE" "$root"/src/*.blood .
sed -E '/^    (src|entry):/d' "$root/package.blood" > package.blood
