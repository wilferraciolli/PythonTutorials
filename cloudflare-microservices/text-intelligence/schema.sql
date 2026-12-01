-- Snapshot of every migration, in order, for Cloudflare D1:
--   001_create_analysis_cache.sql
--   002_create_api_keys.sql
--
--   npx wrangler d1 execute text-intelligence-db --local  --file=./schema.sql
--   npx wrangler d1 execute text-intelligence-db --remote --file=./schema.sql

CREATE TABLE IF NOT EXISTS analysis_cache (
    cache_key TEXT PRIMARY KEY,
    operation TEXT NOT NULL,
    result TEXT NOT NULL,
    created_date TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_analysis_cache_created ON analysis_cache(created_date);

CREATE TABLE IF NOT EXISTS api_keys (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    key_hash TEXT NOT NULL UNIQUE,
    key_prefix TEXT NOT NULL,
    scopes TEXT NOT NULL,
    created_date TEXT NOT NULL,
    last_used_date TEXT,
    revoked_date TEXT
);
