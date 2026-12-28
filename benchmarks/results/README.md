# SQLite benchmark results

6 runs, 108 paired batches per workload and cache setting. Times are median microseconds per call. Deltas are median paired changes in elapsed time for BloodQLC. Negative means faster. The range shows the smallest and largest per-run median versus typed SQL. Allocations are median counts per call in column order. [Method and reproduction](../README.md)

## Statement cache enabled

| Workload | Typed SQL | Manual SQL | BloodQLC | vs typed | vs manual | Run range vs typed | Allocations |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Scalar | 2.28 | 2.29 | 2.31 | +1.50% | +1.08% | +0.97% to +2.10% | 3.00 / 3.00 / 4.00 |
| Lookup | 2.50 | 2.43 | 2.45 | -2.09% | +0.92% | -2.27% to -1.62% | 8.25 / 6.25 / 7.25 |
| Page32 | 12.83 | 12.59 | 12.83 | -0.02% | +1.63% | -0.71% to +0.14% | 168.32 / 166.32 / 170.32 |
| Scan1024 | 218.31 | 217.83 | 220.77 | +1.09% | +1.32% | +1.03% to +1.30% | 4368.00 / 4366.00 / 4374.00 |
| Update | 2.00 | 2.04 | 2.04 | +1.79% | -0.07% | +1.16% to +2.20% | 2.01 / 2.01 / 3.01 |
| Insert | 4.11 | 4.05 | 4.03 | -1.74% | -0.35% | -2.47% to -1.35% | 37.00 / 35.00 / 36.00 |

## Statement cache disabled

| Workload | Typed SQL | Manual SQL | BloodQLC | vs typed | vs manual | Run range vs typed | Allocations |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Scalar | 2.48 | 2.49 | 2.52 | +1.94% | +1.38% | +1.47% to +2.24% | 4.00 / 4.00 / 5.00 |
| Lookup | 2.84 | 2.77 | 2.81 | -0.98% | +1.28% | -1.70% to -0.92% | 12.25 / 10.25 / 11.25 |
| Page32 | 16.20 | 16.08 | 16.24 | +0.39% | +1.21% | -0.19% to +1.65% | 202.32 / 200.32 / 204.32 |
| Scan1024 | 221.42 | 220.83 | 223.63 | +1.03% | +1.26% | +0.89% to +1.19% | 4384.00 / 4382.00 / 4390.00 |
| Update | 3.64 | 3.67 | 3.67 | +1.13% | +0.43% | +0.19% to +1.95% | 17.00 / 17.00 / 18.00 |
| Insert | 6.67 | 6.61 | 6.61 | -0.92% | -0.20% | -1.35% to -0.67% | 54.00 / 52.00 / 53.00 |
