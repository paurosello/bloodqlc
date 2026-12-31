#!/bin/sh
# Usage: sh benchmarks/shared/run.sh /absolute/compiler rounds [--live]
set -eu
compiler=$1
rounds=$2
case "$rounds" in '' | *[!0-9]*) echo "Expected an even number of rounds" >&2; exit 1 ;; esac
test "$rounds" -ge 2 && test "$((rounds % 2))" -eq 0 || exit 1
case "${3:-}" in ''|--live) ;; *) echo "Expected --live" >&2; exit 1 ;; esac
cd "$(dirname "$0")/../.."
repo=$PWD
src=$repo/benchmarks/shared
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
trap 'exit 1' INT TERM HUP

build() (
    probe=$1
    package=$2
    manifest=$3
    shift 3
    mkdir "$work/$probe"
    cd "$work/$probe"
    cp "$manifest/package.blood" "$manifest/package.lock" "$src/"*.sql .
    cp "$src/$probe.blood.in" main.blood
    if [ "$probe" = live ]; then cp "$manifest/wire.blood" .; fi
    for engine do
        sed "s/^namespace PACKAGE$/namespace $package.$engine/" "$src/suite.blood.in" > "$engine.blood"
        cat > sqlc.yaml <<YAML
version: "2"
sql:
  - engine: $engine
    schema: schema.sql
    queries: queries.sql
    gen:
      blood: {out: ${engine}_db, package: $package.$engine.db, emit_portable: true, emit_sqlite_session: false}
YAML
        "$compiler" generate
        "$compiler" diff
    done
    blood pkg fetch
    blood check
    blood build --release -o "./$probe"
)

build sqlite compare "$repo/benchmarks" sqlite >&2
echo 'shared_engine,work,rows,round,calls,elapsed_ns,allocs,bytes,checksum'
(cd "$work/sqlite" && ./sqlite "$rounds")
if [ "${3:-}" = --live ]; then
    build live dialects "$repo/tests/docker" postgresql mysql >&2
    (cd "$work/live" && sh "$repo/benchmarks/engines/servers.sh" "$rounds")
fi
