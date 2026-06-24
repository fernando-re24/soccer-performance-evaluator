-- Runs once, on first container init (docker-entrypoint-initdb.d).
-- Alembic's initial migration also runs `CREATE EXTENSION IF NOT EXISTS
-- vector` so the app works against any Postgres with the pgvector shared
-- library available, not just this compose setup - this file just gets it
-- enabled a little earlier / makes it visible when poking around with psql.
CREATE EXTENSION IF NOT EXISTS vector;
