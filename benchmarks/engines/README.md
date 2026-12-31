# Generated query performance

[Shared workloads on all three engines](../shared/) · [Engine-specific results](results.csv) · [SQLite controls](../performance/README.md)

We used Blood 0.0.28 release builds on Linux x86-64. Each workload checks result counts or checksums before comparing elapsed times. The numbers below are local medians. Expect different network, storage and server behavior in deployment.

## End to end with PostgreSQL 17 and MySQL 8.4

The [live runner](live.blood.in) uses a PostgreSQL pool and a serial MySQL connection. Each run uses fresh disposable containers, one warmup and 64 measured rounds per case. We ran twice for 128 samples. Times include binding, database work, transfers and decoding.

| Work per API call | Median |
| --- | ---: |
| PostgreSQL, 1 ticket | 75.07 µs |
| PostgreSQL, 128 tickets with text arrays | 200.24 µs |
| PostgreSQL, 128 tickets with text and integer arrays | 236.98 µs |
| PostgreSQL, insert 32 tickets | 698.53 µs |
| PostgreSQL, insert 127 tickets | 948.93 µs |
| MySQL, 1 price | 92.91 µs |
| MySQL, 8 prices | 124.48 µs |
| MySQL, insert 8 products | 4.53 ms |
| MySQL, insert 31 products | 20.54 ms |

The runner explicitly sets `copyfrom_rows` to 32 for PostgreSQL and 4 for MySQL. PostgreSQL uses `sql.pg`. The MySQL fixture supports up to eight bound values and prepares and closes each statement over a serial connection. It cannot measure persistent server statement caching. Its grouped autocommit writes save both network calls and commits.

The API still binds all values and returns a total affected-row count. Grouping changes the unit of statement execution. Choose a transaction when earlier groups must roll back, and check statement-level triggers and failure behavior before enabling it.

## Client binding and decoding

The [portable probe](portable.blood.in) runs against an in-process `sql.Db` implementation. It consumes bound arguments and returns a controlled response. The two bind-only cases check SQL and every bound parameter with a recorder before timing calls that return empty rows. Ticket reads include cloning driver-owned data. The times isolate client costs and omit server and transport time. These PostgreSQL batch measurements retain the default one statement per input.

| Work per API call | Median |
| --- | ---: |
| MySQL, bind 4 IDs | 20.60 ns |
| MySQL, bind 32 IDs | 81.00 ns |
| PostgreSQL, encode 32 IDs | 196.84 ns |
| PostgreSQL, decode a ticket with two 32-element arrays | 679.34 ns |
| PostgreSQL, encode 32 labels for one import | 261.05 ns |
| PostgreSQL, import 32 two-label tickets | 1.27 µs |

## Direct SQLite sessions

The [SQLite probe](sqlite.blood.in) uses the pinned Blood SQLite engine, a seeded in-memory database, generated sessions and owned results. Each page query orders by an integer primary key and binds its limit. The session stops an ordered cursor at that limit. Queries with joins, offsets or other ordering still use SQLite's SQL limit.

| Work per API call | Median |
| --- | ---: |
| Page of 32 integer pairs | 1.18 µs |
| Page of 257 integer pairs | 3.40 µs |
| 512 wide rows | 78.27 µs |
| 512 blobs | 40.12 µs |
| One 16 KiB blob | 1.82 µs |
| 32 single-row inserts inside a transaction | 6.28 µs |

Eight paired runs compared one row per statement against `copyfrom_rows: 4` for 32 short messages. With a fresh file and native autocommit, the medians were 2.09 ms and 549.09 µs per call, respectively. Inside an explicit in-memory transaction, they were 6.31 µs and 13.94 µs. The default stays at one row per statement.

## Existing SQLite suites

We built the [Authors](../README.md) and [AnomalyCo](../anomalyco/README.md) packages in release mode. The [full table](sessions.csv) includes generated and handwritten paths, 120 processes each for warm sessions and portable calls, 96 for first use, 48 for in-memory application work and eight for file-backed application work.

| Warm session call | Median |
| --- | ---: |
| Scalar key | 98.90 ns |
| Author lookup | 124.76 ns |
| Page of 32 authors | 2.18 µs |
| Scan 1,024 authors | 49.69 µs |
| Update a biography | 437.22 ns |
| Insert and return a row | 2.10 µs |

The first call includes statement preparation on an open, seeded connection. The `first` rows use cumulative elapsed time and allocations **divided by the number of calls** shown in the route name.

The runners check results against their controls. The warm and portable workloads calibrate iteration counts independently in each process. The replay driver checks the Authors checksum at each batch size and compares all three application routes. The table uses the median of per-process medians. To repeat, use the [Authors runner](../README.md#reproduce) for the default, `--portable` and `--first` modes and the [study runner](../anomalyco/README.md) for the default and `--files` modes.

## Reproduce

From the repository root, build BloodQLC and run the probes:

```sh
work=$(mktemp -d)
blood build --release -o ./bloodqlc
python3 benchmarks/engines/compare.py ./bloodqlc --runs 24 > "$work/engines.csv"
python3 benchmarks/engines/compare.py ./bloodqlc --suite copy --runs 8 > "$work/copy.csv"
```

The driver copies the test schema, pinned manifests and probe sources into temporary directories. It builds release programs and checks identical iteration counts and checksums. It retains all rounds in the output CSV. Each process contributes the median of five rounds after one warmup. The published study uses 24 processes. Use `--suite sqlite` or `--suite portable` to run one part.

The [grouping experiment](copy.blood.in) alternates between one row (`copy`) and four rows (`copy-grouped`) per statement using the same compiler. It verifies all stored messages after each round. Each process uses a fresh directory for its file-backed database.

The optional live test also requires the [Docker fixture](../../tests/docker/README.md), a local Docker daemon and local `postgres:17-alpine` and `mysql:8.4` images. The [script](live.sh) uses loopback-only ephemeral ports, removes its containers and temporary files on exit, and writes samples to stdout.

```sh
sh benchmarks/engines/live.sh "$PWD/bloodqlc" 64 > "$work/live-a.csv"
sh benchmarks/engines/live.sh "$PWD/bloodqlc" 64 > "$work/live-b.csv"
python3 benchmarks/summarize.py "$work/engines.csv" "$work/copy.csv" \
    "$work/live-a.csv" "$work/live-b.csv" > "$work/engine-results.csv"
```

For the live files, discard round 0 and divide elapsed time and allocation totals by `calls`. In the [full results](results.csv), `variant` is the item count, or payload bytes for a single large blob or text field. Heap bytes are cumulative allocator requests per call.
