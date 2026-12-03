CREATE TABLE IF NOT EXISTS links (
    id TEXT PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    url TEXT NOT NULL,
    title TEXT,
    -- The API key that created the link. Each key sees and manages only its own links.
    owner_key_id TEXT NOT NULL,
    click_count INTEGER NOT NULL DEFAULT 0,
    expires_date TEXT,
    last_clicked_date TEXT,
    created_date TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_links_owner ON links(owner_key_id, created_date);

-- One row per redirect. No IP address is stored: only the country Cloudflare
-- reports, the referring site's host and a coarse device class.
CREATE TABLE IF NOT EXISTS clicks (
    id TEXT PRIMARY KEY,
    link_id TEXT NOT NULL REFERENCES links(id) ON DELETE CASCADE,
    clicked_date TEXT NOT NULL,
    country TEXT,
    referrer_host TEXT,
    device TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_clicks_link ON clicks(link_id, clicked_date);
