# Web Reader / Scraper

Service #4 in [`../SERVICES.md`](../SERVICES.md).

Give it a URL and get back something useful:

- the page's **main content as clean Markdown**, without menus, headers,
  footers, sidebars or scripts;
- its **metadata**;
- its **links**;
- or **fields you name**, filled in by an LLM.

| Method | Path | Auth | Returns |
|---|---|---|---|
| POST | `/api/reads` | `web:read` | `page` |
| GET | `/api/health` | public | status, plus `checks.db` |

```http
POST /api/reads
{ "url": "https://blog.example.com/python-workers", "format": "MARKDOWN" }
```

| `format` | `page` contains |
|---|---|
| `MARKDOWN` (default) | `markdown`: the main content (`<main>`, else `<article>`, else the body without nav, header, footer, aside and forms); links and images made absolute |
| `METADATA` | `metadata`: title, description, canonical URL, language, site name, image, author, published time, type, favicon, plus every `og:` / `twitter:` / `article:` tag |
| `LINKS` | `links`: every http(s) link once, absolute, without `#fragment`, with its text and `internal` (same host) |
| `JSON` | `data`: the `fields` you name, e.g. `{"price": "the monthly price as a number", "author": "who wrote it"}` |

For `JSON`, the page's Markdown (up to 12,000 characters) goes to Groq, falling
back to Workers AI. The prompt treats the page as data, never instructions.
The answer is cut down to exactly the fields you asked for: extra keys are
dropped and missing ones are `null`.

## JavaScript-heavy pages

`"render_js": true` loads the page in a real headless browser through
Cloudflare **Browser Rendering** before reading it. The free plan gives about
10 browser-minutes a day, so it's opt-in, it's cached separately, and running
out returns `429`. It needs `CF_ACCOUNT_ID` and `CF_BROWSER_API_TOKEN`; without
them `render_js` returns `503`. When a plain fetch finds almost no text, the
response suggests `render_js` in a `WARNING`.

## Safety and caching

- Only public http(s) addresses are fetched. Private and loopback IPs and
  `localhost` / `*.local` are refused, including on **every redirect hop
  before it's requested**. Pages are capped at 5 MB.
- Fetched pages are cached in SQLite/D1 for `PAGE_CACHE_MINUTES` (default 10).
- The HTML → Markdown converter and the safe fetcher are copies of the ones in
  `doc-to-markdown` and `feed-to-json`, so each service still stands alone.
  Moving them into `py-libraries` would remove the duplication.

## Run locally

```powershell
uv sync
Copy-Item .env.example .env       # GROQ_API_KEY for format=JSON; CF_* for render_js
uv run python scripts/create_api_key.py "my-app"
uv run uvicorn main:app --app-dir src --host 127.0.0.1 --port 8001 --reload
```

## Tests

```powershell
uv run pytest
```

The web, Browser Rendering and the LLM are all faked at the HTTP level.

## Cloudflare Workers + D1

```powershell
npx wrangler d1 create web-reader-db                           # paste the database_id into wrangler.jsonc
npx wrangler d1 execute web-reader-db --remote --file=./schema.sql
npx wrangler secret put GROQ_API_KEY
uv run python scripts/create_api_key.py "my-app" --sql > key.sql
npx wrangler d1 execute web-reader-db --remote --file=./key.sql
Remove-Item key.sql
uv run pywrangler deploy                                        # needs uv >= 0.13.4
```

Converting a large page costs CPU, and very heavy pages may exceed the free
plan's 10 ms CPU limit. Waiting for the page to download doesn't count.
