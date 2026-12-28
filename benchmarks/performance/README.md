# SQLite performance before and after

[File-backed applications](#file-backed-applications) · [In-memory applications](#in-memory-applications) · [Warm Authors](#warm-authors) · [First use](#authors-including-preparation) · [Portable Authors](#portable-authors)

## Findings

The generated session beat upstream on **20 of 20 file-backed cases** and **20 of 20 in-memory cases** by median paired throughput. The baseline won 15 and 16 respectively. All 1,920 application triples matched across the two builds. These counts compare each session to its own upstream control. They do not imply that every new time beat its previous value.

- Crypt’s four file-backed writes ran 4.56× to 6.63× faster in the new session. The ordered mailbox read went from 15.00 to 11.67 µs. The four-query mail read rose from 7.24 to 9.01 µs, still 1.75× upstream throughput. Choosing one engine for the connection keeps reads and writes in the same transaction. The old Blood SQLite path was faster for six individual file-backed point reads.
- Warm Authors updates moved from 1.01 to 0.01 heap allocations per call and edged past the native control. Inserts fell from 28 to 26 allocations but still reached only 0.957× native throughput. They must finish the RETURNING statement and validate and own the returned values. The probe does not isolate the remaining small gap.
- The SQL LIMIT control improved by 17% in throughput but still trailed native. The default streamed page reached 3.45× native throughput. All six default warm cases beat inline SQL by at least 2.22×. First-use sessions beat inline SQL at all 18 workload and reuse combinations, although some first calls took longer than in the previous build.
- The portable path is optional. Its cached Authors update was 3% behind typed SQL. Several other portable comparisons were within 1% of their controls. The direct session remains the default. No workload-specific engine switching or changes to commit frequency were used.

## Why the disk writes were slow

Crypt originally moved from the system SQLite wrapper to Blood SQLite when using generated sessions. Both connections requested WAL and `synchronous=FULL`. They used different operating system calls to synchronize the log on this Apple Silicon Mac. In the [baseline trace](before-sync.csv), the Blood SQLite session made 532 ordinary WAL barrier calls with a median of 259.44 µs. Upstream made 532 ordinary `fsync` calls at 33.21 µs. The [updated session trace](after-sync.csv) recorded 532 ordinary `fsync` calls at 26.38 µs alongside upstream at 26.98 µs. Counts include setup and cleanup.

| Workload | Share of timed session work in sync calls before | After |
| --- | ---: | ---: |
| Revision increment | 86.9% | 56.8% |
| Label counter | 81.0% | 56.3% |
| Label edit | 70.8% | 46.6% |
| Create 32 labels | 71.8% | 47.3% |

The batch share includes checkpoint syncs. Four additional `F_FULLFSYNC` calls in one baseline round account for much of the batch cost. These percentages summarize one instrumented process per version. Replay either trace with `python3 ../anomalyco/probe/report.py before-sync.csv` from this directory. See the [probe notes](../anomalyco/probe/README.md) for attribution limits. The throughput tables below exclude instrumentation.

Crypt now uses generated prepared statements on its original system SQLite wrapper. This preserves its transaction boundaries and connection policy, including FULL synchronization. It changes the sync primitive relative to the old session. The two engines may provide different power-loss behavior. This change bypasses Blood SQLite’s barrier cost for Crypt. Other Blood SQLite clients still use that engine’s sync implementation.

## What changed in generation

- SQLite emits a dedicated session alone by default. Callers using free functions must opt in with `emit_portable: true`. The two benchmark packages enable these functions so the controls still run. The default engine for standalone projects and TodoBackend remains Blood SQLite.
- Fixed statements reuse at most two small text or blob bindings. Each execution binds every parameter again. Large, dynamic and wider bindings are cleared, as are partial bindings on failure.
- Ordered pages bound the stack buffers to the page size. Cursors stop requesting batch drains when the plan signals it cannot drain. The explicit SQL LIMIT control measures the extra engine work when streaming is disabled.
- Portable numeric scalar reads borrow the first record. Common integer and text bindings use direct constructors. Portable calls still pay for the generic adapter and record conversion.

## Reading the results

The [application harness](../anomalyco/README.md) ran four fresh release processes per build and storage mode, with six balanced route orders per process. The [Authors harness](../README.md) ran two fresh processes per build for each of warm, first use and portable. Forward and reverse orders were balanced. All timed processes ran sequentially, with build order reversed between pairs. Both versions used Blood 0.0.24 and the same locked packages on this Mac. The before executables were built from the unmodified workspace. The reports use the same SQL, fixtures, transaction boundaries and checksums. The older tables elsewhere in this repository are historical measurements.

Times are medians in µs per call, or per label for CreateBatch. The main columns compare generated sessions except in the portable section. **Before / after** divides the two elapsed medians. **B → A** gives before and after values. Each comparison against a control uses the median of within-round throughput ratios. Above 1× means the generated path won. Small differences can reverse between processes, particularly for writes. Compare the upstream columns to gauge machine variability. Raw samples are in [before](before/) and [after](after/).

## File-backed applications

| Workload | Before µs | After µs | Before / after | vs upstream B → A | Portable µs B → A | Portable vs upstream B → A | Upstream µs B → A |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Crypt Revision | 1.385 | 1.910 | 0.73× | 2.310× → 1.704× | 1.99 → 2.04 | 1.608× → 1.593× | 3.20 → 3.24 |
| Crypt AccountExists | 1.509 | 1.968 | 0.77× | 2.052× → 1.572× | 2.10 → 2.09 | 1.477× → 1.478× | 3.08 → 3.09 |
| Crypt AccountAddress | 1.337 | 2.078 | 0.64× | 2.561× → 1.664× | 2.15 → 2.20 | 1.595× → 1.558× | 3.46 → 3.46 |
| Crypt ThreadExists | 1.980 | 2.437 | 0.81× | 2.149× → 1.738× | 2.62 → 2.65 | 1.618× → 1.613× | 4.25 → 4.24 |
| Crypt MessageRid | 2.167 | 2.450 | 0.88× | 1.979× → 1.740× | 2.66 → 2.64 | 1.611× → 1.604× | 4.27 → 4.25 |
| Crypt CustomName | 2.328 | 2.452 | 0.95× | 1.975× → 1.831× | 2.67 → 2.66 | 1.703× → 1.695× | 4.57 → 4.50 |
| Crypt AccountBoxes | 15.003 | 11.668 | 1.29× | 0.995× → 1.246× | 12.35 → 12.56 | 1.208× → 1.172× | 14.94 → 14.64 |
| Crypt Bump | 308.982 | 46.636 | 6.63× | 0.183× → 1.104× | 52.45 → 45.45 | 1.076× → 1.171× | 55.22 → 52.83 |
| Crypt NextNumber | 292.990 | 45.208 | 6.48× | 0.201× → 1.180× | 52.54 → 44.06 | 1.095× → 1.167× | 55.96 → 53.98 |
| Crypt LabelEdit | 286.407 | 62.872 | 4.56× | 0.263× → 1.181× | 65.72 → 62.65 | 1.128× → 1.135× | 73.23 → 73.51 |
| Crypt MailRead | 7.242 | 9.011 | 0.80× | 2.188× → 1.751× | 9.61 → 9.67 | 1.643× → 1.637× | 15.75 → 15.74 |
| Crypt CreateBatch | 31.959 | 5.538 | 5.77× | 0.500× → 2.423× | 7.11 → 6.14 | 2.076× → 2.240× | 15.19 → 13.64 |
| TodoBackend Get | 1.475 | 1.500 | 0.98× | 2.959× → 2.882× | 4.11 → 4.13 | 1.056× → 1.048× | 4.34 → 4.31 |
| TodoBackend Count | 10.129 | 10.147 | 1.00× | 1.310× → 1.314× | 12.97 → 13.10 | 1.019× → 1.019× | 13.30 → 13.35 |
| TodoBackend All | 42.935 | 43.073 | 1.00× | 1.311× → 1.336× | 55.96 → 55.96 | 1.009× → 1.029× | 56.13 → 57.52 |
| TodoBackend Active | 34.103 | 34.199 | 1.00× | 1.312× → 1.345× | 44.91 → 44.50 | 1.004× → 1.038× | 44.92 → 45.86 |
| TodoBackend Completed | 20.640 | 20.626 | 1.00× | 1.319× → 1.342× | 26.75 → 27.22 | 1.021× → 1.028× | 27.26 → 27.77 |
| TodoBackend Toggle | 27.253 | 27.571 | 0.99× | 1.443× → 1.417× | 38.46 → 37.96 | 1.024× → 1.018× | 39.58 → 38.89 |
| TodoBackend Lifecycle | 54.989 | 55.891 | 0.98× | 1.184× → 1.192× | 63.24 → 63.94 | 1.033× → 1.045× | 65.20 → 66.32 |
| TodoBackend Dashboard | 44.118 | 44.228 | 1.00× | 1.309× → 1.317× | 57.50 → 58.09 | 1.010× → 1.008× | 57.73 → 58.37 |

## In-memory applications

| Workload | Before µs | After µs | Before / after | vs upstream B → A | Portable µs B → A | Portable vs upstream B → A | Upstream µs B → A |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Crypt Revision | 0.360 | 0.375 | 0.96× | 3.711× → 3.595× | 0.48 → 0.48 | 2.775× → 2.808× | 1.34 → 1.36 |
| Crypt AccountExists | 0.460 | 0.426 | 1.08× | 2.662× → 2.883× | 0.54 → 0.55 | 2.252× → 2.258× | 1.23 → 1.22 |
| Crypt AccountAddress | 0.195 | 0.486 | 0.40× | 7.950× → 3.140× | 0.61 → 0.61 | 2.518× → 2.496× | 1.53 → 1.52 |
| Crypt ThreadExists | 0.931 | 0.604 | 1.54× | 2.175× → 3.352× | 0.75 → 0.76 | 2.680× → 2.682× | 2.02 → 2.03 |
| Crypt MessageRid | 1.072 | 0.619 | 1.73× | 1.855× → 3.194× | 0.76 → 0.76 | 2.635× → 2.592× | 1.98 → 1.97 |
| Crypt CustomName | 1.228 | 0.560 | 2.19× | 1.822× → 3.980× | 0.71 → 0.72 | 3.158× → 3.110× | 2.24 → 2.23 |
| Crypt AccountBoxes | 13.170 | 9.501 | 1.39× | 0.880× → 1.248× | 9.93 → 10.31 | 1.179× → 1.153× | 11.61 → 11.76 |
| Crypt Bump | 4.484 | 1.199 | 3.74× | 0.792× → 2.924× | 1.41 → 1.42 | 2.534× → 2.501× | 3.57 → 3.53 |
| Crypt NextNumber | 2.810 | 1.311 | 2.14× | 1.519× → 3.326× | 1.52 → 1.55 | 2.849× → 2.841× | 4.37 → 4.39 |
| Crypt LabelEdit | 15.514 | 4.269 | 3.63× | 0.647× → 2.331× | 4.82 → 4.92 | 2.064× → 2.055× | 9.98 → 10.07 |
| Crypt MailRead | 2.594 | 2.135 | 1.22× | 2.730× → 3.377× | 2.60 → 2.65 | 2.735× → 2.694× | 7.12 → 7.19 |
| Crypt CreateBatch | 10.562 | 2.937 | 3.60× | 0.995× → 3.530× | 3.59 → 3.45 | 2.906× → 3.008× | 10.33 → 10.27 |
| TodoBackend Get | 0.425 | 0.427 | 0.99× | 7.075× → 6.571× | 2.80 → 2.76 | 1.079× → 1.024× | 3.00 → 2.82 |
| TodoBackend Count | 8.437 | 8.354 | 1.01× | 1.322× → 1.319× | 11.02 → 10.91 | 1.013× → 1.005× | 11.16 → 11.01 |
| TodoBackend All | 40.414 | 40.686 | 0.99× | 1.340× → 1.338× | 53.48 → 54.27 | 1.005× → 1.011× | 54.04 → 54.88 |
| TodoBackend Active | 32.333 | 32.767 | 0.99× | 1.310× → 1.309× | 42.38 → 42.84 | 1.001× → 1.008× | 42.14 → 43.02 |
| TodoBackend Completed | 19.117 | 18.916 | 1.01× | 1.315× → 1.343× | 25.27 → 25.35 | 1.017× → 1.009× | 25.39 → 25.33 |
| TodoBackend Toggle | 11.449 | 11.421 | 1.00× | 1.712× → 1.713× | 18.91 → 19.72 | 1.039× → 0.995× | 19.60 → 19.74 |
| TodoBackend Lifecycle | 9.455 | 9.443 | 1.00× | 2.356× → 2.331× | 21.13 → 22.42 | 1.054× → 0.991× | 22.29 → 22.33 |
| TodoBackend Dashboard | 40.529 | 40.181 | 1.01× | 1.320× → 1.339× | 53.26 → 53.25 | 0.997× → 1.005× | 53.27 → 53.31 |

## Warm Authors

| Workload | Before µs | After µs | Before / after | vs native B → A | vs inline B → A |
| --- | ---: | ---: | ---: | ---: | ---: |
| Scalar | 0.110 | 0.110 | 1.00× | 1.065× → 1.075× | 24.898× → 25.081× |
| Lookup | 0.153 | 0.151 | 1.01× | 1.335× → 1.381× | 19.454× → 19.800× |
| Page32 | 2.645 | 2.623 | 1.01× | 3.340× → 3.454× | 5.269× → 5.295× |
| Page32 (SQL LIMIT) | 12.583 | 10.712 | 1.17× | 0.708× → 0.848× | 1.113× → 1.299× |
| Scan1024 | 67.783 | 67.876 | 1.00× | 2.184× → 2.174× | 3.418× → 3.421× |
| Update | 0.471 | 0.441 | 1.07× | 0.971× → 1.042× | 5.454× → 5.788× |
| Insert | 2.265 | 2.254 | 1.00× | 0.939× → 0.957× | 2.195× → 2.225× |

## Authors including preparation

| Workload | Before µs | After µs | Before / after | vs inline B → A |
| --- | ---: | ---: | ---: | ---: |
| Scalar × 1 | 6.063 | 6.041 | 1.00× | 1.724× → 1.866× |
| Scalar × 4 | 1.828 | 1.859 | 0.98× | 2.892× → 3.106× |
| Scalar × 32 | 0.416 | 0.407 | 1.02× | 8.361× → 8.544× |
| Lookup × 1 | 2.938 | 2.813 | 1.04× | 2.786× → 2.804× |
| Lookup × 4 | 0.948 | 0.917 | 1.03× | 5.104× → 4.994× |
| Lookup × 32 | 0.271 | 0.264 | 1.03× | 12.576× → 12.877× |
| Page32 × 1 | 18.458 | 19.395 | 0.95× | 2.251× → 2.047× |
| Page32 × 4 | 6.838 | 7.031 | 0.97× | 3.271× → 3.159× |
| Page32 × 32 | 3.224 | 3.205 | 1.01× | 4.757× → 4.748× |
| Scan1024 × 1 | 87.605 | 85.834 | 1.02× | 2.872× → 2.895× |
| Scan1024 × 4 | 73.807 | 73.229 | 1.01× | 3.207× → 3.195× |
| Scan1024 × 32 | 69.187 | 68.105 | 1.02× | 3.332× → 3.359× |
| Update × 1 | 14.771 | 15.562 | 0.95× | 1.045× → 1.481× |
| Update × 4 | 4.953 | 5.213 | 0.95× | 1.549× → 2.061× |
| Update × 32 | 2.036 | 2.130 | 0.96× | 2.449× → 2.512× |
| Insert × 1 | 17.104 | 19.520 | 0.88× | 1.175× → 1.217× |
| Insert × 4 | 6.474 | 7.094 | 0.91× | 1.518× → 1.570× |
| Insert × 32 | 2.916 | 2.941 | 0.99× | 2.013× → 1.995× |

## Portable Authors

| Workload | Before µs | After µs | Before / after | vs typed B → A | vs manual B → A |
| --- | ---: | ---: | ---: | ---: | ---: |
| Scalar (cached) | 2.731 | 2.709 | 1.01× | 1.008× → 1.023× | 1.008× → 1.012× |
| Lookup (cached) | 2.856 | 2.895 | 0.99× | 1.047× → 1.027× | 1.020× → 0.998× |
| Page32 (cached) | 13.693 | 13.565 | 1.01× | 1.029× → 1.027× | 1.025× → 1.029× |
| Scan1024 (cached) | 208.021 | 207.845 | 1.00× | 1.087× → 1.087× | 1.089× → 1.092× |
| Update (cached) | 2.439 | 2.473 | 0.99× | 1.000× → 0.970× | 1.016× → 0.994× |
| Insert (cached) | 4.639 | 4.639 | 1.00× | 1.031× → 1.027× | 1.012× → 1.012× |
| Scalar (uncached) | 2.944 | 2.942 | 1.00× | 1.002× → 1.010× | 0.999× → 1.001× |
| Lookup (uncached) | 3.228 | 3.293 | 0.98× | 1.037× → 1.026× | 1.005× → 0.999× |
| Page32 (uncached) | 17.137 | 17.512 | 0.98× | 1.021× → 1.014× | 1.020× → 1.017× |
| Scan1024 (uncached) | 209.833 | 210.563 | 1.00× | 1.092× → 1.085× | 1.093× → 1.089× |
| Update (uncached) | 4.248 | 4.221 | 1.01× | 0.997× → 1.010× | 0.998× → 0.994× |
| Insert (uncached) | 7.521 | 7.533 | 1.00× | 1.018× → 1.017× | 1.009× → 1.002× |
