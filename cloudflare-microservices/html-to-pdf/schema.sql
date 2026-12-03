-- Snapshot of every migration, in order, for Cloudflare D1:
--   001_create_renders.sql
--   002_create_api_keys.sql
--
--   npx wrangler d1 execute html-to-pdf-db --remote --file=./schema.sql

-- Rendered files. The bytes are in the FileStore (R2 / a folder) under renders/{id}.{ext}.
CREATE TABLE IF NOT EXISTS renders (
    id TEXT PRIMARY KEY,               -- also the unguessable part of the public link
    file_key TEXT NOT NULL,
    content_type TEXT NOT NULL,
    size_bytes INTEGER NOT NULL,
    source TEXT NOT NULL,              -- the URL, or "html"
    provider TEXT NOT NULL,
    owner_key_id TEXT NOT NULL,
    expires_date TEXT NOT NULL,
    created_date TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_renders_expires ON renders(expires_date);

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
