# SQLite benchmark results

2 runs, 36 paired batches per workload and cache setting. Times are median microseconds per call. Deltas are median paired changes in elapsed time for BloodQLC. Negative means faster. The range shows the smallest and largest per-run median versus typed SQL. Allocations are median counts per call in column order. [Method and reproduction](../README.md)

## Statement cache enabled

| Workload | Typed SQL | Manual SQL | BloodQLC | vs typed | vs manual | Run range vs typed | Allocations |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Scalar | 2.74 | 2.75 | 2.73 | -0.76% | -0.80% | -1.49% to +0.67% | 3.00 / 3.00 / 3.00 |
| Lookup | 3.00 | 2.91 | 2.86 | -4.46% | -1.92% | -5.58% to -3.44% | 8.25 / 6.25 / 5.50 |
| Page32 | 14.09 | 14.01 | 13.69 | -2.79% | -2.43% | -3.11% to -2.46% | 168.32 / 166.32 / 142.32 |
| Scan1024 | 225.82 | 224.86 | 208.02 | -7.99% | -8.21% | -8.82% to -7.75% | 4368.00 / 4366.00 / 3598.00 |
| Update | 2.46 | 2.49 | 2.44 | -0.04% | -1.54% | -1.03% to +0.35% | 2.01 / 2.01 / 2.01 |
| Insert | 4.77 | 4.70 | 4.64 | -2.99% | -1.23% | -3.85% to -2.31% | 37.00 / 35.00 / 33.00 |

## Statement cache disabled

| Workload | Typed SQL | Manual SQL | BloodQLC | vs typed | vs manual | Run range vs typed | Allocations |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Scalar | 2.95 | 2.94 | 2.94 | -0.24% | +0.10% | -0.45% to -0.05% | 4.00 / 4.00 / 4.00 |
| Lookup | 3.36 | 3.25 | 3.23 | -3.57% | -0.48% | -4.51% to -2.75% | 12.25 / 10.25 / 9.50 |
| Page32 | 17.50 | 17.49 | 17.14 | -2.09% | -1.97% | -2.14% to -2.06% | 202.32 / 200.32 / 176.32 |
| Scan1024 | 229.35 | 229.61 | 209.83 | -8.45% | -8.48% | -8.88% to -8.39% | 4384.00 / 4382.00 / 3614.00 |
| Update | 4.24 | 4.24 | 4.25 | +0.28% | +0.22% | -0.04% to +0.69% | 17.00 / 17.00 / 17.00 |
| Insert | 7.60 | 7.61 | 7.52 | -1.78% | -0.92% | -1.86% to -1.68% | 54.00 / 52.00 / 50.00 |
