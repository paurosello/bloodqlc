#!/bin/sh
# Usage: sh benchmarks/engines/live.sh /absolute/path/before /absolute/path/after [pairs]
set -eu
before=$1
after=$2
pairs=${3:-24}
case "$pairs" in '' | *[!0-9]*) echo "Expected an even number of pairs" >&2; exit 1 ;; esac
test "$pairs" -ge 2 && test "$((pairs % 2))" -eq 0 || exit 1
cd "$(dirname "$0")/../.."
work=$(mktemp -d)
servers=$PWD/benchmarks/engines/servers.sh
trap 'rm -rf "$work"' EXIT
trap 'exit 1' INT TERM HUP

# Assemble a single process so both versions use the same local connections.
cp tests/docker/package.* tests/docker/wire.blood examples/dialects/*.sql "$work/"
cp benchmarks/engines/live.blood.in "$work/main.blood"
cd "$work"
generate() {
    cat > sqlc.yaml <<YAML
version: "2"
sql:
  - engine: postgresql
    schema: pg_schema.sql
    queries: pg_queries.sql
    gen:
      blood: {out: ${2}pg, package: dialects.${2}pg$3}
  - engine: mysql
    schema: mysql_schema.sql
    queries: mysql_queries.sql
    gen:
      blood: {out: ${2}mysql, package: dialects.${2}mysql$4}
YAML
    "$1" generate >&2
}
generate "$before" old_ '' ''
generate "$after" '' ', copyfrom_rows: 32' ', copyfrom_rows: 4'
blood pkg fetch >&2
blood check >&2
blood build --release -o ./live >&2

sh "$servers" "$pairs"
