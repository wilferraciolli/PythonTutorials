-- Snapshot of every migration, in order, for Cloudflare D1:
--   001_create_analysis_cache.sql
--   002_create_api_keys.sql
--
--   npx wrangler d1 execute image-tagger-db --remote --file=./schema.sql

-- Image analyses already paid for, keyed by a SHA-256 of the image's SHA-256 and the language.
-- The image itself is not stored.
CREATE TABLE IF NOT EXISTS analysis_cache (
    cache_key TEXT PRIMARY KEY,
    result TEXT NOT NULL,
    created_date TEXT NOT NULL
);

-- API_KEYS_TABLE_SQL from wiltech-labs-auth: keys for apps that call this service.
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
