-- Transcripts already paid for with free-tier audio quota, keyed by a SHA-256
-- of the audio's SHA-256 and the language hint. The audio is not stored.
CREATE TABLE IF NOT EXISTS transcription_cache (
    cache_key TEXT PRIMARY KEY,
    result TEXT NOT NULL,          -- the TranscriptionDTO as JSON
    created_date TEXT NOT NULL
);
