"""Render benchmark highlights, shared workloads and the Crypt comparison from CSV."""
import argparse
import csv
from html import escape
from pathlib import Path


HERE = Path(__file__).resolve().parent
REPO = HERE.parent
ENGINES = ("SQLite", "PostgreSQL", "MySQL")
QUERIES = [
    ("Look up one name", "lookup", "1"),
    ("Page through 32 names", "page", "32"),
    ("Scan 1,024 names", "scan", "1024"),
    ("Update one author", "update", "1"),
    ("Insert one author", "insert", "1"),
    ("Insert 32 authors", "batch", "32"),
]
PROJECTS = [
    ("shared-catalog-", "1,000 tables", "1,000 lookups"),
    ("shared-", "1 table", "600 queries"),
]


def measurements(path):
    with (HERE / path).open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    data = {(r["suite"], r["work"], r["variant"]): r for r in rows}
    if len(data) != len(rows):
        raise ValueError(f"duplicate measurement in {path}")
    return data


def timings(row):
    a, b = float(row["before_ns"]), float(row["after_ns"])
    scale, unit = (1e6, "ms") if a >= 1e6 else (1e3, "µs") if a >= 1e3 else (1, "ns")
    return f"{a/scale:.2f}", f"{b/scale:.2f}", unit, f"{a/b:.2f}"


def highlights(shared):
    probes = measurements("engines/results.csv")
    cases = [
        ("SQLite", "Read 257 integer pairs", "The session stops scanning as soon as it reaches the row limit.",
         probes["sqlite", "BoundPage", "257"]),
        ("PostgreSQL", "Generate 1,000 lookups", "The compiler indexes table and column names across 1,000 tables.",
         shared["compiler", "shared-catalog-postgresql", "generate"]),
        ("MySQL", "Insert 31 products", "The live test batches four rows per statement. The default is one.",
         probes["live-mysql", "insert", "31"]),
    ]
    html, svg = [], []
    markdown = [
        "", "| Engine | Workload | Before | After | Speedup | Faster pairs |",
        "| --- | --- | ---: | ---: | ---: | ---: |",
    ]
    for i, (engine, title, note, row) in enumerate(cases):
        before, after, unit, speedup = timings(row)
        before, after = f"{before} {unit}", f"{after} {unit}"
        wins = f"{row['after_wins']}/{row['pairs']}"
        a, b = float(row["before_ns"]), float(row["after_ns"])
        # Both bars start at zero and use the longer time in this pair as full width.
        baseline, updated = a / max(a, b), b / max(a, b)
        markdown.append(f"| {engine} | {title} | {before} | {after} | **{speedup}×** | {wins} |")
        html.extend([
            '        <figure>',
            f'          <figcaption>{engine} <small>Faster in {wins} pairs</small></figcaption>',
            f'          <div class="factor">{speedup}<span>×</span></div>',
            f'          <h3>{escape(title)}</h3>',
            f'          <p>{escape(note)}</p>',
            f'          <div class="timing">Before <i style="--relative:{baseline:.4f}"></i>{before}</div>',
            f'          <div class="timing">After <i style="--relative:{updated:.4f}"></i>{after}</div>',
            '        </figure>',
        ])
        svg.extend([
            f'  <g transform="translate({360*i+26} 0)">',
            f'    <text y="38">{engine}</text>',
            f'    <text class="factor" y="115">{speedup}<tspan dx="6" fill="#ff3042">×</tspan></text>',
            f'    <text class="job" y="154">{escape(title)}</text>',
            f'    <text class="before" y="197">Before<tspan x="308" text-anchor="end">{before}</tspan></text>',
            f'    <rect y="206" width="{308*baseline:.2f}" height="10" fill="url(#stripes)"/>',
            f'    <text y="242">After<tspan x="308" text-anchor="end">{after}</tspan></text>',
            '    <rect y="251" width="308" height="10" fill="#302d2d"/>',
            f'    <rect y="251" width="{308*updated:.2f}" height="10" fill="#ff3042"/>',
            '  </g>',
        ])
    return {"README.md": [*markdown, ""], "site/index.html": html, "site/benchmarks.svg": svg}


def shared_workloads():
    for prefix, context, size in PROJECTS:
        commands = []
        for cmd in ("compile", "generate", "diff"):
            keys = [("compiler", prefix + engine.lower(), cmd) for engine in ENGINES]
            commands.append((f"{cmd.title()} {size}", keys))
        yield context, size, 40, commands
    checks = []
    for title, work, variant in QUERIES:
        keys = [("shared-" + engine.lower(), work, variant) for engine in ENGINES]
        checks.append((title, keys))
    yield "Query checks", "1,024 authors", 64, checks


def engine_tables(shared):
    data = shared.copy()
    html, markdown = [], []
    for context, size, pairs, cases in shared_workloads():
        summary = f"{context} · {size}"
        opened = "" if html else " open"
        html.extend([
            f'      <details{opened}>',
            f'        <summary>{summary} <small>{pairs} pairs per engine</small></summary>',
            f'        <table class="shared" aria-label="{summary}">',
            '          <thead>',
            '            <tr><th>Workload</th><th>SQLite</th><th>PostgreSQL</th><th>MySQL</th></tr>',
            '          </thead>',
            '          <tbody>',
        ])
        markdown.extend([
            "", f"| {context} · {pairs} pairs | SQLite | PostgreSQL | MySQL |",
            "| --- | ---: | ---: | ---: |",
        ])
        for title, keys in cases:
            html.extend([
                '            <tr>',
                f'              <th scope="row">{escape(title)}</th>',
            ])
            cells = [title]
            for engine, key in zip(ENGINES, keys):
                row = data.pop(key)
                if int(row["pairs"]) != pairs:
                    raise ValueError(f"expected {pairs} pairs for {key}")
                before, after, unit, speedup = timings(row)
                times = f"{before} → {after} {unit}"
                cells.append(f"**{speedup}×**<br>{times}")
                html.append(
                    f'              <td data-label="{engine}" data-before="{before} {unit}" '
                    f'data-after="{after} {unit}">{speedup}×<small>{times}</small></td>'
                )
            markdown.append("| " + " | ".join(cells) + " |")
            html.append('            </tr>')
        html.extend(['          </tbody>', '        </table>', '      </details>'])
    if data:
        raise ValueError(f"unpublished shared measurements: {list(data)}")
    return {"README.md": [*markdown, ""], "site/index.html": html}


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
    shared = measurements("shared/results.csv")
    publish("highlights", highlights(shared), args.check)
    publish("measurements", engine_tables(shared), args.check)
    publish("crypt", crypt_tables(), args.check)


if __name__ == "__main__":
    main()
