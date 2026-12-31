# First execution and reuse

2 processes with 48 fresh database pairs per workload. Each cell shows median µs per call for inline SQL and the generated session, followed by median paired throughput. The counts are cumulative, including the first statement preparation. Database open, schema, fixtures, transaction setup and rollback are excluded. [Method](../README.md)

| Workload | 1 call | 4 calls | 32 calls |
| --- | ---: | ---: | ---: |
| Scalar | 12.67 / 6.04 · 1.87× | 5.94 / 1.86 · 3.11× | 3.45 / 0.41 · 8.54× |
| Lookup | 8.04 / 2.81 · 2.80× | 4.74 / 0.92 · 4.99× | 3.39 / 0.26 · 12.88× |
| Page32 | 38.54 / 19.40 · 2.05× | 21.06 / 7.03 · 3.16× | 15.25 / 3.21 · 4.75× |
| Scan1024 | 250.46 / 85.83 · 2.90× | 232.54 / 73.23 · 3.19× | 228.00 / 68.11 · 3.36× |
| Update | 20.83 / 15.56 · 1.48× | 8.69 / 5.21 · 2.06× | 4.74 / 2.13 · 2.51× |
| Insert | 20.58 / 19.52 · 1.22× | 9.82 / 7.09 · 1.57× | 5.71 / 2.94 · 1.99× |
