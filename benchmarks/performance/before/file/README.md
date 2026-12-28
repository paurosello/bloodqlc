# File-backed AnomalyCo benchmarks

4 release processes, 24 matched rounds per workload, 2286144 timed workload iterations across the three paths. All 480 triples matched. [Method and reproduction](../README.md)

Times are median microseconds per iteration. Speedups are medians of the upstream time divided by the generated time within each round. Below 1× means slower. Ranges span the per-process median speedups. **Faster** counts the rounds that beat upstream. Allocations cover the Blood heap only and exclude native SQLite allocations.

**U** runs upstream code. **S** runs a generated session (see the study configuration for the engine). **P** runs the generated portable functions on the upstream engine. CreateBatch includes one transaction per 32 labels and reports time per label.

## Crypt

| Workload | Upstream µs | Session µs | Session speedup | Portable µs | Portable speedup |
| --- | ---: | ---: | ---: | ---: | ---: |
| MailRead | 15.75 | 7.24 | 2.19× | 9.61 | 1.64× |
| Revision | 3.20 | 1.39 | 2.31× | 1.99 | 1.61× |
| AccountExists | 3.08 | 1.51 | 2.05× | 2.10 | 1.48× |
| AccountAddress | 3.46 | 1.34 | 2.56× | 2.15 | 1.60× |
| ThreadExists | 4.25 | 1.98 | 2.15× | 2.62 | 1.62× |
| MessageRid | 4.27 | 2.17 | 1.98× | 2.66 | 1.61× |
| CustomName | 4.57 | 2.33 | 1.98× | 2.67 | 1.70× |
| AccountBoxes | 14.94 | 15.00 | 0.99× | 12.35 | 1.21× |
| Bump | 55.22 | 308.98 | 0.18× | 52.45 | 1.08× |
| NextNumber | 55.96 | 292.99 | 0.20× | 52.54 | 1.09× |
| LabelEdit | 73.23 | 286.41 | 0.26× | 65.72 | 1.13× |
| CreateBatch | 15.19 | 31.96 | 0.50× | 7.11 | 2.08× |

| Workload | Iterations per round | Session range | Faster | Portable range | Faster | Blood allocations per iteration U / S / P |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| MailRead | 1024 | 2.17×–2.22× | 24/24 | 1.63×–1.67× | 24/24 | 3.00 / 5.94 / 11.38 |
| Revision | 4096 | 2.28×–2.32× | 24/24 | 1.59×–1.62× | 24/24 | 0.00 / 0.00 / 3.00 |
| AccountExists | 4096 | 2.04×–2.08× | 24/24 | 1.46×–1.50× | 24/24 | 1.00 / 1.00 / 2.88 |
| AccountAddress | 4096 | 2.54×–2.67× | 24/24 | 1.56×–1.63× | 24/24 | 1.00 / 1.94 / 2.88 |
| ThreadExists | 4096 | 2.13×–2.17× | 24/24 | 1.61×–1.63× | 24/24 | 1.00 / 2.00 / 2.75 |
| MessageRid | 4096 | 1.94×–2.01× | 24/24 | 1.59×–1.63× | 24/24 | 1.00 / 2.00 / 2.75 |
| CustomName | 4096 | 1.94×–2.00× | 24/24 | 1.68×–1.73× | 24/24 | 0.00 / 5.05 / 2.05 |
| AccountBoxes | 256 | 0.98×–1.01× | 10/24 | 1.19×–1.23× | 24/24 | 2.81 / 113.94 / 19.75 |
| Bump | 24 | 0.17×–0.20× | 0/24 | 1.03×–1.10× | 18/24 | 0.00 / 25.00 / 3.00 |
| NextNumber | 24 | 0.03×–0.24× | 0/24 | 1.08×–1.11× | 22/24 | 2.00 / 6.00 / 3.00 |
| LabelEdit | 24 | 0.18×–0.30× | 0/24 | 1.09×–1.13× | 22/24 | 0.00 / 86.88 / 6.00 |
| CreateBatch | 32 | 0.38×–0.56× | 2/24 | 1.84×–2.28× | 24/24 | 2.00 / 46.16 / 6.00 |

## TodoBackend

| Workload | Upstream µs | Session µs | Session speedup | Portable µs | Portable speedup |
| --- | ---: | ---: | ---: | ---: | ---: |
| Get | 4.34 | 1.48 | 2.96× | 4.11 | 1.06× |
| Count | 13.30 | 10.13 | 1.31× | 12.97 | 1.02× |
| All | 56.13 | 42.93 | 1.31× | 55.96 | 1.01× |
| Active | 44.92 | 34.10 | 1.31× | 44.91 | 1.00× |
| Completed | 27.26 | 20.64 | 1.32× | 26.75 | 1.02× |
| Dashboard | 57.73 | 44.12 | 1.31× | 57.50 | 1.01× |
| Toggle | 39.58 | 27.25 | 1.44× | 38.46 | 1.02× |
| Lifecycle | 65.20 | 54.99 | 1.18× | 63.24 | 1.03× |

| Workload | Iterations per round | Session range | Faster | Portable range | Faster | Blood allocations per iteration U / S / P |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Get | 4096 | 2.90×–2.98× | 24/24 | 1.04×–1.07× | 24/24 | 10.25 / 1.75 / 4.50 |
| Count | 1024 | 1.28×–1.34× | 24/24 | 1.00×–1.03× | 20/24 | 30.00 / 25.00 / 28.00 |
| All | 96 | 1.30×–1.32× | 24/24 | 0.98×–1.01× | 17/24 | 565.00 / 428.00 / 561.00 |
| Active | 96 | 1.31×–1.32× | 24/24 | 0.98×–1.02× | 14/24 | 399.00 / 304.00 / 395.00 |
| Completed | 96 | 1.30×–1.33× | 24/24 | 1.00×–1.02× | 20/24 | 217.00 / 166.00 / 213.00 |
| Dashboard | 96 | 1.29×–1.33× | 24/24 | 1.01×–1.02× | 17/24 | 423.67 / 324.33 / 417.67 |
| Toggle | 256 | 1.42×–1.52× | 24/24 | 1.01×–1.04× | 19/24 | 48.00 / 30.00 / 36.00 |
| Lifecycle | 32 | 1.16×–1.23× | 23/24 | 1.02×–1.04× | 19/24 | 81.00 / 47.00 / 52.00 |
