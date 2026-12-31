# File-backed AnomalyCo benchmarks

4 release processes, 24 matched rounds per workload, 2286144 timed workload iterations across the three paths. All 480 triples matched. [Method and reproduction](../README.md)

Times are median microseconds per iteration. Speedups are medians of the upstream time divided by the generated time within each round. Below 1× means slower. Ranges span the per-process median speedups. **Faster** counts the rounds that beat upstream. Allocations cover the Blood heap only and exclude native SQLite allocations.

**U** runs upstream code. **S** runs a generated session (see the study configuration for the engine). **P** runs the generated portable functions on the upstream engine. CreateBatch includes one transaction per 32 labels and reports time per label.

## Crypt

| Workload | Upstream µs | Session µs | Session speedup | Portable µs | Portable speedup |
| --- | ---: | ---: | ---: | ---: | ---: |
| MailRead | 15.74 | 9.01 | 1.75× | 9.67 | 1.64× |
| Revision | 3.24 | 1.91 | 1.70× | 2.04 | 1.59× |
| AccountExists | 3.09 | 1.97 | 1.57× | 2.09 | 1.48× |
| AccountAddress | 3.46 | 2.08 | 1.66× | 2.20 | 1.56× |
| ThreadExists | 4.24 | 2.44 | 1.74× | 2.65 | 1.61× |
| MessageRid | 4.25 | 2.45 | 1.74× | 2.64 | 1.60× |
| CustomName | 4.50 | 2.45 | 1.83× | 2.66 | 1.69× |
| AccountBoxes | 14.64 | 11.67 | 1.25× | 12.56 | 1.17× |
| Bump | 52.83 | 46.64 | 1.10× | 45.45 | 1.17× |
| NextNumber | 53.98 | 45.21 | 1.18× | 44.06 | 1.17× |
| LabelEdit | 73.51 | 62.87 | 1.18× | 62.65 | 1.14× |
| CreateBatch | 13.64 | 5.54 | 2.42× | 6.14 | 2.24× |

| Workload | Iterations per round | Session range | Faster | Portable range | Faster | Blood allocations per iteration U / S / P |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| MailRead | 1024 | 1.74×–1.78× | 24/24 | 1.62×–1.66× | 24/24 | 3.00 / 0.00 / 11.38 |
| Revision | 4096 | 1.69×–1.72× | 24/24 | 1.58×–1.62× | 24/24 | 0.00 / 0.00 / 3.00 |
| AccountExists | 4096 | 1.55×–1.59× | 24/24 | 1.46×–1.50× | 24/24 | 1.00 / 0.00 / 2.88 |
| AccountAddress | 4096 | 1.65×–1.68× | 24/24 | 1.53×–1.59× | 24/24 | 1.00 / 0.00 / 2.88 |
| ThreadExists | 4096 | 1.73×–1.74× | 24/24 | 1.60×–1.61× | 24/24 | 1.00 / 0.00 / 2.75 |
| MessageRid | 4096 | 1.72×–1.76× | 24/24 | 1.59×–1.62× | 24/24 | 1.00 / 0.00 / 2.75 |
| CustomName | 4096 | 1.82×–1.85× | 24/24 | 1.66×–1.75× | 24/24 | 0.00 / 0.00 / 2.05 |
| AccountBoxes | 256 | 1.24×–1.28× | 24/24 | 1.15×–1.18× | 24/24 | 2.81 / 1.00 / 19.75 |
| Bump | 24 | 1.07×–1.15× | 22/24 | 1.12×–1.22× | 22/24 | 0.00 / 0.00 / 3.00 |
| NextNumber | 24 | 1.06×–1.24× | 23/24 | 1.08×–1.24× | 24/24 | 2.00 / 0.00 / 3.00 |
| LabelEdit | 24 | 1.12×–1.29× | 22/24 | 1.04×–1.25× | 21/24 | 0.00 / 0.00 / 6.00 |
| CreateBatch | 32 | 2.41×–2.47× | 24/24 | 2.13×–2.35× | 24/24 | 2.00 / 0.00 / 6.00 |

## TodoBackend

| Workload | Upstream µs | Session µs | Session speedup | Portable µs | Portable speedup |
| --- | ---: | ---: | ---: | ---: | ---: |
| Get | 4.31 | 1.50 | 2.88× | 4.13 | 1.05× |
| Count | 13.35 | 10.15 | 1.31× | 13.10 | 1.02× |
| All | 57.52 | 43.07 | 1.34× | 55.96 | 1.03× |
| Active | 45.86 | 34.20 | 1.35× | 44.50 | 1.04× |
| Completed | 27.77 | 20.63 | 1.34× | 27.22 | 1.03× |
| Dashboard | 58.37 | 44.23 | 1.32× | 58.09 | 1.01× |
| Toggle | 38.89 | 27.57 | 1.42× | 37.96 | 1.02× |
| Lifecycle | 66.32 | 55.89 | 1.19× | 63.94 | 1.05× |

| Workload | Iterations per round | Session range | Faster | Portable range | Faster | Blood allocations per iteration U / S / P |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Get | 4096 | 2.82×–2.97× | 24/24 | 1.04×–1.05× | 23/24 | 10.25 / 1.75 / 4.50 |
| Count | 1024 | 1.28×–1.33× | 23/24 | 0.99×–1.04× | 18/24 | 30.00 / 25.00 / 28.00 |
| All | 96 | 0.99×–1.34× | 21/24 | 1.02×–1.03× | 17/24 | 565.00 / 428.00 / 561.00 |
| Active | 96 | 1.33×–1.35× | 24/24 | 1.02×–1.05× | 20/24 | 399.00 / 304.00 / 395.00 |
| Completed | 96 | 1.33×–1.35× | 24/24 | 0.99×–1.05× | 19/24 | 217.00 / 166.00 / 213.00 |
| Dashboard | 96 | 1.29×–1.36× | 24/24 | 1.00×–1.05× | 15/24 | 423.67 / 324.33 / 417.67 |
| Toggle | 256 | 1.38×–1.46× | 24/24 | 1.01×–1.03× | 18/24 | 48.00 / 30.00 / 36.00 |
| Lifecycle | 32 | 1.15×–1.22× | 22/24 | 1.04×–1.05× | 21/24 | 81.00 / 45.00 / 52.00 |
