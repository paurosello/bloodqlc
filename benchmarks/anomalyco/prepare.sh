#!/bin/sh
# Stage just the audited database source files. A local checkout pair also works offline.
set -eu
cd "$(dirname "$0")"
crypt_rev=23dbe0596fe6c0a4ee3372f19ba76a320d3a4053
blood_rev=489df473eee788008757acdb948ff38885c13e85
if [ "$#" -ne 0 ] && [ "$#" -ne 2 ]; then
    echo "usage: $0 [absolute-path-to-crypt absolute-path-to-blood]" >&2
    exit 2
fi
stage=$(mktemp -d "staging.XXXXXX")
trap 'rm -rf "$stage"' EXIT
while read -r sha name; do
    project=${name%%/*}
    path=${name#*/}
    case "$project" in
        crypt) rev=$crypt_rev; root=${1-} ;;
        blood) rev=$blood_rev; root=${2-} ;;
        *) exit 2 ;;
    esac
    mkdir -p "$stage/$(dirname "$name")"
    if [ "$#" = 2 ]; then
        cp "$root/$path" "$stage/$name"
    else
        curl --fail --silent --show-error --retry 3 "https://raw.githubusercontent.com/anomalyco/$project/$rev/$path" -o "$stage/$name"
    fi
    if [ "$(git hash-object "$stage/$name")" != "$sha" ]; then
        echo "Unexpected upstream source for $name" >&2
        exit 1
    fi
done < sources.lock

mkdir -p libs/sqlite runner/src/original schemas
cp "$stage"/crypt/libs/sqlite/* libs/sqlite/
post="$stage/crypt/libs/post"
todo="$stage/blood/bench/everyday/todobackend/main.blood"
# Keep the original declarations and function bodies in the driver's namespace.
{
    echo 'namespace study'
    sed -n '6,77p;90,107p;215,233p;244,247p' "$post/core.blood"
    sed -n '5,9p;70,110p' "$post/labels.blood"
} >runner/src/original/crypt.blood
{
    echo 'namespace study'
    sed -n '5p;730,737p;753,758p;790,844p' "$todo"
    # Isolate the SQL expressions embedded in the HTTP handlers.
    echo 'priv fn original_toggle(next_done: bool, id: i64) needs { sql.Db } fails { sql.Error } {'
    sed -n '954p' "$todo"
    echo '}'
    echo 'priv fn original_patch(title: str, completed: bool, order: i64, cur_id: i64) needs { sql.Db } fails { sql.Error } {'
    sed -n '923p' "$todo"
    echo '}'
    echo 'priv fn original_delete(id: i64) -> i64 needs { sql.Db } fails { sql.Error } {'
    sed -n '1012p' "$todo"
    echo '    deleted'
    echo '}'
} >runner/src/original/todo.blood

# Check each annotated statement against its upstream counterpart. The only
# SQL substitution is Blood's interpolated parameter syntax in TodoBackend.
sed -E 's/\$[A-Za-z_][A-Za-z_0-9]*/?/g' runner/src/original/todo.blood >"$stage/todo.txt"
for project in crypt todo; do
    src=runner/src/original/crypt.blood
    if [ "$project" = todo ]; then src="$stage/todo.txt"; fi
    sed -n 's/;$//p' "$project.sql" >"$stage/queries.txt"
    while IFS= read -r statement; do
        if ! grep -Fq "\"$statement\"" "$src"; then
            echo "SQL differs from $project upstream: $statement" >&2
            exit 1
        fi
    done <"$stage/queries.txt"
done

# Five Crypt tables, their indexes and the schema 2 migration on messages.
sed -n '16p;26,35p;42,50p;56,65p;77,99p;316,317p' "$post/schema.blood" |
    sed 's/^priv const [A-Z0-9_]*: str = "//;s/"$//' >schemas/crypt.sql
sed -n '5s/^const SCHEMA_SQL: str = "\(.*\)"$/\1;/p' "$todo" >schemas/todo.sql
echo "Verified and staged AnomalyCo Crypt and TodoBackend."
