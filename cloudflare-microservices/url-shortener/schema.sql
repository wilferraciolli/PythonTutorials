-- Snapshot of every migration, in order, for Cloudflare D1:
--   001_create_links.sql
--   002_create_api_keys.sql
--
--   npx wrangler d1 execute url-shortener-db --local  --file=./schema.sql
--   npx wrangler d1 execute url-shortener-db --remote --file=./schema.sql

CREATE TABLE IF NOT EXISTS links (
    id TEXT PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    url TEXT NOT NULL,
    title TEXT,
    owner_key_id TEXT NOT NULL,
    click_count INTEGER NOT NULL DEFAULT 0,
    expires_date TEXT,
    last_clicked_date TEXT,
    created_date TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_links_owner ON links(owner_key_id, created_date);

CREATE TABLE IF NOT EXISTS clicks (
    id TEXT PRIMARY KEY,
    link_id TEXT NOT NULL REFERENCES links(id) ON DELETE CASCADE,
    clicked_date TEXT NOT NULL,
    country TEXT,
    referrer_host TEXT,
    device TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_clicks_link ON clicks(link_id, clicked_date);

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
