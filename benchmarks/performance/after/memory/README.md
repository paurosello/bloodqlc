# In-memory AnomalyCo benchmarks

4 release processes, 24 matched rounds per workload, 2462976 timed workload iterations across the three paths. All 480 triples matched. [Method and reproduction](../README.md)

Times are median microseconds per iteration. Speedups are medians of the upstream time divided by the generated time within each round. Below 1× means slower. Ranges span the per-process median speedups. **Faster** counts the rounds that beat upstream. Allocations cover the Blood heap only and exclude native SQLite allocations.

**U** runs upstream code. **S** runs a generated session (see the study configuration for the engine). **P** runs the generated portable functions on the upstream engine. CreateBatch includes one transaction per 32 labels and reports time per label.

## Crypt

| Workload | Upstream µs | Session µs | Session speedup | Portable µs | Portable speedup |
| --- | ---: | ---: | ---: | ---: | ---: |
| MailRead | 7.19 | 2.13 | 3.38× | 2.65 | 2.69× |
| Revision | 1.36 | 0.38 | 3.60× | 0.48 | 2.81× |
| AccountExists | 1.22 | 0.43 | 2.88× | 0.55 | 2.26× |
| AccountAddress | 1.52 | 0.49 | 3.14× | 0.61 | 2.50× |
| ThreadExists | 2.03 | 0.60 | 3.35× | 0.76 | 2.68× |
| MessageRid | 1.97 | 0.62 | 3.19× | 0.76 | 2.59× |
| CustomName | 2.23 | 0.56 | 3.98× | 0.72 | 3.11× |
| AccountBoxes | 11.76 | 9.50 | 1.25× | 10.31 | 1.15× |
| Bump | 3.53 | 1.20 | 2.92× | 1.42 | 2.50× |
| NextNumber | 4.39 | 1.31 | 3.33× | 1.55 | 2.84× |
| LabelEdit | 10.07 | 4.27 | 2.33× | 4.92 | 2.06× |
| CreateBatch | 10.27 | 2.94 | 3.53× | 3.45 | 3.01× |

| Workload | Iterations per round | Session range | Faster | Portable range | Faster | Blood allocations per iteration U / S / P |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| MailRead | 1024 | 3.36×–3.39× | 24/24 | 2.68×–2.85× | 24/24 | 3.00 / 0.00 / 11.38 |
| Revision | 4096 | 3.60×–3.60× | 24/24 | 2.78×–2.84× | 24/24 | 0.00 / 0.00 / 3.00 |
| AccountExists | 4096 | 2.88×–2.90× | 24/24 | 2.24×–2.28× | 24/24 | 1.00 / 0.00 / 2.88 |
| AccountAddress | 4096 | 3.09×–3.16× | 24/24 | 2.46×–2.51× | 24/24 | 1.00 / 0.00 / 2.88 |
| ThreadExists | 4096 | 3.31×–3.41× | 24/24 | 2.63×–2.76× | 24/24 | 1.00 / 0.00 / 2.75 |
| MessageRid | 4096 | 3.16×–3.23× | 24/24 | 2.53×–2.66× | 24/24 | 1.00 / 0.00 / 2.75 |
| CustomName | 4096 | 3.93×–4.01× | 24/24 | 3.06×–3.18× | 24/24 | 0.00 / 0.00 / 2.05 |
| AccountBoxes | 256 | 1.25×–1.26× | 24/24 | 1.13×–1.19× | 24/24 | 2.81 / 1.00 / 19.75 |
| Bump | 1024 | 2.88×–2.96× | 24/24 | 2.43×–2.55× | 24/24 | 0.00 / 0.00 / 3.00 |
| NextNumber | 1024 | 3.31×–3.33× | 24/24 | 2.80×–2.85× | 24/24 | 2.00 / 0.00 / 3.00 |
| LabelEdit | 256 | 2.32×–2.35× | 24/24 | 2.03×–2.08× | 24/24 | 0.00 / 0.00 / 6.00 |
| CreateBatch | 32 | 3.53×–3.55× | 24/24 | 2.94×–3.02× | 24/24 | 2.00 / 0.00 / 6.00 |

## TodoBackend

| Workload | Upstream µs | Session µs | Session speedup | Portable µs | Portable speedup |
| --- | ---: | ---: | ---: | ---: | ---: |
| Get | 2.82 | 0.43 | 6.57× | 2.76 | 1.02× |
| Count | 11.01 | 8.35 | 1.32× | 10.91 | 1.01× |
| All | 54.88 | 40.69 | 1.34× | 54.27 | 1.01× |
| Active | 43.02 | 32.77 | 1.31× | 42.84 | 1.01× |
| Completed | 25.33 | 18.92 | 1.34× | 25.35 | 1.01× |
| Dashboard | 53.31 | 40.18 | 1.34× | 53.25 | 1.01× |
| Toggle | 19.74 | 11.42 | 1.71× | 19.72 | 1.00× |
| Lifecycle | 22.33 | 9.44 | 2.33× | 22.42 | 0.99× |

| Workload | Iterations per round | Session range | Faster | Portable range | Faster | Blood allocations per iteration U / S / P |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Get | 4096 | 6.50×–6.63× | 24/24 | 1.00×–1.03× | 22/24 | 10.25 / 1.75 / 4.50 |
| Count | 1024 | 1.30×–1.34× | 24/24 | 1.00×–1.01× | 14/24 | 30.00 / 25.00 / 28.00 |
| All | 96 | 1.33×–1.37× | 24/24 | 1.00×–1.01× | 17/24 | 565.00 / 428.00 / 561.00 |
| Active | 96 | 1.30×–1.32× | 24/24 | 1.00×–1.01× | 16/24 | 399.00 / 304.00 / 395.00 |
| Completed | 96 | 1.28×–1.35× | 24/24 | 1.00×–1.03× | 17/24 | 217.00 / 166.00 / 213.00 |
| Dashboard | 96 | 1.33×–1.35× | 24/24 | 0.98×–1.01× | 14/24 | 423.67 / 324.33 / 417.67 |
| Toggle | 256 | 1.68×–1.75× | 24/24 | 0.97×–1.00× | 8/24 | 46.00 / 28.00 / 34.00 |
| Lifecycle | 256 | 2.29×–2.40× | 24/24 | 0.97×–1.01× | 8/24 | 77.00 / 37.00 / 48.00 |
