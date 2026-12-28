-- name: CreateAuthor :one
INSERT INTO authors (name, bio)
VALUES (sqlc.arg(name), sqlc.narg(bio))
RETURNING *;

-- name: GetAuthor :one
SELECT * FROM authors WHERE id = ?;

-- name: ListAuthors :many
SELECT * FROM authors ORDER BY name;

-- name: ListByIDs :many
SELECT * FROM authors WHERE id IN (sqlc.slice('ids')) ORDER BY id;

-- name: UpdateBio :execrows
UPDATE authors SET bio = sqlc.narg(bio) WHERE id = @id;

-- name: DeleteAuthor :exec
DELETE FROM authors WHERE id = ?;

-- name: CreateBook :execlastid
INSERT INTO books (author_id, title) VALUES (?, ?);

-- name: DeleteBooks :execresult
DELETE FROM books WHERE author_id = ?;

-- name: CountAuthors :one
SELECT count(*) FROM authors;

-- name: Titles :many
SELECT title FROM books WHERE author_id = ? ORDER BY title;

-- name: AuthorBooks :many
SELECT sqlc.embed(a), sqlc.embed(b)
FROM authors a LEFT JOIN books b ON b.author_id = a.id
ORDER BY a.name, b.title;
