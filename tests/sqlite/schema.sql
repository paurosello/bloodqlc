CREATE TABLE samples (
    id INTEGER PRIMARY KEY,
    flag BOOLEAN NOT NULL,
    maybe_flag BOOLEAN,
    score REAL NOT NULL,
    maybe_score REAL,
    payload BLOB NOT NULL,
    maybe_payload BLOB,
    label TEXT NOT NULL,
    maybe_label TEXT,
    amount INTEGER NOT NULL,
    maybe_amount INTEGER,
    flexible NUMERIC
);

CREATE TABLE counters (
    id INTEGER PRIMARY KEY,
    score INTEGER NOT NULL,
    adjustment INTEGER
);
CREATE TABLE dependents (
    id INTEGER PRIMARY KEY,
    owner INTEGER NOT NULL REFERENCES counters(id) DEFERRABLE INITIALLY DEFERRED
);

CREATE TABLE messages (id INTEGER PRIMARY KEY, body TEXT NOT NULL);
