# OCR Service

Service #1 in [`../SERVICES.md`](../SERVICES.md) and step 5 of its build order.
It introduces a provider interface, an `OCR_PROVIDERS` switch with fallback,
caching by file hash, and 429 handling.

Upload a PDF or an image and get its text back, page by page.

| Method | Path | Auth | Returns |
|---|---|---|---|
| POST | `/api/ocr` | `ocr:read` | `ocrResult` |
| GET | `/api/health` | public | status, plus `checks.db` |

```powershell
curl.exe -H "X-Api-Key: wtk_..." -F "file=@receipt.jpg" -F "language=en" http://127.0.0.1:8001/api/ocr
```

```json
{
  "_data": {
    "ocrResult": {
      "id": "6c1f0f3e-8f0e-4d1b-9a44-2c0d7f3b8e11",
      "name": "receipt.jpg", "mime_type": "image/jpeg", "size_bytes": 284112, "sha256": "…",
      "provider": "GROQ", "model": "meta-llama/llama-4-scout-17b-16e-instruct",
      "pages": [{ "page": 1, "text": "ACME Ltd\nInvoice #1042\n…" }],
      "full_text": "ACME Ltd\nInvoice #1042\n…",
      "cached": false, "created_date": "2026-12-01T22:55:00Z"
    }
  },
  "_metadata": {}, "_metaLinks": {}, "_messages": []
}
```

Form fields: `file` (required, up to 15 MB), `language` (optional ISO 639-1
hint such as `en`), and `provider` (optional, to use only that one).

## Providers

| `provider` | Reads | Free tier (verify) | Key |
|---|---|---|---|
| `GROQ` | images up to 4 MB | per-model daily and per-minute limits | `GROQ_API_KEY` |
| `GEMINI` | images and **PDFs**, natively, page by page | low per-minute and daily caps since Dec 2025 | `GEMINI_API_KEY` |
| `OCRSPACE` | images and PDFs, **1 MB**, PDFs up to 3 pages | about 25k requests/month | `OCRSPACE_API_KEY` |

`OCR_PROVIDERS` (default `GROQ,GEMINI,OCRSPACE`) sets the order. A provider is
skipped when its key isn't set or it can't read the file (wrong type or too
big). Each remaining provider is tried in turn:

- **rate-limited or failing** → the next provider is tried, and `_messages`
  says who read it instead;
- **all rate-limited** → `429` with `Retry-After`;
- **all failing** → `502`;
- **none configured** → `503`, and **none able to read the file** → `422`
  with an explanation.

Groq and Gemini are LLMs: they read messy photos well, but they can sometimes
"tidy" the text. OCR.space is a classic OCR engine and transcribes exactly what
it sees. For scanned PDFs over 1 MB, Gemini is the only free option here.

Results are cached by the file's SHA-256 plus the language hint. The same file
(under any name) is only read once, and the cached reply keeps the original
`id`. The file itself is not stored.

**Not covered yet (from SERVICES.md):**

- Workers AI vision as a provider. It needs images as byte arrays rather than
  data URLs.
- OCRmyPDF/docTR on a home server. There's no standard API for it yet.
- A `url=` input. Fetching arbitrary URLs needs SSRF protection first.

## Run locally

```powershell
uv sync
Copy-Item .env.example .env        # add at least one provider key
uv run python scripts/create_api_key.py "my-app"
uv run uvicorn main:app --app-dir src --host 127.0.0.1 --port 8001 --reload
```

## Tests

```powershell
uv run pytest
```

Each provider is faked at the HTTP level with its documented response shape,
so no keys are needed.

## Cloudflare Workers + D1

```powershell
npx wrangler d1 create ocr-db                                 # paste the database_id into wrangler.jsonc
npx wrangler d1 execute ocr-db --remote --file=./schema.sql
npx wrangler secret put GROQ_API_KEY                          # and/or GEMINI_API_KEY, OCRSPACE_API_KEY
uv run python scripts/create_api_key.py "my-app" --sql > key.sql
npx wrangler d1 execute ocr-db --remote --file=./key.sql
Remove-Item key.sql
uv run pywrangler deploy                                      # needs uv >= 0.13.4
```

The Worker only base64-encodes the file and waits for the provider. No OCR
runs inside it, which keeps it within the 10 ms CPU limit. Base64 of a large
file costs some CPU, so it's best to stay with files of a few MB.

The Gemini and OCR.space clients live in `src/ocr/providers/`. When a second
service needs them (for example the Invoice Extractor), move them into
`wiltech-labs-ai` in `py-libraries`, as SERVICES.md suggests.
