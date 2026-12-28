# First execution and reuse

10 processes with 240 fresh database pairs per workload. Each cell shows median µs per call for inline SQL and the generated session, followed by median paired throughput. The counts are cumulative, including the first statement preparation. Database open, schema, fixtures, transaction setup and rollback are excluded. [Method](../README.md)

| Workload | 1 call | 4 calls | 32 calls |
| --- | ---: | ---: | ---: |
| Scalar | 9.23 / 4.27 · 2.14× | 4.92 / 1.34 · 3.80× | 3.16 / 0.34 · 9.37× |
| Lookup | 6.56 / 2.21 · 2.97× | 4.18 / 0.76 · 5.63× | 3.18 / 0.25 · 12.85× |
| Page32 | 26.29 / 11.48 · 2.29× | 17.69 / 5.00 · 3.55× | 14.42 / 2.94 · 4.91× |
| Scan1024 | 229.06 / 76.33 · 3.03× | 221.61 / 69.32 · 3.21× | 218.98 / 67.11 · 3.27× |
| Update | 10.83 / 8.21 · 1.37× | 5.61 / 2.98 · 2.00× | 4.12 / 1.62 · 2.61× |
| Insert | 14.27 / 11.63 · 1.29× | 7.79 / 4.82 · 1.64× | 5.34 / 2.64 · 2.03× |
