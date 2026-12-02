-- Snapshot of every migration, in order, for Cloudflare D1:
--   001_create_monitors.sql
--   002_create_api_keys.sql
--
--   npx wrangler d1 execute uptime-monitor-db --remote --file=./schema.sql

CREATE TABLE IF NOT EXISTS monitors (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    kind TEXT NOT NULL,                 -- HTTP: we call the URL; HEARTBEAT: a job pings us
    url TEXT,
    method TEXT NOT NULL,
    expected_statuses TEXT,             -- comma-separated codes; NULL means any 2xx or 3xx
    keyword TEXT,                       -- the body must contain it
    timeout_seconds INTEGER NOT NULL,
    interval_minutes INTEGER NOT NULL,
    grace_minutes INTEGER NOT NULL,
    failure_threshold INTEGER NOT NULL,
    public INTEGER NOT NULL,            -- listed on the public status page
    enabled INTEGER NOT NULL,
    ping_token TEXT UNIQUE,             -- HEARTBEAT only: the secret in /ping/{token}
    status TEXT NOT NULL,               -- PENDING, UP or DOWN
    consecutive_failures INTEGER NOT NULL DEFAULT 0,
    last_checked_date TEXT,
    last_change_date TEXT,
    last_ping_date TEXT,
    created_date TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS checks (
    id TEXT PRIMARY KEY,
    monitor_id TEXT NOT NULL REFERENCES monitors(id) ON DELETE CASCADE,
    checked_date TEXT NOT NULL,
    status TEXT NOT NULL,               -- UP or DOWN
    http_status INTEGER,
    latency_ms INTEGER,
    error TEXT
);

CREATE INDEX IF NOT EXISTS idx_checks_monitor ON checks(monitor_id, checked_date);
CREATE INDEX IF NOT EXISTS idx_checks_date ON checks(checked_date);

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
