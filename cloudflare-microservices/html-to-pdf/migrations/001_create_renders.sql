-- Rendered files. The bytes are in the FileStore (R2 / a folder) under renders/{id}.{ext}.
CREATE TABLE IF NOT EXISTS renders (
    id TEXT PRIMARY KEY,               -- also the unguessable part of the public link
    file_key TEXT NOT NULL,
    content_type TEXT NOT NULL,
    size_bytes INTEGER NOT NULL,
    source TEXT NOT NULL,              -- the URL, or "html"
    provider TEXT NOT NULL,
    owner_key_id TEXT NOT NULL,
    expires_date TEXT NOT NULL,
    created_date TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_renders_expires ON renders(expires_date);
