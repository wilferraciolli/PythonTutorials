-- Snapshot of every migration, in order, for Cloudflare D1:
--   001_create_drops.sql
--   002_create_api_keys.sql
--
--   npx wrangler d1 execute file-drop-db --remote --file=./schema.sql

-- One shared file or text paste. The content itself is in the FileStore (R2 / a folder) under drops/{id}.
CREATE TABLE IF NOT EXISTS drops (
    id TEXT PRIMARY KEY,
    token TEXT NOT NULL UNIQUE,          -- the secret in the share link /d/{token}
    kind TEXT NOT NULL,                  -- FILE or TEXT
    filename TEXT NOT NULL,
    content_type TEXT NOT NULL,
    size_bytes INTEGER NOT NULL,
    sha256 TEXT NOT NULL,
    password_hash TEXT,                  -- pbkdf2_sha256$iterations$salt$hash, NULL when open
    burn_after_reading INTEGER NOT NULL,
    max_downloads INTEGER,
    download_count INTEGER NOT NULL DEFAULT 0,
    expires_date TEXT NOT NULL,
    owner_key_id TEXT NOT NULL,
    created_date TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_drops_expires ON drops(expires_date);
CREATE INDEX IF NOT EXISTS idx_drops_owner ON drops(owner_key_id, created_date);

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
