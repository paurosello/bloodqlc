"""Measure generated code in fresh release processes."""
import argparse
import csv
import shutil
import subprocess
import sys
import tempfile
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


def build(root, compiler, suite, grouped):
    root.mkdir()
    folder, entry = SUITES[suite]
    source = REPO / folder
    for name in ("package.blood", "package.lock"):
        shutil.copy(source / name, root)
    shutil.copy(HERE / f"{suite}.blood.in", root / "probe.blood")
    if suite in ("sqlite", "copy"):
        shutil.copy(source / "schema.sql", root)
        shutil.copy(HERE / "sqlite.sql", root / "queries.sql")
        options = "out: db, package: session_tests.db"
        if suite == "copy" and grouped:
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
        variants = ("copy", "copy-grouped") if suite == "copy" else (suite,)
        for variant in variants:
            build(Path(tmp) / variant, args.compiler.resolve(), suite, variant == "copy-grouped")
        reference = None
        for run in range(args.runs):
            for variant in reversed(variants) if run % 2 else variants:
                rows = sample(Path(tmp) / variant, suite)
                checks = {key: row[:2] for key, row in rows.items()}
                if reference is None:
                    reference = checks
                if checks != reference:
                    raise ValueError(f"mismatched {suite} operations or checksums")
                for (work, size, rnd), values in rows.items():
                    writer.writerow([variant, work, size, run, rnd, *values])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("compiler", type=Path)
    parser.add_argument("--runs", type=int, default=6)
    parser.add_argument("--suite", choices=SUITES, action="append")
    args = parser.parse_args()
    if args.runs < 2 or args.runs % 2:
        parser.error("--runs must be positive and even")
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["suite", "work", "size", "run", "round", "iterations", "checksum", *COLUMNS])
    for suite in args.suite or ("portable", "sqlite"):
        compare(args, suite, writer)


if __name__ == "__main__":
    main()
