# First execution and reuse

2 processes with 48 fresh database pairs per workload. Each cell shows median µs per call for inline SQL and the generated session, followed by median paired throughput. The counts are cumulative, including the first statement preparation. Database open, schema, fixtures, transaction setup and rollback are excluded. [Method](../README.md)

| Workload | 1 call | 4 calls | 32 calls |
| --- | ---: | ---: | ---: |
| Scalar | 11.85 / 6.06 · 1.72× | 5.72 / 1.83 · 2.89× | 3.45 / 0.42 · 8.36× |
| Lookup | 7.73 / 2.94 · 2.79× | 4.60 / 0.95 · 5.10× | 3.35 / 0.27 · 12.58× |
| Page32 | 37.42 / 18.46 · 2.25× | 20.89 / 6.84 · 3.27× | 15.09 / 3.22 · 4.76× |
| Scan1024 | 249.40 / 87.60 · 2.87× | 235.35 / 73.81 · 3.21× | 228.38 / 69.19 · 3.33× |
| Update | 18.52 / 14.77 · 1.05× | 8.26 / 4.95 · 1.55× | 4.74 / 2.04 · 2.45× |
| Insert | 20.88 / 17.10 · 1.18× | 9.79 / 6.47 · 1.52× | 5.79 / 2.92 · 2.01× |
