# Tracing Crypt commit latency on Apple Silicon

Use the [study preparation instructions](../README.md#reproduce) to stage the original sources and generate the queries. From `benchmarks/anomalyco`, with Xcode command line tools and Python 3 available, run

```sh
blood build --release study.main -o ./study
./probe/run.sh
```

If the study executable is elsewhere, pass its absolute path as the only argument. The script runs a single full `--files` process and prints the path to its separate diagnostic directory under `local/`. Recompute the summary with `python3 probe/report.py local/probe.XXXXXX/trace.csv` using that directory. The raw file interleaves sync events and study CSV rows.

The script sets `DYLD_INSERT_LIBRARIES` only for this local executable. The probe calls the original `fsync`, `fcntl(F_BARRIERFSYNC)` and `fcntl(F_FULLFSYNC)` operations and records their elapsed time on Crypt files. It leaves the database settings intact. The arm64 tail branches forward unrelated variadic commands unchanged. Use a local build that allows dyld interposition. If the trace is missing, the report fails.

The first table counts calls throughout the process, including warmup and cleanup. The second estimates how much of each timed write workload was spent inside its usual WAL sync call. U means upstream, S means session and P means portable. The report identifies the majority operation per WAL, then matches the last three groups of commits before each round's CSV row against the runner's recorded route order. Each route commits once per iteration except CreateBatch, which commits once per 32 labels. The runner does cleanup after printing each round. The report checks all six orders, row checksums and commit sequences. A different transaction pattern or buffered CSV output would require revisiting this attribution.

The ordinary share divides time inside those calls by total instrumented route time over six rounds. The total share also includes additional WAL and main-file syncs from each route’s first timed ordinary drain through the CSV boundary, including checkpoint calls. It can miss calls before that first drain. Logging also costs time. **Keep the trace separate from performance comparisons.** Use the uninstrumented study for before and after results.
