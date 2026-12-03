-- Feed bodies fetched recently, so a busy caller doesn't hammer the source site.
CREATE TABLE IF NOT EXISTS feed_cache (
    url TEXT PRIMARY KEY,
    final_url TEXT NOT NULL,     -- after redirects and feed discovery
    content_type TEXT,
    body TEXT NOT NULL,
    fetched_date TEXT NOT NULL
);
