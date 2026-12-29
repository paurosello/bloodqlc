#!/bin/sh
set -eu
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

# Generate from the current compiler and fixtures without changing the examples.
cp examples/dialects/*.sql examples/dialects/sqlc.yaml tests/docker/*.blood tests/docker/package.lock "$work/"
blood run -- generate -f "$work/sqlc.yaml"
cd "$work"
blood pkg fetch
blood check
blood build --dev -o live

# The passwordless test account is limited to the throwaway products database.
cat >init.sql <<'SQL'
CREATE USER 'fixture'@'%';
GRANT CREATE, SELECT, INSERT, UPDATE ON fixture.* TO 'fixture'@'%';
SQL
chmod 644 init.sql
pg=$(docker run -d -p 127.0.0.1::5432 -e POSTGRES_PASSWORD=test postgres:17-alpine)
my=$(docker run -d -p 127.0.0.1::3306 -e MYSQL_DATABASE=fixture \
    -e MYSQL_RANDOM_ROOT_PASSWORD=yes -e MYSQL_ROOT_HOST=localhost \
    -v "$work/init.sql:/docker-entrypoint-initdb.d/init.sql:ro" mysql:8.4)
# Use TCP to skip the images' temporary socket-only initialization servers.
tries=0
until docker exec "$pg" pg_isready -q -h 127.0.0.1 -U postgres &&
      docker exec "$my" mysqladmin -h 127.0.0.1 -u fixture ping --silent; do
    tries=$((tries+1))
    if [ "$tries" -ge 90 ]; then echo "Database startup timed out" >&2; exit 1; fi
    sleep 1
done
./live "$(docker port "$pg" 5432/tcp | cut -d: -f2)" "$(docker port "$my" 3306/tcp | cut -d: -f2)"
