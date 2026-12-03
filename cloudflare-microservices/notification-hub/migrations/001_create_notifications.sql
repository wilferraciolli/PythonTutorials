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
