#!/bin/sh
# Use the staged upstream files. Never overwrite the checked-in measurements.
set -eu
cd "$(dirname "$0")"
../../bloodqlc diff
blood build --release study.main -o ./study
mkdir -p local/file local/memory
i=1
while [ "$i" -le 12 ]; do
    a=$(printf 'run%02d.csv' "$i")
    b=$(printf 'run%02d.csv' "$((i+1))")
    ./study > "local/memory/$a"
    ./study --files > "local/file/$a"
    ./study --files --reverse > "local/file/$b"
    ./study --reverse > "local/memory/$b"
    echo "Finished $a and $b on both storage modes"
    i=$((i+2))
done
cd ..
for mode in file memory; do
    dir=anomalyco/local/$mode
    blood run compare.report.main -- --anomalyco "$dir"/run??.csv > "$dir/README.md"
    echo "Verified $dir/README.md"
done
blood run compare.report.main -- --anomalyco-chart anomalyco/local/file/run??.csv anomalyco/local/memory/run??.csv >anomalyco/local/comparison.svg
