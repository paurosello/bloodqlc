"""Render benchmark highlights and the Crypt comparison from CSV."""
import argparse
import csv
from html import escape
from pathlib import Path


HERE = Path(__file__).resolve().parent
REPO = HERE.parent


def timing(row):
    a = float(row["median_ns"])
    scale, unit = (1e6, "ms") if a >= 1e6 else (1e3, "µs") if a >= 1e3 else (1, "ns")
    return f"{a/scale:.2f}", unit


def highlights():
    with (HERE / "engines/results.csv").open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    probes = {(r["suite"], r["work"], r["variant"]): r for r in rows}
    if len(probes) != len(rows):
        raise ValueError("duplicate measurement in engines/results.csv")
    cases = [
        ("SQLite", "Read 257 integer pairs", "The session stops scanning as soon as it reaches the row limit.",
         probes["sqlite", "BoundPage", "257"]),
        ("PostgreSQL", "Read 128 tickets", "The live query returns a text array of labels for each ticket.",
         probes["live-pg", "read", "128"]),
        ("MySQL", "Insert 31 products", "The live test batches four rows per statement. The default is one.",
         probes["live-mysql", "insert", "31"]),
    ]
    html, svg = [], []
    markdown = [
        "", "| Engine | Workload | Median | Samples |",
        "| --- | --- | ---: | ---: |",
    ]
    for i, (engine, title, note, row) in enumerate(cases):
        value, unit = timing(row)
        samples = row["samples"]
        markdown.append(f"| {engine} | {title} | {value} {unit} | {samples} |")
        html.extend([
            '        <figure>',
            f'          <figcaption>{engine} <small>{samples} samples</small></figcaption>',
            f'          <div class="factor">{value}<span>{unit}</span></div>',
            f'          <h3>{escape(title)}</h3>',
            f'          <p>{escape(note)}</p>',
            '        </figure>',
        ])
        svg.extend([
            f'  <g transform="translate({360*i+26} 0)">',
            f'    <text y="38">{engine} · {samples} samples</text>',
            f'    <text class="factor" y="115">{value}<tspan dx="10" fill="#ff3042" font-size="42">{unit}</tspan></text>',
            f'    <text class="job" y="154">{escape(title)}</text>',
            '  </g>',
        ])
    return {"README.md": [*markdown, ""], "site/index.html": html, "site/benchmarks.svg": svg}


MAIL = [
    ("MailRead", "Read mail with four queries"),
    ("AccountBoxes", "List ordered mailboxes"),
    ("LabelEdit", "Rename a label and commit"),
    ("CreateBatch", "Create 32 labels, per label"),
    ("Revision", "Read the revision"),
    ("AccountExists", "Check for an account"),
    ("AccountAddress", "Look up an account address"),
    ("ThreadExists", "Check for a live thread"),
    ("MessageRid", "Look up a message ID"),
    ("CustomName", "Read a custom label name"),
    ("Bump", "Increment and read the revision"),
    ("NextNumber", "Allocate the next label number"),
]


def crypt_tables():
    with (HERE / "anomalyco/crypt.csv").open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    data = {(r["storage"], r["work"]): r for r in rows}
    if len(data) != len(rows) or len(rows) != 2 * len(MAIL):
        raise ValueError("expected one Crypt sample per workload and storage mode")
    markdown = [
        "", "| Operation | On disk, µs | Speedup | In memory, µs | Speedup |",
        "| --- | ---: | ---: | ---: | ---: |",
    ]
    report, html = [], []
    for mode, label in (("file", "On disk"), ("memory", "In memory")):
        report.extend([
            "", f"### {label}", "",
            "| Operation | Crypt µs | Session µs | Session speedup | Session wins | Portable µs | Portable speedup |",
            "| --- | ---: | ---: | ---: | ---: | ---: | ---: |",
        ])
        for i, (work, title) in enumerate(MAIL):
            r = data[mode, work]
            a, b, p = [float(r[k]) / 1000 for k in ("crypt_ns", "session_ns", "portable_ns")]
            wins = f"{r['session_wins']}/{r['processes']}"
            extra = " data-extra" if i >= 4 else ""
            report.append(f"| {title} | {a:.2f} | {b:.2f} | {a/b:.2f}× | {wins} | {p:.2f} | {a/p:.2f}× |")
            html.extend([
                f'          <tr data-storage="{mode}"{extra}>',
                f'            <th scope="row"><small>{label} · BloodQLC faster in {wins} runs</small>{escape(title)}</th>',
                f'            <td data-label="Crypt" style="--relative:{a/max(a,b):.4f}">{a:.2f} µs</td>',
                f'            <td data-label="BloodQLC" style="--relative:{b/max(a,b):.4f}">{b:.2f} µs</td>',
                f'            <td data-label="Speedup">{a/b:.2f}×</td>',
                '          </tr>',
            ])
    for work, title in MAIL[:4]:
        line = f"| {title} |"
        for mode in ("file", "memory"):
            r = data[mode, work]
            a, b = [float(r[k]) / 1000 for k in ("crypt_ns", "session_ns")]
            line += f" {a:.2f} → {b:.2f} | {a/b:.2f}× |"
        markdown.append(line)
    return {
        "README.md": [*markdown, ""],
        "site/index.html": html,
        "benchmarks/anomalyco/README.md": [*report, ""],
    }


def publish(marker, tables, check):
    start, end = f"<!-- {marker}:start -->", f"<!-- {marker}:end -->"
    for filename, rows in tables.items():
        path = REPO / filename
        source = path.read_text(encoding="utf-8")
        if source.count(start) != 1 or source.count(end) != 1:
            raise ValueError(f"missing or duplicate table markers in {filename}")
        left, right = source.index(start) + len(start), source.index(end)
        result = source[:left] + "\n" + "\n".join(rows) + "\n" + source[right:]
        if source != result:
            if check:
                raise SystemExit(f"{filename} is stale. Run python3 benchmarks/publish.py")
            path.write_text(result, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="fail if any table is stale")
    args = parser.parse_args()
    publish("highlights", highlights(), args.check)
    publish("crypt", crypt_tables(), args.check)


if __name__ == "__main__":
    main()
