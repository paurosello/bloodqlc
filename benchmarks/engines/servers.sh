#!/bin/sh
# Run a built probe from its private working directory on fresh databases.
set -eu
work=$PWD
rounds=$1
pg=
my=
cleanup() {
    if [ -n "$my" ]; then docker rm -fv "$my" >/dev/null || true; fi
    if [ -n "$pg" ]; then docker rm -fv "$pg" >/dev/null || true; fi
}
trap cleanup EXIT
trap 'exit 1' INT TERM HUP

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
./live "$(docker port "$pg" 5432/tcp | cut -d: -f2)" "$(docker port "$my" 3306/tcp | cut -d: -f2)" "$rounds"
