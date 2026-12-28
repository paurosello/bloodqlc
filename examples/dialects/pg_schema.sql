CREATE TYPE state AS ENUM ('open', 'in-progress', 'closed');
CREATE TABLE tickets (
  id BIGSERIAL PRIMARY KEY,
  status state NOT NULL,
  labels text[] NOT NULL,
  watchers bigint[]
);
