#!/bin/sh
# Usage: sh benchmarks/shared/run.sh /absolute/before /absolute/after pairs [--live]
set -eu
before=$1
after=$2
pairs=$3
case "$pairs" in '' | *[!0-9]*) echo "Expected an even number of pairs" >&2; exit 1 ;; esac
test "$pairs" -ge 2 && test "$((pairs % 2))" -eq 0 || exit 1
case "${4:-}" in ''|--live) ;; *) echo "Expected --live" >&2; exit 1 ;; esac
cd "$(dirname "$0")/../.."
repo=$PWD
src=$repo/benchmarks/shared
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
trap 'exit 1' INT TERM HUP

# Use the pinned SQLite and Docker packages. Link both versions into the
# same program for each engine so connections and statement caches are shared.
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
        for version in before after; do
            compiler=$before
            if [ "$version" = after ]; then compiler=$after; fi
            cat > sqlc.yaml <<YAML
version: "2"
sql:
  - engine: $engine
    schema: schema.sql
    queries: queries.sql
    gen:
      blood: {out: ${engine}_$version, package: $package.$engine.$version, emit_portable: true, emit_sqlite_session: false}
YAML
            "$compiler" generate
            "$compiler" diff
        done
    done
    blood pkg fetch
    blood check
    blood build --release -o "./$probe"
)

build sqlite compare "$repo/benchmarks" sqlite >&2
echo 'shared_engine,work,rows,round,version,calls,elapsed_ns,allocs,bytes,checksum'
(cd "$work/sqlite" && ./sqlite "$pairs")
if [ "${4:-}" = --live ]; then
    build live dialects "$repo/tests/docker" postgresql mysql >&2
    (cd "$work/live" && sh "$repo/benchmarks/engines/servers.sh" "$pairs")
fi
