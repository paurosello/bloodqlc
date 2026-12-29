"""Run paired release builds of the Authors and AnomalyCo SQLite benchmarks."""
import argparse
import csv
import os
import statistics
import subprocess
import sys
import tempfile
from collections import defaultdict
from functools import cache
from itertools import zip_longest
from pathlib import Path


HERE = Path(__file__).resolve().parent
SUITES = {"session": [], "first": ["--first"], "portable": ["--portable"],
          "memory": [], "file": ["--files"]}
STUDY = ("memory", "file")
VERSIONS = ("before", "after")
AUTHORS = ("Scalar", "Lookup", "Page32", "Scan1024", "Update", "Insert")
PROJECTS = {
    "Crypt": ("Revision", "AccountExists", "AccountAddress", "ThreadExists", "MessageRid",
              "CustomName", "AccountBoxes", "Bump", "NextNumber", "LabelEdit", "MailRead",
              "CreateBatch"),
    "TodoBackend": ("Get", "Count", "All", "Active", "Completed", "Toggle", "Lifecycle", "Dashboard"),
}


def schedule(suite, reverse):
    """Expected raw rows in execution order, including each route rotation."""
    if suite in STUDY:
        orders = ("USP", "PSU", "SPU", "UPS", "PUS", "SUP")
        cases = [(p, w) for p, works in PROJECTS.items() for w in works]
        for project, work in reversed(cases) if reverse else cases:
            for r in range(1, 7):
                yield dict(storage=suite, project=project, work=work, round=r,
                           order=orders[(r + reverse) % 6])
    elif suite == "first":
        for r in range(24):
            first = (r % 2 == 0) != reverse
            for i in range(len(AUTHORS)):
                work = AUTHORS[(r // 2 + i) % len(AUTHORS)]
                for n in (1, 4, 32):
                    yield dict(round=r, work=f"Work.{work}", calls=n, inline_first=str(first).lower())
    elif suite == "portable":
        routes = ("Typed", "Manual", "Generated")
        orders = ("012", "210", "120", "021", "201", "102")
        for cached in (not reverse, reverse):
            for work in AUTHORS:
                for r in range(18):
                    for pos, index in enumerate(orders[r % 6]):
                        yield dict(cached=str(cached).lower(), work=f"Work.{work}", round=r,
                                   position=pos, path=f"Path.{routes[int(index)]}")
    else:
        for work in reversed(AUTHORS) if reverse else AUTHORS:
            routes = ["Inline", "Typed", "Manual", "Generated", "Native", "Session"]
            if work == "Page32":
                routes.append("Exact")
            for r in range(2 * len(routes)):
                for pos in range(len(routes)):
                    shift = -1 - pos if bool(r % 2) != reverse else pos
                    route = routes[(r // 2 + shift) % len(routes)]
                    yield dict(work=f"Work.{work}", round=r, position=pos, route=f"Route.{route}")


@cache
def author_checksum(work, n):
    # Each process calibrates n independently. Reconstruct the expected result
    # from workloads.blood even when the two batches have different lengths.
    def fingerprint(i):
        bio = f"A longer biography for author {i}, stored out of line."
        return 131 * i + 17 * len(f"Author {i}") + (len(bio) + 1 if i % 4 else 0)

    if work == "Update":
        return n
    if work == "Insert":
        fields = 17 * len("An author with a longer name")
        fields += len("New biography long enough to require a heap allocation.") + 1
        return sum(131 * (1025 + i) + fields for i in range(n))
    if work == "Scan1024":
        return n * sum(map(fingerprint, range(1, 1025)))
    keys = (1 + (i * 37) % (993 if work == "Page32" else 1024) for i in range(n))
    if work == "Page32":
        return sum(fingerprint(j) for key in keys for j in range(key, key + 32))
    return sum(keys) if work == "Scalar" else sum(map(fingerprint, keys))


def samples(path, suite, reverse, study_checks):
    times = defaultdict(list)
    counts = {}
    with path.open(newline="") as stream:
        rows = csv.DictReader(stream)
        for row, expected in zip_longest(rows, schedule(suite, reverse)):
            location = f"{path}:{rows.line_num}"
            if row is None or expected is None or None in row or None in row.values() or any(
                row.get(k) != str(v) for k, v in expected.items()
            ):
                raise ValueError(f"{location}: expected {expected or 'end of file'}, got {row}")
            work = row["work"].removeprefix("Work.")
            n = int(row["calls" if suite == "first" else "iterations"])
            if n <= 0:
                raise ValueError(f"{location}: invalid iteration count")
            if suite in STUDY:
                work = row["project"] + "/" + work
                routes = ("session", "portable", "upstream")
                key = suite, work, row["round"]
                checksum = int(row["upstream_checksum"])
                if (checksum == 1 or any(int(row[f"{r}_checksum"]) != checksum for r in routes)
                        or study_checks.setdefault(key, (n, checksum)) != (n, checksum)):
                    raise ValueError(f"{location}: {work} checksum or iteration mismatch")
                readings = [(r, row[f"{r}_ns"], row[f"{r}_allocs"]) for r in routes]
            else:
                if suite != "first" and not 4 <= n <= (1024 if work == "Update" else 65536):
                    raise ValueError(f"{location}: invalid calibrated iteration count")
                if n & (n - 1) or int(row["checksum"]) != author_checksum(work, n):
                    raise ValueError(f"{location}: {work} checksum or iteration mismatch")
                if suite == "first":
                    readings = [(f"{r}{n}", row[f"{r}_ns"], row[f"{r}_allocations"])
                                for r in ("inline", "session")]
                else:
                    if suite == "portable":
                        work += "Cached" if row["cached"] == "true" else "Cold"
                    route = row["path" if suite == "portable" else "route"].split(".")[-1]
                    readings = [(route, row["elapsed_ns"], row["allocations"])]
            if suite != "first" and counts.setdefault(work, n) != n:
                raise ValueError(f"{location}: {work} changed iteration count")
            for route, ns, allocs in readings:
                ns, allocs = int(ns), int(allocs)
                if ns <= 0 or allocs < 0:
                    raise ValueError(f"{location}: invalid measurement")
                times[work, route].append((ns / n, allocs / n))
    return {key: tuple(map(statistics.median, zip(*values))) for key, values in times.items()}


def raw_name(suite, version, pair):
    return f"{suite}-{version}-{pair:03}.csv"


def replay_counts(folder):
    counts = {}
    for suite in SUITES:
        found = {p.name for p in folder.glob(f"{suite}-*.csv")}
        count = len(found) // 2
        expected = {raw_name(suite, v, i) for i in range(count) for v in VERSIONS}
        if found != expected:
            raise ValueError(f"{folder}: incomplete or misnumbered {suite} pairs")
        counts[suite] = count
    if not any(counts.values()):
        raise ValueError(f"{folder}: no paired samples")
    return counts


def record(binary, suite, reverse, pending):
    cwd = HERE / "anomalyco" if suite in STUDY else HERE
    flags = SUITES[suite] + (["--reverse"] if reverse else [])
    print(f"Running {pending.name}", file=sys.stderr, flush=True)
    with pending.open("wb") as output:
        subprocess.run([binary, *flags], cwd=cwd, stdout=output, check=True)


def compare(folder, counts, binaries=None):
    study_checks = {}
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        report = Path(tmp) / "processes.csv"
        with report.open("w", newline="") as stream:
            writer = csv.writer(stream, lineterminator="\n")
            writer.writerow(["suite", "case", "route", "pair", "before_ns", "before_allocs",
                             "after_ns", "after_allocs"])
            for i in range(max(counts.values())):
                # Balance which binary runs first independently of workload order.
                reverse = i % 4 in (1, 2)
                for suite in reversed(SUITES) if i % 2 else SUITES:
                    if i >= counts.get(suite, 0):
                        continue
                    results = {}
                    for version in reversed(VERSIONS) if i % 2 else VERSIONS:
                        raw = folder / raw_name(suite, version, i)
                        if binaries:
                            pending = Path(tmp) / raw.name
                            record(binaries[suite, version], suite, reverse, pending)
                            pending.rename(raw)
                        results[version] = samples(raw, suite, reverse, study_checks)
                    before, after = results["before"], results["after"]
                    if before.keys() != after.keys():
                        raise ValueError(f"{suite} pair {i}: different workloads")
                    for key, values in before.items():
                        writer.writerow([suite, *key, i, *values, *after[key]])
        report.replace(folder / report.name)


def executable(name):
    path = Path(name).resolve()
    if not path.is_file() or not os.access(path, os.X_OK):
        raise argparse.ArgumentTypeError(f"expected an executable file at {path}")
    return path


def main():
    parser = argparse.ArgumentParser(description=__doc__, epilog=(
        "Default: two pairs per available suite. With explicit counts, only selected suites run. "
        "Pass DIR/processes.csv to benchmarks/summarize.py for the summary table."))
    parser.add_argument("before", nargs="?", type=executable, help="baseline compare.main executable")
    parser.add_argument("after", nargs="?", type=executable, help="candidate compare.main executable")
    parser.add_argument("--study-before", type=executable, help="baseline study.main executable")
    parser.add_argument("--study-after", type=executable, help="candidate study.main executable")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path, metavar="DIR", help="new or empty directory for raw files")
    mode.add_argument("--replay", type=Path, metavar="DIR", help="rebuild processes.csv from raw files")
    for suite in SUITES:
        parser.add_argument("--" + suite, metavar="N", type=int, help=f"even number of {suite} pairs")
    args = parser.parse_args()
    counts = {s: getattr(args, s) for s in SUITES if getattr(args, s) is not None}
    if args.replay:
        if counts or args.before or args.after or args.study_before or args.study_after:
            parser.error("--replay takes only a directory")
        compare(args.replay, replay_counts(args.replay))
        return
    if not args.before or not args.after:
        parser.error("provide both Authors executables")
    if bool(args.study_before) != bool(args.study_after):
        parser.error("provide both study executables")
    if not counts:
        counts = {s: 2 for s in SUITES if s not in STUDY or args.study_before}
    if not any(counts.values()) or any(n < 0 or n % 2 for n in counts.values()):
        parser.error("select at least one suite with a positive even pair count")
    if any(counts.get(s) for s in STUDY):
        if not args.study_before:
            parser.error("--memory and --file require --study-before and --study-after")
        if not (HERE / "anomalyco/schemas/crypt.sql").is_file():
            parser.error("run benchmarks/anomalyco/prepare.sh to stage the study schema")
    binaries = {}
    for suite in counts:
        prefix = "study_" if suite in STUDY else ""
        for version in VERSIONS:
            binaries[suite, version] = getattr(args, prefix + version)
    args.out.mkdir(parents=True, exist_ok=True)
    if any(args.out.iterdir()):
        parser.error(f"{args.out} is not empty. Use --replay to read existing samples.")
    compare(args.out, counts, binaries)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError, csv.Error, subprocess.CalledProcessError) as error:
        sys.exit(f"sessions.py: {error}")
