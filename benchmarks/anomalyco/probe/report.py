"""Attribute ordinary WAL drains using the stock study --files CSV boundaries."""
import csv
import sys
from collections import defaultdict
from statistics import median

routes = {"U": "mail-upstream.db-wal", "S": "mail-session.db-wal", "P": "mail-portable.db-wal"}
writes = ("Bump", "NextNumber", "LabelEdit", "CreateBatch")
calls = defaultdict(list)
samples = {}
pending = []
with open(sys.argv[1], newline="") as stream:
    for row in csv.reader(stream):
        if row[0] == "sync":
            _, name, op, ns, result = row
            if result != "0":
                sys.exit(f"Failed sync on {name} via {op}")
            calls[name, op].append(int(ns))
            pending.append((name, op, int(ns)))
        elif row[0] == "file":
            if len(row) != 15 or len(set(row[12:])) != 1:
                sys.exit(f"Unexpected study row or checksum mismatch: {row}")
            key = row[2], int(row[3])
            if row[1] == "Crypt" and row[2] in writes:
                if key in samples:
                    sys.exit(f"Duplicate sample {key}")
                samples[key] = (row, pending)
            pending = []
        elif row[0] != "storage":
            sys.exit(f"Unexpected trace line: {row}")

print("Whole process including setup, warmup, checkpoints and teardown")
print("file,operation,calls,median_us")
for (name, op), times in sorted(calls.items()):
    print(f"{name},{op},{len(times)},{median(times)/1000:.2f}")

# Identify each connection's usual drain empirically. Checkpoints may issue
# different calls. Reject a trace where the observed route order is ambiguous.
usual = {}
for route, name in routes.items():
    counts = sorted((len(v), op) for (f, op), v in calls.items() if f == name)
    if not counts or sum(n for n, _ in counts[:-1]) >= counts[-1][0]:
        sys.exit(f"Missing or ambiguous WAL trace for {name}. Check DYLD interposition.")
    usual[name, counts[-1][1]] = route

if set(samples) != {(w, i) for w in writes for i in range(1, 7)}:
    sys.exit("Expected six full rounds of all four Crypt writes")

print("\nTimed rounds only, ordinary WAL drains and additional syncs")
print("work,route,operation,calls,median_us,ordinary_share,additional_syncs,total_sync_share")
for work in writes:
    drains = defaultdict(list)
    elapsed = defaultdict(int)
    extra = defaultdict(list)
    orders = set()
    for i in range(1, 7):
        row, events = samples[work, i]
        order = row[4]
        orders.add(order)
        n = 1 if work == "CreateBatch" else int(row[5])
        # Warmup, resets and prior label removal precede the timed commits.
        commits = [(j, usual[f, op]) for j, (f, op, _) in enumerate(events) if (f, op) in usual]
        timed = commits[-3*n:]
        if sorted(order) != sorted(routes) or [r for _, r in timed] != [r for r in order for _ in range(n)]:
            sys.exit(f"Unexpected commit sequence in {work} round {i}")
        # For each connection, include subsequent syncs on the WAL or main
        # file up to the CSV boundary. No cleanup occurs within this window.
        for route, wal in routes.items():
            first = next(j for j, r in timed if r == route)
            for name, op, ns in events[first:]:
                if (name, op) in usual and usual[name, op] == route:
                    drains[route].append(ns)
                elif name in (wal, wal[:-4]):
                    extra[route].append(ns)
        for route, ns in zip(routes, row[6:9]):
            elapsed[route] += int(ns)
    if len(orders) != 6:
        sys.exit(f"Unbalanced order for {work}")
    for (name, op), route in usual.items():
        times = drains[route]
        share = sum(times) / elapsed[route]
        total = share + sum(extra[route]) / elapsed[route]
        if total > 1:
            sys.exit(f"Impossible drain share for {work} {route}")
        print(f"{work},{route},{op},{len(times)},{median(times)/1000:.2f},{share:.1%},{len(extra[route])},{total:.1%}")
