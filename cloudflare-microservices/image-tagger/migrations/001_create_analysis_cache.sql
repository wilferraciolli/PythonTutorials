-- Image analyses already paid for, keyed by a SHA-256 of the image's SHA-256 and the language.
-- The image itself is not stored.
CREATE TABLE IF NOT EXISTS analysis_cache (
    cache_key TEXT PRIMARY KEY,
    result TEXT NOT NULL,
    created_date TEXT NOT NULL
);
