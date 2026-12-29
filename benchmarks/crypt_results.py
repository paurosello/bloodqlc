"""Compare Crypt's original helpers and generated queries in the same release process."""
import argparse
import csv
import statistics
import sys
from collections import defaultdict
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("processes", type=Path, help="sessions/processes.csv from sessions.py")
    groups = defaultdict(lambda: defaultdict(dict))
    with parser.parse_args().processes.open(newline="") as stream:
        for row in csv.DictReader(stream):
            if not row["case"].startswith("Crypt/"):
                continue
            key = row["suite"], row["case"].removeprefix("Crypt/")
            sample = groups[key][int(row["pair"])]
            route = row["route"]
            if route in sample:
                parser.error(f"duplicate result for {key} {route}")
            # 'after' identifies the executable built with the new compiler.
            # It runs all three routes, including the original Crypt helpers.
            sample[route] = float(row["after_ns"])
    if not groups:
        parser.error("no Crypt samples")
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(["storage", "work", "processes", "crypt_ns", "session_ns", "session_speedup",
                  "session_wins", "portable_ns", "portable_speedup", "portable_wins"])
    for key, samples in sorted(groups.items()):
        if sorted(samples) != list(range(len(samples))) or any(
            set(s) != {"upstream", "session", "portable"} for s in samples.values()
        ):
            parser.error(f"incomplete samples for {key}")
        original = statistics.median(s["upstream"] for s in samples.values())
        values = [*key, len(samples), round(original, 2)]
        for route in ("session", "portable"):
            elapsed = statistics.median(s[route] for s in samples.values())
            wins = sum(s[route] < s["upstream"] for s in samples.values())
            values.extend([round(elapsed, 2), round(original / elapsed, 4), wins])
        out.writerow(values)


if __name__ == "__main__":
    main()
