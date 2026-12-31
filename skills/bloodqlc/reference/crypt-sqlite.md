# Crypt SQLite

Use Crypt's `sqlite` package and C shim with `allow_ffi: true` on the dependency. Native builds need `sqlite3.h` and the SQLite library. Provide `sqlite.SqliteSys` and leave `emit_sqlite_session` enabled in both modes.

Use fixed bindings, `:exec` for writes and read-only `:one` or `:many` for reads. The wrapper generator rejects `sqlc.slice` and writes returning rows.

## The caller already owns a `sqlite.Db`

For example, to generate `post.mail` inside `post`, use this v2 configuration:

```yaml
version: "2"
sql:
  - engine: sqlite
    schema: schema.sql
    queries: queries.sql
    gen:
      blood:
        package: post.mail
        out: mail
        crypt_sqlite: true
        borrow_connection: true
        omit_unused_structs: true
```

Leave `emit_portable` and `emit_visitors` off. Check that the wrapper exposes `Db.prepare_cached` and `Db.release_cached`. The generated free functions acquire and defer release of each statement, including on errors. Pass the same `mut db` through the transaction. The caller controls commit, rollback and close. No `SqliteQueries` type is generated.

```sql
-- name: AccountAddress :one
SELECT address FROM accounts WHERE id = ?1;
```

For a non-null text address, `mail.account_address(mut db, account)?` returns `Option<str>`: the first row or `.None`. Test a hit and a miss. `:many` returns `Vec<T>`. Propagate `sqlite.SqliteError` separately from a missing row.

## Generated code should own the connection

Set only `crypt_sqlite: true` for the wrapper and include `sql` for `sql.Error`. Use `SqliteQueries.open(path)?` without `SqliteOptions` and defer `SqliteQueries.close` as for the default session. Here a missing `:one` row fails with `sql.Error.NotFound`.
