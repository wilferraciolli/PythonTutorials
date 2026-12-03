-- One translated string per row, keyed by a SHA-256 of (engine, source, target, glossary, text),
-- so re-translating an i18n file only pays for the strings that changed.
CREATE TABLE IF NOT EXISTS translation_cache (
    cache_key TEXT PRIMARY KEY,
    translated TEXT NOT NULL,
    detected_source TEXT,
    created_date TEXT NOT NULL
);
