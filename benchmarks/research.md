# What other projects optimized

The figures here describe upstream workloads. [BloodQLC's measurements](session/README.md) come from the release executable in this repository.

## Blood packages

| Source | Reported change | What we used |
| --- | --- | --- |
| [Blood SQLite #6656](https://github.com/anomalyco/blood/pull/6656) | Cached bound plans for eligible prepared queries. A repeated ordered query with a parameterized limit fell from 8.86 to 6.32 µs. | Keep one prepared statement per query and connection. Rebind every argument for every execution. |
| [Blood SQL #10071](https://github.com/anomalyco/blood/pull/10071) | Reused placeholder layouts and borrowed slices. A fake-database test with ten SQLite chunks and a tail went from 188 to 115 µs. | Pass fixed portable bindings as slices. For variable lists, compare each length and rebuild only when the shape changes. |
| [Querypad #30](https://github.com/zolting/scratch/pull/30) | Deferred projection until filtering and sorting had selected a page. An exclusion query with a 50-row limit dropped from 10,205 to 301 allocations. | Stop eligible ordered primary-key cursors at the requested page size. Preserve the general path for complex projections, joins, offsets and non-unique sorts. |
| [html.blood experiment #10](https://github.com/cjanietz/html.blood/pull/10) | Prepared a GraphQL query once per client. Its first lookup was slower, while its 32-call comparison was 17.9× faster. | Measure the first execution and subsequent calls separately. Keep the 1, 4 and 32 call measurements inclusive of preparation. |

Blood 0.0.24's [SQL query builder](https://github.com/anomalyco/blood/blob/v0.0.24/pkg/sql/query.blood#L657-L740) renders parameters and chooses a statement identifier. The [row mapper](https://github.com/anomalyco/blood/blob/v0.0.24/pkg/sql/row.blood#L83-L151) can resolve column positions once per result. The [SQLite adapter](https://github.com/anomalyco/blood/blob/v0.0.24/pkg/sql/sqlite/convert.blood#L88-L176) materializes column names and records. The [standard value converters](https://github.com/anomalyco/blood/blob/v0.0.24/pkg/sql/value.blood#L205-L228) then copy text and blob values for an owned result.

The portable generator moves these buffers into the result. The generated session bypasses the portable pool and intermediate records. It uses the [packed first-step API](https://github.com/anomalyco/blood/blob/v0.0.24/pkg/bsqlite/ffi/bind.blood#L562-L636) and [batch drain protocol](https://github.com/anomalyco/blood/blob/v0.0.24/pkg/bsqlite/drain_batch_tests.blood#L65-L159). These functions have `c_bs_` names because they also support an ABI. The generator calls their Blood implementations directly. There is no C shim, Go process or external SQLite library.

## Go sqlc and its drivers

- [sqlc's prepared queries](https://docs.sqlc.dev/en/stable/howto/prepared_query.html) reuse statements across calls and support transactions. [sqlc #4534](https://github.com/sqlc-dev/sqlc/pull/4534) also prepared the compiler's internal catalog statements and loaded the initial catalog in one transaction. Its reported 181 to 82 ms for 500 queries measured **analysis time**.
- [sqlc #1437](https://github.com/sqlc-dev/sqlc/pull/1437) added pgx batches. [sqlc's bulk insert support](https://github.com/sqlc-dev/sqlc/pull/1352) can use PostgreSQL COPY. SQLite has no such network round trip to remove. Our batch methods reuse a prepared statement in input order and leave transaction boundaries to the caller.
- The [pgx decoder experiment](https://github.com/jackc/pgx/issues/1946) reused storage, computed field mappings once and scanned into output slots. The [merged change](https://github.com/jackc/pgx/pull/1959) cached the mapping. BloodQLC generates positional decoders and checks the actual storage class, nulls and UTF-8 before returning owned fields.
- An [independent Go benchmark](https://github.com/efectn/go-orm-benchmarks/blob/66291c9549c66ccca00003b3f735ca2f45e9ca2a/results.md#L7-L38) found sqlc close to native pgx on a point read. We included both the portable SQL API and a hand-tuned prepared `bsqlite.Statement` control to distinguish driver costs from code generation.

## Choices tested here

A native prepared statement removed most of the cost on point queries. For larger results the major improvement came from reading a chunk into a bounded scratch buffer and constructing the typed output directly. The [session tests](session_tests.blood) exercise oversized cells where the engine leaves a single row live. The fallback reads that row without advancing or repeating the SQL.

On the pinned engine, [the planner](https://github.com/anomalyco/blood/blob/v0.0.24/pkg/bsqlite/sql/slots.blood#L480-L495) excludes some bounded queries from the fast cursor. Page32 therefore has two measured variants. Only the optimized variant moves the limit into the generated loop. Its next batch is capped by the number of rows still requested. The SQL-only control leaves `LIMIT 32` in place.

The insert benchmark executes the original `INSERT … RETURNING`. Reconstructing rows from input or following an insert with a separate lookup can change the result with coercion, defaults, triggers or concurrent writers. No code path memoizes returned data.
