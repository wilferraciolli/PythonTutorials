# Image Toolkit

Service #6 in [`../SERVICES.md`](../SERVICES.md).

Upload an image once and ask for any size or format just by changing the URL.
Each variant is made the first time it's requested, then stored and cached
forever. JPEG photos lose their EXIF data (GPS position, camera serial) on
upload, without re-encoding.

| Method | Path | Auth | Returns |
|---|---|---|---|
| POST | `/api/images` | `images:write` | `201`, `image`: format, width, height, size, URLs |
| GET | `/api/images` | `images:write` | the caller's images |
| GET | `/api/images/{id}` | `images:write` | one image and the variants made so far |
| DELETE | `/api/images/{id}` | `images:write` | `204`; the original and every variant are deleted |
| GET | `/images/{id}/original` | public (the id is the secret) | the stored original |
| GET | `/images/{id}?w=400&h=300&fit=cover&format=webp&q=80` | public | a variant |
| GET | `/api/health` | public | status, plus `checks.db` |

```html
<img src="https://image-toolkit.<you>.workers.dev/images/6c1f…?w=400&format=webp" alt="…">
```

Variant parameters:

- `w`, `h`: 1–4096 pixels;
- `fit`: `scale-down` (default; never enlarges), `cover` (crop to fill) or
  `contain`;
- `format`: `webp`, `avif`, `jpeg`, `png`, or `keep` (default: PNG stays PNG,
  anything else becomes JPEG);
- `q`: quality, 1–100, default 80.

With no size and `format=keep`, you get the original.

## Engines

The pixel work never runs in Python, because Pillow in a Worker would blow
the free plan's 10 ms CPU limit on anything but thumbnails.

| Engine | What | Notes |
|---|---|---|
| `CLOUDFLARE` | The **Images binding** in a Worker (`env.IMAGES.input(…).transform(…).output(…)`) | free plan: a monthly allowance of unique transformations; Worker-only; **not yet run** |
| `IMGPROXY` | [imgproxy](https://imgproxy.net) on the home server | fetches the original from `/images/{id}/original`, with **signed** URLs (`IMGPROXY_KEY`, `IMGPROXY_SALT`) |

`IMAGE_ENGINES` (default `CLOUDFLARE,IMGPROXY`) sets the order. A failing
engine moves on to the next one. If all fail it's `502`; if none is
configured, `503`.

## Pure-Python parts

These live in `inspect.py` and only read headers, so they cost microseconds:

- **Dimensions and format** of PNG, JPEG, GIF and WebP (VP8, VP8L and VP8X).
- **JPEG metadata stripping:** APP1 (EXIF, XMP), APP13 (IPTC) and comment
  segments are dropped, and every other byte, including the compressed
  pixels, is copied as is. Turn it off with `strip_metadata=false`.

## Limits

- Uploads are up to 15 MB.
- Each image gets at most 25 different variants. Variants are created through
  a public URL, so this stops anyone from generating unlimited files. Past
  that, new sizes return `429`, but existing variants keep being served.
- Files are served with `X-Content-Type-Options: nosniff`. SVG isn't accepted
  (it can carry scripts).

## Run locally

```powershell
docker run --rm -p 8080:8080 darthsim/imgproxy        # an engine for local use (unsigned)
uv sync
Copy-Item .env.example .env                            # IMGPROXY_URL=http://127.0.0.1:8080
uv run python scripts/create_api_key.py "my-app"
uv run uvicorn main:app --app-dir src --host 127.0.0.1 --port 8001 --reload
```

imgproxy must be able to reach this service's `/images/{id}/original`. From
Docker on the same machine, set `PUBLIC_BASE_URL=http://host.docker.internal:8001`.

## Tests

```powershell
uv run pytest
```

The tests use tiny hand-built PNG, GIF, WebP and JPEG files (the JPEG carries
a fake GPS EXIF block), a faked imgproxy, and a real SQLite database and file
store. The signed-URL test recomputes imgproxy's HMAC independently.

## Cloudflare Workers + D1 + R2

```powershell
npx wrangler r2 bucket create image-toolkit
npx wrangler d1 create image-toolkit-db                            # paste the database_id into wrangler.jsonc
npx wrangler d1 execute image-toolkit-db --remote --file=./schema.sql
uv run python scripts/create_api_key.py "my-app" --sql > key.sql
npx wrangler d1 execute image-toolkit-db --remote --file=./key.sql
Remove-Item key.sql
uv run pywrangler deploy                                            # needs uv >= 0.13.4
```
