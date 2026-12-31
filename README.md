# bloodqlc

[![bloodqlc — Write SQL. Get typed Blood.](site/banner.jpg)](https://paurosello.github.io/bloodqlc/bloodqlc.mp4)

[Website](https://paurosello.github.io/bloodqlc/) · [Agent quickstart](#use-the-agent-skill) · [SQLite example](#run-the-sqlite-example) · [Watch the 16-second film](https://paurosello.github.io/bloodqlc/bloodqlc.mp4) · [Commands](#commands) · [Migrations](#migrations) · [Benchmarks](#benchmarks) · [Crypt](#crypt-with-bloodqlc)

**Write SQL. Get typed Blood.**

Give a query a name.

```sql
-- name: GetAuthor :one
SELECT * FROM authors WHERE id = ?;
```

Run `bloodqlc generate` yourself or ask your agent to use the [bloodqlc skill](#use-the-agent-skill). Call the result on an open [SQLite session](#sqlite-session) in [Blood](https://blood-lang.org/).

```blood
let author = queries.get_author(1)?
```

In the [SQLite example](examples/authors), the ID is an `i64` and the result is an [`Author`](examples/authors/db/models.blood). The schema allows a missing bio, so `author.bio` is an `Option<str>`.

bloodqlc implements the local [sqlc](https://github.com/sqlc-dev/sqlc) workflow in Blood. It reads migrations and named queries, then generates models and functions. SQLite uses an in-memory catalog. PostgreSQL and MySQL use static analysis. Generation runs locally without a database server or a separate SQL compiler.

Start with [authors](#run-the-sqlite-example) for a new SQLite project. If your app already owns a Crypt `sqlite.Db`, follow the [borrowed connection example](examples/crypt/README.md) to replace one helper at a time inside the caller’s transaction.

## Use the agent skill

Install the [bloodqlc skill](skills/bloodqlc/SKILL.md) from your Blood project directory. The skill uses the [bloodqlc CLI](#run-the-sqlite-example). Put the binary on your `PATH` or give your agent its full path.

```sh
npx skills add paurosello/bloodqlc --skill bloodqlc
```

Try this with the [authors example](examples/authors) in Codex.

> $bloodqlc Add a BookCounts query that lists each author’s name and book count. Include authors with no books. Generate the Blood code and test both cases.

To check an existing project without rewriting generated files, ask `$bloodqlc` to verify only. The agent runs `bloodqlc compile`, `bloodqlc vet` if rules are configured, and `bloodqlc diff`, then `blood check` and `blood test` in the consuming package.

## Run the SQLite example

Build **BloodQLC 0.1.0** from the root of this checkout with **Blood 0.0.28** and a C compiler (Clang 16 or newer on Linux). The CLI links Blood’s native AWS-LC providers for PostgreSQL authentication and TLS even if you only run the SQLite example. The first build needs access to the locked packages and pinned native archive or a populated Blood cache.

```sh
blood pkg fetch
blood build -o ./bloodqlc
./bloodqlc version
./bloodqlc compile -f examples/authors/sqlc.yaml
./bloodqlc generate -f examples/authors/sqlc.yaml
./bloodqlc diff -f examples/authors/sqlc.yaml
(cd examples/authors && blood check && blood test && blood run)
```

The example creates a fresh SQLite database in memory and prints `Ursula Le Guin — The Dispossessed`. Run `blood run -- --tour` inside `examples/authors` to see updates, filters and deletes. The example uses a [SQLite session](#sqlite-session) by default. Run `blood run -- --portable --tour` to use the portable `sql.Db` layer. See the [SQL](examples/authors/query.sql), [generated models](examples/authors/db/models.blood), [generated functions](examples/authors/db/queries.blood) and [calling program](examples/authors/main.blood).

## Use it in a Blood project

1. Put the built binary on your `PATH` or use its absolute path. Run `bloodqlc init` in the project directory. Edit `sqlc.yaml` and set `package` to a namespace in your Blood package, such as `library.db` inside `library`.
2. For the default SQLite session, add `sql` and `bsqlite` as direct dependencies. Add `sql.sqlite` if you also want a portable `sql.Db` adapter. Copy the capabilities from the [authors manifest](examples/authors/package.blood), then run `blood pkg lock`.
3. Save the schema and queries below. Run `bloodqlc compile` to check the SQL, then `bloodqlc generate` to write the bindings. Run `blood check` and `blood test` in your package. In CI, use `bloodqlc diff` to catch stale bindings without rewriting them.

```yaml
version: "2"
sql:
  - engine: sqlite
    schema: schema.sql
    queries: query.sql
    gen:
      blood:
        package: library.db
        out: db
```

`schema.sql`

```sql
CREATE TABLE authors (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    bio TEXT
);
```

`query.sql`

```sql
-- name: GetAuthor :one
SELECT * FROM authors WHERE id = ?;

-- name: AddAuthor :one
INSERT INTO authors (name, bio)
VALUES (sqlc.arg(name), sqlc.narg(bio))
RETURNING *;
```

## Upgrade from Blood 0.0.24

1. Rebuild the CLI with Blood 0.0.28. In each consuming package, give `bsqlite` and `sql.sqlite` the capabilities `[.Clock, .Fs, .Random, .Stdio]` wherever you use them. Include `std.sys.Random` alongside `std.sys.Fs` and `std.sys.Clock` when opening Blood SQLite connections. This enables SQL `random()` and `randomblob()`.
2. **Before regenerating**, if you call `db.get_author(id)` through `sql.Db`, set `emit_portable: true` under `gen.blood` to keep those functions alongside the SQLite session. The library equivalent is `Options { portable: true }`. For portable functions alone, set `emit_sqlite_session: false` and omit the direct `bsqlite` dependency.
3. Run `blood pkg update` in your consuming package. Prepared statement IDs changed across SQLite, PostgreSQL and MySQL, so run `bloodqlc generate` for every config, then `blood check` and `blood test`.

## SQLite session

SQLite generates only `SqliteQueries` by default. Open one session per connection and call its methods to reuse prepared statements. The [authors config](examples/authors/sqlc.yaml) also enables the [portable API](#portable-sql-api) so you can try both.

```blood
namespace library

pub fn example_session(schema: str) needs { std.sys.Fs, std.sys.Clock, std.sys.Random } fails { sql.Error } {
    let queries = db.SqliteQueries.open(":memory:")?
    defer { assert db.SqliteQueries.close(move queries) }
    queries.exec_script(schema)?
    let created = queries.add_author(db.AddAuthorParams { name: "Octavia Butler", bio: .None })?
    assert queries.get_author(created.id)? == created
}
```

The linear session owns the connection and finalizes every statement on close. It prepares each query on first use, binds new values on every call and reads the database again. A `sqlc.slice` query keeps one shape and replaces it when any list length changes. Multi-row queries decode chunks into owned results. Large text and blob fields use a fallback that reads the current row without repeating the statement.

Pass `db.SqliteOptions { read_only: true }` as the second argument to `open` for a read-only database file. Foreign keys are enabled. The default busy timeout is 5,000 ms.

On simple projections ordered by an ascending integer primary key, the session can stop the cursor at a positive literal limit or a final, separately bound `i64` limit. Negative bounds mean no limit. Zero runs the original statement so database errors still surface. Shared parameters, offsets, joins and more complex orderings keep their SQL limits. Set `stream_limits: false` to use the original SQL for every page.

Repeated scans can reuse an 8 KiB byte buffer per connection. The session also remembers bounded row counts to size result vectors. Returned values are owned, and every call reads current database contents.

Use `exec_script` only for trusted SQL, including `BEGIN IMMEDIATE`, `COMMIT` and `ROLLBACK`. Use the same session throughout a transaction. The session runs batches in order and leaves transaction boundaries to the caller. When a `RETURNING` result can fail decoding, the generator uses a savepoint so a failed decode can undo that write inside an existing transaction. A single insert that returns only its typed bound columns and generated integer key can omit the savepoint. Keep the database schema in sync with the generator inputs.

The default session uses the packed-row functions in Blood's `bsqlite` package. It bypasses `sql.Db` middleware, connection pooling and `sql.InTx`. Use the portable API where those facilities are needed. Both of these paths are implemented entirely in Blood.

### Crypt system SQLite

**Borrow an existing connection** when generated queries must share a transaction with handwritten Crypt helpers. Follow the [Crypt example](examples/crypt/README.md) to check rollback, commit and reuse after a failed write. Add these settings under `gen.blood` in a SQLite job:

```yaml
crypt_sqlite: true
borrow_connection: true
```

Leave `emit_sqlite_session` enabled and `emit_portable` and `emit_visitors` off. BloodQLC generates free functions that take `mut db` first. Provide `sqlite.SqliteSys` and use a Crypt wrapper with `Db.prepare_cached` and `Db.release_cached`. The generated code releases each acquired statement even on error. Your code controls the transaction and closes the connection.

For example, `let address = mail.account_address(mut db, account)?` returns `Option<str>` for the [AccountAddress query](benchmarks/anomalyco/crypt.sql). A missing row yields `.None`. A `:many` query returns `Vec<T>`. Failures preserve `sqlite.SqliteError`.

**Open a separate connection** with `crypt_sqlite: true` alone when the generated session should own it. Provide `sqlite.SqliteSys` and call `SqliteQueries.open(path)`. Crypt opens a writable database with WAL on files and FULL synchronization. This session uses `sql.Error` and can retain bindings until reuse or close. `SqliteOptions` applies only to the default Blood SQLite session. See the [study config](benchmarks/anomalyco/sqlc.yaml) and [runner manifest](benchmarks/anomalyco/runner/package.blood) for the `sqlite` dependency and C shim.

Both Crypt modes support fixed-parameter `:exec` and read-only `:one` and `:many` statements with flat, non-nullable `i64`, `str`, `bool`, `f64` and `Vec<u8>` values. Generation rejects unsupported shapes. The [earlier measurements](benchmarks/performance/README.md) cover the owning session.

## Portable SQL API

For SQLite, enable `emit_portable: true` alongside the session or set `emit_sqlite_session: false` for portable output alone. Other engines always use this API. The generated free functions use `sql.Db` and assign stable statement IDs by default for fixed SQL. The adapter controls caching. Set `emit_prepared_queries: false` to disable those IDs independently of the SQLite session. The API accepts a single argument directly and groups multiple arguments in a struct by default. It binds common integer and text values directly with SQL constructors and uses `sql.ToVal` for other scalar types and checks row width before decoding by position. Duplicate column names in joins remain distinct.

```blood
namespace library

pub fn example() needs { sql.Db } fails { sql.Error } {
    let created = library.db.add_author(library.db.AddAuthorParams {
        name: "Octavia Butler",
        bio: .None,
    })?
    let author = library.db.get_author(created.id)?
    assert author.name == "Octavia Butler"
}
```

Provide `sql.sqlite.Memory`, `sql.sqlite.Open` or a compatible `sql.Db` layer in the caller. Apply your schema before invoking the queries. For transactions, use `provide { sql.InTx(tx.id()) }` inside `sql.tx` or `sql.tx_write`. The [integration tests](examples/authors/main_tests.blood) include rollback and missing-row cases.

For SQLite and MySQL, portable queries with one `sqlc.slice` occurrence can use precomputed SQL and statement IDs for lengths 0 through 8. Long statements get fewer variants to limit generated source size. Larger lists and multiple list occurrences expand dynamically with ID zero. All user values remain bound parameters.

## Visiting rows

Set `emit_visitors: true` to add a `visit_...` function or method for each read-only `:many` query. The [PostgreSQL example](examples/dialects/visitor_tests.blood) can stop after the first ten tickets.

```blood
let ids: Vec<i64> = []
let count = pg.visit_list_tickets(ticket_ids) { move ticket =>
    ids.push(ticket.id)
    ids.len() < 10
}?
```

The callback owns each row. Returning `false` stops iteration and includes that row in the count. An empty result returns zero. Callback failures propagate. A direct SQLite session can stop reading at a chunk boundary and resets the statement for reuse. The portable `sql.Db` API buffers the driver's response before the callback runs. Visiting avoids building a second typed vector and skips decoding any remaining rows.

## Commands

| Command | Behavior |
| --- | --- |
| `init [--v1\|--v2]` | Create a starter configuration. Existing files are preserved. |
| `compile` | Check SQL, names, projections and parameter types without writing output. |
| `generate` | Write `models.blood`, `queries.blood` and optionally `migrations.blood`. |
| `migrate create NAME` | Create the next numbered SQL file with up and down sections. |
| `migrate status` | Verify migration history and list applied and pending versions. |
| `migrate up` | Apply all pending versions in order. |
| `migrate down` | Roll back only the most recently applied version. |
| `diff` | Print differences without writing files. Exit 0 for a match, 1 for differences or errors. |
| `vet` | Compile and evaluate the selected local lint rules. |
| `version`, `help` | Print the CLI version or usage. |

Use `-f PATH` or `--file PATH` before or after a command. Discovery tries `sqlc.yaml`, `sqlc.yml` and `sqlc.json` in the working directory. Paths are relative to the config file. Both v2 `sql` entries and v1 `packages` entries are accepted. For v1, `name` supplies the namespace and `path` the output directory.

Schema and query inputs accept a file, directory, list or filename glob (`*`, `?` and `**/` for recursive lookup). Directories select `*.sql`. Each expansion is sorted lexically, and list order is preserved. Use zero-padded migration numbers. The compiler skips `*.down.sql` and down sections marked by Goose, sql-migrate or dbmate directives.

Generation computes all outputs first, checks path collisions and refuses to replace files without the generated header. Changed files are replaced atomically one at a time. No files are deleted.

Use `bloodqlc --stats generate` to see one JSON object on stderr. The flag also works with `compile`, `vet` and `diff`. `build_ns` includes reading the config and inputs, analysis and any code generation. `publish_ns` covers comparing files, printing differences or writing changes. `heap_allocs` and `heap_bytes` count cumulative Blood heap requests across both phases. `output_bytes` counts generated source bytes, including unchanged files.

## Migrations

**BloodQLC runs migrations on SQLite and PostgreSQL.** MySQL schema changes can commit separately from the migration history, so Blood's `sql.migrate` rejects MySQL. BloodQLC applies the same restriction to all four `migrate` commands and `emit_migrations: true`.

For MySQL, keep using migration files as `schema` inputs for `compile`, `vet`, `generate` and `diff`. Leave `emit_migrations` off and apply the SQL with your existing MySQL migration tool.

### Try it on a temporary SQLite database

After [building the CLI](#run-the-sqlite-example), run this from the repository root. The [second job](tests/sqlite/sqlc.yaml) uses two migrations. The first creates and seeds `notes`. The second adds a `tag` column and fills it in.

```sh
(
  set -e
  work=$(mktemp -d)
  export BLOODQLC_DATABASE="$work/notes.db"
  ./bloodqlc -f tests/sqlite/sqlc.yaml migrate status --job 2
  ./bloodqlc -f tests/sqlite/sqlc.yaml migrate up --job 2
  ./bloodqlc -f tests/sqlite/sqlc.yaml migrate up --job 2
  ./bloodqlc -f tests/sqlite/sqlc.yaml migrate down --job 2
  ./bloodqlc -f tests/sqlite/sqlc.yaml migrate status --job 2
)
```

The first `up` applies two versions. The second applies zero. After `down`, the notes table remains and the `tag` column is gone. The final status shows which version the next `up` will reapply.

```text
applied  1  notes
pending  2  tag
```

### Add migrations to a project

Point `schema` at a directory of numbered SQL files. The CLI reads the files directly. Set `emit_migrations: true` to also ship the forward SQL in your application. Only an explicit migration call applies SQL to your database. Opening a session, compiling queries and generating code never run migrations against it.

```yaml
version: "2"
sql:
  - engine: sqlite
    schema: migrations
    queries: query.sql
    gen:
      blood:
        out: db
        package: library.db
        emit_migrations: true
```

Run `bloodqlc migrate create create_books` to create `migrations/000001_create_books.sql`. Fill in both sections before running it.

```sql
-- +goose Up
CREATE TABLE books (id INTEGER PRIMARY KEY, title TEXT NOT NULL);

-- +goose Down
DROP TABLE books;
```

```sh
bloodqlc migrate status --database library.db
bloodqlc migrate up --database library.db
bloodqlc migrate status --database library.db
```

To undo the latest version, review its down SQL first. In this example `bloodqlc migrate down --database library.db` drops the books table **and its data**. A missing or empty down section stops the rollback. You can also pair `000001_create_books.up.sql` with a sibling `000001_create_books.down.sql`. See the [mixed-format fixture](tests/sqlite/migrations).

### Choosing the target

Pass `--database` after `migrate` or set `BLOODQLC_DATABASE`. Prefer the environment variable for URLs containing credentials. When a config has multiple entries, select one explicitly, e.g. `bloodqlc migrate up --job 2 --database library.db`. Jobs are numbered from 1. The CLI reads only the selected entry's schema files and does not require the query files to exist.

| Engine | Target | Execution |
| --- | --- | --- |
| SQLite | File path relative to the working directory | Blood SQLite. Status leaves missing files untouched. |
| PostgreSQL | PostgreSQL connection URL | Blood's `sql.pg` adapter |

### Embedding migrations

With `emit_migrations: true`, `bloodqlc generate` embeds the forward SQL in `migrations.blood`. Regenerate and rebuild your application whenever you add a migration.

On the default SQLite session, call `q.migrate()` outside a transaction before using queries. It runs on the session's connection, including for `:memory:`, clears cached statements and returns the number of versions applied. A second call returns zero.

```blood
let q = db.SqliteQueries.open("library.db")?
defer { assert db.SqliteQueries.close(move q) }
let applied = q.migrate()?
```

With a SQLite or PostgreSQL `sql.Db` layer in scope, use `let applied = sql.migrate(db.migrations())?`. Both APIs share the CLI's forward checksums and `schema_migrations` table. The Crypt session emits the migration list only. Use the CLI for rollbacks on either engine. If you disable embedding later, remove the old generated `migrations.blood` file from the output directory.

### Ordering and recovery

- Use positive, unique `i64` versions in increasing schema order. Zero-pad numbers so lexical order agrees with numeric order. A name after `_` or `-` can contain ASCII letters, digits, underscores and hyphens. Creation requires one schema directory. Ordinary unnumbered schemas still work for compilation with embedding disabled.
- Use trusted SQL files. The runner owns transaction boundaries. Omit explicit transaction statements and client commands. Put direction markers on lines of their own. The checksum covers the forward SQL, including data changes and comments, with CRLF normalized to LF and direction markers removed. Applied files must stay in place. Add a new version to change the schema.
- Run one migrator at a time. The CLI checks that database history matches the beginning of the local sequence before applying or undoing a migration. SQLite and PostgreSQL commit each version and its history change in one transaction. Earlier successful versions remain applied if a later one fails.

| What happened | How to recover |
| --- | --- |
| `checksum mismatch` | Restore the applied file's original forward SQL from version control. Put the correction in a new migration. |
| `does not match local migration order` | Check the database target and `--job`, then restore any missing applied versions. Run `migrate status` again. |
| `migrate up` failed during execution | Run `migrate status` to identify the first pending version. Fix that version or its prerequisites and retry `up`. |
| A statement failed during `migrate down` | The version remains applied. Correct its down SQL and review the data impact before retrying. |
| Down SQL is missing or ambiguous | Supply one inline down section or a matching `.down.sql` file for a `.up.sql` migration. Use only one format per version. |

## SQL and type mapping

Both `-- name: GetAuthor :one` and `/* name: GetAuthor :one */` are supported. Each annotation names one statement. Use an uppercase initial, unique names and semicolons between statements.

| Annotation | Blood result |
| --- | --- |
| `:one` | First row or scalar. Missing rows raise `sql.Error.NotFound` except on [borrowed Crypt connections](#crypt-system-sqlite), which return `Option<T>` and use `.None` for no row. |
| `:many` | `Vec<T>`, empty when there are no rows. |
| `:exec` | Unit. Database errors propagate. |
| `:execrows` | Affected row count as `i64`. |
| `:execresult` | `ExecResult` with `rows_affected: i64`. |
| `:execlastid` | SQLite insert or replace using `RETURNING rowid`. Requires a rowid table. |
| `:batchone`, `:batchmany` | Ordered `Vec<T>` or `Vec<Vec<T>>` for a vector of inputs. |
| `:batchexec` | A vector of affected row counts. |
| `:copyfrom` | Total affected rows using batched inserts. Native wire COPY is outside this implementation. |

Portable batches use `sql.Db.run_batch` and propagate the first error. Direct SQLite sessions execute batches on their own connection. Use an explicit transaction when the batch must be atomic.

For a plain `:copyfrom` insert such as `INSERT INTO products(description, price) VALUES (?, ?)`, `copyfrom_rows: 4` groups up to four inputs per statement. Seven inputs use statements of four, two and one row. The generator limits each group to the engine's parameter budget and keeps expressions, conflict clauses and multi-tuple inputs on the single-statement-per-input path.

Grouping can reduce round trips and file-backed autocommits. It changes statement-level trigger behavior and which rows can succeed before a failure. Keep the default of one row when those boundaries matter. In our in-memory SQLite transaction tests, executing the original prepared statement once per input was faster.

- PostgreSQL uses numbered `$1` placeholders. SQLite accepts `?` and `?1`. MySQL uses `?`. Use `sqlc.arg(name)` or `sqlc.narg(name)` for named and nullable arguments. `@name` works on PostgreSQL and SQLite.
- `sqlc.slice(ids)` expands SQLite and MySQL `IN` lists into bound placeholders. An empty slice emits the SQL literal `NULL`. On PostgreSQL use `ANY(sqlc.arg(ids)::bigint[])`.
- `sqlc.embed(alias)` produces a nested model. A null-extended join yields `Option<Model>` with `.None` when all its columns are null.
- Integers map to `i64`, floating-point values to `f64`, booleans to `bool` and blobs to `Vec<u8>`. Text, timestamps, UUIDs, JSON and PostgreSQL numeric values use `str`. Nullable columns use `Option<T>`. Unknown or dynamic SQL types use `sql.Val`.
- PostgreSQL enum declarations and inline MySQL enums produce Blood enums with `sql.ToVal` and `sql.FromVal` implementations. PostgreSQL one-dimensional arrays of integers, floats, booleans, text and enums use `Vec<T>`. Arrays with null elements and multidimensional arrays are unsupported.

## Generator settings

All settings below belong under `gen.blood`.

| Key | Default | Effect |
| --- | --- | --- |
| `out` | required | Output directory |
| `package` | final component of `out` | Blood namespace |
| `query_parameter_limit` | `1` | Group more than this many arguments into a params struct. Set to `0` to always group nonempty arguments. |
| `emit_exact_table_names` | `false` | Skip English singularization when naming models |
| `omit_unused_structs` | `false` | Keep only table models returned or embedded by a query |
| `emit_exported_queries` | `false` | Expose SQL constants, including the unexpanded template for slice queries |
| `emit_prepared_queries` | `true` | Assign nonzero statement IDs for adapter caching of fixed SQL shapes |
| `emit_migrations` | `false` | Embed numbered forward migrations for SQLite or PostgreSQL. The library option is `migrations`. |
| `emit_visitors` | `false` | Add row callbacks for read-only `:many` queries. The library option is `visitors`. |
| `copyfrom_rows` | `1` | Maximum rows per eligible `:copyfrom` insert, from 1 to 1024 |
| `emit_sqlite_session` | `true` for SQLite | Generate `SqliteQueries` on a dedicated connection |
| `emit_portable` | `false` | Include portable functions alongside the SQLite session |
| `crypt_sqlite` | `false` | Use Crypt’s system SQLite wrapper for the session |
| `borrow_connection` | `false` | With `crypt_sqlite`, borrow the caller’s `sqlite.Db` instead of opening a session |
| `rename` | empty map | Override generated identifiers, e.g. `{author: Writer}` |
| `overrides` | empty list | Set the Blood type for a column or declared SQL type |

```yaml
overrides:
  - column: authors.id
    blood_type: u64
  - db_type: integer
    blood_type: i32
```

Column overrides take precedence. Specify the base type without `Option`. Custom types need the conversion traits appropriate for their use and must support the model's derived `Eq` and `Show` traits.

## In-memory compilation

To call the [compiler](src/api.blood) from Blood, install the repository root as a Git dependency. The CLI is a separate workspace member, so your application does not need PostgreSQL, network access or native TLS providers. Skip this dependency if you only use generated queries.

Once `v0.1.0` is published, use this standalone `package.blood` with Blood 0.0.28. For a workspace, put `deps` in the consuming package and `grants` in `workspace.blood`.

```blood
Package {
    name: "library"
    deps: [
        Dep { name: "bloodqlc", source: .Git { url: "https://github.com/paurosello/bloodqlc.git", tag: "v0.1.0" }, caps: [.Clock, .Fs, .Random, .Stdio] }
    ]
    grants: [
        Grant { via: ["bloodqlc", "bsqlite"], source: .Blood, caps: [.Clock, .Fs, .Random, .Stdio] }
        Grant { via: ["bloodqlc", "sql"], source: .Blood, caps: [.Clock] }
    ]
}
```

Run `blood pkg lock`, then `blood check` and `blood test`. Commit `package.lock` to pin the resolved revision. To use a specific commit instead, replace `tag` with `rev` and its full commit hash. For an offline source copy, run `sh package-library.sh ../myproject/bloodqlc` from this checkout and add the exported directory as a workspace member.

The package needs these grants for its SQLite dependency. Calling `compile` itself requires no host services. It takes ordered inputs and returns generated source text.

```blood
let files = bloodqlc.compile(
    "sqlite",
    [bloodqlc.Source { path: "schema.sql", text: "CREATE TABLE books(id INTEGER PRIMARY KEY)" }],
    [bloodqlc.Source { path: "query.sql", text: "-- name: IDs :many\nSELECT id FROM books" }],
    bloodqlc.Options { package_name: "library.db" },
)?
```

For repeated compilations, parse migrations once and pass different query sets or options to the same schema.

```blood
let catalog = bloodqlc.Schema.parse("postgresql", migrations)?
let reads = catalog.compile(read_queries, bloodqlc.Options { package_name: "app.reads" })?
let writes = catalog.compile(write_queries, bloodqlc.Options { package_name: "app.writes" })?
```

SQLite recreates its isolated validation database on each compilation. The CLI automatically reuses the catalog for consecutive jobs with the same engine and ordered schema paths. If query paths also match, it reuses the analysis while applying each job's output options and vet rules independently.

## Verification and scope

Run `sh tests/git-install/run.sh` to install the working tree from a temporary Git repository and compile a SQLite query in a separate package. This does not require a published tag.

```sh
blood test
blood check
blood lint
blood run -- diff -f examples/authors/sqlc.yaml
blood run -- diff -f examples/dialects/sqlc.yaml
blood run -- vet -f examples/dialects/sqlc.yaml
(cd examples/authors && blood test)
(cd examples/dialects && blood test)
blood run -- generate -f tests/sqlite/sqlc.yaml
(cd tests/sqlite && blood test)
(cd benchmarks && blood test)
```

SQLite compilation applies schema DDL to an isolated in-memory `bsqlite` catalog and prepares the rewritten queries without stepping them. The SQLite example supports both `SqliteQueries` and `sql.sqlite.Memory`. The [dialect tests](examples/dialects/queries_tests.blood) use `sql.Recorder` to check SQL, parameter ordering, conversions and batch behavior for PostgreSQL and MySQL. Those two engines use static analysis. A compatible database layer is needed for live execution.

With Docker available, run `sh tests/docker/run.sh` for [live PostgreSQL and MySQL checks](tests/docker/README.md) using disposable local databases. Run `sh tests/migrations/run.sh` to exercise creation, status, execution, rollback and recovery on SQLite and PostgreSQL.

This is a local port with a supported SQL subset. The analyzer covers common DDL, migrations, CRUD, joins, aggregates, views, nonrecursive CTEs, derived tables, correlated subqueries and compound queries. It does not implement every vendor grammar, extension or type coercion. SQLite statements must also be supported by the pinned Blood SQLite engine.

`vet` supports local comparisons, `&&`, `||`, `!`, string predicates, ASCII case conversion, and sizes over query metadata. See [the example rules](examples/dialects/sqlc.yaml). Full CEL, live server analysis and EXPLAIN, remote or cloud commands, and external generator plugins are outside this port.

## Benchmarks

[![Speedups for a SQLite page read, PostgreSQL code generation and a batched MySQL insert](site/benchmarks.svg)](https://paurosello.github.io/bloodqlc/#benchmarks)

Each chart compares one workload with its own [baseline](https://github.com/paurosello/bloodqlc/commit/2019814). Speedup is the old median time divided by the new median. We used Blood 0.0.24 release builds on Apple silicon. Compare fresh runs on Blood 0.0.28 separately. To check the published numbers without rerunning the workloads, run `sh benchmarks/verify.sh`.

- The [SQLite session](benchmarks/engines/README.md#direct-sqlite-sessions) stops the ordered scan when it reaches the row limit.
- For [PostgreSQL code generation](benchmarks/shared/README.md#compiler-commands), the compiler indexes table and column names across 1,000 tables.
- The [live MySQL insert](benchmarks/engines/README.md#end-to-end-with-postgresql-17-and-mysql-84) opts into four rows per statement. The default is one.

<details>
<summary>Median times and paired runs for the three highlights</summary>

<!-- highlights:start -->

| Engine | Workload | Before | After | Speedup | Faster pairs |
| --- | --- | ---: | ---: | ---: | ---: |
| SQLite | Read 257 integer pairs | 53.64 µs | 3.13 µs | **17.16×** | 24/24 |
| PostgreSQL | Generate 1,000 lookups | 67.86 ms | 9.03 ms | **7.52×** | 40/40 |
| MySQL | Insert 31 products | 48.06 ms | 14.42 ms | **3.33×** | 128/128 |

<!-- highlights:end -->

</details>

### Same workload, three dialects

We tested two projects on all three dialects. One has a lookup on each of 1,000 tables. The other repeats [six queries](benchmarks/shared/queries.sql) 100 times against one table. The runtime checks use 1,024 authors and the portable API.

Each cell shows **speedup** and median time for [2019814](https://github.com/paurosello/bloodqlc/commit/2019814) → [378748a](https://github.com/paurosello/bloodqlc/commit/378748a). Above 1× means faster. [Filter the results by engine](https://paurosello.github.io/bloodqlc/#shared).

<!-- measurements:start -->

| 1,000 tables · 40 pairs | SQLite | PostgreSQL | MySQL |
| --- | ---: | ---: | ---: |
| Compile 1,000 lookups | **1.13×**<br>479.44 → 424.39 ms | **8.84×**<br>57.73 → 6.53 ms | **8.75×**<br>57.75 → 6.60 ms |
| Generate 1,000 lookups | **1.15×**<br>487.99 → 425.78 ms | **7.52×**<br>67.86 → 9.03 ms | **7.45×**<br>68.52 → 9.20 ms |
| Diff 1,000 lookups | **1.15×**<br>488.03 → 424.86 ms | **7.50×**<br>67.68 → 9.03 ms | **7.51×**<br>67.85 → 9.03 ms |

| 1 table · 40 pairs | SQLite | PostgreSQL | MySQL |
| --- | ---: | ---: | ---: |
| Compile 600 queries | **1.21×**<br>7.74 → 6.41 ms | **1.29×**<br>6.00 → 4.65 ms | **1.32×**<br>5.95 → 4.52 ms |
| Generate 600 queries | **1.36×**<br>9.68 → 7.13 ms | **1.42×**<br>7.92 → 5.59 ms | **1.42×**<br>7.93 → 5.60 ms |
| Diff 600 queries | **1.31×**<br>9.55 → 7.29 ms | **1.46×**<br>8.01 → 5.51 ms | **1.42×**<br>7.99 → 5.62 ms |

| Query checks · 64 pairs | SQLite | PostgreSQL | MySQL |
| --- | ---: | ---: | ---: |
| Look up one name | **1.00×**<br>3.06 → 3.06 µs | **0.99×**<br>110.00 → 111.27 µs | **0.99×**<br>186.63 → 187.87 µs |
| Page through 32 names | **1.00×**<br>17.78 → 17.78 µs | **1.00×**<br>143.15 → 142.80 µs | **1.01×**<br>228.39 → 225.48 µs |
| Scan 1,024 names | **1.00×**<br>112.70 → 112.89 µs | **1.00×**<br>421.86 → 420.71 µs | **0.98×**<br>1.26 → 1.29 ms |
| Update one author | **1.01×**<br>7.29 → 7.22 µs | **1.00×**<br>99.16 → 99.02 µs | **0.95×**<br>149.12 → 156.28 µs |
| Insert one author | **1.00×**<br>5.31 → 5.29 µs | **1.02×**<br>88.41 → 86.56 µs | **0.98×**<br>149.48 → 152.19 µs |
| Insert 32 authors | **1.00×**<br>79.53 → 79.18 µs | **1.00×**<br>233.49 → 233.80 µs | **1.01×**<br>4.87 → 4.80 ms |

<!-- measurements:end -->

Both versions generate identical functions for five of the six runtime checks. Only the batch helper changed, and both versions still issue one statement per row. SQLite runs in memory. PostgreSQL and MySQL include local network and server time. Timings exclude transaction setup and rollback.

Run `sh benchmarks/reproduce.sh --full --live` with the [local Docker images](benchmarks/README.md#reproduce-all-engines) to repeat the shared suite. Without flags, the script checks the compiler on all three dialects and runs the SQLite queries. See the [method and results](benchmarks/shared/README.md) or [verify the samples offline](benchmarks/README.md#verify-the-published-numbers-offline).

The [engine-specific benchmarks](benchmarks/engines/README.md) separately cover direct SQLite sessions, PostgreSQL arrays, MySQL list binding and grouped inserts. The [compiler stress tests](benchmarks/compiler/README.md) cover 14 additional projects.

## Crypt with BloodQLC

These timings cover **owning sessions**. For an existing connection, see the [borrowed connection example](examples/crypt/README.md). The table does not measure that mode.

We ran [Crypt’s original mail-store helpers](https://github.com/anomalyco/crypt/tree/23dbe0596fe6c0a4ee3372f19ba76a320d3a4053/libs/post) alongside generated BloodQLC sessions. Both use Crypt’s system SQLite wrapper. The session reuses prepared statements. The fixture contains 1,024 synthetic messages across eight accounts.

<!-- crypt:start -->

| Operation | On disk, µs | Speedup | In memory, µs | Speedup |
| --- | ---: | ---: | ---: | ---: |
| Read mail with four queries | 15.57 → 8.92 | 1.75× | 7.21 → 2.12 | 3.40× |
| List ordered mailboxes | 14.43 → 11.42 | 1.26× | 11.66 → 9.20 | 1.27× |
| Rename a label and commit | 68.94 → 61.63 | 1.12× | 9.96 → 4.27 | 2.33× |
| Create 32 labels, per label | 13.79 → 5.46 | 2.53× | 10.22 → 2.93 | 3.49× |

<!-- crypt:end -->

Times are median microseconds per operation, from Crypt to BloodQLC. The batch row reports time **per label** in a 32-label transaction. Each process runs six timed rounds after warmup. These measurements cover database work and result conversion, excluding application startup, UI and mail sync.

See [all 12 workloads and the portable API comparison](benchmarks/anomalyco/README.md#crypt-with-bloodqlc), [interactive results](https://paurosello.github.io/bloodqlc/#crypt) and [raw samples](benchmarks/samples.zip). Run `sh benchmarks/reproduce.sh --sessions` for a short check or add `--full` for the published counts.

## Earlier studies

The [earlier SQLite results](benchmarks/performance/README.md) include the [AnomalyCo migration benchmark](benchmarks/anomalyco/README.md), which keeps Crypt on system SQLite and TodoBackend on Blood SQLite. A [macOS sync probe](benchmarks/anomalyco/probe/README.md) isolates time spent committing the write-ahead log.

The [SQLite comparison](benchmarks/README.md) covers inline Blood SQL, typed and manual prepared statements, the portable generated API, a handwritten native control and the generated session. See the [warm results](benchmarks/session/README.md), [first execution and reuse](benchmarks/first/README.md) and [upstream research](benchmarks/research.md).

## License

BloodQLC is available under the [MIT License](LICENSE).
