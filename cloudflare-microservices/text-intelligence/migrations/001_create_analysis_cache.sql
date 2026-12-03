-- Answers already paid for with free-tier quota. The key is a SHA-256 of the
-- operation and its request, so the same question is only sent to an LLM once.
-- The input text itself is not stored, only the result.
CREATE TABLE IF NOT EXISTS analysis_cache (
    cache_key TEXT PRIMARY KEY,
    operation TEXT NOT NULL,
    result TEXT NOT NULL,
    created_date TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_analysis_cache_created ON analysis_cache(created_date);
