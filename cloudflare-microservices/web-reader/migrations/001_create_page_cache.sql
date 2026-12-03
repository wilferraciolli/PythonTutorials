-- Pages fetched recently, keyed by URL (plain fetch) or "render:" + URL (Browser Rendering).
CREATE TABLE IF NOT EXISTS page_cache (
    url TEXT PRIMARY KEY,
    final_url TEXT NOT NULL,
    content_type TEXT,
    body TEXT NOT NULL,
    fetched_date TEXT NOT NULL
);
