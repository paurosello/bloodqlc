# BloodQLC benchmarks

The [shared suite](shared/) measures identical work on SQLite, PostgreSQL and MySQL. The [main table](../README.md#benchmarks) shows three compiler commands on two projects and six query workloads. Each speedup compares two BloodQLC versions on the same engine. The [full results](shared/results.csv) include medians, faster-pair counts, variation and allocation data.

Separate studies cover [engine-specific queries](engines/README.md), [14 compiler projects](compiler/README.md), [SQLite sessions](engines/sessions.csv) and [Crypt’s mail store](anomalyco/README.md#crypt-with-bloodqlc).

## Reproduce all engines

Start with a full Git clone, Blood 0.0.28, Clang 16 or newer, Python 3.9 or newer, and a POSIX shell. Both compiler builds use the current checkout's locked Blood packages. The first run may download them. There are no Python dependencies outside the standard library. The published timings used Blood 0.0.24, so compare fresh runs separately.

```sh
git clone https://github.com/paurosello/bloodqlc.git
cd bloodqlc
sh benchmarks/reproduce.sh
```

This short run builds the [baseline](https://github.com/paurosello/bloodqlc/commit/2019814) and the local checkout in separate directories. It runs two pairs per compiler command on all three dialects and two pairs per SQLite query. The script prints a new directory under `benchmarks/local` containing raw samples, version information and a summary. Use `--out PATH` for a new directory elsewhere.

To reproduce the shared table, start a local Docker daemon and run the following commands. The script uses the locally installed images and removes its disposable databases on exit.

```sh
docker pull postgres:17-alpine
docker pull mysql:8.4
sh benchmarks/reproduce.sh --full --live
```

For the exact database images used on our arm64 host, set these variables and pull the named digests before running the script. Otherwise it uses the local image tags above.

```sh
export BLOODQLC_PG_IMAGE=postgres@sha256:84962f84a57fd2e6333de040999ad81cb6497e10bbf428579955fec06c5db325
export BLOODQLC_MYSQL_IMAGE=mysql@sha256:40cbe63f35f4ebcf8261d4bf3eceabce8a7d0043fef38b36315206a0c91a60ea
docker pull "$BLOODQLC_PG_IMAGE"
docker pull "$BLOODQLC_MYSQL_IMAGE"
sh benchmarks/reproduce.sh --full --live
```

| Option | What it adds |
| --- | --- |
| `--live` | PostgreSQL and MySQL queries on random loopback ports. Use a trusted development machine because the [fixture credentials](../tests/docker/README.md) are public. |
| `--full` | The published repetition counts, including 64 shared query pairs and 40 compiler pairs. |
| `--specialized` | The original 14 compiler projects, client probes and SQLite studies. Combine with `--live` for the engine-specific PostgreSQL and MySQL queries. |
| `--sessions` | Authors, Crypt and TodoBackend. Requires curl and the system SQLite development files. The [preparation script](anomalyco/prepare.sh) verifies pinned sources. |

To run every suite, use `sh benchmarks/reproduce.sh --full --live --specialized --sessions`. Allow two hours or more on a quiet machine. Reruns reproduce the workloads and analysis. Processor speed, disk sync settings, container versions and server latency affect timings.

## Verify the published numbers offline

The [raw samples](samples.zip) contain CSV data only. Recompute all five reports with Python and compare them byte for byte, without a compiler or database.

```sh
sh benchmarks/verify.sh
```

The [summarizer](summarize.py) checks that the shared workloads use the same sizes, call counts and checksums, and that each pair ran in the expected order. The [SQLite replay driver](sessions.py) validates route order and checksums, including independently calibrated batches. Run `python3 benchmarks/publish.py` after updating the CSVs to refresh the website, README tables and [highlight chart](../site/benchmarks.svg). The Pages workflow checks these outputs before deployment.

## Archived SQLite comparisons

The [earlier SQLite comparison](performance/README.md) and the tables below describe archived runs. SQLite generates only a direct session by default. The benchmark configurations explicitly enable portable output for controls.

The [Crypt and TodoBackend study](anomalyco/README.md) measures real upstream functions and two BloodQLC ports. The session reached 2× on 6 of 20 file-backed workloads. It won all eight TodoBackend cases and lost five Crypt cases, including all four writes. The [file](anomalyco/file/) and [memory](anomalyco/memory/) reports include a control that keeps the upstream engine.

The target is **twice the throughput** of an inline Blood SQL statement that binds typed values and maps an ordinary derived row. For fixed work, the speedup is `direct elapsed time / session elapsed time`. A ratio of 2.00× means 100% higher throughput and half the elapsed time.

## Authors microbenchmark results

Across ten fresh processes, **all six warmed workloads exceeded 2× against inline SQL**. The slowest relative gain was an insert with a returned row at 2.16×. All 740 paired batches for these six comparisons cleared the threshold. The [full tables](session/README.md) include all controls, per-process ranges and allocation counts for 17,582,080 timed calls.

| Workload | Inline SQL, µs | Generated session, µs | Throughput vs inline | vs handwritten native |
| --- | ---: | ---: | ---: | ---: |
| Scalar key | 2.78 | 0.11 | 25.01× | 1.07× |
| Author by key | 3.03 | 0.15 | 19.71× | 1.33× |
| 32-row page, cursor limit | 14.01 | 2.60 | 5.38× | 3.36× |
| 32-row page, original SQL | 14.01 | 11.98 | 1.17× | 0.73× |
| 1,024-row scan | 228.30 | 67.05 | 3.35× | 2.15× |
| Update | 2.50 | 0.45 | 5.51× | 0.98× |
| Insert with returning row | 4.81 | 2.23 | 2.16× | 0.95× |

**Where the speedup comes from.** Much of the point-read gain comes from using one connection directly. The handwritten native control was slightly faster for writes. For a full scan, the generated session used 779 allocations per call, compared with 2,564 for the native control, 3,598 for the current portable generator and 4,370 for inline SQL. Moving the page limit into the cursor loop is essential for the page gain on this engine.

**When preparation counts.** Across [240 fresh connection pairs](first/README.md), a single update was 1.37× faster and a single insert 1.29× faster. At 32 calls including preparation, the medians reached 2.61× and 2.03× respectively. The session cleared 2× on all four read workloads even at one call.

**Without a session.** The [portable API](portable/README.md) stayed close to typed SQL for point queries and writes. With caching enabled, it took 8.78% less time for a scan and 3.18% less for a page. Its largest cached slowdown was 1.23% on scalar reads. With caching disabled the largest slowdown was 4.67% on updates. These six processes measured 14,349,312 calls separately from the session suite.

## Paths

| Path | What runs inside the timer |
| --- | --- |
| [Inline SQL](controls.blood) | A Blood `sql"..."` literal with interpolated parameters, followed by `scalar`, `query_one`, `query_as`, `exec` or `returning_one`. The fixed query shape is eligible for the standard adapter's cache. |
| [Typed stmt](workloads.blood) | A handwritten `sql.Stmt` with explicit `sql.int` and `sql.text` bindings and an ordinary `@derive(sql.Row)` result. |
| [Manual SQL](workloads.blood) | `sql.Db.run` with inline bindings, positional decoding, width checks and preallocated result vectors. |
| [Portable](db/queries.blood) | Generated functions using the same `sql.Db` layer. Fixed bindings use slice literals and owned text and blobs move from the driver's result into the typed row. |
| [Native stmt](controls.blood) | A handwritten prepared `bsqlite.Statement` on its own connection. It reads columns directly, checks the storage class and preallocates the known fixture or page size. |
| [Session](db/queries.blood) | Generated `SqliteQueries` methods on a dedicated connection. They combine single-key binding and execution, read packed cells by position and decode batches into owned results. Every call goes to the database. |

Blood infers language types at compile time. In the inline case the database still receives bound parameters, and the derived mapping uses result column names. Each call includes building the query, converting values, looking up the prepared statement, running SQL and decoding the returned values. Timing these steps together cannot attribute a speedup to inference alone.

The first four paths share a `sql.sqlite.MemoryWith` layer with a 64-entry LRU statement cache. The last two use the same Blood SQLite engine on independent in-memory connections, with foreign keys enabled and a 5-second busy timeout. Direct sessions bypass the portable connection pool, middleware and generic record layer. The native control helps isolate how much a programmer can achieve by hand on that same low-level engine.

## Work and checks

The [six statements](queries.sql) run on [1,024 authors](schema.sql) with nonempty names, long text and every fourth biography null. Scalar reads one key. Lookup returns all three columns. Page32 returns 32 ordered authors at changing starting keys. Scan1024 returns all authors ordered by key. Update changes one biography and returns the affected count. Insert executes the complete `INSERT … RETURNING` and returns all three fields.

- SQL text and the ordered interpolated bindings are checked before timing. The sole SQL change is Page32's optimized cursor. On a projection ordered by the unique integer primary key, the generator omits `LIMIT 32` and requests at most the remaining rows from each batch. The separately reported **Page32 (SQL LIMIT)** uses `SqliteOptions { stream_limits: false }` and executes the original text. Its controls are the same batches.
- [The harness](sessions.blood) checks the full typed vectors against the seeded rows before and after timing. It checks insert and update results and rollback. Every timed call consumes the ID and string lengths or affected count. A checksum mismatch aborts the run. All multi-row paths return materialized vectors. There is no result cache.
- Each write batch starts an immediate transaction and rolls it back to keep the starting rows and next rowid identical. The measurements exclude transaction setup, rollback, durable commits, database creation, schema loading, fixture generation, compilation and CSV output.
- Release executable on an Apple M1 Pro, 16 GB, macOS 26.6.2 arm64, Blood 0.0.24. Measurements are single-threaded. Disk latency, network round trips, pool contention and other database engines can change the outcome.

## Sampling

**Warm runs.** Each process calibrates the iteration count on typed statements, doubling toward 15 ms per batch. Updates stop at 1,024 distinct keys. Each route gets a full warmup. Forward and backward rotations put every path twice in each position, for 12 paired rounds per workload and 14 for the seven-path page case. Process order alternates. `std.perf.now_ns` measures time and `std.perf.heap_allocs` counts thread-local allocations. The [report](session_report.blood) validates ordering, counts, checksums and balance. It computes medians of batch times per call and medians of paired throughput ratios before rounding.

**First use.** [The first-use test](first_use.blood) opens 24 fresh database pairs per process and alternates which route runs first. It rotates workload order. Each query starts unprepared. Three consecutive segments measure calls 1, 2–4 and 5–32. The [report](first_report.blood) adds the elapsed segments to show the cumulative cost per call at 1, 4 and 32 executions. Each count includes first preparation. These are first executions on open, seeded connections.

**Portable comparison.** [The original three-path harness](main.blood) also runs separately, both with a 64-entry statement cache and with caching disabled. It uses all six orderings three times per process. [Fresh data](portable/) measures the current generator. [The archived comparison](results/) predates slice bindings, reserved capacity, buffer moves and the optional session. Its historical elapsed times come from a different build. Compare paths within each run. The portable report shows changes in elapsed time, so negative numbers there mean faster.

## Reproduce

From the repository root with Blood 0.0.28 and the locked packages available, run the commands below. The `local` directory keeps fresh measurements separate from the saved runs. Run each process sequentially. The default comparison includes the optimized session. `--portable` runs only the adapter comparison.

```sh
blood run -- diff -f benchmarks/sqlc.yaml
cd benchmarks
blood test
blood build --release compare.main -o ./compare
mkdir -p local/session local/first local/portable
./compare --smoke
for n in 1 3 5 7 9; do
  ./compare > "local/session/run$n.csv"
  ./compare --first > "local/first/run$n.csv"
  ./compare --reverse > "local/session/run$((n+1)).csv"
  ./compare --first --reverse > "local/first/run$((n+1)).csv"
done
for n in 1 3 5; do
  ./compare --portable > "local/portable/run$n.csv"
  ./compare --portable --reverse > "local/portable/run$((n+1)).csv"
done
blood run compare.report.main -- local/session/run*.csv
blood run compare.report.main -- --first local/first/run*.csv
blood run compare.report.main -- local/portable/run*.csv
```

To regenerate the tables from the checked-in samples, run these commands from `benchmarks`.

```sh
blood run compare.report.main -- --session session/run*.csv
blood run compare.report.main -- --first first/run*.csv
blood run compare.report.main -- portable/run*.csv
blood run compare.report.main -- results/run*.csv
```
