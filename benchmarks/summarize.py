"""Summarize paired samples from the compiler, generated code and live probes."""
import argparse
import csv
import statistics
import sys
from collections import defaultdict
from pathlib import Path


HEADERS = [
    "suite", "work", "variant", "pairs", "before_ns", "after_ns", "speedup",
    "after_wins", "paired_p10", "paired_p90", "before_allocs", "after_allocs",
    "before_bytes", "after_bytes",
]


def unique(mapping, key, value):
    if key in mapping:
        raise ValueError(f"duplicate sample for {key}")
    mapping[key] = value


def compiler(rows):
    for row in rows:
        key = ("compiler", row["case"], row["command"])
        yield key, row["pair"], (int(row["before_ns"]), int(row["after_ns"]))


def generated(rows):
    processes = defaultdict(dict)
    for row in rows:
        key = (row["suite"], row["work"], int(row["size"]))
        pair = row["pair"]
        n = int(row["iterations"])
        values = [int(row[f"{version}_{field}"]) / n
                  for field in ("elapsed_ns", "allocations", "bytes")
                  for version in ("before", "after")]
        unique(processes[key, pair], int(row["round"]), values)
    for (key, pair), rounds in processes.items():
        if set(rounds) != set(range(6)):
            raise ValueError(f"incomplete rounds for {key} pair {pair}")
        del rounds[0]
        yield key, pair, list(map(statistics.median, zip(*rounds.values())))


def shared(rows):
    # Check the whole matrix, including the discarded warmup. A matching
    # before/after checksum alone would miss differences between engines.
    cases = {"lookup": (1, 64), "page": (32, 32), "scan": (1024, 4),
             "update": (1, 32), "insert": (1, 32), "batch": (32, 2)}
    seen = defaultdict(list)
    checksums = {}
    samples = list(rows)
    for row in samples:
        engine, work = row["shared_engine"], row["work"]
        if cases.get(work) != (int(row["rows"]), int(row["calls"])):
            raise ValueError(f"unexpected shared workload: {row}")
        if int(row["elapsed_ns"]) <= 0 or int(row["checksum"]) <= 0:
            raise ValueError(f"invalid shared sample: {row}")
        if checksums.setdefault(work, row["checksum"]) != row["checksum"]:
            raise ValueError(f"different shared checksums for {work}")
        seen[engine, work].append((int(row["round"]), row["version"]))
    engines = {engine for engine, _ in seen}
    if engines not in ({"sqlite"}, {"sqlite", "postgresql", "mysql"}):
        raise ValueError("expected SQLite alone or all three engines")
    rounds = len(next(iter(seen.values()))) // 2
    order = [(i, v) for i in range(rounds)
             for v in (("after", "before") if i % 2 else ("before", "after"))]
    for engine in engines:
        for work in cases:
            if rounds < 3 or rounds % 2 == 0 or seen[engine, work] != order:
                raise ValueError(f"incomplete or unbalanced shared samples for {engine} {work}")
    yield from live(samples, "shared_engine", "shared-")


def live(rows, column="engine", prefix="live-"):
    pairs = defaultdict(dict)
    for row in rows:
        key = (prefix + row[column], row["work"], int(row["rows"]))
        unique(pairs[key, row["round"]], row["version"], row)
    for (key, pair), versions in pairs.items():
        before, after = versions["before"], versions["after"]
        if before["checksum"] != after["checksum"] or before["calls"] != after["calls"]:
            raise ValueError(f"different work for {key} pair {pair}")
        if pair != "0":
            yield key, pair, [int(row[k]) / int(row["calls"])
                              for k in ("elapsed_ns", "allocs", "bytes")
                              for row in (before, after)]


def sessions(rows):
    for row in rows:
        key = (row["suite"], row["case"], row["route"])
        yield key, row["pair"], [float(row[k]) for k in (
            "before_ns", "after_ns", "before_allocs", "after_allocs")]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="+", type=Path)
    groups = defaultdict(dict)
    for path in parser.parse_args().files:
        with path.open(newline="") as stream:
            reader = csv.DictReader(stream)
            fields = reader.fieldnames or []
            if "command" in fields:
                parse = compiler
            elif "before_elapsed_ns" in fields:
                parse = generated
            elif "shared_engine" in fields:
                parse = shared
            elif "engine" in fields:
                parse = live
            elif "route" in fields and "before_ns" in fields:
                parse = sessions
            else:
                parser.error(f"unknown CSV format in {path}")
            for key, pair, values in parse(reader):
                unique(groups[key], (path, pair), values)
    if not groups:
        parser.error("no complete samples")
    out = csv.writer(sys.stdout, lineterminator="\n")
    width = max(len(v) for group in groups.values() for v in group.values())
    out.writerow(HEADERS[:8+width])
    for key, group in sorted(groups.items()):
        samples = group.values()
        if len(samples) < 2:
            parser.error(f"need at least two pairs for {key}")
        a, b, *other = map(statistics.median, zip(*samples))
        ratios = [v[0] / v[1] for v in samples]
        q = statistics.quantiles(ratios, n=10, method="inclusive")
        out.writerow([*key, len(samples), round(a, 2), round(b, 2), round(a/b, 3),
                      sum(x > 1 for x in ratios), round(q[0], 3), round(q[-1], 3),
                      *[round(v, 3) for v in other], *([""] * (width-2-len(other)))])


if __name__ == "__main__":
    main()
