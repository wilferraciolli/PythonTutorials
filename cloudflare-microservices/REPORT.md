# Cloudflare microservices: overview

*Status as of 3 December 2026*

19 small HTTP services that run for free on Cloudflare Python Workers. Any app
can call them over HTTP. Python handles HTTP, validation, storage and auth.
The heavy lifting goes to free backends: Workers AI, Groq, Gemini, OCR.space,
Browser Rendering, or a home server behind a Cloudflare Tunnel.

| | |
|---|---|
| Services | **19** |
| Tests | **405 passing** across all 19 services (8 of them are the new QR tests in url-shortener) |
| Runs on Cloudflare's runtime (`pywrangler dev`) | **19 / 19** start up and answer `/api/health` with 200 |
| Deployed | **0**: nothing is deployed yet |
| Branch | `worktree-cloudflare-microservices-doc`, pushed, not merged to `main` |

## The services at a glance

### Documents and text

| Service | What it does | Main endpoints | Backend |
|---|---|---|---|
| **doc-to-markdown** | PDF, Office, HTML, CSV or image in, Markdown out | `POST /api/conversions` | Workers AI `toMarkdown` |
| **ocr-service** | PDF or image in, extracted text out | `POST /api/ocr` | Groq vision → Gemini → OCR.space |
| **invoice-extractor** | Invoice, receipt or business card in, validated JSON out | `POST /api/extractions` | ocr-service + Groq |
| **text-intelligence** | Summaries, sentiment, classification, PII redaction, entities, keywords | `POST /api/summaries`, `/sentiments`, `/classifications`, `/redactions`, `/entities`, `/keywords` | Groq → Workers AI |
| **translation** | Text, batches and i18n JSON translated, placeholders kept | `POST /api/translations`, `/translations/i18n` | Groq → Workers AI m2m100 |
| **semantic-search** | Document collections searched by meaning plus keywords, with cited answers (RAG) | `/api/collections`, `…/documents`, `…/queries` | Workers AI embeddings + D1, Groq for answers |

### Web

| Service | What it does | Main endpoints | Backend |
|---|---|---|---|
| **web-reader** | URL in, clean Markdown, metadata, links or LLM-extracted JSON out | `POST /api/reads` | Safe fetcher, Groq, optional Browser Rendering |
| **feed-to-json** | Any RSS, Atom or JSON Feed (or a site URL) in, normalised JSON out, with merging and keyword filters | `GET /api/feeds`, `POST /api/feeds/merge` | Pure Python + D1 cache |
| **html-to-pdf** | URL or HTML in, PDF or screenshot out, behind an expiring link | `POST /api/renders`, `GET /renders/{id}.{ext}` | Browser Rendering or Gotenberg, R2 |
| **url-shortener** | Short links with click analytics, plus **QR codes for each link** (new) | `/api/links`, `/{code}`, `…/stats`, **`…/qr-code`** | D1, segno |

### Media

| Service | What it does | Main endpoints | Backend |
|---|---|---|---|
| **qr-service** | QR codes (any text or URL, Wi-Fi, vCard) and barcodes as SVG or PNG | `GET /api/qr-codes`, `/qr-codes/wifi`, `/qr-codes/vcard`, `/barcodes` | segno, python-barcode (no backend) |
| **image-tagger** | Image in: caption, alt text, tags, objects, safe-for-work flag | `POST /api/image-analyses` | Groq vision → Gemini |
| **image-toolkit** | Store images once, serve resized or converted variants by URL, strip EXIF | `/api/images`, `GET /images/{id}` | Images binding or imgproxy, R2 |
| **speech-to-text** | Audio in, transcript with timestamps and subtitles out | `POST /api/transcriptions` | Groq Whisper → Workers AI Whisper |
| **text-to-speech** | Text in, cached MP3 out | `POST /api/speech`, `GET /audio/{hash}.mp3` | Workers AI Deepgram Aura or Piper at home, R2 |

### Plumbing and operations

| Service | What it does | Main endpoints | Backend |
|---|---|---|---|
| **notification-hub** | One API for Telegram, Discord, Slack, ntfy and email, with history and de-duplication | `POST /api/notifications`, `GET /api/channels` | The channels' own APIs |
| **uptime-monitor** | Checks URLs on a schedule, accepts cron-job heartbeats, sends alerts | `/api/monitors`, `/api/status`, `POST /api/runs` | Cron Trigger + D1, sends alerts through notification-hub |
| **webhook-inbox** | Unique URLs that capture any webhook, verify signatures, store, replay and relay with retries | `ANY /hooks/{token}`, `/api/inboxes`, `/api/events/{id}/replays` | D1 + Cron Trigger |
| **file-drop** | Upload a file or paste text, get an expiring share link (password, burn after reading) | `POST /api/drops`, `GET /d/{token}` | R2 + D1 + Cron Trigger |

## How they fit together

```
invoice-extractor ──► ocr-service
uptime-monitor ─────► notification-hub
url-shortener ──────► (QR of the short link, scans counted in stats)
everything else ────► standalone
```

## Shared conventions

- **Self-contained:** each folder has its own `pyproject.toml`, `uv.lock`,
  `wrangler.jsonc`, README, tests and Dockerfile. The only shared code is the
  published `wiltech-labs-*` packages, so the folder can move to another repo
  as it is.
- **One API style:** FastAPI, routes under `/api`, the `_data` / `_metadata`
  / `_metaLinks` / `_messages` envelope, `AppError` errors, `/api/health`.
- **Runs in three places:** uvicorn locally (SQLite), Docker, and Cloudflare
  Workers (D1, R2, Workers AI).
- **Free tier first:** each service's README says how it fits the free plan.
  For example, url-shortener uses D1 rather than KV because KV's free plan
  allows only 1,000 writes a day.
- **Postman:** [`postman/`](postman/) has one collection for all 19 services,
  generated from their OpenAPI specs.

## What a service needs before it does real work

| Needs | Services |
|---|---|
| Nothing | qr-service, url-shortener, feed-to-json, webhook-inbox, file-drop |
| Cloudflare account (Workers AI, Browser Rendering, Images) | doc-to-markdown, semantic-search, text-to-speech, html-to-pdf, image-toolkit |
| Free Groq key (Workers AI or Gemini as fallback) | text-intelligence, translation, speech-to-text, invoice-extractor, image-tagger, web-reader (JSON mode) |
| Groq, Gemini or OCR.space key | ocr-service |
| At least one channel's settings (Telegram, Discord, …) | notification-hub, uptime-monitor (for alerts) |

## New: QR codes for short links

`GET /api/links/{id}/qr-code` on **url-shortener** returns a PNG (default) or
SVG of the link's short URL. Options are `scale` (1–40), `border` (0–20) and
`download`. Each link's `links.qrCode` points at it.

The QR code encodes the short URL, not the destination, so every scan goes
through the redirect and counts in the link's stats. That makes it the right
choice for posters, flyers and packaging. For a plain QR code of any text or
URL with no account or tracking, use `qr-service`:
`GET /api/qr-codes?data=https://example.com&format=png`.

## Next steps

1. Deploy: create the D1 databases and R2 buckets, run each service's
   migrations, then `pywrangler deploy`.
2. Add secrets (Groq, Gemini, channel tokens) with `wrangler secret put`.
3. Open a pull request to merge the branch into `main`.
4. Move duplicated code (safe fetcher, HTML → Markdown, Gemini and OCR.space
   clients) into the `wiltech-labs-*` libraries.
