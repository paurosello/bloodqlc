"""Summarize samples from the compiler, generated code and live probes."""
import argparse
import csv
import statistics
import sys
from collections import defaultdict
from pathlib import Path


HEADERS = ["suite", "work", "variant", "samples", "median_ns", "allocs", "bytes"]


def unique(mapping, key, value):
    if key in mapping:
        raise ValueError(f"duplicate sample for {key}")
    mapping[key] = value


def compiler(rows):
    for row in rows:
        key = ("compiler", row["case"], row["command"])
        yield key, row["run"], (int(row["elapsed_ns"]),)


def generated(rows):
    processes = defaultdict(dict)
    for row in rows:
        key = (row["suite"], row["work"], int(row["size"]))
        run = row["run"]
        n = int(row["iterations"])
        values = [int(row[field]) / n for field in ("elapsed_ns", "allocations", "bytes")]
        unique(processes[key, run], int(row["round"]), values)
    for (key, run), rounds in processes.items():
        if set(rounds) != set(range(6)):
            raise ValueError(f"incomplete rounds for {key} run {run}")
        del rounds[0]
        yield key, run, list(map(statistics.median, zip(*rounds.values())))


def shared(rows):
    # Check the whole matrix across engines, including the discarded warmup.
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
        seen[engine, work].append(int(row["round"]))
    engines = {engine for engine, _ in seen}
    if engines not in ({"sqlite"}, {"sqlite", "postgresql", "mysql"}):
        raise ValueError("expected SQLite alone or all three engines")
    rounds = len(next(iter(seen.values())))
    order = list(range(rounds))
    for engine in engines:
        for work in cases:
            if rounds < 3 or rounds % 2 == 0 or seen[engine, work] != order:
                raise ValueError(f"incomplete or unbalanced shared samples for {engine} {work}")
    yield from live(samples, "shared_engine", "shared-")


def live(rows, column="engine", prefix="live-"):
    checks = {}
    for row in rows:
        key = (prefix + row[column], row["work"], int(row["rows"]))
        check = row["checksum"], row["calls"]
        if checks.setdefault(key, check) != check:
            raise ValueError(f"different work for {key}")
        if row["round"] != "0":
            yield key, row["round"], [int(row[k]) / int(row["calls"])
                                      for k in ("elapsed_ns", "allocs", "bytes")]


def sessions(rows):
    for row in rows:
        key = (row["suite"], row["case"], row["route"])
        yield key, row["run"], (float(row["elapsed_ns"]), float(row["allocs"]))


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
            elif "iterations" in fields:
                parse = generated
            elif "shared_engine" in fields:
                parse = shared
            elif "engine" in fields:
                parse = live
            elif "route" in fields and "elapsed_ns" in fields:
                parse = sessions
            else:
                parser.error(f"unknown CSV format in {path}")
            for key, run, values in parse(reader):
                unique(groups[key], (path, run), values)
    if not groups:
        parser.error("no complete samples")
    out = csv.writer(sys.stdout, lineterminator="\n")
    width = max(len(v) for group in groups.values() for v in group.values())
    out.writerow(HEADERS[:4+width])
    for key, group in sorted(groups.items()):
        samples = group.values()
        if len(samples) < 2:
            parser.error(f"need at least two runs for {key}")
        elapsed, *other = map(statistics.median, zip(*samples))
        out.writerow([*key, len(samples), round(elapsed, 2),
                      *[round(v, 3) for v in other], *([""] * (width-1-len(other)))])


if __name__ == "__main__":
    main()
