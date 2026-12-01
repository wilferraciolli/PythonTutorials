-- Snapshot of every migration, in order, for Cloudflare D1:
--   001_create_conversion_cache.sql
--   002_create_api_keys.sql
--
--   npx wrangler d1 execute doc-to-markdown-db --local  --file=./schema.sql
--   npx wrangler d1 execute doc-to-markdown-db --remote --file=./schema.sql

CREATE TABLE IF NOT EXISTS conversion_cache (
    cache_key TEXT PRIMARY KEY,
    converter TEXT NOT NULL,
    markdown TEXT NOT NULL,
    tokens INTEGER,
    created_date TEXT NOT NULL
);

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
