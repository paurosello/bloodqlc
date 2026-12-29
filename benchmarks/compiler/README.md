# Compiler performance

[Shared suite across all three dialects](../shared/) · [All 42 specialized measurements](results.csv) · [Generated query performance](../engines/README.md)

These timings include starting a new process, reading configuration and inputs, doing analysis and, for `generate`, producing source and comparing it with files already on disk. They compare the compiler at `2019814` with the updated implementation on the same arm64 Mac running macOS 26.6.2 and Blood 0.0.24. They do not measure executing queries on a database server.

The largest general gains came from indexing table and column names, sharing the catalog across nested scopes, reusing a token buffer, and resolving fields once for both the struct and its decoder. Repeated jobs with identical inputs can also share analysis. SQLite still prepares queries against an isolated validation database.

## Median time per process

All times are milliseconds, before → after. The last column is the ratio of the two `generate` medians. Each cell represents 40 pairs. The [CSV](results.csv) includes `diff`, the count of faster candidate runs, and the 10th and 90th percentiles of the paired speed ratios.

| Engine and input | Compile | Generate | Generation speedup |
| --- | ---: | ---: | ---: |
| SQLite, 3 lookups | 3.51 → 3.48 | 3.85 → 3.85 | 1.00× |
| SQLite, 500 lookups | 6.07 → 4.94 | 8.75 → 6.87 | 1.27× |
| SQLite, 500 pages with bound limits | 7.99 → 6.58 | 11.85 → 9.37 | 1.26× |
| PostgreSQL, 2,000 lookups | 11.48 → 6.81 | 16.35 → 9.57 | 1.71× |
| PostgreSQL, 1,000 array queries | 9.44 → 5.80 | 12.68 → 7.68 | 1.65× |
| PostgreSQL, 1,000 joins with embedded rows | 18.22 → 7.97 | 27.11 → 11.61 | 2.33× |
| PostgreSQL, 1,000 tables and 1,000 queries | 57.39 → 6.37 | 67.36 → 8.82 | 7.64× |
| PostgreSQL, 1,000 tables and 250 CTEs | 61.73 → 5.59 | 65.92 → 6.63 | 9.94× |
| PostgreSQL, 3 jobs sharing 1,000 tables and 250 queries | 65.89 → 5.32 | 79.70 → 8.20 | 9.72× |
| MySQL, 1,000 slice queries | 10.23 → 5.79 | 17.66 → 13.15 | 1.34× |
| MySQL, 1,000 tables and 1,000 ALTER statements | 48.76 → 6.21 | 57.09 → 7.99 | 7.14× |
| MySQL, 200 queries returning all 161 columns | 11.20 → 5.61 | 12.79 → 6.35 | 2.02× |
| MySQL, 200 explicit projections of 100 columns | 28.62 → 8.90 | 54.47 → 12.71 | 4.29× |
| MySQL, one IN list with 1,200 placeholders | 68.17 → 4.02 | 1,138.66 → 4.57 | 249.43× |

The last case deliberately stresses two former bottlenecks. The analyzer searched backwards for each placeholder and the generator repeatedly searched for an unused suffix for the same parameter name. It now reuses the list's column and keeps a next-suffix index for large argument lists. This extreme case is a poor predictor of typical speedups.

For records wider than 256 fields the generator emits explicit `Eq` and `Show` implementations. The 1,200-field parameter record exceeded Blood 0.0.24's automatic derivation budget on the baseline. The new generated package also passed `blood check`. The table times BloodQLC only, excluding downstream Blood compilation.

## Reproduce

From the repository root, build both release binaries with the same toolchain and pinned dependencies. The driver creates independent temporary directories, verifies each version with `compile`, `generate` and `diff`, alternates which executable runs first, and checks for drift again after timing.

```sh
work=$(mktemp -d)
git archive 2019814 | tar -xf - -C "$work"
(cd "$work" && blood build --release -o ./before)
blood build --release -o ./bloodqlc
python3 benchmarks/compiler/compare.py "$work/before" ./bloodqlc \
    --runs 40 --command compile --command generate --command diff > "$work/compiler.csv"
python3 benchmarks/summarize.py "$work/compiler.csv" > "$work/summary.csv"
```

Use `--case cte` or `--case slices` to isolate a fixture. The command writes paired nanosecond samples to stdout and prints medians to stderr. For your own project, `./bloodqlc generate --stats -f path/to/sqlc.yaml` reports timings, cumulative Blood heap requests and output size. The byte counters measure allocations over the run, so they can exceed peak resident memory.
