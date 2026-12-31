# Live PostgreSQL and MySQL tests

Run `./tests/docker/run.sh` from the repository root with Blood 0.0.28 and Docker.
The script generates both dialects from `examples/dialects` in a temporary
directory, builds the Blood program, and starts fresh PostgreSQL 17 and
MySQL 8.4 containers on random loopback ports. It removes the containers,
their anonymous volumes and the temporary directory on exit.

Blood applies both schemas and calls nine generated functions over TCP.
The PostgreSQL tests use `sql.pg.Pooled`. The MySQL tests use the small
`sql.Db` implementation in `wire.blood`, which sends binary prepared statements
and reads single-column decimal and text results. It supports only the fixture's
short values, positive integer IDs, and serial autocommit operations.

The [live benchmark](../../benchmarks/engines/README.md) also uses this adapter
to compare single-row and grouped product inserts.
The [shared benchmark](../../benchmarks/shared/README.md) reuses the wire
functions with a separate transaction layer for the authors fixture. It
rolls back each write sample after checking the stored names.

Use this on a trusted development machine. The disposable servers use plaintext
connections, a fixed PostgreSQL test password and a passwordless MySQL account
restricted to the fixture database. The MySQL client is for this test only.
