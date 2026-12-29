---
name: bloodqlc
description: Use bloodqlc to write named SQL queries, generate typed Blood code, or verify generated files against a schema for SQLite, PostgreSQL, or MySQL.
---

# bloodqlc

Use the project's `bloodqlc` binary or build it in a [bloodqlc checkout](https://github.com/paurosello/bloodqlc) with Blood 0.0.24 (`blood pkg fetch && blood build -o ./bloodqlc`).

Read `package.blood` and `sqlc.yaml`, `sqlc.yml` or `sqlc.json`. Run beside the config or pass `-f path/to/sqlc.yaml` to each command. Paths are relative to the config.

For **verification only**, skip setup, edits and generation. Run both checks below and report any drift.

1. For a [new project](https://github.com/paurosello/bloodqlc#use-it-in-a-blood-project) without a config, run `bloodqlc init`. Set the engine, paths, Blood namespace and package dependencies.
2. Edit the configured SQL. Name each statement, e.g. `-- name: GetAuthor :one` above `SELECT * FROM authors WHERE id = ?;`. Use `:many` for lists and `:exec` for writes without results. Bind values with `?` for SQLite/MySQL or `$1`, `$2` for PostgreSQL.
3. **Check SQL** with `bloodqlc compile` and, if rules are configured, `bloodqlc vet`. Fix input errors before generating.
4. Run `bloodqlc generate`. Update callers and tests from the generated signatures. Never hand-edit generated `models.blood` or `queries.blood`.
5. **Check output** with `bloodqlc diff` (exit 0 means a match), then run `blood check` and `blood test` in the consuming Blood package. Report failed or skipped checks.
