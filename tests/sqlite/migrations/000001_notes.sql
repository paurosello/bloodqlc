-- +goose Up
CREATE TABLE notes (id INTEGER PRIMARY KEY, title TEXT NOT NULL);
INSERT INTO notes (title) VALUES ('first; note');
-- +goose Down
DROP TABLE notes;
