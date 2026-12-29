#!/bin/sh
# Run from a checkout with Docker. All database state lives in disposable
# containers or in work. Pass an existing binary to skip the build.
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

cli=${1:-"$work/bloodqlc"}
if [ "$#" = 0 ]; then blood build --dev -o "$cli"; fi
pg=$(docker run -d -p 127.0.0.1::5432 -e POSTGRES_PASSWORD=test postgres:17-alpine)
my=$(docker run -d -e MYSQL_DATABASE=fixture -e MYSQL_ALLOW_EMPTY_PASSWORD=yes -e MYSQL_ROOT_HOST=localhost mysql:8.4)
export MYSQL_CONTAINER=$my
# Exercise the stock mysql client without requiring a host installation.
cat >"$work/mysql" <<'SH'
#!/bin/sh
exec docker exec -i "$MYSQL_CONTAINER" mysql -uroot "$@"
SH
chmod +x "$work/mysql"
export PATH="$work:$PATH"
tries=0
until docker exec "$pg" pg_isready -q -h 127.0.0.1 -U postgres &&
      docker exec "$my" mysqladmin -h 127.0.0.1 -uroot ping --silent; do
    tries=$((tries+1))
    if [ "$tries" -ge 90 ]; then echo "Database startup timed out" >&2; exit 1; fi
    sleep 1
done
migrate() {
    "$cli" -f "$work/$engine.yaml" migrate "$@"
}
must_fail() {
    if migrate "$@" >"$work/output" 2>&1; then
        echo "Unexpected success for $engine $*" >&2
        exit 1
    fi
}
for engine in sqlite postgresql mysql; do
    case "$engine" in
        sqlite) BLOODQLC_DATABASE="$work/test.db" ;;
        postgresql) BLOODQLC_DATABASE="postgres://postgres:test@127.0.0.1:$(docker port "$pg" 5432/tcp | cut -d: -f2)/postgres?sslmode=disable" ;;
        mysql) BLOODQLC_DATABASE=fixture ;;
    esac
    export BLOODQLC_DATABASE
    cat >"$work/$engine.yaml" <<YAML
version: 2
sql:
- engine: $engine
  schema: migrations-$engine
  queries: q.sql
YAML
    migrate create base
    dir="$work/migrations-$engine"
    cat >"$dir/000001_base.sql" <<'SQL'
-- +goose Up
CREATE TABLE notes (id INTEGER PRIMARY KEY, title TEXT NOT NULL);
INSERT INTO notes VALUES (1, 'a; b');
-- +goose Down
DROP TABLE notes;
SQL
    echo "ALTER TABLE notes ADD COLUMN tag TEXT;" >"$dir/000002_tag.up.sql"
    echo "ALTER TABLE notes DROP COLUMN tag;" >"$dir/000002_tag.down.sql"
    migrate status | grep 'pending.*2.*tag'
    if [ "$engine" = sqlite ]; then test ! -f "$BLOODQLC_DATABASE"; fi
    migrate up | grep 'applied 2'
    migrate up | grep 'applied 0'
    migrate status | grep 'applied.*2.*tag'
    cp "$dir/000002_tag.up.sql" "$work/save"
    echo "DROP TABLE notes;" >>"$dir/000002_tag.up.sql"
    must_fail up
    grep 'checksum mismatch' "$work/output"
    must_fail down
    cp "$work/save" "$dir/000002_tag.up.sql"
    migrate down | grep 'rolled back 2'
    migrate down | grep 'rolled back 1'
    must_fail down
    migrate up | grep 'applied 2'
    echo 'CREATE TABLE partial_step(id INTEGER); INSERT INTO missing VALUES (1);' >"$dir/000003_fail.sql"
    must_fail up
    if [ "$engine" = mysql ]; then
        must_fail status
        grep 'interrupted MySQL migration' "$work/output"
        must_fail up
        must_fail down
    else
        # Both the DDL and the history write must have rolled back.
        echo 'CREATE TABLE partial_step(id INTEGER);' >"$dir/000003_fail.sql"
        migrate up | grep 'applied 1'
        must_fail down
        migrate status | grep 'applied.*3.*fail'
        # A failed rollback must restore the history row and undo its DDL.
        printf '%b' '-- migrate:down\nDROP TABLE partial_step; DROP TABLE missing;\n' >>"$dir/000003_fail.sql"
        must_fail down
        migrate status | grep 'applied.*3.*fail'
        printf 'CREATE TABLE partial_step(id INTEGER);\n-- migrate:down\nDROP TABLE partial_step;\n' >"$dir/000003_fail.sql"
        migrate down | grep 'rolled back 3'
    fi
    echo "$engine migrations passed"
done
