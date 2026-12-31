#!/bin/sh
# Usage: sh benchmarks/engines/live.sh /absolute/path/compiler [rounds]
set -eu
compiler=$1
rounds=${2:-24}
case "$rounds" in '' | *[!0-9]*) echo "Expected an even number of rounds" >&2; exit 1 ;; esac
test "$rounds" -ge 2 && test "$((rounds % 2))" -eq 0 || exit 1
cd "$(dirname "$0")/../.."
work=$(mktemp -d)
servers=$PWD/benchmarks/engines/servers.sh
trap 'rm -rf "$work"' EXIT
trap 'exit 1' INT TERM HUP

cp tests/docker/package.* tests/docker/wire.blood examples/dialects/*.sql "$work/"
cp benchmarks/engines/live.blood.in "$work/main.blood"
cd "$work"
cat > sqlc.yaml <<YAML
version: "2"
sql:
  - engine: postgresql
    schema: pg_schema.sql
    queries: pg_queries.sql
    gen:
      blood: {out: pg, package: dialects.pg, copyfrom_rows: 32}
  - engine: mysql
    schema: mysql_schema.sql
    queries: mysql_queries.sql
    gen:
      blood: {out: mysql, package: dialects.mysql, copyfrom_rows: 4}
YAML
"$compiler" generate >&2
blood pkg fetch >&2
blood check >&2
blood build --release -o ./live >&2

sh "$servers" "$rounds"
