# Doc → Markdown

Service #2 in [`../SERVICES.md`](../SERVICES.md) and step 4 of its build order.
It introduces the Cloudflare `AI` binding and file uploads.

Upload documents and get clean Markdown back, the best format for feeding
documents to an LLM (and to the Semantic Search service later).

| Method | Path | Auth | Returns |
|---|---|---|---|
| POST | `/api/conversions` | `documents:convert` | `conversions`: one result per file, in order |
| GET | `/api/conversions/formats` | public | every format, which converters read it, and whether one is configured here |
| GET | `/api/health` | public | status, plus `checks.db` |

```powershell
curl.exe -H "X-Api-Key: wtk_..." -F "files=@report.pdf" -F "files=@budget.xlsx" http://127.0.0.1:8001/api/conversions
```

```json
{
  "_data": {
    "conversions": [
      {
        "name": "report.pdf", "mime_type": "application/pdf", "size_bytes": 182344,
        "sha256": "9f2c…", "status": "CONVERTED", "converter": "CLOUDFLARE",
        "markdown": "# Annual report\n…", "tokens": 5120, "error": null,
        "cached": false, "created_date": "2026-12-01T22:40:00Z"
      }
    ]
  },
  "_metadata": {},
  "_metaLinks": { "createConversion": {…}, "formats": {…} },
  "_messages": []
}
```

## Converters

| Converter | Reads | Needs |
|---|---|---|
| `CLOUDFLARE` | PDF, DOCX, ODT, XLSX/XLSM/XLSB/XLS/ET, ODS, Numbers, XML, HTML, CSV, images (JPG, PNG, WebP, SVG, GIF, BMP) | The `AI` binding in a Worker, or `CF_AI_ACCOUNT_ID` + `CF_AI_API_TOKEN` elsewhere |
| `BASIC` | txt, md, csv, html, json | Nothing. Pure Python in this service, so the file never leaves it |

Each file gets the first converter in the order `BASIC`, then `CLOUDFLARE`
that can read it and is configured. Send `converter=CLOUDFLARE` (a form
field) to force one. Forcing a converter that isn't configured is a `503`.

`toMarkdown` is free for documents. Images are described by Workers AI vision
models, which count against the 10,000 Neurons/day free allowance. PDFs are
read from their text layer: a scanned PDF with no text layer needs the **OCR
service** (step 5).

## Behaviour

- **A failed file doesn't fail the request.** It gets `status: FAILED`, an
  `error`, and a `WARNING` in `_messages`. This covers an unsupported type, a
  format that needs an unconfigured converter, or Cloudflare refusing that one
  file. The other files still convert.
- **Caching:** results are keyed by converter plus the file's SHA-256 and stored
  in `conversion_cache` (SQLite/D1). The same bytes, even under another name,
  are only converted once (`cached: true`). The file itself is never stored.
  Failures and results over 1 MB aren't cached.
- **Limits:** 5 files, 10 MB each, 20 MB in total. Bigger uploads get a `422`.
- **Errors:** `502` when Cloudflare itself fails (the details go to the log,
  not the client), `503` when a forced converter isn't configured.

## Run locally

```powershell
uv sync
Copy-Item .env.example .env        # add CF_AI_ACCOUNT_ID / CF_AI_API_TOKEN for PDF and Office
uv run python scripts/create_api_key.py "my-app"
uv run uvicorn main:app --app-dir src --host 127.0.0.1 --port 8001 --reload
```

## Tests

```powershell
uv run pytest
```

Cloudflare's REST endpoint is faked with `httpx.MockTransport` using the
response shape from its docs, so no account is needed.

## Cloudflare Workers + D1

```powershell
npx wrangler d1 create doc-to-markdown-db                    # paste the database_id into wrangler.jsonc
npx wrangler d1 execute doc-to-markdown-db --remote --file=./schema.sql
uv run python scripts/create_api_key.py "my-app" --sql > key.sql
npx wrangler d1 execute doc-to-markdown-db --remote --file=./key.sql
Remove-Item key.sql
uv run pywrangler deploy                                      # needs uv >= 0.13.4
```

Inside the Worker, `CloudflareBindingConverter` calls `env.AI.toMarkdown()`.
That is the only code in this service that is specific to Pyodide, and it can
only run on Cloudflare. **It hasn't been run yet**, so check it on the first
`pywrangler dev`.
