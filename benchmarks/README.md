# BloodQLC benchmarks

The [shared suite](shared/) measures six query workloads on SQLite, PostgreSQL and MySQL. The [full results](shared/results.csv) include medians, sample counts and allocation data.

Separate studies cover [engine-specific queries](engines/README.md), [SQLite sessions](engines/sessions.csv) and [Crypt’s mail store](anomalyco/README.md#crypt-with-bloodqlc).

## Reproduce all engines

Start with a Git clone, Blood 0.0.28, Clang 16 or newer, Python 3.9 or newer, and a POSIX shell. The compiler build uses the current checkout's locked Blood packages. The first run may download them. There are no Python dependencies outside the standard library. We ran the published suites on Linux x86-64 with an AMD Ryzen 5 PRO 8500GE and Blood 0.0.28. The raw archive includes `run.txt` with the build and Docker image IDs.

```sh
git clone https://github.com/paurosello/bloodqlc.git
cd bloodqlc
sh benchmarks/reproduce.sh
```

This short run builds the local checkout in a temporary directory and runs two samples per SQLite query. The script prints a new directory under `benchmarks/local` containing raw samples, version information and a summary. Use `--out PATH` for a new directory elsewhere.

To reproduce the shared suite, start a local Docker daemon and run the following commands. The script uses the locally installed images and removes its disposable databases on exit.

```sh
docker pull postgres:17-alpine
docker pull mysql:8.4
sh benchmarks/reproduce.sh --full --live
```

For the exact database images used on our x86-64 host, set these variables and pull the named digests before running the script. Otherwise it uses the local image tags above.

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
| `--full` | The published repetition counts, including 64 samples per shared query. |
| `--specialized` | Client probes and SQLite studies. Combine with `--live` for the engine-specific PostgreSQL and MySQL queries. |
| `--sessions` | Authors, Crypt and TodoBackend. Requires curl and the system SQLite development files. The [preparation script](anomalyco/prepare.sh) verifies pinned sources. |

To run every suite, use `sh benchmarks/reproduce.sh --full --live --specialized --sessions`. Allow two hours or more on a quiet machine. Reruns reproduce the workloads and analysis. Processor speed, disk sync settings, container versions and server latency affect timings.

## Verify the published numbers offline

The [raw samples](samples.zip) include the run metadata and CSV files. Recompute all four reports with Python and compare them byte for byte, without a compiler or database.

```sh
sh benchmarks/verify.sh
```

The [summarizer](summarize.py) checks that the shared workloads use the same sizes, call counts and checksums, and that each workload has a complete sequence of rounds. The [SQLite replay driver](sessions.py) validates route order and checksums, including independently calibrated batches. Run `python3 benchmarks/publish.py` after updating the CSVs to refresh the website, README tables and [highlight chart](../site/benchmarks.svg). The Pages workflow checks these outputs before deployment.

## SQLite comparisons

The [SQLite control studies](performance/README.md) are archived separately. SQLite generates only a direct session by default. The benchmark configurations explicitly enable portable output for controls.

The [Crypt and TodoBackend study](anomalyco/README.md) measures real upstream functions and two BloodQLC ports. The archived [file](anomalyco/file/) and [memory](anomalyco/memory/) reports include a control that keeps the upstream engine.

The target is **twice the throughput** of an inline Blood SQL statement that binds typed values and maps an ordinary derived row. For fixed work, the speedup is `direct elapsed time / session elapsed time`. A ratio of 2.00× means 100% higher throughput and half the elapsed time.

## Authors microbenchmark results

Across ten fresh processes, five of the six default workloads exceeded twice the throughput of inline SQL. The insert with a returned row reached 1.81×. The [full tables](session/README.md) include controls, per-process ranges and allocation counts for 17,876,992 timed calls.

| Workload | Inline SQL, µs | Generated session, µs | Throughput vs inline | vs handwritten native |
| --- | ---: | ---: | ---: | ---: |
| Scalar key | 2.09 | 0.10 | 20.93× | 0.73× |
| Author by key | 2.24 | 0.13 | 17.98× | 0.84× |
| 32-row page, cursor limit | 9.54 | 2.19 | 4.37× | 2.86× |
| 32-row page, original SQL | 9.54 | 8.40 | 1.14× | 0.74× |
| 1,024-row scan | 183.24 | 50.09 | 3.66× | 2.72× |
| Update | 1.92 | 0.44 | 4.39× | 0.86× |
| Insert with returning row | 3.79 | 2.09 | 1.81× | 0.91× |

The handwritten native control was faster for single-row reads and writes. The generated session led on pages and scans. For a full scan it used 774 allocations per call, compared with 2,564 for the native control, 3,598 for the portable generator and 4,370 for inline SQL.

**When preparation counts.** Across [240 fresh connection pairs](first/README.md), the session reached 1.61× inline throughput for a single update and 1.03× for a single insert. Over 32 calls including preparation, the medians reached 2.10× and 1.67× respectively.

**Without a session.** With statement caching enabled, the [portable API](portable/README.md) stayed within 1.2% of typed SQL on all six workloads across six fresh processes.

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
- Blood 0.0.28 release executable on Linux x86-64. The standalone tables use the first ten warm and first-use runs and the first six portable runs from [the full suite](samples.zip). Measurements are single-threaded. Disk latency, network round trips, pool contention and other database engines can change the outcome.

## Sampling

**Warm runs.** Each process calibrates the iteration count on typed statements, doubling toward 15 ms per batch. Updates stop at 1,024 distinct keys. Each route gets a full warmup. Forward and backward rotations put every path twice in each position, for 12 paired rounds per workload and 14 for the seven-path page case. Half the processes reverse the workload order. `std.perf.now_ns` measures time and `std.perf.heap_allocs` counts thread-local allocations. The [report](session_report.blood) validates ordering, counts, checksums and balance. It computes medians of batch times per call and medians of paired throughput ratios before rounding.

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
