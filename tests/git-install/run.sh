#!/bin/sh
# A workspace build alone cannot detect host wiring forbidden in Git dependencies.
set -eu
cd "$(dirname "$0")/../.."
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
repo=$work/repo
git init -q "$repo"
cp -R package.blood package.lock workspace.blood src cli LICENSE "$repo/"
git -C "$repo" add .
git -C "$repo" -c user.name=Fixture -c user.email=test@example.invalid commit -qm fixture
rev=$(git -C "$repo" rev-parse HEAD)

mkdir "$work/app"
cd "$work/app"
cat >package.blood <<EOF
Package {
    name: "consumer"
    deps: [
        Dep { name: "bloodqlc", source: .Git { url: "file://$repo", rev: "$rev" }, caps: [.Clock, .Fs, .Random, .Stdio] }
    ]
    grants: [
        Grant { via: ["bloodqlc", "bsqlite"], source: .Blood, caps: [.Clock, .Fs, .Random, .Stdio] }
        Grant { via: ["bloodqlc", "sql"], source: .Blood, caps: [.Clock] }
    ]
}
EOF
cat >consumer.blood <<'EOF'
namespace consumer

test "compile SQLite through the Git dependency" {
    let files = bloodqlc.compile(
        "sqlite",
        [bloodqlc.Source { path: "schema.sql", text: "CREATE TABLE books(id INTEGER PRIMARY KEY)" }],
        [bloodqlc.Source { path: "query.sql", text: "-- name: Books :many\nSELECT id FROM books" }],
    )?
    assert files.len() == 2 && files[1].content.contains("SqliteQueries.books(")
}
EOF
blood pkg lock
blood check --frozen
blood test --frozen
