-- Snapshot of every migration, in order, for Cloudflare D1:
--   001_create_feed_cache.sql
--   002_create_api_keys.sql
--
--   npx wrangler d1 execute feed-to-json-db --remote --file=./schema.sql

-- Feed bodies fetched recently, so a busy caller doesn't hammer the source site.
CREATE TABLE IF NOT EXISTS feed_cache (
    url TEXT PRIMARY KEY,
    final_url TEXT NOT NULL,     -- after redirects and feed discovery
    content_type TEXT,
    body TEXT NOT NULL,
    fetched_date TEXT NOT NULL
);

-- API_KEYS_TABLE_SQL from wiltech-labs-auth: keys for apps that create links.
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
