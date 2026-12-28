# SQLite session benchmark

2 fresh release processes, 916 timed batches, 3511808 calls. [Method, paths and reproduction](../README.md)

## Median microseconds per call

| Workload | Inline SQL | Typed stmt | Manual SQL | Portable | Native stmt | Session |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Scalar | 2.78 | 2.67 | 2.72 | 2.71 | 0.12 | 0.11 |
| Lookup | 2.96 | 2.91 | 2.86 | 2.82 | 0.20 | 0.15 |
| Page32 | 13.92 | 13.81 | 13.69 | 13.36 | 8.87 | 2.64 |
| Page32 (SQL LIMIT) | 13.92 | 13.81 | 13.69 | 13.36 | 8.87 | 12.58 |
| Scan1024 | 232.22 | 231.80 | 230.25 | 214.69 | 149.38 | 67.78 |
| Update | 2.56 | 2.41 | 2.48 | 2.41 | 0.46 | 0.47 |
| Insert | 4.98 | 4.83 | 4.76 | 4.76 | 2.14 | 2.26 |

All paths execute identical SQL except the session in Page32. It stops the ordered primary-key cursor after 32 rows. Page32 (SQL LIMIT) repeats that comparison with the original statement and the same controls.

## Session throughput relative to each control

| Workload | vs inline | vs typed | vs manual | vs portable | vs native | Gain vs inline | Run medians vs inline | ≥2× vs inline |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Scalar | 24.90× | 23.98× | 24.43× | 24.42× | 1.06× | +2389.83% | 24.79× to 25.11× | 24/24 |
| Lookup | 19.45× | 18.86× | 18.67× | 18.40× | 1.33× | +1845.37% | 19.42× to 19.49× | 24/24 |
| Page32 | 5.27× | 5.22× | 5.19× | 5.04× | 3.34× | +426.90% | 5.24× to 5.27× | 28/28 |
| Page32 (SQL LIMIT) | 1.11× | 1.11× | 1.10× | 1.07× | 0.71× | +11.30% | 1.10× to 1.12× | 0/28 |
| Scan1024 | 3.42× | 3.38× | 3.41× | 3.12× | 2.18× | +241.84% | 3.30× to 3.52× | 24/24 |
| Update | 5.45× | 5.12× | 5.13× | 5.10× | 0.97× | +445.44% | 5.40× to 5.50× | 24/24 |
| Insert | 2.20× | 2.14× | 2.10× | 2.10× | 0.94× | +119.50% | 2.19× to 2.20× | 24/24 |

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
