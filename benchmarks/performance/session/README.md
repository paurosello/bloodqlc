# SQLite session benchmark

2 fresh release processes, 916 timed batches, 3511808 calls. [Method, paths and reproduction](../README.md)

## Median microseconds per call

| Workload | Inline SQL | Typed stmt | Manual SQL | Portable | Native stmt | Session |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Scalar | 2.78 | 2.69 | 2.72 | 2.69 | 0.12 | 0.11 |
| Lookup | 3.00 | 2.90 | 2.86 | 2.86 | 0.21 | 0.15 |
| Page32 | 13.84 | 13.89 | 13.68 | 13.32 | 9.04 | 2.62 |
| Page32 (SQL LIMIT) | 13.84 | 13.89 | 13.68 | 13.32 | 9.04 | 10.71 |
| Scan1024 | 231.54 | 229.38 | 230.33 | 213.11 | 148.27 | 67.88 |
| Update | 2.56 | 2.42 | 2.42 | 2.43 | 0.46 | 0.44 |
| Insert | 5.01 | 4.86 | 4.75 | 4.80 | 2.15 | 2.25 |

All paths execute identical SQL except the session in Page32. It stops the ordered primary-key cursor after 32 rows. Page32 (SQL LIMIT) repeats that comparison with the original statement and the same controls.

## Session throughput relative to each control

| Workload | vs inline | vs typed | vs manual | vs portable | vs native | Gain vs inline | Run medians vs inline | ≥2× vs inline |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Scalar | 25.08× | 24.36× | 24.62× | 24.28× | 1.07× | +2408.07% | 25.08× to 25.11× | 24/24 |
| Lookup | 19.80× | 19.10× | 18.79× | 18.89× | 1.38× | +1880.01% | 19.80× to 19.80× | 24/24 |
| Page32 | 5.30× | 5.32× | 5.24× | 5.08× | 3.45× | +429.53% | 5.28× to 5.30× | 28/28 |
| Page32 (SQL LIMIT) | 1.30× | 1.30× | 1.28× | 1.25× | 0.85× | +29.87% | 1.29× to 1.30× | 0/28 |
| Scan1024 | 3.42× | 3.35× | 3.41× | 3.14× | 2.17× | +242.15% | 3.35× to 3.49× | 24/24 |
| Update | 5.79× | 5.49× | 5.51× | 5.44× | 1.04× | +478.83% | 5.78× to 5.83× | 24/24 |
| Insert | 2.23× | 2.15× | 2.12× | 2.14× | 0.96× | +122.52% | 2.21× to 2.23× | 24/24 |

Each multiple is the median of paired control time divided by session time before rounding. 2× means twice the throughput, or 50% less elapsed time per call. The last column counts individual paired batches reaching that threshold. The range uses each process's median.

## Median heap allocations per call

| Workload | Inline SQL | Typed stmt | Manual SQL | Portable | Native stmt | Session |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Scalar | 7.00 | 3.00 | 3.00 | 3.00 | 0.00 | 0.00 |
| Lookup | 12.25 | 8.25 | 6.25 | 5.50 | 2.50 | 0.75 |
| Page32 | 172.32 | 168.32 | 166.32 | 142.32 | 105.32 | 29.07 |
| Page32 (SQL LIMIT) | 172.32 | 168.32 | 166.32 | 142.32 | 105.32 | 105.32 |
| Scan1024 | 4370.00 | 4368.00 | 4366.00 | 3598.00 | 2564.00 | 779.00 |
| Update | 6.01 | 2.01 | 2.01 | 2.01 | 1.01 | 0.01 |
| Insert | 41.00 | 37.00 | 35.00 | 33.00 | 28.00 | 26.00 |

All runs include parameter binding, SQL execution, decoding into owned results, and consuming those results. Statement preparation, warmup, transaction setup and rollback are outside these timings. The in-memory, single-connection session bypasses the portable adapter's pool. No path caches result rows.
