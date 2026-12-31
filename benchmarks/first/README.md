# First execution and reuse

10 processes with 240 fresh database pairs per workload. Each cell shows median µs per call for inline SQL and the generated session, followed by median paired throughput. The counts are cumulative, including the first statement preparation. Database open, schema, fixtures, transaction setup and rollback are excluded. [Method](../README.md)

| Workload | 1 call | 4 calls | 32 calls |
| --- | ---: | ---: | ---: |
| Scalar | 5.23 / 3.40 · 1.62× | 3.15 / 1.13 · 2.98× | 2.33 / 0.30 · 7.86× |
| Lookup | 3.77 / 1.76 · 2.09× | 2.74 / 0.62 · 4.36× | 2.32 / 0.20 · 11.25× |
| Page32 | 23.99 / 13.72 · 1.81× | 13.71 / 5.34 · 2.61× | 10.26 / 2.65 · 3.84× |
| Scan1024 | 195.00 / 57.77 · 3.38× | 189.27 / 52.31 · 3.63× | 185.47 / 50.47 · 3.69× |
| Update | 10.23 / 9.29 · 1.61× | 4.80 / 3.38 · 1.93× | 3.04 / 1.50 · 2.10× |
| Insert | 15.66 / 14.13 · 1.03× | 7.23 / 5.55 · 1.19× | 4.30 / 2.58 · 1.67× |
