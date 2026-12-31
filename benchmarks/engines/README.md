# Generated query performance

[Shared workloads on all three engines](../shared/) · [Engine-specific results](results.csv) · [Compiler measurements](../compiler/README.md) · [SQLite controls](../performance/README.md)

The runs used the same pinned packages and Blood 0.0.24 release mode on an arm64 Mac with macOS 26.6.2. Each workload checks result counts or checksums before comparing elapsed times. The numbers below are local medians. Expect different network, storage and server behavior in deployment.

## End to end with PostgreSQL 17 and MySQL 8.4

The [live runner](live.blood.in) uses a PostgreSQL pool and a serial MySQL connection. Each run uses fresh disposable containers, one warmup and 64 measured rounds per case. We ran twice for 128 samples. Times include binding, database work, transfers and decoding.

| Work per API call | Median |
| --- | ---: |
| PostgreSQL, 1 ticket | 146 µs |
| PostgreSQL, 128 tickets with text arrays | 273 µs |
| PostgreSQL, 128 tickets with text and integer arrays | 375 µs |
| PostgreSQL, insert 32 tickets | 0.91 ms |
| PostgreSQL, insert 127 tickets | 1.99 ms |
| MySQL, 1 price | 196 µs |
| MySQL, 8 prices | 222 µs |
| MySQL, insert 8 products | 4.00 ms |
| MySQL, insert 31 products | 14.42 ms |

The runner explicitly sets `copyfrom_rows` to 32 for PostgreSQL and 4 for MySQL. PostgreSQL uses `sql.pg`. The MySQL fixture supports up to eight bound values and prepares and closes each statement over a serial connection. It cannot measure persistent server statement caching. Its grouped autocommit writes save both network calls and commits.

The API still binds all values and returns a total affected-row count. Grouping changes the unit of statement execution. Choose a transaction when earlier groups must roll back, and check statement-level triggers and failure behavior before enabling it.

## Client binding and decoding

The [portable probe](portable.blood.in) runs against an in-process `sql.Db` implementation. It consumes bound arguments and returns a controlled response. The two bind-only cases check SQL and every bound parameter with a recorder before timing calls that return empty rows. Ticket reads include cloning driver-owned data. The times isolate client costs and omit server and transport time. These PostgreSQL batch measurements retain the default one statement per input.

| Work per API call | Median |
| --- | ---: |
| MySQL, bind 4 IDs | 27.9 ns |
| MySQL, bind 32 IDs | 112.0 ns |
| PostgreSQL, encode 32 IDs | 216.3 ns |
| PostgreSQL, decode a ticket with two 32-element arrays | 1.00 µs |
| PostgreSQL, encode 32 labels for one import | 0.43 µs |
| PostgreSQL, import 32 two-label tickets | 2.01 µs |

## Direct SQLite sessions

The [SQLite probe](sqlite.blood.in) uses the pinned Blood SQLite engine, a seeded in-memory database, generated sessions and owned results. Each page query orders by an integer primary key and binds its limit. The session stops an ordered cursor at that limit. Queries with joins, offsets or other ordering still use SQLite's SQL limit.

| Work per API call | Median |
| --- | ---: |
| Page of 32 integer pairs | 1.05 µs |
| Page of 257 integer pairs | 3.13 µs |
| 512 wide rows | 120.11 µs |
| 512 blobs | 56.38 µs |
| One 16 KiB blob | 1.87 µs |
| 32 single-row inserts inside a transaction | 5.88 µs |

Eight paired runs compared one row per statement against `copyfrom_rows: 4` for 32 short messages. With a fresh file and native autocommit, the median fell from 666.47 to 163.86 ms per call. Inside an explicit in-memory transaction, grouping increased the median from 5.58 to 14.05 µs. File sync policy and transaction scope dominate this comparison. The default stays at one row per statement.

## Existing SQLite suites

We built the [Authors](../README.md) and [AnomalyCo](../anomalyco/README.md) packages in release mode. The [full table](sessions.csv) includes generated and handwritten paths, 120 processes each for warm sessions and portable calls, 96 for first use, 48 for in-memory application work and eight for file-backed application work.

| Warm session call | Median |
| --- | ---: |
| Scalar key | 100.49 ns |
| Author lookup | 141.34 ns |
| Page of 32 authors | 2.41 µs |
| Scan 1,024 authors | 64.93 µs |
| Update a biography | 433.40 ns |
| Insert and return a row | 2.24 µs |

The first call includes statement preparation on an open, seeded connection. The `first` rows use cumulative elapsed time and allocations **divided by the number of calls** shown in the route name.

The runners check results against their controls. The warm and portable workloads calibrate iteration counts independently in each process. The replay driver checks the Authors checksum at each batch size and compares all three application routes. The table uses the median of per-process medians. To repeat, use the [Authors runner](../README.md#reproduce) for the default, `--portable` and `--first` modes and the [study runner](../anomalyco/README.md) for the default and `--files` modes.

## Reproduce

Build the compiler as in the [compiler instructions](../compiler/README.md). From the repository root, use the same `work` directory.

```sh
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
