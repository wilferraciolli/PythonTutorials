# QR Service

Service #18 in [`../SERVICES.md`](../SERVICES.md) and step 1 of its build order:
the first Python Worker.

Text in, image out. It makes QR codes (any text or URL, Wi-Fi logins, vCard
contacts) and 1D barcodes (EAN, UPC, ISBN, Code 128, ...). The encoders are
pure Python ([segno](https://segno.readthedocs.io/) and
[python-barcode](https://python-barcode.readthedocs.io/)), so the same code
runs under uvicorn, in Docker and on Cloudflare Python Workers. It needs no
database, no API keys and no bindings.

## Endpoints

Every image endpoint is a `GET`, so the URL itself is the image:

```html
<img src="https://qr-service.<you>.workers.dev/api/qr-codes?data=https://example.com">
```

| Method | Path | Returns |
|---|---|---|
| GET | `/api/health` | `{"status": "API is running", ...}` |
| GET | `/api/qr-codes?data=...` | QR code (SVG or PNG) |
| GET | `/api/qr-codes/wifi?ssid=...&password=...&security=WPA` | QR code that joins a Wi-Fi network |
| GET | `/api/qr-codes/vcard?first_name=...&last_name=...&email=...` | QR code that saves a contact |
| GET | `/api/qr-codes/template` | Envelope: defaults, allowed values, limits, links |
| GET | `/api/barcodes?data=...&type=ean13` | Barcode (SVG) |
| GET | `/api/barcodes/template` | Envelope: defaults, allowed types, limits, links |

QR style options (all optional, on every QR endpoint):

| Param | Default | Notes |
|---|---|---|
| `format` | `svg` | `svg` or `png` |
| `scale` | `10` | pixels per module, 1–50 |
| `border` | `4` | quiet zone in modules, 0–20 |
| `error` | `M` | error correction `L` / `M` / `Q` / `H` (H survives a logo over ~30% of it) |
| `dark`, `light` | `000000`, `ffffff` | six hex digits, **no `#`** (a `#` starts the URL fragment) |
| `transparent` | `false` | no background |
| `download` | `false` | `Content-Disposition: attachment` instead of `inline` |

Barcode options: `type` (`code128` default, `ean13`, `ean8`, `ean14`, `upca`,
`isbn13`, `isbn10`, `issn`, `code39`, `itf`, `codabar`, `gs1_128`), `height`
(mm, 5–50), `show_text`, `dark`, `light`, `download`. For EAN/UPC/ISBN you can
leave out the check digit and it is calculated.

### Responses

- Images are returned as-is, **not** in the JSON envelope, so they work in
  `<img>`, Markdown and emails. They carry
  `Cache-Control: public, max-age=31536000, immutable`: the same URL always
  produces the same image, so browsers and Cloudflare's cache keep it.
- The `template` endpoints use the standard envelope (`_data`, `_metadata`,
  `_metaLinks`, `_messages`). A form can be built from them.
- Errors are `{"detail": "..."}`: `422` for bad input, including "too much data
  for a QR code" and "not a valid ean13 value".

## Run locally

```powershell
uv sync
uv run uvicorn main:app --app-dir src --host 127.0.0.1 --port 8001 --reload
```

Open http://127.0.0.1:8001/docs, or try
http://127.0.0.1:8001/api/qr-codes?data=hello&format=png.

## Tests

```powershell
uv run pytest
# Also decode a generated QR code with OpenCV (optional, heavy):
uv run --with opencv-python-headless pytest
```

## Docker

```powershell
docker build -t qr-service .
docker run --rm -p 8001:8001 qr-service
```

## Cloudflare Workers

```powershell
uv run pywrangler dev          # local Workers runtime (Pyodide) on http://localhost:8787
npx wrangler login             # once
uv run pywrangler deploy       # → https://qr-service.<your-subdomain>.workers.dev
```

`src/entry.py` is the only Cloudflare-specific file. There are no secrets to
set. Restrict browser callers with a `CORS_ORIGINS` var in `wrangler.jsonc`.

### Free-tier fit

Each request only encodes a few hundred bytes, which is well within the free
plan's 10 ms CPU limit. The long cache lifetime means repeat requests for the
same image are usually served from Cloudflare's cache and don't run the Worker
at all. PNG output takes more CPU than SVG, so use SVG when you can.

## Notes

- `wiltech-labs-core` is installed **without** the `[sqlite]` extra because
  this service has no database.
- Barcodes are SVG only. PNG barcodes need Pillow, which is too heavy for a
  Worker.
- CORS defaults to `*` because the service is public and stateless: no
  cookies, no user data.
