# In-memory AnomalyCo benchmarks

4 release processes, 24 matched rounds per workload, 2462976 timed workload iterations across the three paths. All 480 triples matched. [Method and reproduction](../README.md)

Times are median microseconds per iteration. Speedups are medians of the upstream time divided by the generated time within each round. Below 1× means slower. Ranges span the per-process median speedups. **Faster** counts the rounds that beat upstream. Allocations cover the Blood heap only and exclude native SQLite allocations.

**U** runs upstream code. **S** runs a generated session (see the study configuration for the engine). **P** runs the generated portable functions on the upstream engine. CreateBatch includes one transaction per 32 labels and reports time per label.

## Crypt

| Workload | Upstream µs | Session µs | Session speedup | Portable µs | Portable speedup |
| --- | ---: | ---: | ---: | ---: | ---: |
| MailRead | 7.12 | 2.59 | 2.73× | 2.60 | 2.73× |
| Revision | 1.34 | 0.36 | 3.71× | 0.48 | 2.77× |
| AccountExists | 1.23 | 0.46 | 2.66× | 0.54 | 2.25× |
| AccountAddress | 1.53 | 0.19 | 7.95× | 0.61 | 2.52× |
| ThreadExists | 2.02 | 0.93 | 2.18× | 0.75 | 2.68× |
| MessageRid | 1.98 | 1.07 | 1.86× | 0.76 | 2.63× |
| CustomName | 2.24 | 1.23 | 1.82× | 0.71 | 3.16× |
| AccountBoxes | 11.61 | 13.17 | 0.88× | 9.93 | 1.18× |
| Bump | 3.57 | 4.48 | 0.79× | 1.41 | 2.53× |
| NextNumber | 4.37 | 2.81 | 1.52× | 1.52 | 2.85× |
| LabelEdit | 9.98 | 15.51 | 0.65× | 4.82 | 2.06× |
| CreateBatch | 10.33 | 10.56 | 0.99× | 3.59 | 2.91× |

| Workload | Iterations per round | Session range | Faster | Portable range | Faster | Blood allocations per iteration U / S / P |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| MailRead | 1024 | 2.68×–2.77× | 24/24 | 2.72×–2.74× | 24/24 | 3.00 / 5.00 / 11.38 |
| Revision | 4096 | 3.69×–3.77× | 24/24 | 2.74×–2.82× | 24/24 | 0.00 / 0.00 / 3.00 |
| AccountExists | 4096 | 2.65×–2.70× | 24/24 | 2.23×–2.30× | 24/24 | 1.00 / 1.00 / 2.88 |
| AccountAddress | 4096 | 7.86×–7.99× | 24/24 | 2.51×–2.54× | 24/24 | 1.00 / 1.00 / 2.88 |
| ThreadExists | 4096 | 2.16×–2.21× | 24/24 | 2.64×–2.74× | 24/24 | 1.00 / 2.00 / 2.75 |
| MessageRid | 4096 | 1.84×–1.88× | 24/24 | 2.59×–2.66× | 24/24 | 1.00 / 2.00 / 2.75 |
| CustomName | 4096 | 1.80×–1.84× | 24/24 | 3.10×–3.25× | 24/24 | 0.00 / 5.05 / 2.05 |
| AccountBoxes | 256 | 0.87×–0.94× | 0/24 | 1.15×–1.23× | 24/24 | 2.81 / 113.94 / 19.75 |
| Bump | 1024 | 0.77×–0.82× | 0/24 | 2.49×–2.58× | 24/24 | 0.00 / 23.00 / 3.00 |
| NextNumber | 1024 | 1.47×–1.58× | 24/24 | 2.81×–2.90× | 24/24 | 2.00 / 4.00 / 3.00 |
| LabelEdit | 256 | 0.63×–0.66× | 0/24 | 2.01×–2.12× | 24/24 | 0.00 / 84.38 / 6.00 |
| CreateBatch | 32 | 0.96×–1.00× | 8/24 | 2.87×–2.91× | 24/24 | 2.00 / 46.03 / 6.00 |

## TodoBackend

| Workload | Upstream µs | Session µs | Session speedup | Portable µs | Portable speedup |
| --- | ---: | ---: | ---: | ---: | ---: |
| Get | 3.00 | 0.42 | 7.08× | 2.80 | 1.08× |
| Count | 11.16 | 8.44 | 1.32× | 11.02 | 1.01× |
| All | 54.04 | 40.41 | 1.34× | 53.48 | 1.01× |
| Active | 42.14 | 32.33 | 1.31× | 42.38 | 1.00× |
| Completed | 25.39 | 19.12 | 1.32× | 25.27 | 1.02× |
| Dashboard | 53.27 | 40.53 | 1.32× | 53.26 | 1.00× |
| Toggle | 19.60 | 11.45 | 1.71× | 18.91 | 1.04× |
| Lifecycle | 22.29 | 9.46 | 2.36× | 21.13 | 1.05× |

| Workload | Iterations per round | Session range | Faster | Portable range | Faster | Blood allocations per iteration U / S / P |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Get | 4096 | 6.82×–7.20× | 24/24 | 1.06×–1.09× | 24/24 | 10.25 / 1.75 / 4.50 |
| Count | 1024 | 1.32×–1.33× | 24/24 | 1.01×–1.02× | 20/24 | 30.00 / 25.00 / 28.00 |
| All | 96 | 1.33×–1.36× | 24/24 | 1.00×–1.01× | 18/24 | 565.00 / 428.00 / 561.00 |
| Active | 96 | 1.28×–1.32× | 24/24 | 0.99×–1.01× | 13/24 | 399.00 / 304.00 / 395.00 |
| Completed | 96 | 1.29×–1.33× | 24/24 | 1.00×–1.02× | 17/24 | 217.00 / 166.00 / 213.00 |
| Dashboard | 96 | 1.30×–1.35× | 24/24 | 0.99×–1.00× | 11/24 | 423.67 / 324.33 / 417.67 |
| Toggle | 256 | 1.70×–1.74× | 24/24 | 1.02×–1.05× | 20/24 | 46.00 / 28.00 / 34.00 |
| Lifecycle | 256 | 2.33×–2.36× | 24/24 | 1.05×–1.07× | 22/24 | 77.00 / 39.00 / 48.00 |
