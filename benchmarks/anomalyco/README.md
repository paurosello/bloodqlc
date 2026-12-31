# Migrating AnomalyCo queries to BloodQLC

[Current Crypt results](#crypt-with-bloodqlc) · [Crypt SQL](crypt.sql) · [Raw samples](../samples.zip) · [Archived file runs](file/) · [Archived memory runs](memory/) · [TodoBackend SQL](todo.sql)

## Crypt with BloodQLC

We measured eight file-backed processes and 48 in-memory processes with Blood 0.0.28, the [locked packages](package.lock) and system SQLite 3.46.1 on Linux x86-64.

We ran [Crypt's original helpers](https://github.com/anomalyco/crypt/tree/23dbe0596fe6c0a4ee3372f19ba76a320d3a4053/libs/post) and both BloodQLC paths in the [same release executable](runner/src/crypt.blood). All three use Crypt's own system SQLite wrapper and identical synthetic fixtures on separate connections. Crypt prepares and finalizes each statement per call. The [generated session](sqlc.yaml) uses `crypt_sqlite: true` to reuse prepared statements. The portable API runs through a [benchmark adapter](runner/src/crypt_adapter.blood) with a statement cache.

The [fixture](runner/src/crypt_fixture.blood) has eight accounts, 128 mailboxes and 1,024 messages. The mail read combines revision, account address, thread existence and message ID queries. Editing a label includes the commit. Creating labels allocates a number, inserts a mailbox and updates the revision for each label. The table divides the full transaction by 32. The measurements exclude application startup, the UI and mail sync.

<!-- crypt:start -->

### On disk

| Operation | Crypt µs | Session µs | Session speedup | Session wins | Portable µs | Portable speedup |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Read mail with four queries | 13.87 | 6.64 | 2.09× | 8/8 | 7.24 | 1.91× |
| List ordered mailboxes | 9.17 | 6.32 | 1.45× | 8/8 | 7.01 | 1.31× |
| Rename a label and commit | 21.88 | 14.32 | 1.53× | 8/8 | 14.86 | 1.47× |
| Create 32 labels, per label | 12.49 | 3.17 | 3.94× | 8/8 | 3.77 | 3.31× |
| Read the revision | 3.00 | 1.46 | 2.05× | 8/8 | 1.61 | 1.87× |
| Check for an account | 2.84 | 1.51 | 1.88× | 8/8 | 1.67 | 1.71× |
| Look up an account address | 3.09 | 1.60 | 1.93× | 8/8 | 1.77 | 1.74× |
| Check for a live thread | 3.70 | 1.72 | 2.15× | 8/8 | 1.89 | 1.96× |
| Look up a message ID | 3.49 | 1.73 | 2.01× | 8/8 | 1.89 | 1.84× |
| Read a custom label name | 3.90 | 1.74 | 2.25× | 8/8 | 1.90 | 2.05× |
| Increment and read the revision | 11.60 | 7.91 | 1.47× | 8/8 | 8.10 | 1.43× |
| Allocate the next label number | 12.85 | 8.08 | 1.59× | 8/8 | 8.31 | 1.55× |

### In memory

| Operation | Crypt µs | Session µs | Session speedup | Session wins | Portable µs | Portable speedup |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Read mail with four queries | 8.27 | 1.87 | 4.41× | 48/48 | 2.48 | 3.33× |
| List ordered mailboxes | 7.70 | 5.07 | 1.52× | 48/48 | 5.67 | 1.36× |
| Rename a label and commit | 11.32 | 4.23 | 2.68× | 48/48 | 4.72 | 2.40× |
| Create 32 labels, per label | 12.02 | 2.68 | 4.49× | 48/48 | 3.25 | 3.70× |
| Read the revision | 1.66 | 0.31 | 5.37× | 48/48 | 0.44 | 3.79× |
| Check for an account | 1.55 | 0.37 | 4.24× | 48/48 | 0.50 | 3.12× |
| Look up an account address | 1.77 | 0.42 | 4.17× | 48/48 | 0.58 | 3.07× |
| Check for a live thread | 2.37 | 0.52 | 4.56× | 48/48 | 0.69 | 3.46× |
| Look up a message ID | 2.16 | 0.53 | 4.12× | 48/48 | 0.68 | 3.17× |
| Read a custom label name | 2.58 | 0.53 | 4.83× | 48/48 | 0.67 | 3.82× |
| Increment and read the revision | 4.21 | 1.18 | 3.56× | 48/48 | 1.39 | 3.03× |
| Allocate the next label number | 5.22 | 1.36 | 3.85× | 48/48 | 1.60 | 3.26× |

<!-- crypt:end -->

### Reading the results

Times are median microseconds per operation. Each process warms up, then rotates through all six execution orders and checks that every route returns matching checksums. We take each route's median across six rounds, then its median across processes. Speedup divides Crypt's median by the corresponding generated median. Wins count processes where the generated session ran faster. Disk tests use WAL and FULL synchronization. The [sync probe](probe/README.md) examines commit costs separately.

The [CSV](crypt.csv) includes both generated paths and their win counts. The [analysis](../crypt_results.py) uses all three routes from the same executable. The [session table](../engines/sessions.csv) lists each route’s median and allocation count.

### Reproduce this comparison

Run these commands from the repository root. The [full instructions](../README.md#reproduce-all-engines) cover dependencies and image versions. Docker is optional for the Crypt study.

```sh
sh benchmarks/verify.sh
sh benchmarks/reproduce.sh --sessions --full
```

The first command checks the published data offline. The second runs fresh trials and writes `crypt.csv` alongside the raw session samples. Omit `--full` for two runs per storage mode. For the [interactive chart](https://paurosello.github.io/bloodqlc/#crypt), switch between disk and memory and expand the full list of workloads.

## Archived comparison with Blood SQLite sessions

We benchmarked database code from two Blood projects. [Crypt](https://github.com/anomalyco/crypt/tree/23dbe0596fe6c0a4ee3372f19ba76a320d3a4053) is an email client. [TodoBackend](https://github.com/anomalyco/blood/blob/489df473eee788008757acdb948ff38885c13e85/bench/everyday/todobackend/main.blood) is the REST and HTMX application in Blood's everyday benchmarks. The original functions, generated session methods and portable generated functions ran together in one release executable. These are warm database operations on synthetic data. HTTP, rendering, network sync, application startup and first preparation are outside the timer.

**For Crypt, keep system SQLite for a mixed read/write workload.** The portable port with a statement cache cut the four-query read from 15.73 to 9.57 µs and the label edit from 71.24 to 59.63 µs on disk. The direct Blood SQLite session was faster on the read at 7.24 µs but took 281.11 µs for the edit. Switching database engines is a consequential part of that migration.

**For TodoBackend, use a session if the caller can own a connection.** Both upstream and generated queries use Blood SQLite. The session improved all eight median file-backed timings. Fetching one item reached 3.04× throughput, loading the dashboard reached 1.33× and the create-through-delete sequence reached 1.17×. The portable port kept the existing pool and gained less.

![Session and portable throughput relative to the upstream queries on disk and in memory](comparison.svg)

## Selected file-backed measurements

| Workload | Upstream µs | BloodQLC session µs | Session speedup | BloodQLC portable µs | Portable speedup |
| --- | ---: | ---: | ---: | ---: | ---: |
| Crypt · mail read | 15.73 | 7.24 | 2.17× | 9.57 | 1.64× |
| Crypt · ordered mailboxes | 14.39 | 14.82 | 0.97× | 12.12 | 1.19× |
| Crypt · label edit with commit | 71.24 | 281.11 | 0.25× | 59.63 | 1.18× |
| Crypt · create 32 labels, per label | 14.70 | 34.18 | 0.45× | 6.87 | 2.07× |
| TodoBackend · get | 4.53 | 1.49 | 3.04× | 4.12 | 1.10× |
| TodoBackend · dashboard | 57.60 | 43.16 | 1.33× | 55.79 | 1.03× |
| TodoBackend · toggle | 38.56 | 27.03 | 1.42× | 37.27 | 1.03× |
| TodoBackend · lifecycle | 65.10 | 55.82 | 1.17× | 63.97 | 1.02× |

Speedup is the median of matched elapsed-time ratios. It can differ from the ratio of the two individual medians. A value of 2× means twice the throughput. The session reached that mark in **6 of 20** file-backed cases. It lost on five Crypt cases, including all four writes. Check the [per-process ranges](file/README.md) before interpreting small differences. For example, the portable revision increment beat upstream in 52 of 72 rounds and its per-process medians ranged from 0.85× to 1.23×.

In memory, the same Crypt read reached 2.71× with a session and 2.74× with the portable port. The TodoBackend point read reached 7.04× with a session. The [in-memory report](memory/README.md) also shows where those gains disappeared on other queries.

## What changed

| Path | Crypt | TodoBackend |
| --- | --- | --- |
| Upstream | Original [store helpers](https://github.com/anomalyco/crypt/blob/23dbe0596fe6c0a4ee3372f19ba76a320d3a4053/libs/post/core.blood#L6-L107), [account and message lookups](https://github.com/anomalyco/crypt/blob/23dbe0596fe6c0a4ee3372f19ba76a320d3a4053/libs/post/core.blood#L215-L247) and [label functions](https://github.com/anomalyco/crypt/blob/23dbe0596fe6c0a4ee3372f19ba76a320d3a4053/libs/post/labels.blood#L70-L110). Crypt prepares, binds, steps and finalizes each statement using its system SQLite wrapper. | Original [typed database functions](https://github.com/anomalyco/blood/blob/489df473eee788008757acdb948ff38885c13e85/bench/everyday/todobackend/main.blood#L790-L844) and the SQL expressions from the patch, toggle and delete handlers. The normal Blood SQL statement cache stays enabled. |
| Session | [Generated methods](runner/src/crypt.blood) on one Blood SQLite connection. This changes engine as well as query code. | [Generated methods](runner/src/todo.blood) on the same Blood SQLite engine, with a dedicated connection. |
| Portable | [Generated functions](runner/src/crypt_portable.blood) on Crypt's unchanged SQLite wrapper via a [benchmark adapter](runner/src/crypt_adapter.blood). The adapter caches statements by ID and exact SQL and checks the selected result types. | [Generated functions](runner/src/todo_portable.blood) through the same `sql.sqlite` layer and default statement cache as upstream. |

Each path binds inputs and reads or writes the database on every call. Both generated paths use [the default optimization settings](sqlc.yaml). The only type override keeps TodoBackend's `completed` field a Blood `bool`. Missing single-row results recover the caller's original optional value or empty address. All other errors fail the run.

Crypt has no upstream `sql.Db` layer. The portable result includes the new adapter and its cache, so it measures the combined migration. The adapter only covers this workload's fixed statements, text bindings and integer/text result columns. It is benchmark code. Crypt's existing C shim and system SQLite are dependencies of its original and portable timings. BloodQLC, the generated session and the measurement and reporting code are written in Blood.

## Workloads

[Crypt's schema](https://github.com/anomalyco/crypt/blob/23dbe0596fe6c0a4ee3372f19ba76a320d3a4053/libs/post/schema.blood#L16-L99) supplies five tables, their indexes and the [schema 2 messages migration](https://github.com/anomalyco/crypt/blob/23dbe0596fe6c0a4ee3372f19ba76a320d3a4053/libs/post/schema.blood#L315-L317). The [fixture](runner/src/crypt_fixture.blood) creates 8 accounts, 128 mailboxes, 512 active conversations, 8 empty conversations and 1,024 messages. It cycles through 1,024 deterministic inputs, including missing accounts, missing messages and empty threads.

- `Revision`, `AccountExists`, `AccountAddress`, `ThreadExists`, `MessageRid`, `CustomName` and `AccountBoxes` call the corresponding upstream helpers. The last query returns ordered mailbox IDs, names and roles.
- `Bump` increments and rereads the revision. `NextNumber` upserts and rereads a label counter. Each runs in autocommit mode to expose the cost of an individual write.
- `MailRead` combines four real queries for revision, address, live thread and message ID. `LabelEdit` renames a custom label, reads it back and bumps the revision inside one committed transaction.
- `CreateBatch` allocates a number, inserts a mailbox and bumps the revision for each of 32 labels within a single timed transaction. Verification and removal of the new labels happen after timing. These combined cases are synthetic sequences of upstream calls. They omit the full UI command, validation and undo log.

TodoBackend starts with 128 items, 42 completed, non-ASCII titles and repeated sort keys. Each path constructs the same `Todo` values and URLs. The original [schema](https://github.com/anomalyco/blood/blob/489df473eee788008757acdb948ff38885c13e85/bench/everyday/todobackend/main.blood#L5) and query text are preserved.

- `Get` mixes seven existing IDs with one miss. `Count` counts active tasks. `All`, `Active` and `Completed` read the three ordered lists.
- `Dashboard` runs the [HTMX list and count](https://github.com/anomalyco/blood/blob/489df473eee788008757acdb948ff38885c13e85/bench/everyday/todobackend/main.blood#L869-L883) and cycles through all three filters. `Toggle` follows the [get, update and count](https://github.com/anomalyco/blood/blob/489df473eee788008757acdb948ff38885c13e85/bench/everyday/todobackend/main.blood#L946-L959) sequence. Two full passes per round restore all flags.
- `Lifecycle` composes create with `RETURNING`, get, patch, get and delete. Each write commits independently.

## Archived measurement and validation

The archived runs used macOS 26.6.2 arm64, Blood 0.0.24 and system SQLite 3.51.0. Every path owns a fresh database. File runs use real temporary database files. We requested WAL with `synchronous=FULL` for Crypt, following [its connection setup](https://github.com/anomalyco/crypt/blob/23dbe0596fe6c0a4ee3372f19ba76a320d3a4053/libs/sqlite/db.blood#L125-L148), and WAL with `synchronous=NORMAL` for TodoBackend, following [the Blood adapter](https://github.com/anomalyco/blood/blob/v0.0.24/pkg/sql/sqlite/layer.blood#L95-L107). The direct session receives the matching pragmas before timing. These are single-client measurements. Filesystem caches, sync implementations and checkpoint timing can affect write latency.

The [runner](runner/src/main.blood) verifies full values, order, missing rows, updates and rollback behavior. It then warms each case and [rotates through all six orders](runner/src/routes.blood) of upstream, session and portable in every process. Alternate processes reverse project and workload order. Each timed loop includes binding, database work, conversion, application values and identical checksum consumption. The CSV records each elapsed interval, Blood heap allocation count, iteration count and three checksums. Native SQLite allocations are outside the Blood counters.

The [Blood report](../anomalyco_report.blood) checks result agreement both within a round and across process orders. It also checks for duplicate inputs, complete workload coverage and all six permutations. Across 12 fresh processes per storage mode, **2,880 matched rounds** passed for **14,247,360 timed iterations**. Iterations can include several SQL statements. No aggregate speedup is implied by these counts.

## Reproduce

From the repository root with Blood 0.0.28, Git, curl, a C compiler and system SQLite development files available, run the following.

```sh
blood build -o ./bloodqlc
cd benchmarks/anomalyco
./prepare.sh
../../bloodqlc generate
blood check
blood test
blood lint
./measure.sh
```

[Preparation](prepare.sh) fetches only the pinned GitHub files from [Crypt at 23dbe059](https://github.com/anomalyco/crypt/tree/23dbe0596fe6c0a4ee3372f19ba76a320d3a4053) and [Blood at 489df473](https://github.com/anomalyco/blood/tree/489df473eee788008757acdb948ff38885c13e85/bench/everyday/todobackend). It checks [Git blob IDs](sources.lock) before extracting the original declarations, query bodies and DDL. It also verifies the annotated SQL, normalizing TodoBackend's interpolated placeholders to `?`. The original files remain local. To stage offline, use `./prepare.sh /absolute/path/to/crypt /absolute/path/to/blood` with those revisions and a populated Blood package cache.

[Measurement](measure.sh) builds the release executable and writes fresh results under `local/file` and `local/memory`. For a quick check, run `./study --smoke` or `./study --files --smoke` after building. To recheck the archived CSVs alone, use the commands below from `benchmarks`. They require only the normal Blood dependencies.

```sh
mkdir -p local
blood run compare.report.main -- --anomalyco anomalyco/file/run*.csv
blood run compare.report.main -- --anomalyco anomalyco/memory/run*.csv
blood run compare.report.main -- --anomalyco-chart anomalyco/file/run*.csv anomalyco/memory/run*.csv >local/comparison.svg
```
