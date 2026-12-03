-- Snapshot of every migration, in order, for Cloudflare D1:
--   001_create_images.sql
--   002_create_api_keys.sql
--
--   npx wrangler d1 execute image-toolkit-db --remote --file=./schema.sql

-- Uploaded originals. Bytes are in the FileStore under images/{id}/original; variants under images/{id}/{spec}.
CREATE TABLE IF NOT EXISTS images (
    id TEXT PRIMARY KEY,               -- also the unguessable part of every public URL
    filename TEXT NOT NULL,
    format TEXT NOT NULL,
    content_type TEXT NOT NULL,
    width INTEGER,
    height INTEGER,
    size_bytes INTEGER NOT NULL,
    metadata_stripped INTEGER NOT NULL,
    owner_key_id TEXT NOT NULL,
    created_date TEXT NOT NULL
);

-- Which variants exist, so deleting an image can delete them too.
CREATE TABLE IF NOT EXISTS variants (
    image_id TEXT NOT NULL REFERENCES images(id) ON DELETE CASCADE,
    spec TEXT NOT NULL,
    size_bytes INTEGER NOT NULL,
    created_date TEXT NOT NULL,
    PRIMARY KEY (image_id, spec)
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
