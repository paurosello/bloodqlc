"""Compare the code produced by two bloodqlc binaries in fresh release processes."""
import argparse
import csv
import shutil
import statistics
import subprocess
import sys
import tempfile
from collections import defaultdict
from pathlib import Path


HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
# A separate package keeps benchmark-only entry points out of example builds.
SUITES = {
    "portable": ("examples/dialects", "dialects.probe.main"),
    "sqlite": ("tests/sqlite", "session_tests.main"),
    "copy": ("tests/sqlite", "session_tests.main"),
}
COLUMNS = ["elapsed_ns", "allocations", "bytes"]


def build(root, compiler, suite, candidate):
    root.mkdir()
    folder, entry = SUITES[suite]
    source = REPO / folder
    for name in ("package.blood", "package.lock"):
        shutil.copy(source / name, root)
    shutil.copy(HERE / f"{suite}.blood.in", root / "probe.blood")
    if suite in ("sqlite", "copy"):
        shutil.copy(source / "schema.sql", root)
        shutil.copy(HERE / "sqlite.sql", root / "queries.sql")
        # Grouping is a separate option comparison, never enabled for the
        # default session results. Use the same compiler twice for --suite copy.
        options = "out: db, package: session_tests.db"
        if suite == "copy" and candidate:
            options += ", copyfrom_rows: 4"
        (root / "sqlc.yaml").write_text(f"""version: "2"
sql:
  - engine: sqlite
    schema: schema.sql
    queries: queries.sql
    gen:
      blood: {{{options}}}
""")
    else:
        for path in source.glob("*.sql"):
            shutil.copy(path, root)
        shutil.copy(source / "sqlc.yaml", root)
    for cmd in ([compiler, "generate"], [compiler, "diff"],
                ["blood", "build", "--release", entry, "-o", "./probe"]):
        subprocess.run(cmd, check=True, cwd=root, stdout=sys.stderr)


def sample(root, suite):
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        # Start each on-disk database in an empty directory.
        cwd = tmp if suite == "copy" else root
        process = subprocess.run([root / "probe"], cwd=cwd, text=True, capture_output=True)
    if process.returncode:
        raise RuntimeError(f"probe failed in {root}\n{process.stderr}")
    rows = {}
    for row in csv.DictReader(process.stdout.splitlines()):
        key = row["work"].removeprefix("Work."), int(row["size"]), int(row["round"])
        if key in rows or int(row["iterations"]) < 1:
            raise ValueError(f"invalid sample {row}")
        rows[key] = [int(row[k]) for k in ("iterations", "checksum", *COLUMNS)]
    if not rows:
        raise ValueError("probe produced no results")
    return rows


def compare(args, suite, writer):
    with tempfile.TemporaryDirectory(prefix="bloodqlc-") as tmp:
        dirs = [Path(tmp) / s for s in ("before", "after")]
        for compiler, root in zip((args.before, args.after), dirs):
            build(root, compiler.resolve(), suite, root == dirs[1])
        reference = None
        values = defaultdict(list)
        for pair in range(args.pairs):
            trials = [None, None]
            for i in (pair % 2, 1 - pair % 2):
                trials[i] = sample(dirs[i], suite)
                checks = {key: row[:2] for key, row in trials[i].items()}
                if reference is None:
                    reference = checks
                if checks != reference:
                    raise ValueError(f"mismatched {suite} operations or checksums in {dirs[i]}")
            per_process = defaultdict(list)
            for key, (count, checksum, *a) in trials[0].items():
                work, size, rnd = key
                times = a + trials[1][key][2:]
                writer.writerow([suite, work, size, pair, rnd, count, checksum, *times])
                if rnd:  # Exclude warm-up from the report, retain it in the CSV.
                    per_process[work, size].append([v / count for v in times])
            for key, samples in per_process.items():
                if len(samples) != 5:
                    raise ValueError(f"incomplete rounds for {key}")
                values[key].append(list(map(statistics.median, zip(*samples))))
            sys.stdout.flush()
        for (work, size), medians in values.items():
            a, alloc_a, _, b, alloc_b, _ = map(statistics.median, zip(*medians))
            print(f"{suite:8} {work:12} {size:5} {a:10.1f} -> {b:10.1f} ns  "
                  f"{a/b:5.2f}x  allocations {alloc_a:.2f} -> {alloc_b:.2f}", file=sys.stderr)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    parser.add_argument("--pairs", type=int, default=6)
    parser.add_argument("--suite", choices=SUITES, action="append")
    args = parser.parse_args()
    if args.pairs < 2 or args.pairs % 2:
        parser.error("--pairs must be positive and even")
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["suite", "work", "size", "pair", "round", "iterations", "checksum",
                     *(f"{v}_{c}" for v in ("before", "after") for c in COLUMNS)])
    for suite in args.suite or ("portable", "sqlite"):
        compare(args, suite, writer)


if __name__ == "__main__":
    main()
