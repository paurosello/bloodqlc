# Generated query performance

[Shared workloads on all three engines](../shared/) · [Engine-specific results](results.csv) · [Compiler measurements](../compiler/README.md) · [Earlier SQLite study](../performance/README.md)

The baseline is `2019814`. Both builds use the same pinned packages and Blood 0.0.24 release mode on an arm64 Mac with macOS 26.6.2. Each workload checks result counts or checksums before comparing elapsed times. The numbers below are local medians. Expect different network, storage and server behavior in deployment.

## End to end with PostgreSQL 17 and MySQL 8.4

The [live runner](live.blood.in) executes both generated APIs in one process on the same connection pool or socket. Each run uses fresh disposable containers, one warmup pair and 64 measured pairs per case. The order alternates within pairs. We ran twice for 128 pairs. Times include binding, database work, transfers and decoding.

| Work per API call | Before | After | Speedup | Faster pairs |
| --- | ---: | ---: | ---: | ---: |
| PostgreSQL, 1 ticket | 146 µs | 146 µs | 1.00× | 69 / 128 |
| PostgreSQL, 128 tickets with text arrays | 291 µs | 273 µs | 1.07× | 110 / 128 |
| PostgreSQL, 128 tickets with text and integer arrays | 416 µs | 375 µs | 1.11× | 115 / 128 |
| PostgreSQL, insert 32 tickets | 1.10 ms | 0.91 ms | 1.22× | 113 / 128 |
| PostgreSQL, insert 127 tickets | 2.62 ms | 1.99 ms | 1.32× | 124 / 128 |
| MySQL, 1 price | 196 µs | 196 µs | 1.00× | 59 / 128 |
| MySQL, 8 prices | 229 µs | 222 µs | 1.03× | 84 / 128 |
| MySQL, insert 8 products | 14.93 ms | 4.00 ms | 3.74× | 128 / 128 |
| MySQL, insert 31 products | 48.06 ms | 14.42 ms | 3.33× | 128 / 128 |

The candidate explicitly sets `copyfrom_rows` to 32 for PostgreSQL and 4 for MySQL. The baseline uses one statement per row. PostgreSQL uses `sql.pg`. The MySQL fixture supports up to eight bound values and prepares and closes each statement over a serial connection. It cannot measure persistent server statement caching. Its grouped autocommit writes save both network calls and commits. Single-row read and insert medians changed by less than 0.4% on both engines.

The API still binds all values and returns a total affected-row count. Grouping changes the unit of statement execution. Choose a transaction when earlier groups must roll back, and check statement-level triggers and failure behavior before enabling it.

## Client binding and decoding

The [portable probe](portable.blood.in) runs against an in-process `sql.Db` implementation. It consumes bound arguments and returns a controlled response. The two bind-only cases check SQL and every bound parameter with a recorder before timing calls that return empty rows. Ticket reads include cloning driver-owned data. The times isolate client costs and omit server and transport time. These PostgreSQL batch measurements retain the default one statement per input.

| Work per API call | Before | After | Speedup |
| --- | ---: | ---: | ---: |
| MySQL, bind 4 IDs | 83.4 ns | 27.9 ns | 2.99× |
| MySQL, bind 32 IDs | 306.9 ns | 112.0 ns | 2.74× |
| PostgreSQL, encode 32 IDs | 632.9 ns | 216.3 ns | 2.93× |
| PostgreSQL, decode a ticket with two 32-element arrays | 1.99 µs | 1.00 µs | 2.00× |
| PostgreSQL, encode 32 labels for one import | 1.20 µs | 0.43 µs | 2.76× |
| PostgreSQL, import 32 two-label tickets | 3.44 µs | 2.01 µs | 1.71× |

## Direct SQLite sessions

The [SQLite probe](sqlite.blood.in) uses the pinned Blood SQLite engine, a seeded in-memory database, generated sessions and owned results. Both versions use the default session settings. Each page query orders by an integer primary key and binds its limit. The faster path stops an ordered cursor at that limit. Queries with joins, offsets or other ordering still use SQLite's SQL limit.

| Work per API call | Before | After | Speedup | Heap allocations |
| --- | ---: | ---: | ---: | ---: |
| Page of 32 integer pairs | 8.57 µs | 1.05 µs | 8.16× | 26 → 2 |
| Page of 257 integer pairs | 53.64 µs | 3.13 µs | 17.16× | 30 → 2 |
| 512 wide rows | 158.43 µs | 120.11 µs | 1.32× | 2,446 → 1,419 |
| 512 blobs | 75.13 µs | 56.38 µs | 1.33× | 1,035 → 519 |
| One 16 KiB blob | 2.92 µs | 1.87 µs | 1.56× | 5 → 3 |
| 32 single-row inserts inside a transaction | 5.86 µs | 5.88 µs | 1.00× | Same |

Eight paired runs compared one row per statement against `copyfrom_rows: 4` for 32 short messages. With a fresh file and native autocommit, the median fell from 666.47 to 163.86 ms per call. Inside an explicit in-memory transaction, grouping increased the median from 5.58 to 14.05 µs. File sync policy and transaction scope dominate this comparison. The default stays at one row per statement.

## Existing SQLite suites

We generated the [Authors](../README.md) and [AnomalyCo](../anomalyco/README.md) packages twice and built their unchanged release runners. The [full table](sessions.csv) includes generated and handwritten paths, 120 process pairs each for warm sessions and portable calls, 96 for first use, 48 for in-memory application work and eight for file-backed application work.

| Warm session call | Before | After | Faster pairs |
| --- | ---: | ---: | ---: |
| Scalar key | 109.91 ns | 100.49 ns | 120 / 120 |
| Author lookup | 149.97 ns | 141.34 ns | 120 / 120 |
| Page of 32 authors | 2.60 µs | 2.41 µs | 120 / 120 |
| Scan 1,024 authors | 67.27 µs | 64.93 µs | 120 / 120 |
| Update a biography | 437.35 ns | 433.40 ns | 84 / 120 |
| Insert and return a row | 2.23 µs | 2.24 µs | 43 / 120 |

The first call includes statement preparation on an open, seeded connection. On first use, an author lookup rose from 2.69 to 2.85 µs. At 32 calls, including the first, the average cost was 259 versus 258 ns per call. The page went from 14.92 to 15.41 µs on first use and from 3.06 to 2.94 µs per call over 32 calls. The `first` rows use cumulative elapsed time and allocations **divided by the number of calls** shown in the route name.

The combined executable showed a regression in the portable SQLite write path. Cached updates rose from 2.40 to 2.66 µs and cached inserts from 4.58 to 5.07 µs. Both were slower in 120 of 120 pairs. The unchanged typed and manual controls slowed by comparable amounts. Both compilers generated byte-identical portable functions for this fixture. A separate pair of portable-only builds did not show the same slowdown. That one pair is a diagnostic check. The cause in the combined executable remains unresolved.

In memory, the TodoBackend session for all tasks fell from 40.23 to 38.91 µs and the active list fell from 32.12 to 31.33 µs. Both were faster in 48 of 48 pairs. The lifecycle workload rose from 9.38 to 9.51 µs. Crypt session medians moved by less than 1.3% in either direction. File-backed timings were variable across the eight process pairs, especially for writes.

Each pair alternated which binary ran first. Every other pair of runs reversed the benchmark's internal order. The runners check results against their controls. The warm and portable workloads calibrate iteration counts independently in each process. The replay driver checks the Authors checksum at each batch size and compares all three application routes. The table uses the median of per-process medians. To repeat, use the [Authors runner](../README.md#reproduce) for the default, `--portable` and `--first` modes and the [study runner](../anomalyco/README.md) for the default and `--files` modes. Run both releases with the same arguments in a pair.

## Reproduce

Build the baseline and updated compilers as in the [compiler instructions](../compiler/README.md). From the repository root, use the same `work` directory.

```sh
python3 benchmarks/engines/compare.py "$work/before" ./bloodqlc --pairs 24 > "$work/engines.csv"
python3 benchmarks/engines/compare.py ./bloodqlc ./bloodqlc --suite copy --pairs 8 > "$work/copy.csv"
```

The driver copies the test schema, pinned manifests and probe sources into temporary directories. It builds both release programs, alternates process order and checks identical iteration counts and checksums. It retains all rounds in the output CSV. Each process contributes the median of five rounds after one warmup. The default comparison uses 24 process pairs. Use `--suite sqlite` or `--suite portable` to run one part.

The [grouping experiment](copy.blood.in) uses the updated compiler for both versions, with the default group size on the left and four rows on the right. It verifies all stored messages after each round. Each process uses a fresh directory for its file-backed database.

The optional live test also requires the [Docker fixture](../../tests/docker/README.md), a local Docker daemon and local `postgres:17-alpine` and `mysql:8.4` images. The [script](live.sh) uses loopback-only ephemeral ports, removes its containers and temporary files on exit, and writes samples to stdout.

```sh
sh benchmarks/engines/live.sh "$work/before" "$PWD/bloodqlc" 64 > "$work/live-a.csv"
sh benchmarks/engines/live.sh "$work/before" "$PWD/bloodqlc" 64 > "$work/live-b.csv"
python3 benchmarks/summarize.py "$work/engines.csv" "$work/copy.csv" \
    "$work/live-a.csv" "$work/live-b.csv" > "$work/engine-results.csv"
```

For the live files, discard round 0 and divide elapsed time and allocation totals by `calls`. For every table, speedup is baseline median divided by candidate median. In the [full results](results.csv), `variant` is the item count, or payload bytes for a single large blob or text field. `after_wins` counts strictly faster pairs. `paired_p10` and `paired_p90` describe variation in the within-pair speed ratios. Heap bytes are cumulative allocator requests per call.
