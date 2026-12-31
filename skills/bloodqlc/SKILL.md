---
name: bloodqlc
description: Generates and verifies typed Blood queries from named SQL for SQLite, PostgreSQL and MySQL. Use for bloodqlc setup, query changes, generated file drift, runtime upgrades or borrowing a Crypt SQLite connection.
---

# bloodqlc

Read the consumer's `package.blood`, callers and `sqlc.yaml`, `sqlc.yml` or `sqlc.json`. Run `bloodqlc` beside the config or pass `-f path/to/sqlc.yaml` to each command. Schema, query and output paths resolve from the config directory.

Use the project's generator. To build the 0.1.0 candidate from a [bloodqlc checkout](https://github.com/paurosello/bloodqlc), use Blood 0.0.28 and a C compiler. Run `blood pkg fetch && blood build -o ./bloodqlc` there, then use the binary's absolute path in the consumer.

## Verify without rewriting output

For verification only, skip initialization, dependency changes, edits and generation. Run `bloodqlc compile`, then `bloodqlc vet` if rules are configured. Run the output checks below even when the user only asks about drift.

## Add or change queries

1. If there's no config, run `bloodqlc init`. Set the engine, schema and query paths. Under `gen.blood`, set `out` and a namespace inside the consuming package, e.g. `package: library.db`. Choose the API below. Run `blood pkg lock` after adding dependencies.
2. Edit the configured SQL, never generated `models.blood` or `queries.blood`. Put `-- name: GetAuthor :one` above `SELECT * FROM authors WHERE id = ?;`. Use `:many` for lists and `:exec` for writes without results. Bind values with `?` for SQLite/MySQL or `$1`, `$2` for PostgreSQL.
3. Run `bloodqlc compile` and, if rules are configured, `bloodqlc vet`. Fix input errors before running `bloodqlc generate`. Update callers and tests from the emitted signatures, then run the output checks.

## Match the caller's API

Set flags under `gen.blood` in each v2 SQL entry or directly on the v1 package entry.

- SQLite defaults to an owning `SqliteQueries` session. Depend on `sql` and `bsqlite`. Open once with `let q = db.SqliteQueries.open(path)?`, immediately register `defer { assert db.SqliteQueries.close(move q) }` and reuse `q` throughout a transaction.
- PostgreSQL and MySQL generate free functions requiring `sql.Db`. To keep SQLite calls like `db.get_author(id)?`, set `emit_portable: true` alongside the session or `emit_sqlite_session: false` for portable only. The Blood SQLite adapter uses `sql.sqlite`; portable-only code needs no direct `bsqlite` dependency.
- For Crypt's system SQLite wrapper, read [Crypt SQLite](reference/crypt-sqlite.md) before choosing flags. An existing `sqlite.Db` takes a different API from `sql.Db`.

On Blood 0.0.28, grant `[.Clock]` to `sql` and `[.Clock, .Fs, .Random, .Stdio]` to `bsqlite` and `sql.sqlite` where used. Provide `std.sys.Random` alongside `std.sys.Fs` and `std.sys.Clock` when opening the Blood SQLite session.

When upgrading from Blood 0.0.24 to 0.0.28, run `blood pkg update` in the upgrading package, then follow step 3 for **every dialect**. Prepared statement IDs changed even where SQL did not.

## Check output

Run `bloodqlc diff`. Exit 0 means a match. Exit 1 with a patch means drift; report a diagnostic separately if generation failed. Run `blood check` and `blood test` in the consuming package. Report drift and any failed or skipped checks.
