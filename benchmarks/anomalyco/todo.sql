-- bench/everyday/todobackend/main.blood
-- name: ListAll :many
SELECT id, title, completed, ord FROM todos ORDER BY ord, id;

-- name: ListActive :many
SELECT id, title, completed, ord FROM todos WHERE completed = 0 ORDER BY ord, id;

-- name: ListCompleted :many
SELECT id, title, completed, ord FROM todos WHERE completed = 1 ORDER BY ord, id;

-- name: GetTodo :one
SELECT id, title, completed, ord FROM todos WHERE id = ?;

-- name: CreateTodo :one
INSERT INTO todos(title, completed, ord) VALUES(?, ?, ?) RETURNING id, title, completed, ord;

-- name: CountLeft :one
SELECT count(*) FROM todos WHERE completed = 0;

-- name: PatchTodo :exec
UPDATE todos SET title = ?, completed = ?, ord = ? WHERE id = ?;

-- name: ToggleTodo :exec
UPDATE todos SET completed = ? WHERE id = ?;

-- name: DeleteTodo :execrows
DELETE FROM todos WHERE id = ?;
