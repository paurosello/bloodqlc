-- name: PutSample :one
INSERT INTO samples(id, flag, maybe_flag, score, maybe_score, payload, maybe_payload, label, maybe_label, amount, maybe_amount, flexible)
VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?) RETURNING *;

-- name: GetSample :one
SELECT * FROM samples WHERE id = ?;

-- name: AllSamples :many
SELECT * FROM samples ORDER BY id;

-- name: PageSamples :many
SELECT * FROM samples WHERE id >= ? ORDER BY id LIMIT 129;

-- name: ChangeSamples :many
UPDATE samples SET maybe_flag = ?, maybe_payload = ?, flexible = ? WHERE id <= ? RETURNING *;

-- name: Flags :many
SELECT flag FROM samples ORDER BY id;

-- name: Pairs :many
SELECT id, amount FROM samples ORDER BY id;

-- name: Blobs :many
SELECT maybe_payload FROM samples ORDER BY id;

-- name: Flexible :many
SELECT flexible FROM samples ORDER BY id;

-- name: SetFlexible :one
UPDATE samples SET flexible = ? WHERE id = ? RETURNING flexible;

-- name: RemoveSamples :execrows
DELETE FROM samples WHERE id >= ?;

-- name: Counters :many
SELECT id, score FROM counters ORDER BY id;

-- name: CounterPage :many
SELECT id, score FROM counters WHERE id >= ? ORDER BY id ASC LIMIT 257;

-- name: CounterCursor :many
SELECT id, score FROM counters WHERE id > ? ORDER BY id LIMIT 1;

-- name: GetCounter :one
SELECT * FROM counters WHERE id = ?;

-- name: ScorePage :many
SELECT score FROM counters WHERE id >= ? ORDER BY id LIMIT 128;

-- name: InsertCounter :exec
INSERT INTO counters(id, score, adjustment) VALUES (?, ?, ?);

-- name: AddCounter :execlastid
INSERT INTO counters(score) VALUES (?);

-- name: EditCounters :execresult
UPDATE counters SET score = ? WHERE id < ?;

-- name: AddDependent :one
INSERT INTO dependents(owner) VALUES (?) RETURNING *;

-- name: Dependents :many
SELECT * FROM dependents ORDER BY id;

-- name: BadFirst :one
INSERT INTO messages(body) VALUES (CAST(X'FFFE' AS TEXT)) RETURNING body;

-- name: BadLater :many
INSERT INTO messages(body) VALUES ('first'), (CAST(X'FFFE' AS TEXT)) RETURNING body;

-- name: BadExtra :one
INSERT INTO messages(body) VALUES ('first'), (CAST(X'FFFE' AS TEXT)) RETURNING body;

-- name: PutMessage :one
INSERT INTO messages(body) VALUES (?) RETURNING *;

-- name: ReadMessages :many
SELECT body FROM messages ORDER BY id;

-- name: InsertMessages :copyfrom
INSERT INTO messages(body) VALUES (?);

-- name: RenameMessages :batchexec
UPDATE messages SET body = ? WHERE id = ?;

-- name: BatchMessages :batchone
SELECT * FROM messages WHERE id = ?;

-- name: BatchPages :batchmany
SELECT * FROM messages WHERE id >= ? ORDER BY id LIMIT 2;

-- name: FilterMessages :many
SELECT * FROM messages
WHERE (id IN (sqlc.slice('ids')) OR body IN (sqlc.slice('names'))) AND id >= sqlc.arg(start_id)
ORDER BY id;

-- name: RepeatedLists :many
SELECT id FROM messages
WHERE (id IN (sqlc.slice('ids')) OR id IN (sqlc.slice('ids'))) AND body <> sqlc.arg(skip)
ORDER BY id;
