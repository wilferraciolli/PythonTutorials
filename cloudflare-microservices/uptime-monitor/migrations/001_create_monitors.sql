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
