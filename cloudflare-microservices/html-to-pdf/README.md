# HTML / URL → PDF & Screenshot

Service #5 in [`../SERVICES.md`](../SERVICES.md).

A real headless browser renders a URL, or HTML you send (an invoice
template, a report), into a **PDF** or a **PNG/JPEG** screenshot. The result
is stored behind a link that expires, or returned directly.

| Method | Path | Auth | Returns |
|---|---|---|---|
| POST | `/api/renders` | `renders:create` | `render` with `file_url`, or the file itself with `delivery: "FILE"` |
| POST | `/api/renders/runs` | `renders:run` | deletes expired files; the cron does this hourly |
| GET | `/renders/{id}.{pdf,png,jpg}` | public (the id is the secret) | the stored file, until it expires |
| GET | `/api/health` | public | status, plus `checks.db` |

```http
POST /api/renders
{ "html": "<h1>Invoice #1042</h1>…", "output": "PDF", "page_size": "A4", "print_background": true,
  "expires_in_hours": 72 }
```

```json
{
  "_data": {
    "render": {
      "id": "…", "file_url": "https://html-to-pdf.<you>.workers.dev/renders/….pdf",
      "content_type": "application/pdf", "size_bytes": 48211, "source": "html", "provider": "CLOUDFLARE",
      "expires_date": "2026-12-05T11:00:00Z", "created_date": "2026-12-02T11:00:00Z"
    }
  },
  "_metadata": {}, "_metaLinks": {}, "_messages": []
}
```

Fields:

- **either** `url` (a public page) **or** `html` (up to 2 MB);
- `output`: `PDF` (default), `PNG` or `JPEG`;
- PDFs: `page_size` (`A4`, `A3`, `LETTER`, `LEGAL`), `landscape`,
  `print_background`;
- screenshots: `full_page`, plus the viewport `width` and `height`;
- `expires_in_hours`: 1–720, default 24;
- `delivery`: `LINK` or `FILE`;
- `provider` (optional, to use only that engine).

## Engines

| `provider` | What | Limits |
|---|---|---|
| `CLOUDFLARE` | Cloudflare **Browser Rendering** REST API (`/pdf`, `/screenshot`) | free plan: about 10 browser-minutes a day |
| `GOTENBERG` | [Gotenberg](https://gotenberg.dev) (`/forms/chromium/convert/…`, `/forms/chromium/screenshot/…`) on the **home server**, through a Cloudflare Tunnel | your hardware |

`RENDER_PROVIDERS` (default `CLOUDFLARE,GOTENBERG`) sets the order. When
Browser Rendering's daily allowance runs out (`429`), Gotenberg takes over. If
every engine is out it's `429` with `Retry-After: 3600`; if they all fail,
`502`; if none is configured, `503`.

## Safety

- `url` must be a public http(s) address. Private and loopback IPs and
  `localhost` / `*.local` are refused.
- `html` is rendered by the engine's browser, and any links it contains are
  loaded from there. With Cloudflare that's the public internet. With
  Gotenberg at home, HTML could point at your LAN, so start Gotenberg with
  `--chromium-deny-list` (or a network policy) if untrusted callers can send
  HTML.
- Files are served with `X-Content-Type-Options: nosniff`, and links stop
  working when they expire. The hourly cleanup deletes the files.

## Run locally

```powershell
docker run --rm -p 3000:3000 gotenberg/gotenberg:8       # an engine with no account needed
uv sync
Copy-Item .env.example .env                               # GOTENBERG_URL=http://127.0.0.1:3000
uv run python scripts/create_api_key.py "my-app"
uv run uvicorn main:app --app-dir src --host 127.0.0.1 --port 8001 --reload
```

## Tests

```powershell
uv run pytest
```

Both engines are faked at the HTTP level. The database and file store are
real (SQLite and a temp folder).

## Cloudflare Workers + D1 + R2

```powershell
npx wrangler r2 bucket create html-to-pdf
npx wrangler d1 create html-to-pdf-db                            # paste the database_id into wrangler.jsonc
npx wrangler d1 execute html-to-pdf-db --remote --file=./schema.sql
npx wrangler secret put CF_ACCOUNT_ID
npx wrangler secret put CF_BROWSER_API_TOKEN
uv run python scripts/create_api_key.py "my-app" --sql > key.sql
npx wrangler d1 execute html-to-pdf-db --remote --file=./key.sql
Remove-Item key.sql
uv run pywrangler deploy                                          # needs uv >= 0.13.4
```

**Not built yet (from SERVICES.md):** Office → PDF through Gotenberg's
LibreOffice route.
