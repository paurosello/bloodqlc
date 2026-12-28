# In-memory AnomalyCo benchmarks

12 release processes, 72 matched rounds per workload, 7388928 timed workload iterations across the three paths. All 1440 triples matched. [Method and reproduction](../README.md)

Times are median microseconds per iteration. Speedups are medians of the upstream time divided by the generated time within each round. Below 1× means slower. Ranges span the per-process median speedups. **Faster** counts the rounds that beat upstream. Allocations cover the Blood heap only and exclude native SQLite allocations.

**U** runs upstream code. **S** runs a generated session on Blood SQLite. **P** runs the generated portable functions on the upstream engine. CreateBatch includes one transaction per 32 labels and reports time per label.

## Crypt

| Workload | Upstream µs | Session µs | Session speedup | Portable µs | Portable speedup |
| --- | ---: | ---: | ---: | ---: | ---: |
| MailRead | 7.16 | 2.64 | 2.71× | 2.62 | 2.74× |
| Revision | 1.34 | 0.36 | 3.72× | 0.48 | 2.79× |
| AccountExists | 1.21 | 0.45 | 2.67× | 0.54 | 2.23× |
| AccountAddress | 1.52 | 0.19 | 7.92× | 0.60 | 2.51× |
| ThreadExists | 1.99 | 0.92 | 2.16× | 0.74 | 2.69× |
| MessageRid | 1.97 | 1.06 | 1.86× | 0.74 | 2.66× |
| CustomName | 2.20 | 1.19 | 1.85× | 0.69 | 3.19× |
| AccountBoxes | 11.49 | 13.04 | 0.88× | 9.76 | 1.18× |
| Bump | 3.49 | 4.49 | 0.79× | 1.38 | 2.53× |
| NextNumber | 4.30 | 2.82 | 1.53× | 1.51 | 2.85× |
| LabelEdit | 9.97 | 15.28 | 0.65× | 4.81 | 2.07× |
| CreateBatch | 10.46 | 10.51 | 0.99× | 3.54 | 2.96× |

| Workload | Iterations per round | Session range | Faster | Portable range | Faster | Blood allocations per iteration U / S / P |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| MailRead | 1024 | 2.65×–2.74× | 72/72 | 2.67×–2.78× | 72/72 | 3.00 / 5.00 / 11.38 |
| Revision | 4096 | 3.60×–3.77× | 72/72 | 2.72×–2.82× | 72/72 | 0.00 / 0.00 / 3.00 |
| AccountExists | 4096 | 2.63×–2.71× | 72/72 | 2.21×–2.27× | 72/72 | 1.00 / 1.00 / 2.88 |
| AccountAddress | 4096 | 7.85×–8.08× | 72/72 | 2.47×–2.54× | 72/72 | 1.00 / 1.00 / 2.88 |
| ThreadExists | 4096 | 2.14×–2.18× | 72/72 | 2.66×–2.72× | 72/72 | 1.00 / 2.00 / 2.75 |
| MessageRid | 4096 | 1.83×–1.87× | 72/72 | 2.61×–2.69× | 72/72 | 1.00 / 2.00 / 2.75 |
| CustomName | 4096 | 1.82×–1.88× | 72/72 | 3.14×–3.20× | 72/72 | 0.00 / 5.05 / 2.05 |
| AccountBoxes | 256 | 0.87×–0.94× | 0/72 | 1.16×–1.21× | 72/72 | 2.81 / 113.94 / 19.75 |
| Bump | 1024 | 0.76×–0.84× | 0/72 | 2.51×–2.56× | 72/72 | 0.00 / 23.00 / 3.00 |
| NextNumber | 1024 | 1.50×–1.60× | 72/72 | 2.80×–2.91× | 72/72 | 2.00 / 4.00 / 3.00 |
| LabelEdit | 256 | 0.65×–0.66× | 0/72 | 2.05×–2.09× | 72/72 | 0.00 / 84.38 / 6.00 |
| CreateBatch | 32 | 0.97×–1.02× | 26/72 | 2.93×–3.02× | 72/72 | 2.00 / 46.03 / 6.00 |

## TodoBackend

| Workload | Upstream µs | Session µs | Session speedup | Portable µs | Portable speedup |
| --- | ---: | ---: | ---: | ---: | ---: |
| Get | 3.00 | 0.43 | 7.04× | 2.81 | 1.07× |
| Count | 11.08 | 8.34 | 1.33× | 10.87 | 1.02× |
| All | 52.93 | 40.02 | 1.32× | 52.69 | 1.00× |
| Active | 41.77 | 31.91 | 1.31× | 41.44 | 1.01× |
| Completed | 25.05 | 18.81 | 1.33× | 24.72 | 1.01× |
| Dashboard | 52.50 | 39.50 | 1.33× | 51.85 | 1.01× |
| Toggle | 19.50 | 11.30 | 1.72× | 18.88 | 1.03× |
| Lifecycle | 22.09 | 9.51 | 2.32× | 21.12 | 1.04× |

| Workload | Iterations per round | Session range | Faster | Portable range | Faster | Blood allocations per iteration U / S / P |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Get | 4096 | 6.86×–7.23× | 72/72 | 1.04×–1.09× | 71/72 | 10.25 / 1.75 / 4.50 |
| Count | 1024 | 1.30×–1.34× | 72/72 | 1.01×–1.03× | 65/72 | 30.00 / 25.00 / 28.00 |
| All | 96 | 1.30×–1.33× | 72/72 | 0.99×–1.02× | 50/72 | 565.00 / 428.00 / 561.00 |
| Active | 96 | 1.29×–1.32× | 72/72 | 1.00×–1.02× | 58/72 | 399.00 / 304.00 / 395.00 |
| Completed | 96 | 1.31×–1.35× | 72/72 | 1.00×–1.02× | 58/72 | 217.00 / 166.00 / 213.00 |
| Dashboard | 96 | 1.31×–1.36× | 72/72 | 0.99×–1.02× | 57/72 | 423.67 / 324.33 / 417.67 |
| Toggle | 256 | 1.69×–1.75× | 72/72 | 1.02×–1.04× | 71/72 | 46.00 / 28.00 / 34.00 |
| Lifecycle | 256 | 2.28×–2.35× | 72/72 | 1.03×–1.07× | 70/72 | 77.00 / 39.00 / 48.00 |
