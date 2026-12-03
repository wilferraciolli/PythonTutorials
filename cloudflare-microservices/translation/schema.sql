-- Snapshot of every migration, in order, for Cloudflare D1:
--   001_create_translation_cache.sql
--   002_create_api_keys.sql
--
--   npx wrangler d1 execute translation-db --remote --file=./schema.sql

-- One translated string per row, keyed by a SHA-256 of (engine, source, target, glossary, text),
-- so re-translating an i18n file only pays for the strings that changed.
CREATE TABLE IF NOT EXISTS translation_cache (
    cache_key TEXT PRIMARY KEY,
    translated TEXT NOT NULL,
    detected_source TEXT,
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
