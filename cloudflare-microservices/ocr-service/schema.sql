-- Snapshot of every migration, in order, for Cloudflare D1:
--   001_create_ocr_cache.sql
--   002_create_api_keys.sql
--
--   npx wrangler d1 execute ocr-db --local  --file=./schema.sql
--   npx wrangler d1 execute ocr-db --remote --file=./schema.sql

-- OCR results already paid for with free-tier quota, keyed by a SHA-256 of the
-- file's SHA-256 and the language hint. The file itself is not stored.
CREATE TABLE IF NOT EXISTS ocr_cache (
    cache_key TEXT PRIMARY KEY,
    result_id TEXT NOT NULL,
    provider TEXT NOT NULL,
    model TEXT NOT NULL,
    pages TEXT NOT NULL,          -- JSON: [{"page": 1, "text": "..."}]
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
