-- name: ListTickets :many
SELECT * FROM tickets WHERE id = ANY(sqlc.arg(ids)::bigint[]) ORDER BY id;

-- name: CreateTicket :one
INSERT INTO tickets (status, labels, watchers) VALUES (@status, @labels, @watchers) RETURNING *;

-- name: GetTicket :one
SELECT * FROM tickets WHERE status = $2 AND (id = $1 OR id = $1);

-- name: GetTickets :batchone
SELECT * FROM tickets WHERE id = $1;

-- name: ListIDs :batchmany
SELECT id FROM tickets WHERE status = $1;

-- name: ChangeStatus :batchexec
UPDATE tickets SET status = $1 WHERE id = $2;

-- name: ImportTickets :copyfrom
INSERT INTO tickets (status, labels) VALUES ($1, $2);
