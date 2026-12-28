# File-backed AnomalyCo benchmarks

12 release processes, 72 matched rounds per workload, 6858432 timed workload iterations across the three paths. All 1440 triples matched. [Method and reproduction](../README.md)

Times are median microseconds per iteration. Speedups are medians of the upstream time divided by the generated time within each round. Below 1× means slower. Ranges span the per-process median speedups. **Faster** counts the rounds that beat upstream. Allocations cover the Blood heap only and exclude native SQLite allocations.

**U** runs upstream code. **S** runs a generated session on Blood SQLite. **P** runs the generated portable functions on the upstream engine. CreateBatch includes one transaction per 32 labels and reports time per label.

## Crypt

| Workload | Upstream µs | Session µs | Session speedup | Portable µs | Portable speedup |
| --- | ---: | ---: | ---: | ---: | ---: |
| MailRead | 15.73 | 7.24 | 2.17× | 9.57 | 1.64× |
| Revision | 3.26 | 1.42 | 2.31× | 2.05 | 1.60× |
| AccountExists | 3.11 | 1.54 | 2.02× | 2.13 | 1.46× |
| AccountAddress | 3.46 | 1.36 | 2.55× | 2.19 | 1.59× |
| ThreadExists | 4.28 | 2.02 | 2.12× | 2.62 | 1.63× |
| MessageRid | 4.28 | 2.18 | 1.96× | 2.66 | 1.61× |
| CustomName | 4.51 | 2.32 | 1.94× | 2.65 | 1.70× |
| AccountBoxes | 14.39 | 14.82 | 0.97× | 12.12 | 1.19× |
| Bump | 53.02 | 257.92 | 0.21× | 49.41 | 1.08× |
| NextNumber | 54.47 | 237.58 | 0.22× | 48.67 | 1.17× |
| LabelEdit | 71.24 | 281.11 | 0.25× | 59.63 | 1.18× |
| CreateBatch | 14.70 | 34.18 | 0.45× | 6.87 | 2.07× |

| Workload | Iterations per round | Session range | Faster | Portable range | Faster | Blood allocations per iteration U / S / P |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| MailRead | 1024 | 2.12×–2.26× | 72/72 | 1.62×–1.67× | 72/72 | 3.00 / 5.94 / 11.38 |
| Revision | 4096 | 2.23×–2.37× | 72/72 | 1.52×–1.64× | 72/72 | 0.00 / 0.00 / 3.00 |
| AccountExists | 4096 | 1.99×–2.11× | 71/72 | 1.42×–1.49× | 72/72 | 1.00 / 1.00 / 2.88 |
| AccountAddress | 4096 | 2.48×–2.60× | 72/72 | 1.56×–1.61× | 72/72 | 1.00 / 1.94 / 2.88 |
| ThreadExists | 4096 | 2.08×–2.14× | 72/72 | 1.61×–1.66× | 72/72 | 1.00 / 2.00 / 2.75 |
| MessageRid | 4096 | 1.90×–2.00× | 72/72 | 1.59×–1.64× | 72/72 | 1.00 / 2.00 / 2.75 |
| CustomName | 4096 | 1.90×–1.98× | 72/72 | 1.68×–1.73× | 72/72 | 0.00 / 5.05 / 2.05 |
| AccountBoxes | 256 | 0.96×–0.98× | 4/72 | 1.17×–1.20× | 72/72 | 2.81 / 113.94 / 19.75 |
| Bump | 24 | 0.11×–0.25× | 0/72 | 0.85×–1.23× | 52/72 | 0.00 / 25.00 / 3.00 |
| NextNumber | 24 | 0.02×–0.28× | 0/72 | 1.00×–1.30× | 60/72 | 2.00 / 6.00 / 3.00 |
| LabelEdit | 24 | 0.13×–0.30× | 0/72 | 1.10×–1.26× | 70/72 | 0.00 / 86.88 / 6.00 |
| CreateBatch | 32 | 0.34×–0.53× | 6/72 | 1.72×–2.39× | 72/72 | 2.00 / 46.16 / 6.00 |

## TodoBackend

| Workload | Upstream µs | Session µs | Session speedup | Portable µs | Portable speedup |
| --- | ---: | ---: | ---: | ---: | ---: |
| Get | 4.53 | 1.49 | 3.04× | 4.12 | 1.10× |
| Count | 13.23 | 10.01 | 1.32× | 12.82 | 1.03× |
| All | 55.08 | 41.86 | 1.31× | 54.20 | 1.01× |
| Active | 44.28 | 33.80 | 1.31× | 43.20 | 1.02× |
| Completed | 28.08 | 20.56 | 1.35× | 26.61 | 1.05× |
| Dashboard | 57.60 | 43.16 | 1.33× | 55.79 | 1.03× |
| Toggle | 38.56 | 27.03 | 1.42× | 37.27 | 1.03× |
| Lifecycle | 65.10 | 55.82 | 1.17× | 63.97 | 1.02× |

| Workload | Iterations per round | Session range | Faster | Portable range | Faster | Blood allocations per iteration U / S / P |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Get | 4096 | 2.93×–3.11× | 72/72 | 1.06×–1.11× | 72/72 | 10.25 / 1.75 / 4.50 |
| Count | 1024 | 1.31×–1.47× | 72/72 | 1.02×–1.14× | 71/72 | 30.00 / 25.00 / 28.00 |
| All | 96 | 1.29×–1.34× | 72/72 | 0.99×–1.03× | 47/72 | 565.00 / 428.00 / 561.00 |
| Active | 96 | 1.29×–1.34× | 72/72 | 1.00×–1.05× | 67/72 | 399.00 / 304.00 / 395.00 |
| Completed | 96 | 1.31×–1.40× | 72/72 | 1.00×–1.08× | 69/72 | 217.00 / 166.00 / 213.00 |
| Dashboard | 96 | 1.30×–1.34× | 72/72 | 1.01×–1.04× | 71/72 | 423.67 / 324.33 / 417.67 |
| Toggle | 256 | 1.39×–1.56× | 70/72 | 1.02×–1.09× | 66/72 | 48.00 / 30.00 / 36.00 |
| Lifecycle | 32 | 1.15×–1.24× | 70/72 | 1.01×–1.05× | 61/72 | 81.00 / 47.00 / 52.00 |
