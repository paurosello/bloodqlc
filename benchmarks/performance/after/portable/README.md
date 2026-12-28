# SQLite benchmark results

2 runs, 36 paired batches per workload and cache setting. Times are median microseconds per call. Deltas are median paired changes in elapsed time for BloodQLC. Negative means faster. The range shows the smallest and largest per-run median versus typed SQL. Allocations are median counts per call in column order. [Method and reproduction](../README.md)

## Statement cache enabled

| Workload | Typed SQL | Manual SQL | BloodQLC | vs typed | vs manual | Run range vs typed | Allocations |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Scalar | 2.77 | 2.74 | 2.71 | -2.26% | -1.23% | -2.55% to -2.01% | 3.00 / 3.00 / 3.00 |
| Lookup | 2.97 | 2.90 | 2.89 | -2.63% | +0.21% | -3.01% to -2.12% | 8.25 / 6.25 / 5.50 |
| Page32 | 13.96 | 13.95 | 13.57 | -2.58% | -2.77% | -2.78% to -2.22% | 168.32 / 166.32 / 142.32 |
| Scan1024 | 225.94 | 226.52 | 207.85 | -8.00% | -8.39% | -8.32% to -7.91% | 4368.00 / 4366.00 / 3598.00 |
| Update | 2.41 | 2.47 | 2.47 | +3.13% | +0.61% | +1.70% to +3.57% | 2.01 / 2.01 / 2.01 |
| Insert | 4.79 | 4.72 | 4.64 | -2.67% | -1.22% | -2.69% to -2.50% | 37.00 / 35.00 / 33.00 |

## Statement cache disabled

| Workload | Typed SQL | Manual SQL | BloodQLC | vs typed | vs manual | Run range vs typed | Allocations |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Scalar | 2.98 | 2.95 | 2.94 | -0.97% | -0.11% | -2.15% to -0.13% | 4.00 / 4.00 / 4.00 |
| Lookup | 3.36 | 3.29 | 3.29 | -2.54% | +0.11% | -2.69% to -2.19% | 12.25 / 10.25 / 9.50 |
| Page32 | 17.78 | 17.83 | 17.51 | -1.43% | -1.64% | -2.01% to -1.30% | 202.32 / 200.32 / 176.32 |
| Scan1024 | 228.35 | 229.27 | 210.56 | -7.87% | -8.14% | -8.05% to -7.71% | 4384.00 / 4382.00 / 3614.00 |
| Update | 4.25 | 4.20 | 4.22 | -1.03% | +0.58% | -1.96% to +0.66% | 17.00 / 17.00 / 17.00 |
| Insert | 7.62 | 7.51 | 7.53 | -1.68% | -0.19% | -1.83% to -0.90% | 54.00 / 52.00 / 50.00 |
