# Feed → JSON

Service #19 in [`../SERVICES.md`](../SERVICES.md).

Give it any RSS, Atom or JSON Feed, or just a website's address (it finds the
feed from the page), and get one normalised JSON shape back. It can also merge
several feeds and filter by keyword.

| Method | Path | Auth | Returns |
|---|---|---|---|
| GET | `/api/feeds?url=...&limit=50&q=...` | `feeds:read` | `feed`: the feed and its items, newest first |
| POST | `/api/feeds/merge` | `feeds:read` | `merged`: up to 10 feeds as one newest-first list |
| GET | `/api/health` | public | status, plus `checks.db` |

```powershell
curl.exe -H "X-Api-Key: wtk_..." "http://127.0.0.1:8001/api/feeds?url=https://blog.cloudflare.com/&limit=5"
```

```json
{
  "_data": {
    "feed": {
      "url": "https://blog.cloudflare.com/",
      "feed_url": "https://blog.cloudflare.com/rss/",
      "title": "The Cloudflare Blog", "site_url": "https://blog.cloudflare.com/", "description": "…",
      "format": "rss20",
      "items": [
        { "id": "…", "title": "…", "url": "https://blog.cloudflare.com/…", "summary": "Plain text, ~500 chars…",
          "author": "…", "published": "2026-12-01T14:00:00Z", "image": "https://…png", "tags": ["Python"],
          "feed_title": null }
      ],
      "fetched_date": "2026-12-02T09:00:00Z", "cached": false
    }
  },
  "_metadata": {}, "_metaLinks": {}, "_messages": []
}
```

```http
POST /api/feeds/merge
{ "urls": ["https://blog.example.com/feed.xml", "https://news.example.org/"], "limit": 50, "q": "python" }
```

A merged result lists every source with its item count or its `error`. A feed
that fails doesn't fail the others: there's a `WARNING`, and `502` only if
every feed failed. The same link appearing in two feeds is shown once.

## How it works

- **Parsing:** `feedparser` (pure Python) reads every RSS and Atom version.
  JSON Feed 1.x is read directly. Every item becomes `id`, `title`, `url`, a
  plain-text `summary` (HTML stripped, cut at a word near 500 characters),
  `author`, `published` (UTC), `image` (media thumbnail or image enclosure)
  and `tags`.
- **Discovery:** if the address is a web page, its
  `<link rel="alternate" type="application/rss+xml|atom+xml|feed+json">` is
  followed.
- **Cache:** each fetched body is kept in `feed_cache` (SQLite/D1) for
  `FEED_CACHE_MINUTES` (default 15), so frequent callers don't hit the source
  site every time. `cached: true` and an `INFO` message show when that
  happened.
- **Safety:** only `http(s)` URLs are fetched. Literal private, loopback and
  link-local IPs and `localhost` / `*.local` names are refused, at the start
  and on **every redirect hop, before that hop is requested** (redirects are
  followed by hand, up to 5). A name that resolves to a private IP isn't
  caught locally, but a deployed Worker can't reach private networks anyway.
  Feeds are capped at 5 MB.

## Run locally

```powershell
uv sync
uv run python scripts/create_api_key.py "my-app"
uv run uvicorn main:app --app-dir src --host 127.0.0.1 --port 8001 --reload
```

## Tests

```powershell
uv run pytest
```

The web is faked with `httpx.MockTransport` serving sample RSS, Atom and
JSON Feed documents, redirects and errors.

## Cloudflare Workers + D1

```powershell
npx wrangler d1 create feed-to-json-db                        # paste the database_id into wrangler.jsonc
npx wrangler d1 execute feed-to-json-db --remote --file=./schema.sql
uv run python scripts/create_api_key.py "my-app" --sql > key.sql
npx wrangler d1 execute feed-to-json-db --remote --file=./key.sql
Remove-Item key.sql
uv run pywrangler deploy                                       # needs uv >= 0.13.4
```

`feedparser` and its `sgmllib3k` dependency are pure Python, so they should
install in a Worker, but this hasn't been run under `pywrangler dev` yet.
Parsing a very large feed costs CPU; the 10 ms free limit fits ordinary
feeds, not 5 MB archives.

**Not built yet (from SERVICES.md):** summarising each item through Text
Intelligence.
