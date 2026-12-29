-- name: GetPrices :many
SELECT price FROM products WHERE id IN (sqlc.slice('ids')) ORDER BY id;

-- name: RenameProduct :execrows
UPDATE products SET `description` = sqlc.arg(description) WHERE id = ?;

-- name: InsertProducts :copyfrom
INSERT INTO products(description, price) VALUES (?, ?);
