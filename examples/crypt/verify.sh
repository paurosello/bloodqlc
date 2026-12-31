#!/bin/sh
set -eu
cd "$(dirname "$0")"
example=$PWD
cli=$example/../../bloodqlc
before=1170e67be7b5f88ca4e2fbfdf47d375fe5a90025
after=aa71f35047241cba698151a2ec5f01b82c37a17c
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT

git init -q "$tmp"
git -C "$tmp" fetch -q --depth=1 https://github.com/paurosello/crypt.git "$before" "$after"
for rev in "$before" "$after"; do
    echo "Testing Crypt $rev"
    mkdir "$tmp/$rev"
    git -C "$tmp" archive -o "$tmp/libs.tar" "$rev" libs/post libs/letter libs/sqlite
    (
        cd "$tmp/$rev"
        tar xf ../libs.tar
        echo 'Workspace { members: ["libs/sqlite", "libs/letter", "libs/post"], default: ["libs/post"] }' > workspace.blood
        if [ "$rev" = "$after" ]; then
            mv libs/post/mail expected
            "$cli" generate -f libs/post/sqlc.yaml
            diff -ru expected libs/post/mail
        fi
        cp "$example/transaction_tests.blood.in" libs/post/transaction_tests.blood
        blood check
        blood test -k 'label helpers share'
    )
done
