-- owner_key is 'user:<users.id>' for a signed-in owner or
-- 'guest:<sha256 of the guest token>' for a guest.
CREATE TABLE IF NOT EXISTS media_assets (
    id TEXT PRIMARY KEY,
    owner_key TEXT NOT NULL,
    kind TEXT NOT NULL,
    content_type TEXT NOT NULL,
    size INTEGER NOT NULL,
    file_key TEXT NOT NULL,
    original_name TEXT,
    created_date TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS ix_media_assets_owner ON media_assets(owner_key);

CREATE TABLE IF NOT EXISTS cards (
    id TEXT PRIMARY KEY,
    owner_key TEXT NOT NULL,
    template_id TEXT NOT NULL,
    title TEXT NOT NULL,
    front_text TEXT NOT NULL DEFAULT '',
    inside_message TEXT NOT NULL DEFAULT '',
    signature TEXT NOT NULL DEFAULT '',
    font TEXT,
    effects TEXT NOT NULL DEFAULT '{}',
    front_media_id TEXT,
    inside_media_id TEXT,
    status TEXT NOT NULL,
    created_date TEXT NOT NULL,
    updated_date TEXT NOT NULL,
    FOREIGN KEY (template_id) REFERENCES card_templates(id),
    FOREIGN KEY (front_media_id) REFERENCES media_assets(id),
    FOREIGN KEY (inside_media_id) REFERENCES media_assets(id)
);
CREATE INDEX IF NOT EXISTS ix_cards_owner ON cards(owner_key);
