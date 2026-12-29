# Shared benchmarks

[Main table](../../README.md#benchmarks) · [All 36 measurements](results.csv) · [Raw samples](../samples.zip) · [Reproduction instructions](../README.md#reproduce-all-engines)

The shared suite compares [2019814](https://github.com/paurosello/bloodqlc/commit/2019814) with [378748a](https://github.com/paurosello/bloodqlc/commit/378748a) using Blood 0.0.24 release builds on an arm64 Mac with macOS 26.6.2. The same [schema](schema.sql) and [six named queries](queries.sql) feed both compilers on SQLite, PostgreSQL 17 and MySQL 8.4. The generated API uses `sql.Db` throughout. The generator translates named arguments into each database’s placeholders.

## Compiler commands

The [compiler driver](../compiler/compare.py) measures `compile`, `generate` and `diff` on two projects per engine. All use the same portable output settings.

- **One table.** The driver repeats the six author queries 100 times with distinct names for a total of 600 definitions.
- **1,000 tables.** The driver adapts the [existing PostgreSQL catalog test](../compiler/) to all three dialects. Each table has an ID, a name and a score. Each query selects one row by ID from a different table. This synthetic stress test exercises table lookup across a large schema. The newer compiler indexes table and column names. SQLite also loads the schema and prepares queries in a validation database, which adds work to both versions.

Each command runs in a fresh process, with 40 measured pairs per engine and project. The driver prepares each version’s own output first, alternates process order and checks for drift after timing. The measurements include startup, reading inputs and analysis. Generation compares against files already on disk. No live server is needed.

## Query regression checks

The two compilers emit identical portable functions for lookup, page, scan, update and single insert. The 32-row batch uses a revised helper, with the same statement count on both versions. These checks show how much ordinary calls vary alongside the [engine-specific optimizations](../engines/).

Each engine starts with 1,024 authors. IDs run from 1 to 1,024 and every name is “Author” followed by a space and the ID. The [runner](run.sh) builds the same [workload code](suite.blood.in) for all three engines. Each process runs both versions on the same adapter and database. Each case has a warmup pair followed by 64 measured pairs, alternating which version runs first.

| Work per generated API call | Calls per sample | Result check |
| --- | ---: | --- |
| Look up a name by primary key | 64 | Exact name at each key |
| Read an ordered page starting at a changing key | 32 | All 32 names in order |
| Scan all names by primary key | 4 | All 1,024 names in order |
| Update one name | 32 | One change per call |
| Insert one author | 32 | One new row per call |
| Insert a batch of 32 authors | 2 | 32 new rows per call |

The timer includes binding, database work, transfers, decoding and the checks above. Each write sample runs in a transaction. The batch uses `:copyfrom` with the default one statement per row in both versions. Outside the timer the runner checks the stored names, rolls back, then checks the original data. The times exclude durable commits. The batch row measures one complete 32-row call.

[SQLite](sqlite.blood.in) uses the in-memory Blood SQL adapter with a 64-entry statement cache. The [server runner](live.blood.in) uses a PostgreSQL pool and a serial MySQL connection in disposable containers. The [MySQL test client](../../tests/docker/wire.blood) prepares and closes each statement. These timings include local network costs and adapter behavior. Compare each engine with its own baseline.

## Reproduce and inspect

Run `sh benchmarks/reproduce.sh --full --live` from the repository root with the [required images](../README.md#reproduce-all-engines). The script compares the original baseline with the working tree. For a quick check without Docker, omit both flags.

The archive contains `shared.csv` for queries and `shared-compiler.csv` for compiler commands. The [summarizer](../summarize.py) discards query round zero and divides elapsed time and allocations by calls. Speedup is the baseline median divided by the candidate median, before display rounding. The results include the number of faster candidate runs and the 10th and 90th percentiles of within-pair speed ratios. These percentiles describe variation between pairs. Small shifts around 1× can reflect timing noise.

Run `sh benchmarks/verify.sh` to replay the archive offline. See [engine-specific probes](../engines/) for SQLite sessions, PostgreSQL arrays, MySQL binding and opt-in grouping, and [compiler stress tests](../compiler/) for larger schemas.
