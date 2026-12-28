-- name: LookupID :one
SELECT id FROM authors WHERE id = ?;

-- name: GetAuthor :one
SELECT id, name, bio FROM authors WHERE id = ?;

-- name: PageAuthors :many
SELECT id, name, bio FROM authors WHERE id >= ? ORDER BY id LIMIT 32;

-- name: AllAuthors :many
SELECT id, name, bio FROM authors ORDER BY id;

-- name: UpdateBio :execrows
UPDATE authors SET bio = ? WHERE id = ?;

-- name: InsertAuthor :one
INSERT INTO authors (name, bio) VALUES (?, ?) RETURNING id, name, bio;
