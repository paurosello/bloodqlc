# Crypt: typed queries inside an existing transaction

[Crypt’s mail-store migration](https://github.com/paurosello/crypt/compare/dev...bloodqlc-mail) replaces 12 handwritten statements in `post` with generated Blood calls. Crypt still owns the SQLite connection, statement cache and transaction. You can test both implementations without building the desktop app or opening a mail profile.

## Run the same test before and after

Use Blood 0.0.28, Git, `tar`, `diff`, a C compiler (tested with Clang 19) and SQLite development headers and library on Linux. From this repository’s root, build the BloodQLC 0.1.0 candidate from source:

```sh
blood pkg fetch
blood build -o ./bloodqlc
sh examples/crypt/verify.sh
```

[verify.sh](verify.sh) fetches two pinned public revisions into a temporary directory. It checks `post` with `letter` and `sqlite` and runs [one in-memory test](transaction_tests.blood.in) twice. Expect `passed=1` for each revision:

1. [Before](https://github.com/paurosello/crypt/blob/1170e67be7b5f88ca4e2fbfdf47d375fe5a90025/libs/post/labels.blood#L71-L79): Crypt prepares and closes the label lookup on every call.
2. [After](https://github.com/paurosello/crypt/blob/aa71f35047241cba698151a2ec5f01b82c37a17c/libs/post/labels.blood#L65-L68): the script moves the checked-in `mail` directory aside, regenerates it from `libs/post/sqlc.yaml` and requires a byte-for-byte match before testing the fresh output.

The test calls the same `lb_*` helpers in both revisions. It reads an uncommitted label, checks that another account cannot see it, catches `ConstraintUnique` for a duplicate name and inserts again. The caller rolls back both valid inserts, then commits a new label on the same connection and reads it back.

## From positional binds to a typed call

Here’s the body of `lb_custom_name` before and after:

```diff
-    let st = db.prepare("SELECT name FROM mailboxes WHERE id = ?1 AND account = ?2 AND role = 'custom'")?
-    defer { let _ = try st.close() }
-    st.bind_text(1, label)?
-    st.bind_text(2, account)?
-    if !st.step()? { return .None }
-    .Some(st.text(0)?)
+    mail.custom_name(mut db, mail.CustomNameParams { id: label.clone(), account: account.clone() })?
```

The SQL now lives in [queries.sql](https://github.com/paurosello/crypt/blob/aa71f35047241cba698151a2ec5f01b82c37a17c/libs/post/queries.sql):

```sql
-- name: CustomName :one
SELECT name FROM mailboxes WHERE id = ?1 AND account = ?2 AND role = 'custom';
```

The [config](https://github.com/paurosello/crypt/blob/aa71f35047241cba698151a2ec5f01b82c37a17c/libs/post/sqlc.yaml) sets `crypt_sqlite: true` and `borrow_connection: true` under `gen.blood`. The [generated functions](https://github.com/paurosello/crypt/blob/aa71f35047241cba698151a2ec5f01b82c37a17c/libs/post/mail/queries.blood) take `mut db`, call Crypt’s `prepare_cached` and defer `release_cached` even on error. `custom_name` returns `Option<str>` (`None` on a miss), `account_boxes` returns `Vec<mail.AccountBoxesRow>` and `insert_box` takes `mail.InsertBoxParams`. Only the caller commits, rolls back or closes the database.

## Caching explains most of the label gains

The study compared the original helpers, handwritten SQL with caching added to just four label helpers, and generated calls. **The cached handwritten medians came within 1% of both generated label timings.** The four-query read showed no consistent disk improvement.

| Disk operation (µs/op) | Original | Cache only | Generated | Paired original/generated, median (range) |
| --- | ---: | ---: | ---: | ---: |
| Look up a custom label | 3.915 | 1.863 | 1.852 | 2.11× (2.10–2.12) |
| List ordered mailboxes | 9.034 | 6.289 | 6.241 | 1.45× (1.16–1.72) |
| Read mail with four queries | 7.064 | 7.042 | 6.897 | 1.03× (0.68–1.04) |

All three builds used Blood 0.0.28 and SQLite 3.46.1 on ext4 with WAL and FULL synchronization. The fixture held 1,024 synthetic messages and 128 mailboxes across eight accounts. Times are medians of process medians across all six build orders. Ratios compare runs within each order. These results cover store operations only, excluding startup, UI and sync.

The branch tip keeps only the migration. For all 12 workloads, use the [raw samples](https://github.com/paurosello/crypt/blob/c68ffa05c8b4be422f7639f95b75035387dab3d1/study/results.csv) or rerun the [benchmark](https://github.com/paurosello/crypt/tree/c68ffa05c8b4be422f7639f95b75035387dab3d1/study) in a fresh clone with GNU sed and Python 3.9+. This replaces the clone’s sample CSV:

```sh
git clone https://github.com/paurosello/crypt.git crypt-study
cd crypt-study
git checkout --detach c68ffa05c8b4be422f7639f95b75035387dab3d1
for route in original cache migrated; do sh study/build.sh "$route" || exit 1; done
python3 study/measure.py
```
