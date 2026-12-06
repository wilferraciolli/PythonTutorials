# Cloudflare microservices

Small, reusable HTTP services that deploy for free on Cloudflare Python
Workers and can be called from any app. [`SERVICES.md`](SERVICES.md) is the
catalogue: 20 services, their backends, and the build order.

Each service is a standalone app in its own folder, with its own
`pyproject.toml`, `uv.lock`, `wrangler.jsonc` and README. They share no code
except the published `wiltech-labs-*` packages from PyPI, so this folder can be
moved to another repository as it is.

They follow the Python app conventions (`Tutorials/docs/PYTHON_APP_CONVENTIONS.md`
in the PythonTutorials repo): FastAPI, `uv`, routes under `/api`, the
`_data` / `_metadata` / `_metaLinks` / `_messages` envelope, `AppError` errors,
and local port `8001`.

[`postman/`](postman/) holds one Postman collection covering every service,
generated from their OpenAPI specs, with tests and request chaining.

## Status

| Step | Service | Folder | Status |
|---|---|---|---|
| 1 | QR / Barcode Generator (#18) | [`qr-service/`](qr-service/) | ✅ Built and tested locally |
| 2 | URL Shortener + Analytics (#13) | [`url-shortener/`](url-shortener/) | ✅ Built and tested locally |
| 3 | Text Intelligence (#11) | [`text-intelligence/`](text-intelligence/) | ✅ Built and tested locally (needs a Groq key to answer) |
| 4 | Doc → Markdown (#2) | [`doc-to-markdown/`](doc-to-markdown/) | ✅ Built and tested locally (PDF/Office need a Cloudflare token) |
| 5 | OCR (#1) | [`ocr-service/`](ocr-service/) | ✅ Built and tested locally (needs a Groq, Gemini or OCR.space key) |
| 6 | Invoice Extractor (#3) | [`invoice-extractor/`](invoice-extractor/) | ✅ Built and tested locally (calls the OCR service; needs a Groq key) |
| 7 | Speech-to-Text (#8) | [`speech-to-text/`](speech-to-text/) | ✅ Built and tested locally (needs a Groq key or Cloudflare token) |
| 8 | Notification Hub (#15) | [`notification-hub/`](notification-hub/) | ✅ Built and tested locally (needs at least one channel's settings) |
| 9 | Uptime Monitor (#16) | [`uptime-monitor/`](uptime-monitor/) | ✅ Built and tested locally (alerts through the Notification Hub) |
| 10 | Semantic Search / RAG (#12) | [`semantic-search/`](semantic-search/) | ✅ Built and tested locally (needs Workers AI for embeddings, Groq for answers) |
| 11 | Feed → JSON (#19) | [`feed-to-json/`](feed-to-json/) | ✅ Built and tested locally |
| 12 | Translation (#10) | [`translation/`](translation/) | ✅ Built and tested locally (needs a Groq key or Workers AI) |
| 13 | Webhook Inbox & Relay (#14) | [`webhook-inbox/`](webhook-inbox/) | ✅ Built and tested locally |
| 14 | File Drop / Pastebin (#17) | [`file-drop/`](file-drop/) | ✅ Built and tested locally |
| 15 | Web Reader / Scraper (#4) | [`web-reader/`](web-reader/) | ✅ Built and tested locally (JSON needs Groq; render_js needs Browser Rendering) |
| 16 | Image Tagger / Captioner (#7) | [`image-tagger/`](image-tagger/) | ✅ Built and tested locally (needs a Groq or Gemini key) |
| 17 | Text-to-Speech (#9) | [`text-to-speech/`](text-to-speech/) | ✅ Built and tested locally (Workers AI Aura or a home TTS server) |
| 18 | HTML/URL → PDF & Screenshot (#5) | [`html-to-pdf/`](html-to-pdf/) | ✅ Built and tested locally (Browser Rendering or Gotenberg) |
| 19 | Image Toolkit (#6) | [`image-toolkit/`](image-toolkit/) | ✅ Built and tested locally (Images binding or imgproxy) |
| 20 | CV Parser (#20) | [`cv-parser/`](cv-parser/) | ✅ Built and tested locally (calls the OCR service for PDFs; needs a Groq key) |

"Tested locally" means the tests pass and the app works under uvicorn. On
2026-12-03 every service also started under `pywrangler dev` (the real
`workerd` runtime with Pyodide) and returned 200 on `/api/health`. The eight
services with an `ai` binding need `wrangler login` first, because local dev
calls Workers AI on Cloudflare. None is deployed yet.

[`REPORT.md`](REPORT.md) is a one-page overview of all 19 services.
