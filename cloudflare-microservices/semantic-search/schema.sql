-- Snapshot of every migration, in order, for Cloudflare D1:
--   001_create_collections.sql
--   002_create_api_keys.sql
--
--   npx wrangler d1 execute semantic-search-db --remote --file=./schema.sql

CREATE TABLE IF NOT EXISTS collections (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    description TEXT,
    owner_key_id TEXT NOT NULL,        -- the API key that created it; other keys can't see it
    embedding_model TEXT,              -- set by the first document; vectors from another model can't be compared
    created_date TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_collections_owner ON collections(owner_key_id);

CREATE TABLE IF NOT EXISTS documents (
    id TEXT PRIMARY KEY,
    collection_id TEXT NOT NULL REFERENCES collections(id) ON DELETE CASCADE,
    title TEXT NOT NULL,
    source_url TEXT,
    char_count INTEGER NOT NULL,
    chunk_count INTEGER NOT NULL,
    created_date TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_documents_collection ON documents(collection_id, created_date);

CREATE TABLE IF NOT EXISTS chunks (
    id TEXT PRIMARY KEY,
    document_id TEXT NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    collection_id TEXT NOT NULL,
    position INTEGER NOT NULL,
    text TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_chunks_document ON chunks(document_id, position);

-- Keyword search (BM25). SQLite and D1 both ship FTS5.
CREATE VIRTUAL TABLE IF NOT EXISTS chunks_fts USING fts5(text, chunk_id UNINDEXED, collection_id UNINDEXED);

-- RESOURCE_EMBEDDINGS_TABLE_SQL from wiltech-labs-ai: one vector per chunk,
-- resource_type 'chunk', user_id = the collection id (the scope every query filters by).
CREATE TABLE IF NOT EXISTS resource_embeddings (
    resource_type TEXT NOT NULL,
    resource_id TEXT NOT NULL,
    user_id TEXT NOT NULL,
    model TEXT NOT NULL,
    embedding TEXT NOT NULL,
    created_date TEXT NOT NULL,
    PRIMARY KEY (resource_type, resource_id)
);

CREATE INDEX IF NOT EXISTS idx_resource_embeddings_user_type
    ON resource_embeddings(user_id, resource_type);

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
