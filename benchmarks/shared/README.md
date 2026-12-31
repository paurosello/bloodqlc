# Shared benchmarks

[Benchmark highlights](../../README.md#benchmarks) · [All 18 measurements](results.csv) · [Raw samples](../samples.zip) · [Reproduction instructions](../README.md#reproduce-all-engines)

The shared suite used Blood 0.0.28 release builds on Linux x86-64. The same [schema](schema.sql) and [six named queries](queries.sql) cover SQLite, PostgreSQL 17 and MySQL 8.4. The generated API uses `sql.Db` throughout. The generator translates named arguments into each database’s placeholders.

## Query checks

Each engine starts with 1,024 authors. IDs run from 1 to 1,024 and every name is “Author” followed by a space and the ID. The [runner](run.sh) builds the same [workload code](suite.blood.in) for all three engines. Each case has one warmup followed by 64 measured rounds.

| Work per generated API call | Calls per sample | Result check |
| --- | ---: | --- |
| Look up a name by primary key | 64 | Exact name at each key |
| Read an ordered page starting at a changing key | 32 | All 32 names in order |
| Scan all names by primary key | 4 | All 1,024 names in order |
| Update one name | 32 | One change per call |
| Insert one author | 32 | One new row per call |
| Insert a batch of 32 authors | 2 | 32 new rows per call |

The timer includes binding, database work, transfers, decoding and the checks above. Each write sample runs in a transaction. The batch uses `:copyfrom` with the default one statement per row. Outside the timer the runner checks the stored names, rolls back, then checks the original data. The times exclude durable commits. The batch row measures one complete 32-row call.

[SQLite](sqlite.blood.in) uses the in-memory Blood SQL adapter with a 64-entry statement cache. The [server runner](live.blood.in) uses a PostgreSQL pool and a serial MySQL connection in disposable containers. The [MySQL test client](../../tests/docker/wire.blood) prepares and closes each statement. These timings include local network costs and adapter behavior.

## Reproduce and inspect

Run `sh benchmarks/reproduce.sh --full --live` from the repository root with the [required images](../README.md#reproduce-all-engines). The script measures the working tree. For a quick check without Docker, omit both flags.

The [summarizer](../summarize.py) reads `shared.csv` from the archive, discards query round zero and divides elapsed time and allocations by calls. The results report medians per call.

Run `sh benchmarks/verify.sh` to replay the archive offline. See [engine-specific probes](../engines/) for SQLite sessions, PostgreSQL arrays, MySQL binding and opt-in grouping.
