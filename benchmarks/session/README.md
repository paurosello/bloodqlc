# SQLite session benchmark

10 fresh release processes, 4580 timed batches, 17876992 calls. [Method, paths and reproduction](../README.md)

## Median microseconds per call

| Workload | Inline SQL | Typed stmt | Manual SQL | Portable | Native stmt | Session |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Scalar | 2.09 | 2.00 | 2.01 | 2.03 | 0.07 | 0.10 |
| Lookup | 2.24 | 2.14 | 2.10 | 2.13 | 0.10 | 0.13 |
| Page32 | 9.54 | 9.44 | 9.38 | 9.68 | 6.25 | 2.19 |
| Page32 (SQL LIMIT) | 9.54 | 9.44 | 9.38 | 9.68 | 6.25 | 8.40 |
| Scan1024 | 183.24 | 181.57 | 180.34 | 183.34 | 137.12 | 50.09 |
| Update | 1.92 | 1.81 | 1.81 | 1.84 | 0.38 | 0.44 |
| Insert | 3.79 | 3.69 | 3.63 | 3.65 | 1.90 | 2.09 |

All paths execute identical SQL except the session in Page32. It stops the ordered primary-key cursor after 32 rows. Page32 (SQL LIMIT) repeats that comparison with the original statement and the same controls.

## Session throughput relative to each control

| Workload | vs inline | vs typed | vs manual | vs portable | vs native | Gain vs inline | Run medians vs inline | ≥2× vs inline |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Scalar | 20.93× | 20.08× | 20.18× | 20.29× | 0.73× | +1992.62% | 18.75× to 21.51× | 120/120 |
| Lookup | 17.98× | 17.04× | 16.80× | 17.05× | 0.84× | +1697.62% | 15.77× to 18.41× | 120/120 |
| Page32 | 4.37× | 4.33× | 4.29× | 4.42× | 2.86× | +336.58% | 4.27× to 4.42× | 140/140 |
| Page32 (SQL LIMIT) | 1.14× | 1.12× | 1.12× | 1.15× | 0.74× | +13.52% | 1.05× to 1.16× | 0/140 |
| Scan1024 | 3.66× | 3.63× | 3.60× | 3.66× | 2.72× | +266.13% | 3.53× to 3.80× | 120/120 |
| Update | 4.39× | 4.14× | 4.15× | 4.19× | 0.86× | +339.31% | 4.29× to 4.49× | 120/120 |
| Insert | 1.81× | 1.76× | 1.73× | 1.74× | 0.91× | +81.27% | 1.67× to 1.86× | 3/120 |

Each multiple is the median of paired control time divided by session time before rounding. 2× means twice the throughput, or 50% less elapsed time per call. The last column counts individual paired batches reaching that threshold. The range uses each process's median.

## Median heap allocations per call

| Workload | Inline SQL | Typed stmt | Manual SQL | Portable | Native stmt | Session |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Scalar | 7.00 | 3.00 | 3.00 | 3.00 | 0.00 | 0.00 |
| Lookup | 12.25 | 8.25 | 6.25 | 5.50 | 2.50 | 0.75 |
| Page32 | 163.32 | 159.32 | 157.32 | 133.32 | 96.32 | 29.07 |
| Page32 (SQL LIMIT) | 163.32 | 159.32 | 157.32 | 133.32 | 96.32 | 96.32 |
| Scan1024 | 4370.00 | 4368.00 | 4366.00 | 3598.00 | 2564.00 | 774.00 |
| Update | 6.02 | 2.02 | 2.02 | 2.02 | 1.02 | 0.02 |
| Insert | 41.00 | 37.00 | 35.00 | 33.00 | 28.00 | 26.00 |

All runs include parameter binding, SQL execution, decoding into owned results, and consuming those results. Statement preparation, warmup, transaction setup and rollback are outside these timings. The in-memory, single-connection session bypasses the portable adapter's pool. No path caches result rows.
