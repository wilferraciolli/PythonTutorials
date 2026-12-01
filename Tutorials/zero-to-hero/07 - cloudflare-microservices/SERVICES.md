# 07 - Reusable Python Microservices on Cloudflare (Free Tier)

A catalog of small, single-purpose HTTP services you can write in Python, deploy to
**Cloudflare Python Workers** for free, and reuse from any app (scripts, websites,
other services, n8n/Zapier flows, mobile apps).

Each service follows the same pattern: **send a file / URL / text in, get JSON back.**

The ideas come from what people commonly self-host on home servers. Projects like
Stirling-PDF, Gotenberg, imgproxy, Paperless-ngx, LibreTranslate, Uptime Kuma, Shlink,
ntfy/Apprise, Whisper ASR and Firecrawl all appear in awesome-selfhosted lists. Each one
is redesigned here to fit Cloudflare's serverless free tier.

---

## 1. The ground rules: what "free on Cloudflare" really means

Python Workers run on **Pyodide**, which is CPython compiled to WebAssembly. That brings
some hard constraints, and every service below is designed around them.

| Resource | Free plan (verify on the limits page before relying on it) |
|---|---|
| Worker requests | **100,000 / day** (resets 00:00 UTC) |
| CPU time per request | **10 ms**. Waiting on `fetch()`, KV, D1, R2 or AI calls does **not** count |
| Worker bundle size | 64 MiB uncompressed (older docs say 3 MB gzipped) |
| Subrequests | 50 per request |
| Workers AI | **10,000 Neurons / day** (LLMs, vision, Whisper, embeddings, translation) |
| `AI.toMarkdown()` | Free for PDF, Office and HTML conversion. Images use Neurons (vision model) |
| Browser Rendering | **10 browser-minutes / day**, 3 concurrent browsers |
| KV | 100k reads/day, 1k writes/day |
| D1 (SQLite) | 10 DBs, 500 MB each, 5 GB total. Daily read/write caps apply |
| R2 (object storage) | ~10 GB storage free (verify current numbers) |
| Cron Triggers | Included |

### The most important consequence

> **Don't do heavy computation in Python. Delegate it to a Cloudflare binding.**

10 ms of CPU is enough to parse JSON, validate input and call another service. It is
**not** enough to run Tesseract, PyMuPDF, Pillow resizing on large images, or pandas on
big files. Packages with native C extensions that haven't been compiled to WebAssembly
won't install at all. So the pattern is:

```
client ──► Python Worker (validate, auth, shape JSON) ──► Workers AI / toMarkdown / Browser Rendering / R2 / D1
                                                       ◄── result
        ◄── clean JSON response
```

### When a service doesn't fit the free tier

Some tools need native binaries: Tesseract, LibreOffice, ffmpeg, Chromium with custom
fonts. For those you have two options:

1. **Home server + Cloudflare Tunnel (free).** Run the container at home (e.g. Docker on
   a mini PC or Raspberry Pi), expose it with `cloudflared`, and put a Python Worker in
   front of it for auth, rate limiting and caching. This is what most homelab users do.
2. **Cloudflare Containers.** Real Docker containers on Cloudflare, but they need the
   **Workers Paid** plan (~$5/month).

Each service below lists a **Plan B** for when you outgrow the free tier.

---

## 2. Shared conventions (build these once, reuse everywhere)

Build one small internal library, e.g. `common/`, that every service copies or vendors in.

- **Framework:** FastAPI (supported in Python Workers) or a plain `on_fetch` handler for
  the smallest, fastest services.
- **Auth:** `Authorization: Bearer <key>`, with the key stored as a Worker secret
  (`wrangler secret put API_KEY`).
- **Response envelope.** Every service returns the same shape:

  ```json
  {
    "ok": true,
    "service": "ocr",
    "version": "1.0.0",
    "data": { },
    "meta": { "duration_ms": 412, "source": "workers-ai:llama-3.2-11b-vision" },
    "error": null
  }
  ```

- **Errors:** `{"ok": false, "error": {"code": "FILE_TOO_LARGE", "message": "..."}}`,
  with a matching HTTP status code.
- **Input:** `multipart/form-data` for files, JSON for everything else. Accept a `url`
  field as an alternative to uploading a file.
- **Health:** `GET /health` returns `{"ok": true}`.
- **Docs:** `GET /openapi.json` (FastAPI gives you this for free), which you can import
  into Postman.
- **Limits:** reject files over a configured size. Rate-limit per API key with KV or the
  Rate Limiting binding.
- **Caching:** hash the input (SHA-256). If the hash is already in KV or R2, return the
  cached JSON instead of spending Neurons again.
- **Composition:** services can call each other through **Service Bindings**
  (Worker-to-Worker, no public hop). For example, the Invoice service calls the OCR
  service.

Suggested repo layout:

```
07 - cloudflare-microservices/
  SERVICES.md            <- this file
  common/                <- auth, envelope, errors, caching helpers
  ocr/                   <- one folder per service
    src/entry.py
    wrangler.toml
    pyproject.toml
    tests/
  doc-to-markdown/
  ...
  postman/               <- one collection covering every service
```

---

## 3. The services

Quick overview:

| # | Service | Input → Output | Main Cloudflare building block | Free-tier fit |
|---|---|---|---|---|
| 1 | OCR | PDF/image → JSON text + blocks | Workers AI vision + `toMarkdown` | ✅ Good (watch Neurons) |
| 2 | Doc → Markdown | PDF/DOCX/XLSX/HTML → Markdown JSON | `AI.toMarkdown()` | ✅ Excellent |
| 3 | Invoice / Receipt Extractor | PDF/image → structured JSON | Workers AI LLM (JSON mode) | ✅ Good |
| 4 | Web Reader / Scraper | URL → clean Markdown/JSON | Browser Rendering | ⚠️ 10 min/day |
| 5 | HTML/URL → PDF & Screenshot | HTML/URL → PDF/PNG in R2 | Browser Rendering + R2 | ⚠️ 10 min/day |
| 6 | Image Toolkit | image → resized/converted + metadata | Image transformations, R2 | ✅ Good |
| 7 | Image Tagger / Captioner | image → tags, caption, NSFW flag | Workers AI vision/classification | ✅ Good |
| 8 | Speech-to-Text | audio → transcript JSON | Workers AI Whisper | ✅ Short clips |
| 9 | Text-to-Speech | text → audio URL | Workers AI TTS + R2 | ✅ Good |
| 10 | Translation | text → translated text | Workers AI m2m100 | ✅ Excellent |
| 11 | Text Intelligence | text → summary/sentiment/PII/classify | Workers AI LLM | ✅ Good |
| 12 | Semantic Search / RAG | docs → embeddings, query → matches | Workers AI embeddings + Vectorize + D1 | ✅ Good |
| 13 | URL Shortener + Analytics | URL → short link, clicks | KV + D1 | ✅ Excellent |
| 14 | Webhook Inbox & Relay | any webhook → stored, inspected, forwarded | D1 (+ Queues) | ✅ Excellent |
| 15 | Notification Hub | message → Telegram/Discord/Slack/email/ntfy | `fetch` + Email Workers | ✅ Excellent |
| 16 | Uptime & Cron Monitor | list of URLs → status history | Cron Triggers + D1 | ✅ Excellent |
| 17 | File Drop / Pastebin | file/text → expiring share link | R2 + KV TTL | ✅ Good |
| 18 | QR / Barcode Generator | text → SVG/PNG | Pure-Python `segno` | ✅ Excellent |
| 19 | Feed → JSON | RSS/Atom/URL → normalized JSON | `feedparser` (pure Python) | ✅ Excellent |

That's 19 services, nearly double the 10 you asked for. Start with the ones marked
**⭐ Start here** below.

---

### 1. OCR Service ⭐ Start here

**What it does:** Upload a PDF or image and get back the extracted text as JSON, page by
page, with optional layout blocks.

**Self-hosted equivalents:** Stirling-PDF (OCR feature), Paperless-ngx's OCR pipeline,
Tesseract/OCRmyPDF, docTR.

**How it works on Cloudflare:**
- **PDFs with a text layer:** `env.AI.toMarkdown()` extracts the text. This is free and
  fast.
- **Images and scanned PDFs:** use a Workers AI vision model (e.g. a Llama vision model),
  prompted to "transcribe all text verbatim, return JSON".
- The Python Worker only routes the request, calls the AI binding, and shapes the JSON.

**API:**

```
POST /ocr
Content-Type: multipart/form-data
  file=@invoice.pdf          (or url=https://...)
  mode=auto|text|vision      (default auto)
  pages=1-3                  (optional)
```

```json
{
  "ok": true,
  "service": "ocr",
  "data": {
    "pages": [
      { "page": 1, "text": "ACME Ltd\nInvoice #1042\n...", "confidence": null }
    ],
    "full_text": "ACME Ltd\nInvoice #1042\n...",
    "language": "en",
    "mime_type": "application/pdf"
  },
  "meta": { "method": "toMarkdown", "duration_ms": 380 }
}
```

**Free-tier notes:** Vision calls use Neurons, so cache results by file hash. Large
multi-page scanned PDFs will burn through the daily budget quickly.

**Plan B:** OCRmyPDF or docTR in a container on your home server behind Cloudflare
Tunnel. The Worker keeps the same API and just forwards the request.

**Learning goals:** multipart uploads, file hashing, AI bindings, prompt-to-JSON.

---

### 2. Document → Markdown Converter ⭐ Start here

**What it does:** Converts PDF, DOCX, XLSX, ODT, HTML, CSV and images into clean Markdown
in a JSON envelope. Markdown is the best format for feeding documents into LLMs.

**Self-hosted equivalents:** Microsoft MarkItDown, IBM Docling, Pandoc servers, Gotenberg
(the reverse direction).

**How it works:** almost a direct wrapper around `env.AI.toMarkdown()`, which accepts
several files in one call.

**API:**

```
POST /convert        (multipart: one or more files)
```

```json
{
  "ok": true,
  "data": {
    "documents": [
      { "name": "report.docx", "mime_type": "application/vnd...", "tokens": 1840, "markdown": "# Q3 Report\n..." }
    ]
  }
}
```

**Free-tier notes:** document conversions are free. Images use Neurons.

**Learning goals:** the simplest possible useful service. A good first deploy.

---

### 3. Invoice / Receipt / ID Extractor

**What it does:** Turns a document into **structured** fields, not just raw text.

**Self-hosted equivalents:** Paperless-ngx (auto-tagging), Firefly III receipt importers,
commercial tools like Mindee and Veryfi.

**How it works:** calls the **OCR service** (#1) through a Service Binding, then sends the
text to a Workers AI LLM with JSON mode / a JSON schema. The caller can pass its own schema.

**API:**

```
POST /extract
  file=@receipt.jpg
  schema=invoice|receipt|business_card|custom
  custom_schema={...JSON Schema...}   (optional)
```

```json
{
  "ok": true,
  "data": {
    "vendor": "ACME Ltd",
    "invoice_number": "1042",
    "date": "2026-11-20",
    "currency": "NZD",
    "total": 230.00,
    "tax": 30.00,
    "line_items": [ { "description": "Widget", "qty": 2, "unit_price": 100.0 } ]
  },
  "meta": { "schema": "invoice", "validated": true }
}
```

**Learning goals:** service-to-service calls, JSON Schema validation with `pydantic`, LLM
structured output.

---

### 4. Web Reader / Scraper

**What it does:** Takes a URL and returns readable content (Markdown), metadata (title,
description, Open Graph tags, links), or LLM-extracted JSON.

**Self-hosted equivalents:** Firecrawl, Jina Reader, Changedetection.io, RSS-Bridge.

**How it works:**
- Static pages: a plain `fetch()` plus HTML parsing in Python (cheap).
- JavaScript-heavy pages: Cloudflare **Browser Rendering**, which has ready-made
  `/markdown`, `/json`, `/links` and `/scrape` endpoints.

**API:**

```
POST /read   { "url": "https://example.com/article", "format": "markdown|metadata|links|json", "render_js": false }
```

**Free-tier notes:** use `render_js: true` sparingly, because you only get 10 browser
minutes per day. Cache results by URL in KV for a few hours.

**Learning goals:** reuses what you learned in `03 - web scraping`, now as an API.

---

### 5. HTML / URL → PDF & Screenshot

**What it does:** Renders a URL or raw HTML (an invoice template, a report) into a PDF or
PNG. It stores the file in R2 and returns a download link.

**Self-hosted equivalents:** Gotenberg, Browserless, wkhtmltopdf/WeasyPrint servers.

**How it works:** Browser Rendering's `/pdf` and `/screenshot` endpoints, plus R2 for
storage, plus a signed or expiring URL.

**API:**

```
POST /render  { "html": "<h1>Invoice</h1>...", "output": "pdf", "page_size": "A4" }
POST /render  { "url": "https://example.com", "output": "png", "width": 1280, "full_page": true }
```

```json
{ "ok": true, "data": { "file_url": "https://files.example.dev/r/8f3a...pdf", "bytes": 48213, "expires_at": "2026-12-08T00:00:00Z" } }
```

**Plan B:** Gotenberg on your home server behind Tunnel. You'll want it for Office → PDF
conversion, which needs LibreOffice.

---

### 6. Image Toolkit

**What it does:** Resize, crop, convert (JPEG/PNG/WebP/AVIF), strip EXIF, and return image
metadata (dimensions, format, dominant colours).

**Self-hosted equivalents:** imgproxy, Thumbor, Imaginary.

**How it works:** store originals in R2, then use Cloudflare **image transformations**
(`cf.image` options on `fetch`, or the Images binding) for the pixel work. Keep Python for
validation and metadata. Doing Pillow resizes in Pyodide will exceed 10 ms on anything but
tiny images.

**API:**

```
POST /images            (upload → returns id)
GET  /images/{id}?w=400&h=300&fit=cover&format=webp
GET  /images/{id}/info
```

**Free-tier notes:** image transformations have a monthly free allowance. Check the
current number. Using them needs a domain on Cloudflare.

---

### 7. Image Tagger / Captioner / Moderation

**What it does:** Returns a caption, tags, detected objects and a "safe for work" flag for
an image. Useful for photo libraries, alt text and upload moderation.

**Self-hosted equivalents:** Immich and PhotoPrism machine-learning containers, NSFW
detectors.

**How it works:** Workers AI image classification (ResNet-style), object detection, and a
vision LLM for captions and alt text.

```json
{ "ok": true, "data": { "caption": "A brown dog running on a beach", "tags": ["dog","beach","outdoor"], "objects": [{"label":"dog","score":0.97,"box":[12,40,300,280]}], "nsfw": false } }
```

---

### 8. Speech-to-Text (Transcription)

**What it does:** Upload audio (voice memo, meeting clip) and get a transcript with
timestamps.

**Self-hosted equivalents:** Whisper ASR Webservice, faster-whisper, WhisperX.

**How it works:** Workers AI Whisper models.

```json
{ "ok": true, "data": { "text": "Hi team...", "language": "en", "segments": [ { "start": 0.0, "end": 3.2, "text": "Hi team" } ], "vtt": "WEBVTT\n..." } }
```

**Free-tier notes:** good for short clips. For long recordings, chunk them and queue the
chunks, or use a home-server Whisper with a GPU (Plan B).

---

### 9. Text-to-Speech

**What it does:** Turns text into an audio file. Use it for accessibility, notifications,
or reading articles aloud.

**Self-hosted equivalents:** Piper TTS, Coqui, OpenedAI-Speech.

**How it works:** a Workers AI TTS model generates the audio, R2 stores it, and the
response returns a URL. Cache by `hash(text + voice)`.

---

### 10. Translation

**What it does:** Translates text, or a batch of strings (e.g. i18n JSON files), and
detects the source language.

**Self-hosted equivalents:** LibreTranslate, Argos Translate.

**How it works:** Workers AI translation model (m2m100), with an LLM fallback for
tone-aware translations.

```
POST /translate { "text": ["Hello", "Goodbye"], "source": "auto", "target": "pt" }
```

```json
{ "ok": true, "data": { "source": "en", "target": "pt", "translations": ["Olá", "Adeus"] } }
```

---

### 11. Text Intelligence (the "Swiss-army LLM")

**What it does:** One service with several small endpoints that every app ends up
needing:

- `/summarize`: TL;DR, bullet points, or a fixed word count
- `/sentiment`: positive / neutral / negative, with a score
- `/classify`: you pass the labels and it picks one
- `/redact`: finds and masks PII (emails, phones, names, card numbers). Regex first, LLM
  second
- `/extract`: entities (people, orgs, dates, amounts)
- `/keywords`: tags and keywords

**Self-hosted equivalents:** Microsoft Presidio (PII), spaCy servers, Ollama + prompts.

**Learning goals:** prompt templates, `pydantic` models for every response, regex.

---

### 12. Semantic Search / RAG Service

**What it does:** You push documents in, and later ask a question in natural language. It
returns the most relevant passages and, optionally, an answer with citations. Pairs
naturally with #2 (Doc → Markdown).

**Self-hosted equivalents:** AnythingLLM, Khoj, Meilisearch (hybrid search), Qdrant.

**How it works:** Workers AI embedding model, **Vectorize** (vector DB), D1 for document
text and metadata, and an LLM for the answer step.

```
POST /collections/{name}/documents   { "id": "doc1", "text": "...", "metadata": {...} }
POST /collections/{name}/query       { "q": "What is our refund policy?", "top_k": 5, "answer": true }
```

---

### 13. URL Shortener + Click Analytics ⭐ Start here

**What it does:** `POST` a long URL to get a short code. `GET /{code}` redirects and
records the click (country, referrer, device).

**Self-hosted equivalents:** Shlink, YOURLS, Kutt, Dub.

**How it works:** KV for `code → url` (fast reads), and D1 for click events. Cloudflare
gives you `request.cf.country` for free.

```json
{ "ok": true, "data": { "code": "x7Kp2", "short_url": "https://go.example.dev/x7Kp2", "clicks": 0 } }
```

**Learning goals:** KV vs D1, redirects, SQL. No AI needed, and it's 100% free.

---

### 14. Webhook Inbox & Relay

**What it does:** Gives you unique URLs that accept any webhook (Stripe, GitHub, Shopify,
IoT devices). It stores each payload so you can inspect and replay it, optionally checks
signatures, and forwards it to one or more targets with retries.

**Self-hosted equivalents:** webhook.site, Hookdeck, Svix, Convoy.

**How it works:** D1 stores the payloads. Retries use Queues or Cron. HMAC signature
checks are done in Python.

```
POST /in/{inbox_id}                  ← providers send here
GET  /inboxes/{inbox_id}/events      ← list captured events
POST /events/{id}/replay
```

**Learning goals:** HMAC, idempotency, retries. Very useful when you test APIs with
Postman.

---

### 15. Notification Hub

**What it does:** One API to send a message to Telegram, Discord, Slack, ntfy, Pushover or
email. Every other service (and your home server) uses it to alert you.

**Self-hosted equivalents:** Apprise, ntfy, Gotify.

**How it works:** plain `fetch()` calls to each provider's webhook or bot API. Email goes
through Cloudflare Email Workers, which can send to your verified addresses. Channel
credentials are stored as Worker secrets.

```
POST /notify { "channels": ["telegram", "discord"], "title": "Backup done", "message": "NAS backup finished in 12m", "priority": "normal" }
```

---

### 16. Uptime & Cron Monitor

**What it does:** Checks a list of URLs and APIs every N minutes, records status and
latency, and alerts through #15 when something goes down. It can also receive
"heartbeat" pings from your cron jobs and backups ("dead man's switch").

**Self-hosted equivalents:** Uptime Kuma, Gatus, Healthchecks.io.

**How it works:** Cron Triggers run the checks, D1 stores the history, and the Service
Binding to #15 sends alerts. It also exposes `GET /status` JSON for a status page.

**Why this is nice:** your monitor runs **outside** your house, so it still works when
your home server or internet is down.

---

### 17. File Drop / Pastebin

**What it does:** Upload a file or text snippet and get a share link with an expiry
(1h / 1d / 7d), an optional password, and an optional "burn after reading" setting.

**Self-hosted equivalents:** PrivateBin, PsiTransfer, Pingvin Share, Pastefy.

**How it works:** R2 stores the files, KV stores metadata with a TTL, and Cron cleans up
expired files.

---

### 18. QR Code / Barcode Generator

**What it does:** `GET /qr?data=...&format=svg&size=300` returns a QR code. It can also
make Wi-Fi QR codes, vCards and EAN/Code128 barcodes.

**Self-hosted equivalents:** QR code generator containers, Barcode Buddy.

**How it works:** pure-Python `segno` (QR) and `python-barcode`. SVG output is cheap and
stays well within 10 ms. Responses are cached at the edge.

**Learning goals:** the easiest service in the list, with no bindings at all. A great
"hello world" for Python Workers packages.

---

### 19. Feed → JSON (RSS/Atom Normalizer)

**What it does:** Give it any RSS, Atom or JSON Feed (or a site URL, and it finds the
feed) and get a normalized JSON list of items. It can also merge several feeds into one
and filter by keyword.

**Self-hosted equivalents:** FreshRSS, Miniflux, RSS-Bridge, RSSHub.

**How it works:** `fetch()` the feeds, parse them with `feedparser` (pure Python), and
cache the results in KV for 15 minutes.

---

## 4. Suggested build order (tutorial path)

| Step | Service | New concept introduced |
|---|---|---|
| 1 | QR Generator (#18) | First Python Worker, `wrangler`/`pywrangler`, packages |
| 2 | URL Shortener (#13) | KV, D1, redirects |
| 3 | Doc → Markdown (#2) | AI binding, file uploads |
| 4 | OCR (#1) | Vision models, caching by hash |
| 5 | Invoice Extractor (#3) | Service Bindings, structured LLM output, pydantic |
| 6 | Notification Hub (#15) | Secrets, calling external APIs |
| 7 | Uptime Monitor (#16) | Cron Triggers, composing services |
| 8 | Webhook Inbox (#14) | HMAC, idempotency, retries |
| 9 | Semantic Search (#12) | Embeddings, Vectorize, RAG |
| 10 | Web Reader + Render (#4, #5) | Browser Rendering, R2 |
| 11+ | The rest | Mix and match |

At each step, add the endpoints to the shared **Postman collection** and write tests for
them, so you end up with a documented, tested API catalog.

---

## 5. Hybrid architecture: Cloudflare edge + home server

This is the setup many homelab users settle on:

```
                    ┌──────────── Cloudflare (free) ─────────────┐
 apps / scripts ──► │  api-gateway Worker (auth, rate limit)     │
                    │    ├─► ocr, doc2md, translate, ... Workers │──► Workers AI, R2, D1, KV
                    │    └─► heavy-* routes ──────────────┐      │
                    └─────────────────────────────────────┼──────┘
                                                          │ Cloudflare Tunnel (free)
                                       ┌──────────────────▼─────────────────┐
                                       │ Home server (Docker)               │
                                       │  Gotenberg, OCRmyPDF, Whisper GPU, │
                                       │  Ollama, Stirling-PDF              │
                                       └────────────────────────────────────┘
```

- Callers only ever see one API surface and one API key.
- Light work stays at the edge for free. Heavy work goes home, with no port forwarding
  needed.
- If the home server is offline, the gateway can fall back to the Workers AI version.

---

## 6. Gotchas to remember

- **Check package compatibility first.** Pure-Python packages and those bundled with
  Pyodide work. Anything that needs native C extensions not compiled to WebAssembly
  won't. Test with `pywrangler dev` before designing around a library.
- **CPU time vs wall time.** A request can take 5 seconds waiting on AI and still use only
  3 ms of CPU. Keep Python logic thin.
- **Neurons are the real budget.** 10k per day goes fast with vision and LLM calls. Cache
  aggressively and log Neuron usage per service.
- **Cold starts.** Python Workers use memory snapshots to start faster, but keep imports
  lean anyway: import inside handlers when you can, and avoid huge dependency trees.
- **Secrets never go in `wrangler.toml`.** Use `wrangler secret put`.
- **Limits change.** Several numbers above changed during 2025–2026. Re-check the
  official limits and pricing pages before committing to a design.

---

## 7. Sources

- Cloudflare Workers limits: https://developers.cloudflare.com/workers/platform/limits
- Python Workers packages: https://developers.cloudflare.com/workers/languages/python/packages/
- Python Workers GA announcement: https://blog.cloudflare.com/python-workers-ga/
- Python Workers redux (uv, snapshots): https://blog.cloudflare.com/python-workers-advancements
- Workers AI Markdown conversion: https://developers.cloudflare.com/workers-ai/features/markdown-conversion/
- Workers AI pricing (10k Neurons/day free): https://developers.cloudflare.com/workers-ai/platform/pricing/
- Browser Rendering limits: https://developers.cloudflare.com/browser-rendering/limits/
- KV limits: https://developers.cloudflare.com/kv/platform/limits
- D1 limits: https://developers.cloudflare.com/d1/platform/limits
- awesome-selfhosted: https://github.com/awesome-selfhosted/awesome-selfhosted
- Self-hosted PDF/document tools overview: https://selfhostyourself.com/categories/document-processing-pdf-tools
- State of self-hosting 2026: https://dev.to/selfhostingsh/state-of-self-hosting-2026-data-from-315-apps-and-1165-articles-3jcl
