# SQLite benchmark results

6 runs, 108 paired batches per workload and cache setting. Times are median microseconds per call. Deltas are median paired changes in elapsed time for BloodQLC. Negative means faster. The range shows the smallest and largest per-run median versus typed SQL. Allocations are median counts per call in column order. [Method and reproduction](../README.md)

## Statement cache enabled

| Workload | Typed SQL | Manual SQL | BloodQLC | vs typed | vs manual | Run range vs typed | Allocations |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Scalar | 2.00 | 2.02 | 2.01 | +0.74% | +0.29% | -6.30% to +1.58% | 3.00 / 3.00 / 3.00 |
| Lookup | 2.14 | 2.10 | 2.10 | -1.11% | +0.68% | -7.88% to +0.00% | 8.25 / 6.25 / 5.50 |
| Page32 | 9.49 | 9.42 | 9.61 | +1.13% | +2.05% | -0.86% to +2.65% | 159.32 / 157.32 / 133.32 |
| Scan1024 | 181.65 | 180.33 | 183.65 | +1.04% | +1.81% | +0.43% to +3.86% | 4368.00 / 4366.00 / 3598.00 |
| Update | 1.82 | 1.82 | 1.83 | +0.39% | +0.19% | -0.14% to +2.06% | 2.02 / 2.02 / 2.02 |
| Insert | 3.67 | 3.61 | 3.64 | -1.20% | +0.54% | -1.63% to +0.22% | 37.00 / 35.00 / 33.00 |

## Statement cache disabled

| Workload | Typed SQL | Manual SQL | BloodQLC | vs typed | vs manual | Run range vs typed | Allocations |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Scalar | 2.25 | 2.26 | 2.24 | +0.51% | -0.04% | -0.62% to +1.56% | 4.00 / 4.00 / 4.00 |
| Lookup | 2.58 | 2.53 | 2.51 | -1.74% | +0.34% | -3.18% to -1.23% | 12.25 / 10.25 / 9.50 |
| Page32 | 12.04 | 11.95 | 12.22 | +1.35% | +2.12% | +1.03% to +2.44% | 186.32 / 184.32 / 160.32 |
| Scan1024 | 184.58 | 183.65 | 187.51 | +1.75% | +2.31% | +0.50% to +2.64% | 4384.00 / 4382.00 / 3614.00 |
| Update | 3.22 | 3.23 | 3.24 | +0.42% | +0.42% | -0.18% to +1.08% | 20.00 / 20.00 / 20.00 |
| Insert | 5.78 | 5.72 | 5.72 | -0.73% | +0.25% | -1.24% to -0.21% | 54.00 / 52.00 / 50.00 |
