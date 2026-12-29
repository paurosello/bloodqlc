-- name: BoundPage :many
SELECT id, score FROM counters WHERE id >= sqlc.arg(start_id) ORDER BY id LIMIT sqlc.arg(page_size);

-- name: ReadText :one
SELECT body FROM messages WHERE id = ?;

-- name: ReadBlob :one
SELECT payload FROM samples WHERE id = ?;

-- name: AllSamples :many
SELECT * FROM samples ORDER BY id;

-- name: Blobs :many
SELECT payload FROM samples ORDER BY id;

-- name: Projection :many
SELECT id, label, maybe_label FROM samples WHERE id >= ? ORDER BY id;

-- name: InsertMessages :copyfrom
INSERT INTO messages(body) VALUES (?);

-- name: ReadMessages :many
SELECT body FROM messages ORDER BY id;
