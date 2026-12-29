-- name: Lookup :one
SELECT name FROM authors WHERE id = sqlc.arg(id);

-- name: Page :many
SELECT name FROM authors WHERE id >= sqlc.arg(id) ORDER BY id LIMIT 32;

-- name: Scan :many
SELECT name FROM authors ORDER BY id;

-- name: RenameAuthor :execrows
UPDATE authors SET name = sqlc.arg(name) WHERE id = sqlc.arg(id);

-- name: AddAuthor :execrows
INSERT INTO authors (id, name) VALUES (sqlc.arg(id), sqlc.arg(name));

-- name: AddAuthors :copyfrom
INSERT INTO authors (id, name) VALUES (sqlc.arg(id), sqlc.arg(name));
