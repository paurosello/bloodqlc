# Compiler performance

[Shared suite across all three dialects](../shared/) · [All 42 specialized measurements](results.csv) · [Generated query performance](../engines/README.md)

These timings include starting a new process, reading configuration and inputs, doing analysis and, for `generate`, producing source and comparing it with files already on disk. We ran the tests on an arm64 Mac running macOS 26.6.2 and Blood 0.0.24. They do not measure executing queries on a database server.

The compiler indexes table and column names, shares the catalog across nested scopes, reuses a token buffer and resolves fields once for both the struct and its decoder. Repeated jobs with identical inputs can also share analysis. SQLite still prepares queries against an isolated validation database.

## Median time per process

Each cell shows the median of 40 runs in milliseconds. The [CSV](results.csv) also includes `diff`.

| Engine and input | Compile | Generate |
| --- | ---: | ---: |
| SQLite, 3 lookups | 3.48 | 3.85 |
| SQLite, 500 lookups | 4.94 | 6.87 |
| SQLite, 500 pages with bound limits | 6.58 | 9.37 |
| PostgreSQL, 2,000 lookups | 6.81 | 9.57 |
| PostgreSQL, 1,000 array queries | 5.80 | 7.68 |
| PostgreSQL, 1,000 joins with embedded rows | 7.97 | 11.61 |
| PostgreSQL, 1,000 tables and 1,000 queries | 6.37 | 8.82 |
| PostgreSQL, 1,000 tables and 250 CTEs | 5.59 | 6.63 |
| PostgreSQL, 3 jobs sharing 1,000 tables and 250 queries | 5.32 | 8.20 |
| MySQL, 1,000 slice queries | 5.79 | 13.15 |
| MySQL, 1,000 tables and 1,000 ALTER statements | 6.21 | 7.99 |
| MySQL, 200 queries returning all 161 columns | 5.61 | 6.35 |
| MySQL, 200 explicit projections of 100 columns | 8.90 | 12.71 |
| MySQL, one IN list with 1,200 placeholders | 4.02 | 4.57 |

The last case stresses placeholder handling. The compiler reuses the list’s column and tracks the next suffix for repeated parameter names.

For records wider than 256 fields the generator emits explicit `Eq` and `Show` implementations. The generated package with 1,200 parameters also passed `blood check`. The table times BloodQLC only, excluding downstream Blood compilation.

## Reproduce

From the repository root, build the release binary. The driver creates temporary directories, verifies each fixture with `compile`, `generate` and `diff` and checks for drift again after timing.

```sh
work=$(mktemp -d)
blood build --release -o ./bloodqlc
python3 benchmarks/compiler/compare.py ./bloodqlc \
    --runs 40 --command compile --command generate --command diff > "$work/compiler.csv"
python3 benchmarks/summarize.py "$work/compiler.csv" > "$work/summary.csv"
```

Use `--case cte` or `--case slices` to isolate a fixture. The command writes nanosecond samples to stdout and prints medians to stderr. For your own project, `./bloodqlc generate --stats -f path/to/sqlc.yaml` reports timings, cumulative Blood heap requests and output size. The byte counters measure allocations over the run, so they can exceed peak resident memory.
