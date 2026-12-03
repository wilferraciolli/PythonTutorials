-- Snapshot of every migration, in order, for Cloudflare D1:
--   001_create_transcription_cache.sql
--   002_create_api_keys.sql
--
--   npx wrangler d1 execute speech-to-text-db --remote --file=./schema.sql

-- Transcripts already paid for with free-tier audio quota, keyed by a SHA-256
-- of the audio's SHA-256 and the language hint. The audio is not stored.
CREATE TABLE IF NOT EXISTS transcription_cache (
    cache_key TEXT PRIMARY KEY,
    result TEXT NOT NULL,          -- the TranscriptionDTO as JSON
    created_date TEXT NOT NULL
);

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
