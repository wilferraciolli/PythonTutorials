-- OCR results already paid for with free-tier quota, keyed by a SHA-256 of the
-- file's SHA-256 and the language hint. The file itself is not stored.
CREATE TABLE IF NOT EXISTS ocr_cache (
    cache_key TEXT PRIMARY KEY,
    result_id TEXT NOT NULL,
    provider TEXT NOT NULL,
    model TEXT NOT NULL,
    pages TEXT NOT NULL,          -- JSON: [{"page": 1, "text": "..."}]
    created_date TEXT NOT NULL
);
