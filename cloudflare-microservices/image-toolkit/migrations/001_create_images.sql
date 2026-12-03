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
