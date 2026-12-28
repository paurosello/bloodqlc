# SQLite benchmark results

6 runs, 108 paired batches per workload and cache setting. Times are median microseconds per call. Deltas are median paired changes in elapsed time for BloodQLC. Negative means faster. The range shows the smallest and largest per-run median versus typed SQL. Allocations are median counts per call in column order. [Method and reproduction](../README.md)

## Statement cache enabled

| Workload | Typed SQL | Manual SQL | BloodQLC | vs typed | vs manual | Run range vs typed | Allocations |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Scalar | 2.74 | 2.80 | 2.77 | +1.23% | -0.99% | +0.28% to +2.27% | 3.00 / 3.00 / 3.00 |
| Lookup | 2.95 | 2.91 | 2.90 | -1.95% | -0.30% | -2.33% to -1.31% | 8.25 / 6.25 / 5.50 |
| Page32 | 13.92 | 13.80 | 13.49 | -3.18% | -2.41% | -3.44% to -2.96% | 168.32 / 166.32 / 142.32 |
| Scan1024 | 218.76 | 218.72 | 199.49 | -8.78% | -8.79% | -8.91% to -8.72% | 4368.00 / 4366.00 / 3598.00 |
| Update | 2.40 | 2.41 | 2.41 | +0.50% | -0.18% | -0.33% to +1.13% | 2.01 / 2.01 / 2.01 |
| Insert | 4.64 | 4.59 | 4.62 | -0.59% | +0.59% | -0.99% to -0.38% | 37.00 / 35.00 / 33.00 |

## Statement cache disabled

| Workload | Typed SQL | Manual SQL | BloodQLC | vs typed | vs manual | Run range vs typed | Allocations |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Scalar | 2.95 | 3.02 | 3.00 | +1.82% | -0.69% | +0.33% to +2.71% | 4.00 / 4.00 / 4.00 |
| Lookup | 3.34 | 3.35 | 3.31 | -0.59% | -1.03% | -1.66% to +0.13% | 12.25 / 10.25 / 9.50 |
| Page32 | 17.41 | 17.31 | 17.05 | -2.25% | -1.57% | -2.74% to -1.91% | 202.32 / 200.32 / 176.32 |
| Scan1024 | 220.68 | 220.78 | 201.64 | -8.69% | -8.65% | -8.94% to -8.30% | 4384.00 / 4382.00 / 3614.00 |
| Update | 4.15 | 4.30 | 4.37 | +4.67% | +0.77% | +1.42% to +7.51% | 17.00 / 17.00 / 17.00 |
| Insert | 7.45 | 7.69 | 7.42 | -0.54% | -2.65% | -1.12% to -0.09% | 54.00 / 52.00 / 50.00 |
