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
pg=
my=
cleanup() {
    if [ -n "$my" ]; then docker rm -fv "$my" >/dev/null || true; fi
    if [ -n "$pg" ]; then docker rm -fv "$pg" >/dev/null || true; fi
    rm -rf "$work"
}
trap cleanup EXIT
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

# The fixture login is limited to the throwaway MySQL database.
cat > init.sql <<'SQL'
CREATE USER 'fixture'@'%';
GRANT CREATE, SELECT, INSERT, UPDATE ON fixture.* TO 'fixture'@'%';
SQL
chmod 644 init.sql
pg=$(docker run --pull never -d -p 127.0.0.1::5432 -e POSTGRES_PASSWORD=test "${BLOODQLC_PG_IMAGE:-postgres:17-alpine}")
my=$(docker run --pull never -d -p 127.0.0.1::3306 -e MYSQL_DATABASE=fixture \
    -e MYSQL_RANDOM_ROOT_PASSWORD=yes -e MYSQL_ROOT_HOST=localhost \
    -v "$work/init.sql:/docker-entrypoint-initdb.d/init.sql:ro" "${BLOODQLC_MYSQL_IMAGE:-mysql:8.4}")
tries=0
until docker exec "$pg" pg_isready -q -h 127.0.0.1 -U postgres &&
      docker exec "$my" mysqladmin -h 127.0.0.1 -u fixture ping --silent >/dev/null; do
    tries=$((tries+1))
    if [ "$tries" -ge 90 ]; then echo "Database startup timed out" >&2; exit 1; fi
    sleep 1
done
./live "$(docker port "$pg" 5432/tcp | cut -d: -f2)" "$(docker port "$my" 3306/tcp | cut -d: -f2)" "$pairs"
