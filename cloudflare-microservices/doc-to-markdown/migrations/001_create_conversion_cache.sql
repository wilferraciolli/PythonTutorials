-- Markdown already produced, keyed by a SHA-256 of the converter and the file's
-- SHA-256, so the same file is only converted once. The file itself isn't stored.
CREATE TABLE IF NOT EXISTS conversion_cache (
    cache_key TEXT PRIMARY KEY,
    converter TEXT NOT NULL,
    markdown TEXT NOT NULL,
    tokens INTEGER,
    created_date TEXT NOT NULL
);
