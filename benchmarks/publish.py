"""Render the selected performance rows in the front page and README from CSV."""
import argparse
import csv
from html import escape
from pathlib import Path


HERE = Path(__file__).resolve().parent
REPO = HERE.parent
# Engine, displayed workload, CSV suite, case, variant.
ROWS = [
    ("SQLite", "Bound page of 257 integer pairs", "sqlite", "BoundPage", "257"),
    ("PostgreSQL", "Live read of 128 tickets with arrays", "live-pg", "watchers", "128"),
    ("MySQL", "Live insert of 31 products, groups of 4", "live-mysql", "insert", "31"),
    ("SQLite", "First author lookup", "first", "Lookup", "session1"),
    ("SQLite", "Warm author lookup", "session", "Lookup", "Session"),
    ("SQLite", "Portable cached update, combined build", "portable", "UpdateCached", "Generated"),
    ("PostgreSQL", "Live read of one ticket", "live-pg", "read", "1"),
    ("MySQL", "Live read of one price", "live-mysql", "read", "1"),
    ("SQLite", "Generate 500 lookups", "compiler", "sqlite", "generate"),
    ("PostgreSQL", "Generate 1,000 lookups on 1,000 tables", "compiler", "catalog", "generate"),
    ("MySQL", "Generate 200 queries with 100 columns", "compiler", "projection", "generate"),
]


def render():
    data = {}
    for path in ["compiler/results.csv", "engines/results.csv", "engines/sessions.csv"]:
        with (HERE / path).open(newline="") as stream:
            for row in csv.DictReader(stream):
                key = row["suite"], row["work"], row["variant"]
                if key in data:
                    raise ValueError(f"duplicate measurement {key}")
                data[key] = row
    html = []
    markdown = [
        "| Engine | Workload | Pairs | Before | After | Speedup |",
        "| --- | --- | ---: | ---: | ---: | ---: |",
    ]
    for engine, title, suite, work, variant in ROWS:
        row = data[suite, work, variant]
        a, b = float(row["before_ns"]), float(row["after_ns"])
        pairs = int(row["pairs"])
        scale, unit = (1e6, "ms") if a >= 1e6 else (1e3, "µs") if a >= 1e3 else (1, "ns")
        before, after = [f"{n/scale:.2f} {unit}" for n in (a, b)]
        speedup = f"{a/b:.2f}×"
        markdown.append(f"| {engine} | {title} | {pairs} | {before} | {after} | {speedup} |")
        html.extend([
            f'          <tr data-engine="{engine}">',
            f'            <th scope="row"><small>{engine} · {pairs} pairs</small>{escape(title)}</th>',
            f'            <td data-label="Before" style="--relative:{a/max(a,b):.4f}">{before}</td>',
            f'            <td data-label="After" style="--relative:{b/max(a,b):.4f}">{after}</td>',
            f'            <td data-label="Speedup">{speedup}</td>',
            '          </tr>',
        ])
    return {"README.md": ["", *markdown, ""], "site/index.html": html}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="fail if either table is stale")
    args = parser.parse_args()
    start, end = "<!-- measurements:start -->", "<!-- measurements:end -->"
    for filename, rows in render().items():
        path = REPO / filename
        source = path.read_text(encoding="utf-8")
        if source.count(start) != 1 or source.count(end) != 1:
            raise ValueError(f"missing or duplicate table markers in {filename}")
        left, right = source.index(start) + len(start), source.index(end)
        result = source[:left] + "\n" + "\n".join(rows) + "\n" + source[right:]
        if source != result:
            if args.check:
                raise SystemExit(f"{filename} is stale. Run python3 benchmarks/publish.py")
            path.write_text(result, encoding="utf-8")


if __name__ == "__main__":
    main()
