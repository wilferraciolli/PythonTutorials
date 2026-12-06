# Reusable Python Microservices on Cloudflare (Free Tier)

A catalog of small, single-purpose HTTP services you can write in Python, deploy to
**Cloudflare Python Workers** for free, and reuse from any app (scripts, websites, the
`showcase` Angular app, other services, n8n/Zapier flows).

Each service follows the same pattern: **send a file / URL / text in, get JSON back.**

> **The Python is the glue, not the engine.** Each service is a thin FastAPI app running
> on Cloudflare. It does auth, validation, caching and response shaping. The actual work
> (OCR, transcription, LLM extraction, translation…) is done by **whichever free backend
> fits best**: Groq's free API, Cloudflare Workers AI, Google Gemini, OCR.space, or a
> container on your home server. You can swap the backend with a config value without
> changing the API your apps call.

The ideas come from what people commonly self-host on home servers. Projects like
Stirling-PDF, Gotenberg, imgproxy, Paperless-ngx, LibreTranslate, Uptime Kuma, Shlink,
ntfy/Apprise, Whisper ASR and Firecrawl all appear in awesome-selfhosted lists. Each one
is redesigned here as a Cloudflare-hosted API.

---

## 1. The ground rules: what "free on Cloudflare" really means

Python Workers run on **Pyodide**, which is CPython compiled to WebAssembly. That brings
some hard constraints.

| Resource | Free plan (verify on the limits page before relying on it) |
|---|---|
| Worker requests | **100,000 / day** (resets 00:00 UTC) |
| CPU time per request | **10 ms**. Waiting on `fetch()`, KV, D1, R2, AI or any external API does **not** count |
| Worker bundle size | 64 MiB uncompressed (older docs say 3 MB gzipped) |
| Subrequests | 50 per request |
| Workers AI | **10,000 Neurons / day** |
| `AI.toMarkdown()` | Free for PDF, Office and HTML conversion. Images use Neurons |
| Browser Rendering | **10 browser-minutes / day**, 3 concurrent browsers |
| KV | 100k reads/day, 1k writes/day |
| D1 (SQLite) | 10 DBs, 500 MB each, 5 GB total. Daily read/write caps apply |
| R2 (object storage) | ~10 GB storage free (verify current numbers) |
| Cron Triggers | Included |

### The consequence

> **Don't do heavy computation in Python. Call a backend that does it for you.**

10 ms of CPU is enough to parse JSON, validate input and make HTTP calls. It is **not**
enough to run Tesseract, PyMuPDF, or Pillow on large images. Packages with native C
extensions that haven't been compiled to WebAssembly won't install anyway. Calling an
external API costs almost no CPU, because the Worker is just waiting for the response.

```
client ──► Python Worker (auth, validate, cache, shape JSON)
              │
              ├─► Groq API            (LLMs, vision, Whisper)          GROQ_API_KEY
              ├─► Cloudflare bindings (Workers AI, toMarkdown, R2, D1) no key, binding
              ├─► Gemini / OCR.space / other free APIs                 *_API_KEY
              └─► Home server via Cloudflare Tunnel (Ollama, Gotenberg…)
           ◄── {"_data": ..., "_metadata": ..., "_metaLinks": ..., "_messages": []}
```

---

## 2. Pluggable backends (free tiers)

Every service names a **default backend** and **alternatives**. Pick per service with an
env var such as `OCR_PROVIDER=groq|cloudflare|gemini|ocrspace|local`.

> ⚠️ **Free-tier numbers change often**, and several of them changed during 2025–2026.
> The figures below are what public sources reported in late 2026. Confirm them in each
> provider's console before designing around them. Read the `x-ratelimit-*` response
> headers where a provider sends them, and turn a provider `429` into a
> `TooManyRequestsError` (HTTP 429 + `Retry-After`).

| Backend | Good at | Free tier (verify) | Secret / config |
|---|---|---|---|
| **Groq** (OpenAI-compatible API) | Very fast LLM chat, JSON output, vision (e.g. `meta-llama/llama-4-scout-17b-16e-instruct`), speech-to-text (`whisper-large-v3`, `-turbo`) | Free plan, no card. Limits are **per model, per organisation**: roughly 30 req/min and from about 1K to 14.4K req/day depending on the model, plus token-per-minute and per-day caps. Exact numbers are on the console's limits page | `GROQ_API_KEY`, `GROQ_BASE_URL=https://api.groq.com/openai/v1`, `GROQ_MODEL` |
| **Cloudflare Workers AI** | LLMs, vision, Whisper, TTS, translation (m2m100), embeddings, image classification, `toMarkdown` | 10,000 Neurons/day. `toMarkdown` is free for documents | Binding `AI` in `wrangler.jsonc`. No key inside Workers |
| **Google Gemini API** | Native PDF and image understanding (great for OCR and extraction), long context | Free tier in AI Studio, but quotas were cut sharply in Dec 2025 (reports of ~5–15 req/min and low daily caps). Check AI Studio | `GEMINI_API_KEY` |
| **OCR.space** | Classic OCR (text + word boxes), no LLM | Free key. Reports vary: ~500 req/day per IP or ~25k/month, 1 MB files, 3-page PDFs | `OCRSPACE_API_KEY` |
| **OpenRouter** (`:free` models) | Many open models behind one OpenAI-compatible API | Free models with daily request caps | `OPENROUTER_API_KEY` |
| **Home server** (Ollama, Gotenberg, OCRmyPDF, faster-whisper…) via **Cloudflare Tunnel** | Anything needing native binaries or a GPU. No quotas | Free (your hardware). Tunnel is free | `LOCAL_AI_BASE_URL`, plus a Cloudflare Access service token |
| **Cloudflare Containers** | Real Docker containers on Cloudflare | **Workers Paid** only (~$5/month) | n/a |
| Notification APIs (Telegram bot, Discord/Slack webhooks, ntfy.sh) | Sending messages | Free | `TELEGRAM_BOT_TOKEN`, `DISCORD_WEBHOOK_URL`, … |

**Mistral OCR** is excellent but **not free** on the API (about $1 per 1,000 pages). Treat
it as a paid upgrade path.

### Already in this repo: the Groq pattern

`Tutorials/fastapi-groq-ai` already calls Groq through its OpenAI-compatible API (see
`src/ai.py`, `GroqAdapter`, and `.env.example`):

```env
GROQ_API_KEY=
GROQ_BASE_URL=https://api.groq.com/openai/v1
GROQ_MODEL=openai/gpt-oss-20b
```

New services should not copy that adapter. They should use `get_ai(request, provider)`
from **`wiltech-labs-ai`**, which already supports `"cloudflare"`, `"groq"` and `"local"`
(Ollama or any OpenAI-compatible server). When a service needs a provider the library
doesn't have yet (Gemini, OCR.space, Whisper transcription), **add it to `py-libraries`**
so every service can reuse it. Don't write it inside one service (see the conventions
below).

### Secrets

- **Local:** `.env` (copy it from `.env.example`, which only holds empty placeholders).
- **Cloudflare:** `npx wrangler secret put GROQ_API_KEY` (one command per secret). Use
  `.dev.vars` for `pywrangler dev`.
- Read every secret with `get_config(request, "GROQ_API_KEY")`, never `os.environ`.
- A missing key raises `NotConfiguredError`, which returns **503**, not a crash.

---

## 3. Shared conventions: follow the repo's Python app conventions

Every service in this folder is a normal app built to
**[`Tutorials/docs/PYTHON_APP_CONVENTIONS.md`](../Tutorials/docs/PYTHON_APP_CONVENTIONS.md)**.
Start each one from **`Tutorials/fastapi-template`**. In short:

- **Shared packages, not copied code:** `wiltech-labs-rest` (envelope, links, dates),
  `wiltech-labs-core` (config, errors, health, database), `wiltech-labs-auth` (API keys,
  Clerk) and `wiltech-labs-ai` (Groq, Workers AI, Ollama, embeddings, Vectorize).
- **Local first:** `uv run uvicorn main:app --app-dir src --port 8001 --reload` works
  without Cloudflare. `src/entry.py` (`fetch = asgi.fetch(app)`) is the only
  Cloudflare-specific file, and it is deployed with `npx wrangler deploy`.
- **Layers:** router → service → repository (only if the service stores data) → database
  adapter. Backend calls happen in the **service** layer through a provider interface, so
  `OCR_PROVIDER` can be switched without touching routers.
- **Routes** are mounted under `/api`. Health is `GET /api/health`, and docs are at `/docs`
  (import them into Postman).
- **Auth** between apps uses `require_api_key(...)` from `wiltech-labs-auth` (an
  `X-Api-Key` header). User-facing endpoints use Clerk.
- **Response envelope** for every successful non-delete response:

  ```json
  {
    "_data": { "ocrResult": { } },
    "_metadata": {},
    "_metaLinks": {},
    "_messages": []
  }
  ```

  The `_data` key is a camelCase constant from the domain's `constants.py`.
  `_messages` can carry e.g. `{"type": "WARNING", "value": "Served from cache"}`.
- **Errors** are `AppError` subclasses, which return `{"detail": "..."}` with a proper
  status: `InvalidInputError` 422, `TooManyRequestsError` 429, `UpstreamError` 502 when a
  backend fails, and `NotConfiguredError` 503 when a key is missing.
- **IDs** are UUID strings. **Dates** are UTC `YYYY-MM-DDTHH:MM:SSZ`.
- **Caching:** hash the input (SHA-256). If the hash is already in KV, D1 or R2, return the
  stored result instead of spending quota again.
- **Composition:** services call each other over HTTP with an API key, or through
  Cloudflare **Service Bindings** when both are Workers.

Suggested layout:

```
cloudflare-microservices/
  README.md                   <- status of each service
  SERVICES.md                 <- this file
  ocr-service/                <- one app per service, from fastapi-template
    src/main.py, src/entry.py
    src/ocr/ (ocr_router.py, ocr_service.py, providers/, schemas.py, constants.py)
    wrangler.jsonc, pyproject.toml, uv.lock, .env.example
  doc-to-markdown-service/
  ...
  postman/                    <- one collection covering every service
```

---

## 4. The services

| # | Service | Input → Output | Default backend | Alternatives | Free-tier fit |
|---|---|---|---|---|---|
| 1 | OCR | PDF/image → text JSON | Groq vision | Workers AI (`toMarkdown` + vision), Gemini, OCR.space, OCRmyPDF at home | ✅ |
| 2 | Doc → Markdown | PDF/DOCX/XLSX/HTML → Markdown | Workers AI `toMarkdown` | Gemini, MarkItDown/Docling at home | ✅✅ |
| 3 | Invoice / Receipt Extractor | PDF/image → structured JSON | OCR (#1) + Groq LLM (JSON) | Gemini (one call), Workers AI | ✅ |
| 4 | Web Reader / Scraper | URL → Markdown/JSON | `fetch` + Python parsing | Browser Rendering, Groq for JSON extraction | ✅ / ⚠️ JS pages |
| 5 | HTML/URL → PDF & Screenshot | HTML/URL → PDF/PNG link | Browser Rendering + R2 | Gotenberg at home | ⚠️ 10 min/day |
| 6 | Image Toolkit | image → resized/converted | Cloudflare image transformations + R2 | imgproxy at home | ✅ |
| 7 | Image Tagger / Captioner | image → caption, tags, NSFW | Groq vision | Workers AI classification/vision, Gemini | ✅ |
| 8 | Speech-to-Text | audio → transcript | Groq Whisper | Workers AI Whisper, faster-whisper at home | ✅ |
| 9 | Text-to-Speech | text → audio link | Workers AI TTS + R2 | Piper at home | ✅ |
| 10 | Translation | text → translated text | Groq LLM | Workers AI m2m100, LibreTranslate at home | ✅✅ |
| 11 | Text Intelligence | text → summary/sentiment/PII/… | Groq LLM | Workers AI, Gemini, Ollama at home | ✅✅ |
| 12 | Semantic Search / RAG | docs → index, question → answer | Workers AI embeddings + Vectorize/D1, Groq for answers | Qdrant + Ollama at home | ✅ |
| 13 | URL Shortener + Analytics | URL → short link | KV + D1 | n/a | ✅✅ |
| 14 | Webhook Inbox & Relay | webhook → stored/forwarded | D1 | n/a | ✅✅ |
| 15 | Notification Hub | message → Telegram/Discord/… | Provider HTTP APIs | Apprise at home | ✅✅ |
| 16 | Uptime & Cron Monitor | URLs → status history | Cron Triggers + D1 | n/a | ✅✅ |
| 17 | File Drop / Pastebin | file/text → expiring link | R2 + KV TTL | n/a | ✅ |
| 18 | QR / Barcode Generator | text → SVG/PNG | Pure-Python `segno` | n/a | ✅✅ |
| 19 | Feed → JSON | RSS/Atom → normalized JSON | `feedparser` | n/a | ✅✅ |
| 20 | CV Parser | DOCX/PDF/image → structured CV JSON | DOCX read in Python, OCR (#1) for PDFs, Groq LLM (JSON) | Workers AI | ✅ |

That's 20 services: #20 was added after the first 19, as the first service picked for
selling to integrators. Start with the ones marked **⭐ Start here**. Each AI service has at
least two free backends, so if one quota runs out you can fall back to another (see
"Provider fallback" in section 6).

---

### 1. OCR Service ⭐ Start here

**What it does:** Upload a PDF or image and get back the extracted text as JSON, page by
page.

**Self-hosted equivalents:** Stirling-PDF (OCR), Paperless-ngx, Tesseract/OCRmyPDF,
docTR.

**Backends** (`OCR_PROVIDER`):
- `groq` (default): send each image to a Groq vision model with "transcribe all text
  verbatim, return JSON". It's fast, and the free tier is generous. Needs `GROQ_API_KEY`.
- `cloudflare`: `env.AI.toMarkdown()` for PDFs that already have a text layer (free), and
  a Workers AI vision model for scans. No key needed, but it uses Neurons.
- `gemini`: Gemini accepts whole PDFs natively, which makes it good for multi-page scans.
  Needs `GEMINI_API_KEY`.
- `ocrspace`: classic OCR with word bounding boxes. Small files only on the free tier.
  Needs `OCRSPACE_API_KEY`.
- `local`: OCRmyPDF or docTR on your home server through Cloudflare Tunnel.

**API:**

```
POST /api/ocr
Content-Type: multipart/form-data
  file=@invoice.pdf          (or url=https://...)
  provider=groq              (optional override)
```

```json
{
  "_data": {
    "ocrResult": {
      "id": "6c1f0f3e-8f0e-4d1b-9a44-2c0d7f3b8e11",
      "mime_type": "application/pdf",
      "provider": "groq",
      "model": "meta-llama/llama-4-scout-17b-16e-instruct",
      "pages": [ { "page": 1, "text": "ACME Ltd\nInvoice #1042\n..." } ],
      "full_text": "ACME Ltd\nInvoice #1042\n...",
      "created_date": "2026-12-01T09:12:44Z"
    }
  },
  "_metadata": {},
  "_metaLinks": {},
  "_messages": []
}
```

**Gotchas:** Vision APIs take **images**, so a scanned PDF must be split into page images
first. Splitting PDFs in Pyodide is CPU-heavy, so prefer `toMarkdown` (text layer),
Gemini (native PDF support) or the home server for PDFs. Cache results by file hash.

**Learning goals:** multipart uploads, file hashing, provider interface + config switch,
`UpstreamError` / `TooManyRequestsError`.

---

### 2. Document → Markdown Converter ⭐ Start here

**What it does:** Converts PDF, DOCX, XLSX, ODT, HTML, CSV and images into clean Markdown.
Markdown is the best format for feeding documents into LLMs.

**Self-hosted equivalents:** Microsoft MarkItDown, IBM Docling, Pandoc servers.

**Backends:** `cloudflare` (default; `env.AI.toMarkdown()`, which is free for documents
and takes several files per call), `gemini`, or `local` (MarkItDown or Docling at home).

```
POST /api/conversions       (multipart: one or more files)
```

`_data.conversions` is a list of `{ name, mime_type, tokens, markdown }`.

**Learning goals:** the simplest useful service. A good first deploy.

---

### 3. Invoice / Receipt / ID Extractor

**What it does:** Turns a document into **structured** fields, not just raw text.

**Self-hosted equivalents:** Paperless-ngx (auto-tagging), Firefly III importers,
commercial tools like Mindee and Veryfi.

**Backends:**
- Default: call the **OCR service** (#1), then a **Groq** LLM in JSON mode with the
  target schema.
- `gemini`: one call that takes the image or PDF plus a JSON schema and returns
  structured output directly.
- Workers AI LLM with JSON mode.

```
POST /api/extractions
  file=@receipt.jpg
  schema=invoice|receipt|business_card|custom
  custom_schema={...JSON Schema...}   (optional)
```

```json
{
  "_data": {
    "extraction": {
      "id": "0b8f…",
      "schema": "invoice",
      "fields": {
        "vendor": "ACME Ltd", "invoice_number": "1042", "date": "2026-11-20",
        "currency": "NZD", "total": 230.00, "tax": 30.00,
        "line_items": [ { "description": "Widget", "qty": 2, "unit_price": 100.0 } ]
      },
      "validated": true
    }
  },
  "_metadata": {},
  "_metaLinks": {},
  "_messages": []
}
```

**Learning goals:** service-to-service calls, validating LLM output against a pydantic
model (a failed validation becomes a retry, then `UpstreamError`).

---

### 4. Web Reader / Scraper

**What it does:** Takes a URL and returns readable content (Markdown), metadata (title,
Open Graph tags, links), or LLM-extracted JSON for a schema you pass in.

**Self-hosted equivalents:** Firecrawl, Jina Reader, Changedetection.io, RSS-Bridge.

**Backends:** a plain `fetch()` plus HTML parsing in Python for static pages (reuses
`03 - web scraping`). Cloudflare **Browser Rendering** (10 min/day) for JavaScript-heavy
pages. **Groq** turns the page text into JSON when `format=json`.

```
POST /api/reads   { "url": "https://example.com/article", "format": "markdown|metadata|links|json", "render_js": false }
```

---

### 5. HTML / URL → PDF & Screenshot

**What it does:** Renders a URL or raw HTML (an invoice template, a report) into a PDF or
PNG, stores it in R2, and returns a link.

**Self-hosted equivalents:** Gotenberg, Browserless, WeasyPrint.

**Backends:** Browser Rendering (`/pdf`, `/screenshot`) + R2. Or `local`: Gotenberg at
home, which also handles Office → PDF through LibreOffice.

```
POST /api/renders  { "html": "<h1>Invoice</h1>...", "output": "pdf", "page_size": "A4" }
```

---

### 6. Image Toolkit

**What it does:** Resize, crop, convert (JPEG/PNG/WebP/AVIF), strip EXIF, and return image
metadata.

**Self-hosted equivalents:** imgproxy, Thumbor, Imaginary.

**Backends:** originals go in R2, and Cloudflare **image transformations** (the Images
binding or `cf.image` on `fetch`) do the pixel work. Using them needs a domain on
Cloudflare, and the monthly free allowance should be verified. `local`: imgproxy at home.
Pillow inside Pyodide will exceed 10 ms on anything but tiny images.

```
POST /api/images                 (upload → returns id)
GET  /api/images/{id}?w=400&h=300&fit=cover&format=webp
```

---

### 7. Image Tagger / Captioner / Moderation

**What it does:** Returns a caption, tags, alt text and a "safe for work" flag for an
image.

**Self-hosted equivalents:** Immich and PhotoPrism machine-learning containers.

**Backends:** **Groq** vision (default, JSON output), Workers AI (cheap ResNet
classification plus a vision LLM), or Gemini.

`_data.imageAnalysis` = `{ caption, alt_text, tags[], nsfw }`.

---

### 8. Speech-to-Text (Transcription)

**What it does:** Upload audio (voice memo, meeting clip) and get a transcript with
timestamps, optionally as WebVTT subtitles.

**Self-hosted equivalents:** Whisper ASR Webservice, faster-whisper, WhisperX.

**Backends:**
- `groq` (default): `whisper-large-v3` / `whisper-large-v3-turbo` through the
  OpenAI-compatible `/audio/transcriptions` endpoint. It is very fast. Free-tier audio
  limits apply (requests per day and audio seconds per hour), so check the console.
- `cloudflare`: Workers AI Whisper.
- `local`: faster-whisper with a GPU at home, for long recordings.

```
POST /api/transcriptions   file=@memo.m4a  format=json|vtt  language=auto
```

`_data.transcription` = `{ text, language, segments[{start,end,text}], vtt }`.

**Gotchas:** upload size limits differ per provider. Split long audio into chunks before
sending it.

---

### 9. Text-to-Speech

**What it does:** Turns text into an audio file. Use it for accessibility, notifications,
or reading articles aloud.

**Self-hosted equivalents:** Piper TTS, Coqui, OpenedAI-Speech.

**Backends:** Workers AI TTS (default) + R2, or `local` (Piper at home). Groq has offered
TTS models at times, so check its models page. Cache by `hash(text + voice)`.

---

### 10. Translation

**What it does:** Translates text, or a batch of strings (e.g. i18n JSON files), and
detects the source language.

**Self-hosted equivalents:** LibreTranslate, Argos Translate.

**Backends:** **Groq** LLM (default; handles tone and context, and keeps the placeholders
in i18n files intact), Workers AI `m2m100` (cheap, literal), or `local` (LibreTranslate
at home).

```
POST /api/translations { "text": ["Hello", "Goodbye"], "source": "auto", "target": "pt" }
```

---

### 11. Text Intelligence (the "Swiss-army LLM")

**What it does:** One service with several small endpoints that every app ends up
needing:

- `POST /api/summaries`: TL;DR, bullet points, or a fixed word count
- `POST /api/sentiments`: positive / neutral / negative, with a score
- `POST /api/classifications`: you pass the labels and it picks one
- `POST /api/redactions`: finds and masks PII. Regex first, LLM second
- `POST /api/entities`: people, orgs, dates, amounts
- `POST /api/keywords`: tags and keywords

**Self-hosted equivalents:** Microsoft Presidio (PII), spaCy servers, Ollama + prompts.

**Backends:** **Groq** (default, fast and free), Workers AI, Gemini, or `local` (Ollama).

**Learning goals:** prompt templates, pydantic models for every LLM output, regex.

---

### 12. Semantic Search / RAG Service

**What it does:** You push documents in, and later ask a question in natural language. It
returns the most relevant passages and, optionally, an answer with citations. Pairs with
#2 (Doc → Markdown).

**Self-hosted equivalents:** AnythingLLM, Khoj, Meilisearch, Qdrant.

**Backends:** `wiltech-labs-ai` already provides the pieces: `get_embedder` (Workers AI
embeddings), `VectorStore` (`DatabaseVectorStore` on D1, `VectorizeVectorStore`, or
`QdrantVectorStore` at home), `reciprocal_rank_fusion` for hybrid search, and
`get_ai(request, "groq")` for the answer step.

```
POST /api/collections/{id}/documents
POST /api/collections/{id}/queries   { "q": "What is our refund policy?", "top_k": 5, "answer": true }
```

---

### 13. URL Shortener + Click Analytics ⭐ Start here

**What it does:** `POST` a long URL to get a short code. `GET /{code}` redirects and
records the click (country, referrer, device).

**Self-hosted equivalents:** Shlink, YOURLS, Kutt, Dub.

**Backends:** KV for `code → url` (fast reads) and D1 for links and click events. Clicks
go through the standard repository/`Database` layer. Cloudflare gives you
`request.cf.country` for free. No AI and no external keys.

**Learning goals:** KV vs D1, redirects, repository layer, collection responses.

---

### 14. Webhook Inbox & Relay

**What it does:** Gives you unique URLs that accept any webhook (Stripe, GitHub, Clerk,
IoT devices). It stores each payload so you can inspect and replay it, checks signatures,
and forwards it to targets with retries.

**Self-hosted equivalents:** webhook.site, Hookdeck, Svix, Convoy.

**Backends:** D1 stores the payloads. Cron or Queues handle retries. HMAC checks are done
in Python.

```
POST /api/inboxes/{id}/events          ← providers send here (no auth, signature-checked)
GET  /api/inboxes/{id}/events          ← list captured events
POST /api/events/{id}/replays
```

---

### 15. Notification Hub

**What it does:** One API to send a message to Telegram, Discord, Slack, ntfy, Pushover or
email. Every other service (and your home server) uses it for alerts.

**Self-hosted equivalents:** Apprise, ntfy, Gotify.

**Backends:** each provider's free HTTP API (`TELEGRAM_BOT_TOKEN`, `DISCORD_WEBHOOK_URL`,
`SLACK_WEBHOOK_URL`, `NTFY_TOPIC`), plus Cloudflare Email Workers for your own verified
addresses.

```
POST /api/notifications { "channels": ["telegram", "discord"], "title": "Backup done", "message": "NAS backup finished in 12m" }
```

---

### 16. Uptime & Cron Monitor

**What it does:** Checks URLs and APIs every N minutes, records status and latency, and
alerts through #15. It also accepts "heartbeat" pings from your cron jobs and backups
("dead man's switch").

**Self-hosted equivalents:** Uptime Kuma, Gatus, Healthchecks.io.

**Backends:** Cron Triggers and D1. It runs **outside** your house, so it still alerts you
when the home server or your internet is down.

---

### 17. File Drop / Pastebin

**What it does:** Upload a file or text snippet and get a share link with an expiry, an
optional password, and an optional "burn after reading" setting.

**Self-hosted equivalents:** PrivateBin, PsiTransfer, Pingvin Share.

**Backends:** R2 stores the files, KV stores metadata with a TTL, and Cron cleans up.
Deleting a drop returns `204 No Content`.

---

### 18. QR Code / Barcode Generator

**What it does:** `GET /api/qr-codes?data=...&format=svg&size=300` returns a QR code. It
can also make Wi-Fi QR codes, vCards and EAN/Code128 barcodes.

**Backends:** pure-Python `segno` and `python-barcode`, with SVG output. No external
calls, and well under 10 ms. Note that image endpoints return the image itself, not the
JSON envelope.

**Learning goals:** the easiest service in the list. A great "hello world" for Python
Workers packages.

---

### 19. Feed → JSON (RSS/Atom Normalizer)

**What it does:** Give it any RSS, Atom or JSON Feed (or a site URL, and it finds the
feed) and get a normalized JSON list of items. It can also merge feeds and filter by
keyword. It can optionally summarise each item through #11.

**Self-hosted equivalents:** FreshRSS, Miniflux, RSS-Bridge, RSSHub.

**Backends:** `fetch()` + `feedparser` (pure Python), with results cached in KV.

---

### 20. CV Parser

**What it does:** Give it a CV (DOCX, PDF, image or plain text) and get structured
JSON: contact details, links, experience, education, skills, languages and
certifications. Dates are normalised to `YYYY-MM` in several languages. It returns
only what the CV states. Options: `redact` profiles (MINIMAL, NAME_BLIND,
AGE_BLIND, DE, BR) and `mask_sensitive` for data minimisation, opt-in
`experience_totals` (plain arithmetic), and opt-in `document_checks` (hidden
text, lines aimed at AI screeners, overlapping dates), stated as facts.

**Why it's separate from #3:** it's sold to a different buyer (job boards, ATS
and recruitment tools), and it promises that **the CV is never stored**. It also
never scores or ranks candidates: AI that evaluates job applicants is high-risk
under the EU AI Act, so it only reads what the CV says.

**Backends:** DOCX is read with the Python standard library (no OCR); PDFs and
images go through #1; Groq (or Workers AI) fills the fields in JSON mode.

---

## 5. Suggested build order (tutorial path)

| Step | Service | New concept introduced |
|---|---|---|
| 1 | QR Generator (#18) | First Python Worker from `fastapi-template`, `pywrangler`, packages |
| 2 | URL Shortener (#13) | KV, D1, repository layer |
| 3 | Text Intelligence (#11) | `get_ai(request, "groq")`, `GROQ_API_KEY` as a Worker secret, prompt → pydantic |
| 4 | Doc → Markdown (#2) | Cloudflare `AI` binding, file uploads |
| 5 | OCR (#1) | Provider interface, `OCR_PROVIDER` switch, caching by hash, 429 handling |
| 6 | Invoice Extractor (#3) | Service-to-service calls, structured output |
| 7 | Speech-to-Text (#8) | Audio uploads, Groq Whisper |
| 8 | Notification Hub (#15) | Several external APIs and their secrets |
| 9 | Uptime Monitor (#16) | Cron Triggers, composing services |
| 10 | Semantic Search (#12) | Embeddings, `VectorStore`, RAG |
| 11+ | The rest | Mix and match |

At each step, add the endpoints to the shared **Postman collection** and write tests for
them, so you end up with a documented, tested API catalog.

---

## 6. Hybrid architecture: Cloudflare edge + free APIs + home server

```
                     ┌──────────────── Cloudflare (free) ─────────────────┐
 apps / scripts ───► │ each service: FastAPI on Python Workers            │
 (X-Api-Key)         │   auth · validate · cache (KV/R2) · envelope       │
                     └──┬──────────────┬──────────────────┬───────────────┘
                        │              │                  │ Cloudflare Tunnel (free)
                        ▼              ▼                  ▼
                 Groq / Gemini /   Workers AI,      Home server (Docker)
                 OCR.space /       toMarkdown,      Ollama, Gotenberg,
                 OpenRouter        Browser Rend.    OCRmyPDF, faster-whisper
```

**Provider fallback.** Because each AI service talks to backends through one provider
interface, a service can take an ordered list such as
`OCR_PROVIDERS=groq,cloudflare,local`. If the first provider returns 429 or fails, the
service tries the next one. The response's `provider` field and an `INFO` message tell the
client which backend answered. This spreads your work across several free tiers.

---

## 7. Gotchas to remember

- **Check package compatibility first.** Pure-Python packages and those bundled with
  Pyodide work, and so does the `openai` client used for Groq. Test with
  `uv run pywrangler dev` before designing around a library.
- **CPU time vs wall time.** A request can take 5 seconds waiting on Groq and still use
  only 3 ms of CPU. Keep the Python thin.
- **Free quotas are the real budget,** and they're per provider. Cache aggressively, log
  usage per service, and use provider fallback.
- **Free tiers aren't for sensitive data.** Check each provider's data-use terms before
  sending private documents. Some free tiers may use inputs to improve their models.
  Route sensitive files to `local` (your home server).
- **Secrets never go in `wrangler.jsonc` or git.** Use `.env` locally and
  `wrangler secret put` on Cloudflare.
- **Limits change.** Re-check the official limits and pricing pages before committing to
  a design.

---

## 8. Sources

- Repo conventions: [`Tutorials/docs/PYTHON_APP_CONVENTIONS.md`](../Tutorials/docs/PYTHON_APP_CONVENTIONS.md)
- Groq example in this repo: [`Tutorials/fastapi-groq-ai`](../Tutorials/fastapi-groq-ai/)
- Cloudflare Workers limits: https://developers.cloudflare.com/workers/platform/limits
- Python Workers packages: https://developers.cloudflare.com/workers/languages/python/packages/
- Python Workers GA: https://blog.cloudflare.com/python-workers-ga/
- Python Workers redux (uv, snapshots): https://blog.cloudflare.com/python-workers-advancements
- Workers AI Markdown conversion: https://developers.cloudflare.com/workers-ai/features/markdown-conversion/
- Workers AI pricing: https://developers.cloudflare.com/workers-ai/platform/pricing/
- Browser Rendering limits: https://developers.cloudflare.com/browser-rendering/limits/
- KV limits: https://developers.cloudflare.com/kv/platform/limits
- D1 limits: https://developers.cloudflare.com/d1/platform/limits
- Groq rate limits: https://console.groq.com/docs/rate-limits
- Groq models: https://console.groq.com/docs/models
- Groq speech-to-text: https://console.groq.com/docs/speech-text
- Groq free tier discussion: https://community.groq.com/t/is-there-a-free-tier-and-what-are-its-limits/790
- Free LLM APIs compared (2026): https://openrouter.ai/blog/tutorials/free-llm-apis-compared/
- Gemini API rate limits: https://ai.google.dev/gemini-api/docs/rate-limits
- Gemini free-tier quota reduction: https://discuss.ai.google.dev/t/clarification-on-gemini-api-free-tier-quota-reduction-and-paid-tier-stability/112941
- OCR.space FAQ: https://ocr.space/faq
- Mistral OCR pricing (DataCamp): https://www.datacamp.com/tutorial/mistral-ocr
- awesome-selfhosted: https://github.com/awesome-selfhosted/awesome-selfhosted
- Self-hosted PDF/document tools: https://selfhostyourself.com/categories/document-processing-pdf-tools
- State of self-hosting 2026: https://dev.to/selfhostingsh/state-of-self-hosting-2026-data-from-315-apps-and-1165-articles-3jcl
