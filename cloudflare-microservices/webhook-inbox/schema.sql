-- Snapshot of every migration, in order, for Cloudflare D1:
--   001_create_inboxes.sql
--   002_create_api_keys.sql
--
--   npx wrangler d1 execute webhook-inbox-db --remote --file=./schema.sql

CREATE TABLE IF NOT EXISTS inboxes (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    token TEXT NOT NULL UNIQUE,         -- the secret part of the capture URL /hooks/{token}
    verification TEXT NOT NULL,         -- NONE, HMAC_SHA256, GITHUB, STRIPE, SVIX
    signing_secret TEXT,                -- the provider's webhook secret (never returned by the API)
    signature_header TEXT,              -- HMAC_SHA256 only: where the signature is
    forward_url TEXT,                   -- relay target; NULL = store only
    owner_key_id TEXT NOT NULL,
    created_date TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS events (
    id TEXT PRIMARY KEY,
    inbox_id TEXT NOT NULL REFERENCES inboxes(id) ON DELETE CASCADE,
    received_date TEXT NOT NULL,
    method TEXT NOT NULL,
    query TEXT,
    headers TEXT NOT NULL,              -- JSON, with credentials redacted
    content_type TEXT,
    body TEXT NOT NULL,                 -- text, or base64 when body_encoding is BASE64
    body_encoding TEXT NOT NULL,        -- UTF8 or BASE64
    size_bytes INTEGER NOT NULL,
    signature_valid INTEGER,            -- 1, 0, or NULL when the inbox doesn't verify
    forward_status TEXT NOT NULL,       -- NONE, PENDING, DELIVERED, FAILED, GAVE_UP, REJECTED
    forward_attempts INTEGER NOT NULL DEFAULT 0,
    next_attempt_date TEXT,
    last_forward_status INTEGER,        -- the target's HTTP status
    last_forward_error TEXT
);

CREATE INDEX IF NOT EXISTS idx_events_inbox ON events(inbox_id, received_date);
CREATE INDEX IF NOT EXISTS idx_events_retry ON events(forward_status, next_attempt_date);
CREATE INDEX IF NOT EXISTS idx_events_received ON events(received_date);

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
