# SQLite session benchmark

10 fresh release processes, 4580 timed batches, 17582080 calls. [Method, paths and reproduction](../README.md)

## Median microseconds per call

| Workload | Inline SQL | Typed stmt | Manual SQL | Portable | Native stmt | Session |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Scalar | 2.78 | 2.75 | 2.75 | 2.70 | 0.12 | 0.11 |
| Lookup | 3.03 | 2.95 | 2.89 | 2.85 | 0.20 | 0.15 |
| Page32 | 14.01 | 13.81 | 13.81 | 13.57 | 8.73 | 2.60 |
| Page32 (SQL LIMIT) | 14.01 | 13.81 | 13.81 | 13.57 | 8.73 | 11.98 |
| Scan1024 | 228.30 | 234.74 | 226.53 | 208.61 | 146.49 | 67.05 |
| Update | 2.50 | 2.40 | 2.39 | 2.38 | 0.44 | 0.45 |
| Insert | 4.81 | 4.64 | 4.56 | 4.56 | 2.12 | 2.23 |

All paths execute identical SQL except the session in Page32. It stops the ordered primary-key cursor after 32 rows. Page32 (SQL LIMIT) repeats that comparison with the original statement and the same controls.

## Session throughput relative to each control

| Workload | vs inline | vs typed | vs manual | vs portable | vs native | Gain vs inline | Run medians vs inline | ≥2× vs inline |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Scalar | 25.01× | 24.66× | 24.56× | 24.22× | 1.07× | +2401.22% | 24.77× to 25.45× | 120/120 |
| Lookup | 19.71× | 19.17× | 18.85× | 18.62× | 1.33× | +1871.27% | 19.15× to 20.40× | 120/120 |
| Page32 | 5.38× | 5.30× | 5.30× | 5.20× | 3.36× | +438.39% | 5.36× to 5.43× | 140/140 |
| Page32 (SQL LIMIT) | 1.17× | 1.15× | 1.15× | 1.13× | 0.73× | +17.04% | 1.16× to 1.18× | 0/140 |
| Scan1024 | 3.35× | 3.42× | 3.33× | 3.06× | 2.15× | +234.95% | 3.27× to 3.45× | 120/120 |
| Update | 5.51× | 5.30× | 5.28× | 5.26× | 0.98× | +451.12% | 5.47× to 5.61× | 120/120 |
| Insert | 2.16× | 2.08× | 2.04× | 2.04× | 0.95× | +115.78% | 2.13× to 2.18× | 120/120 |

Each multiple is the median of paired control time divided by session time before rounding. 2× means twice the throughput, or 50% less elapsed time per call. The last column counts individual paired batches reaching that threshold. The range uses each process's median.

## Median heap allocations per call

| Workload | Inline SQL | Typed stmt | Manual SQL | Portable | Native stmt | Session |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Scalar | 7.00 | 3.00 | 3.00 | 3.00 | 0.00 | 0.00 |
| Lookup | 12.25 | 8.25 | 6.25 | 5.50 | 2.50 | 0.75 |
| Page32 | 172.32 | 168.32 | 166.32 | 142.32 | 105.32 | 29.07 |
| Page32 (SQL LIMIT) | 172.32 | 168.32 | 166.32 | 142.32 | 105.32 | 105.32 |
| Scan1024 | 4370.00 | 4368.00 | 4366.00 | 3598.00 | 2564.00 | 779.00 |
| Update | 6.01 | 2.01 | 2.01 | 2.01 | 1.01 | 1.01 |
| Insert | 41.00 | 37.00 | 35.00 | 33.00 | 28.00 | 28.00 |

All runs include parameter binding, SQL execution, decoding into owned results, and consuming those results. Statement preparation, warmup, transaction setup and rollback are outside these timings. The in-memory, single-connection session bypasses the portable adapter's pool. No path caches result rows.
