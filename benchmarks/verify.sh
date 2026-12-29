#!/bin/sh
# Replay the published samples. Requires only a POSIX shell and Python 3.9+.
set -eu
cd "$(dirname "$0")/.."
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
trap 'exit 1' INT TERM HUP
python3 -m zipfile -e benchmarks/samples.zip "$work"
python3 benchmarks/summarize.py "$work/shared-compiler.csv" "$work/shared.csv" > "$work/shared-results.csv"
python3 benchmarks/summarize.py "$work/compiler.csv" > "$work/compiler-results.csv"
python3 benchmarks/summarize.py "$work/engines.csv" "$work/copy.csv" \
    "$work/live-a.csv" "$work/live-b.csv" > "$work/engine-results.csv"
python3 benchmarks/sessions.py --replay "$work/sessions"
python3 benchmarks/summarize.py "$work/sessions/processes.csv" > "$work/session-results.csv"
python3 benchmarks/crypt_results.py "$work/sessions/processes.csv" > "$work/crypt.csv"
diff -u benchmarks/shared/results.csv "$work/shared-results.csv"
diff -u benchmarks/compiler/results.csv "$work/compiler-results.csv"
diff -u benchmarks/engines/results.csv "$work/engine-results.csv"
diff -u benchmarks/engines/sessions.csv "$work/session-results.csv"
diff -u benchmarks/anomalyco/crypt.csv "$work/crypt.csv"
python3 benchmarks/publish.py --check
echo "Verified benchmark summaries, README and website."
