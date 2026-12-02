# File Drop / Pastebin

Service #17 in [`../SERVICES.md`](../SERVICES.md).

Upload a file or paste some text and get a share link that expires. You can
add a password, a download limit, or "burn after reading" (the link works
once, then the content is deleted).

| Method | Path | Auth | Returns |
|---|---|---|---|
| POST | `/api/drops` | `drops:write` | `201`, the drop with its `share_url` |
| GET | `/api/drops` | `drops:write` | the caller's drops |
| DELETE | `/api/drops/{id}` | `drops:write` | `204`; the link stops working and the content is deleted |
| POST | `/api/drops/runs` | `drops:run` | deletes expired and used-up drops; the cron does this hourly |
| GET | `/d/{token}/info` | public (the token is the secret) | name, size, rules; doesn't count as a download |
| GET | `/d/{token}` | public | the file (attachment) or the paste (plain text); password in `X-Drop-Password` |
| POST | `/d/{token}` | public | the same, with `password` as a form field (for a browser form) |
| GET | `/api/health` | public | status, plus `checks.db` |

Form fields for `POST /api/drops`:

- **either** `file` (up to 20 MB) **or** `text` (up to 1,000,000 characters);
- `filename` (optional, to rename);
- `expires_in_hours`: 1–720, default 24;
- `password` (optional, at least 4 characters);
- `burn_after_reading`: `true` / `false`;
- `max_downloads`: 1–10,000.

```powershell
curl.exe -H "X-Api-Key: wtk_..." -F "file=@report.pdf" -F "expires_in_hours=72" -F "password=hunter22" http://127.0.0.1:8001/api/drops
curl.exe -H "X-Drop-Password: hunter22" -OJ http://127.0.0.1:8001/d/<token>
```

## Behaviour

- **Storage:** contents go in `wiltech-labs-core`'s `FileStore`: a folder
  locally, the R2 bucket `FILES` in a Worker. The record goes in SQLite/D1
  (D1 rather than KV with a TTL as SERVICES.md suggested, for the same
  write-limit reasons as the URL shortener). The content is saved before the
  record, so a link never points at nothing.
- **Downloads are counted atomically:** one
  `UPDATE … WHERE download_count < max_downloads … RETURNING` claims each
  download, so two people opening a burn-after-reading link at the same moment
  can't both get it. A burn-after-reading drop is deleted right after it's
  read.
- **Gone vs unknown:** an expired or used-up link answers `410`, and an
  unknown or deleted one `404`. The hourly cleanup deletes finished drops and
  their content.
- **Passwords:** PBKDF2-SHA256 with a random salt. The share token is already
  a 192-bit secret, so the password is a second factor. The iteration count
  (`PASSWORD_ITERATIONS`, default 20,000) is kept modest for the free plan's
  10 ms CPU limit.
- **Safe serving:** downloads carry `Content-Security-Policy: sandbox`,
  `X-Content-Type-Options: nosniff` and `Cache-Control: no-store`. That way an
  uploaded HTML or SVG file can't run as a page on this domain, and nothing is
  cached by a proxy. File names are cleaned before they go in
  `Content-Disposition`.

## Run locally

```powershell
uv sync
Copy-Item .env.example .env
uv run python scripts/create_api_key.py "me"
uv run uvicorn main:app --app-dir src --host 127.0.0.1 --port 8001 --reload
```

## Tests

```powershell
uv run pytest
```

The tests use the real wiring (SQLite plus a local `FileStore` in a temp
folder) with nothing faked.

## Cloudflare Workers + D1 + R2

```powershell
npx wrangler r2 bucket create file-drop
npx wrangler d1 create file-drop-db                            # paste the database_id into wrangler.jsonc
npx wrangler d1 execute file-drop-db --remote --file=./schema.sql
uv run python scripts/create_api_key.py "me" --sql > key.sql
npx wrangler d1 execute file-drop-db --remote --file=./key.sql
Remove-Item key.sql
uv run pywrangler deploy                                        # needs uv >= 0.13.4
```

R2's free tier includes 10 GB of storage, and downloads (egress) are free.
Files are held in memory while they pass through the Worker, which is fine
for 20 MB but not for video.
