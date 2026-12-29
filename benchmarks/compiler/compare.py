"""Measure release compiler processes against identical generated SQL fixtures."""
import argparse
import csv
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path


def cases():
    simple = "CREATE TABLE authors (id INTEGER PRIMARY KEY, name TEXT NOT NULL, bio TEXT);"
    lookups = [
        f"-- name: GetAuthor{i} :one\nSELECT * FROM authors WHERE id = sqlc.arg(id);"
        for i in range(2000)
    ]
    yield "lookups", "postgresql", simple, lookups
    yield "sqlite", "sqlite", simple, lookups[:500]
    yield "small", "sqlite", simple, lookups[:3]
    yield "pages", "sqlite", simple, [
        f"-- name: Page{i} :many\nSELECT * FROM authors WHERE id >= ? ORDER BY id LIMIT ?;"
        for i in range(500)
    ]
    yield "slices", "mysql", simple, [
        f"-- name: Find{i} :many\nSELECT id, name FROM authors "
        "WHERE id IN (sqlc.slice('ids')) AND name <> ? ORDER BY id;"
        for i in range(1000)
    ]
    yield "binds", "mysql", simple, [
        "-- name: ManyIDs :many\nSELECT * FROM authors WHERE id IN ("
        + ", ".join(["?"] * 1200) + ");"
    ]
    yield "arrays", "postgresql", """
CREATE TABLE tickets(id bigint PRIMARY KEY, labels text[] NOT NULL, watchers bigint[]);
""", [
        f"-- name: List{i} :many\nSELECT * FROM tickets "
        "WHERE id = ANY(sqlc.arg(ids)::bigint[]) ORDER BY id;"
        for i in range(1000)
    ]

    catalog = "\n".join(
        f"CREATE TABLE account_{i} (id bigint PRIMARY KEY, name TEXT, score INTEGER NOT NULL);"
        for i in range(1000)
    )
    yield "catalog", "postgresql", catalog, [
        f"-- name: AccountById{i} :one\nSELECT * FROM account_{i} WHERE id = $1;"
        for i in range(1000)
    ]
    yield "cte", "postgresql", catalog, [
        f"-- name: Ranked{i} :many\nWITH active AS (SELECT * FROM account_{i} WHERE score > $1) "
        "SELECT id, name FROM active ORDER BY id;"
        for i in range(250)
    ]
    yield "shared", "postgresql", catalog, lookups_for_accounts(250), 3
    migrations = "\n".join(
        f"ALTER TABLE account_{i} ADD COLUMN notes TEXT;" for i in range(1000)
    )
    yield "migrations", "mysql", catalog + "\n" + migrations, lookups_for_accounts(500)

    columns = ", ".join(f"metric_{i} bigint" for i in range(160))
    yield "wide", "mysql", f"CREATE TABLE stats (id bigint PRIMARY KEY, {columns});", [
        f"-- name: Stats{i} :one\nSELECT * FROM stats WHERE id = ?;"
        for i in range(200)
    ]
    projection = ", ".join(f"metric_{i} AS item_{i}" for i in range(100))
    yield "projection", "mysql", f"CREATE TABLE stats (id bigint PRIMARY KEY, {columns});", [
        f"-- name: Summary{i} :many\nSELECT {projection} FROM stats WHERE id > ?;"
        for i in range(200)
    ]
    yield "joins", "postgresql", simple + """
CREATE TABLE books (id INTEGER PRIMARY KEY, author_id INTEGER NOT NULL, title TEXT NOT NULL);
""", [
        f"-- name: BooksByAuthor{i} :many\nSELECT sqlc.embed(a), b.id, b.title "
        "FROM authors a LEFT JOIN books b ON b.author_id = a.id "
        "WHERE a.id >= sqlc.arg(start_id) AND a.name <> sqlc.arg(name) ORDER BY a.id;"
        for i in range(1000)
    ]


def lookups_for_accounts(count):
    return [
        f"-- name: FindAccount{i} :one\nSELECT * FROM account_{i} WHERE id = sqlc.arg(id);"
        for i in range(count)
    ]


def fixture(root, engine, schema, queries, jobs=1):
    root.mkdir()
    (root / "schema.sql").write_text(schema)
    (root / "query.sql").write_text("\n".join(queries))
    config = 'version: "2"\nsql:\n'
    for i in range(jobs):
        config += f"""  - engine: {engine}
    schema: schema.sql
    queries: query.sql
    gen:
      blood:
        out: db{i}
"""
    (root / "sqlc.yaml").write_text(config)


def run(binary, command, root):
    start = time.perf_counter_ns()
    subprocess.run([binary, command], cwd=root, check=True, stdout=subprocess.DEVNULL)
    return time.perf_counter_ns() - start


def compare(args, writer, case, engine, schema, queries, jobs=1):
    binaries = [args.before.resolve(), args.after.resolve()]
    with tempfile.TemporaryDirectory(prefix="bloodqlc-") as tmp:
        dirs = [Path(tmp) / s for s in ("before", "after")]
        for binary, root in zip(binaries, dirs):
            fixture(root, engine, schema, queries, jobs)
            for cmd in ("compile", "generate", "diff"):
                run(binary, cmd, root)
        # Repeated generation includes the unchanged-file check. Each binary
        # sees its own outputs even across generator template changes.
        for command in (args.command or ("compile", "generate")):
            times = [[], []]
            for i in range(args.runs):
                for b in (i % 2, 1 - i % 2):
                    times[b].append(run(binaries[b], command, dirs[b]))
                writer.writerow([case, command, i, times[0][-1], times[1][-1]])
            a, b = map(statistics.median, times)
            print(f"{case:10} {command:8} {a/1e6:9.2f} {b/1e6:9.2f} ms  {a/b:6.2f}x", file=sys.stderr)
        for binary, root in zip(binaries, dirs):
            run(binary, "diff", root)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    parser.add_argument("--runs", type=int, default=10, help="even number of pairs per case")
    parser.add_argument("--case", choices=[case[0] for case in cases()], action="append")
    parser.add_argument("--command", choices=["compile", "generate", "diff"], action="append")
    args = parser.parse_args()
    if args.runs < 2 or args.runs % 2:
        parser.error("--runs must be positive and even")
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["case", "command", "pair", "before_ns", "after_ns"])
    for case in cases():
        if not args.case or case[0] in args.case:
            compare(args, writer, *case)


if __name__ == "__main__":
    main()
