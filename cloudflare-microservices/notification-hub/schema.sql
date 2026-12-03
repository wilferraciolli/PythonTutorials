-- Snapshot of every migration, in order, for Cloudflare D1:
--   001_create_notifications.sql
--   002_create_api_keys.sql
--
--   npx wrangler d1 execute notification-hub-db --remote --file=./schema.sql

CREATE TABLE IF NOT EXISTS notifications (
    id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    message TEXT NOT NULL,
    priority TEXT NOT NULL,
    url TEXT,
    tags TEXT NOT NULL,             -- JSON list
    dedupe_key TEXT,
    status TEXT NOT NULL,
    deliveries TEXT NOT NULL,       -- JSON: [{"channel", "status", "error"}]
    sender_key_id TEXT NOT NULL,    -- the API key that sent it
    created_date TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_notifications_created ON notifications(created_date);
CREATE INDEX IF NOT EXISTS idx_notifications_dedupe ON notifications(dedupe_key, created_date);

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
