# URL Shortener

Service #13 in [`../SERVICES.md`](../SERVICES.md) and step 2 of its build order.
It introduces a database (SQLite locally, Cloudflare D1 deployed), the
repository layer, and API keys for app-to-app calls.

Apps create short links with an API key. Anyone can follow a short link: it
answers `302` to the destination and records the click. Each link has stats
for clicks per day, top countries, referring sites and device types.

## Endpoints

| Method | Path | Auth | Returns |
|---|---|---|---|
| GET | `/{code}` | public | `302` to the destination. `404` unknown, `410` expired |
| GET | `/api/health` | public | status, plus `checks.db` |
| POST | `/api/links` | `links:write` | `201`, the new link |
| GET | `/api/links?limit=50&offset=0` | `links:read` | the caller's links, newest first, with a `nextPage` meta link |
| GET | `/api/links/template` | `links:write` | the create form: defaults and limits |
| GET | `/api/links/{id}` | `links:read` | one link |
| PUT | `/api/links/{id}` | `links:write` | changes the destination, title, expiry (the code never changes) |
| DELETE | `/api/links/{id}` | `links:write` | `204`, and the link and its clicks are deleted |
| GET | `/api/links/{id}/stats?days=30` | `links:read` | clicks per day (zeros included) and top 10 countries, referrers, devices |
| GET | `/api/links/{id}/qr-code?format=png&scale=10&border=4&download=false` | `links:read` | a QR code image (PNG or SVG) of the short URL |

The QR code encodes the short URL, not the destination, so every scan goes
through the redirect and shows up in the link's stats. It uses error correction
M and `segno` (pure Python, so it runs on Workers). Each link's `links.qrCode`
points at it. For a QR code of any text without an API key, use
[`qr-service`](../qr-service/).

Auth is an `X-Api-Key` header (`require_api_key` from `wiltech-labs-auth`).
Every key sees only the links it created. Another key's link answers `404`,
as if it didn't exist.

```http
POST /api/links
X-Api-Key: wtk_...
Content-Type: application/json

{ "url": "https://example.com/a/long/page", "code": "launch", "title": "Launch post", "expires_date": "2027-01-31T00:00:00Z" }
```

```json
{
  "_data": {
    "link": {
      "id": "bdfff392-dcb6-47f3-9b5a-9f610eb8fc8a",
      "code": "launch",
      "short_url": "https://go.example.com/launch",
      "url": "https://example.com/a/long/page",
      "title": "Launch post",
      "click_count": 0,
      "expires_date": "2027-01-31T00:00:00Z",
      "last_clicked_date": null,
      "created_date": "2026-12-01T22:10:00Z",
      "links": { "self": {...}, "shortUrl": {...}, "updateLink": {...}, "deleteLink": {...}, "linkStats": {...} }
    }
  },
  "_metadata": { "url": { "mandatory": true, "maxLength": 2048 }, ... },
  "_metaLinks": {},
  "_messages": []
}
```

Rules:

- `code` is optional. If you leave it out, a random 7-character code is
  generated. A custom code is 3–32 characters of `A-Z a-z 0-9 _ -`. It can't
  be a reserved word (`api`, `docs`, ...), and it can't already be in use
  (`409`).
- `url` must be an absolute `http(s)://` address and can't point back at the
  shortener itself, so links can't loop.
- `expires_date`, when set, must be in the future.

### What a click records

Only the date, the country Cloudflare reports (`CF-IPCountry`), the referring
site's host name, and a device class (`DESKTOP`, `MOBILE`, `TABLET`, `BOT`,
`UNKNOWN`) worked out from the User-Agent. It does **not** store the IP
address, the full User-Agent or the full referrer URL. Country is only
available on Cloudflare. Locally it is `unknown`.

Redirects are `302` with `Cache-Control: no-store`. Browsers keep a `301`
forever, so later clicks would skip the counter and a changed destination
would never be seen.

## Run locally

```powershell
uv sync
Copy-Item .env.example .env
uv run python scripts/create_api_key.py "my-app"     # prints X-Api-Key: wtk_...
uv run uvicorn main:app --app-dir src --host 127.0.0.1 --port 8001 --reload
```

The first request creates `local.db` and applies `migrations/`. Open
http://127.0.0.1:8001/docs, click **Authorize** and paste the key.

## Tests

```powershell
uv run pytest
```

Each test gets its own SQLite file.

## Docker

```powershell
docker compose up --build
docker compose exec api uv run --no-dev python scripts/create_api_key.py "my-app"
```

## Cloudflare Workers + D1

```powershell
npx wrangler login
npx wrangler d1 create url-shortener-db                       # paste the database_id into wrangler.jsonc
npx wrangler d1 execute url-shortener-db --remote --file=./schema.sql
uv run python scripts/create_api_key.py "my-app" --sql > key.sql
npx wrangler d1 execute url-shortener-db --remote --file=./key.sql
Remove-Item key.sql
uv run pywrangler deploy                                       # needs uv >= 0.13.4
```

For local Workers emulation, run the same `d1 execute` commands with `--local`
and then `uv run pywrangler dev`.

To use your own short domain, add it to the Worker as a custom domain in the
Cloudflare dashboard and set `SHORT_URL_BASE` in `wrangler.jsonc` `vars`.

### Revoking a key

```powershell
npx wrangler d1 execute url-shortener-db --remote --command "UPDATE api_keys SET revoked_date = '2026-12-01T00:00:00Z' WHERE name = 'my-app'"
```

### Free-tier fit

- A redirect is one read plus a two-statement batch (insert the click, bump
  the counter). D1's free plan allows 100,000 rows written per day, which is
  about 50,000 clicks per day.
- **Why D1 only, not KV + D1 as SERVICES.md suggested:** KV's free plan allows
  only 1,000 writes per day, and every click needs a write either way. D1 reads
  are fast and plentiful (5 million rows per day), so a KV cache would add a
  second store for little gain. `wiltech-labs-core` also has no KV adapter
  yet. If you add one later, it belongs in `py-libraries`.
- If clicks ever outgrow D1's write limit, the next step is Cloudflare
  Analytics Engine or batching clicks through a Queue.
