# Image Tagger / Captioner

Service #7 in [`../SERVICES.md`](../SERVICES.md).

Send an image and get back:

- a caption;
- short alt text for accessibility;
- tags and the main objects;
- any readable text in the image;
- a "not safe for work" flag with a reason.

| Method | Path | Auth | Returns |
|---|---|---|---|
| POST | `/api/image-analyses` | `images:analyse` | `imageAnalysis` |
| GET | `/api/health` | public | status, plus `checks.db` |

```powershell
curl.exe -H "X-Api-Key: wtk_..." -F "file=@cat.jpg" -F "language=en" http://127.0.0.1:8001/api/image-analyses
```

```json
{
  "_data": {
    "imageAnalysis": {
      "name": "cat.jpg", "mime_type": "image/jpeg", "size_bytes": 214332, "sha256": "…",
      "caption": "A ginger cat asleep on a laptop keyboard.",
      "alt_text": "Ginger cat sleeping on a laptop",
      "tags": ["cat", "laptop", "sleeping", "pet", "home office"],
      "objects": ["cat", "laptop"],
      "text_in_image": null,
      "nsfw": false, "nsfw_reason": null,
      "provider": "GROQ", "model": "meta-llama/llama-4-scout-17b-16e-instruct", "language": "en",
      "cached": false, "created_date": "2026-12-02T10:00:00Z"
    }
  },
  "_metadata": {}, "_metaLinks": {}, "_messages": []
}
```

Form fields: `file` (PNG, JPEG, WebP or GIF) and `language` (ISO 639-1, the
language for the caption, alt text and tags; default `en`).

## How it works

- **Providers:** `IMAGE_PROVIDERS` (default `GROQ,GEMINI`). Groq's Llama 4
  Scout takes images up to 4 MB; Gemini takes up to about 14 MB. A provider
  is skipped when its key isn't set or the image is too big for it. A rate
  limit or failure moves on to the next provider, and `_messages` says so. If
  all are rate-limited the response is `429`; if all fail, `502`; if none is
  configured, `503`.
- **Validation:** the model must return JSON matching `VisionAnswer`. Tags and
  objects are lower-cased, de-duplicated and capped at 20, and blank text
  becomes `null`. A wrong answer gets one retry with the reason, then the next
  provider is tried.
- **Moderation:** `nsfw` covers nudity, sexual content, graphic violence and
  gore. A flagged image also gets a `WARNING`. It's a model's judgement, not a
  guarantee, so keep a person in the loop for anything that matters.
- **Prompt injection:** text inside the image is described, never followed.
- **Cache:** results are cached by the image's SHA-256 plus the language. The
  image itself isn't stored.

Not built (from SERVICES.md): Workers AI as a provider. Its vision models take
images as byte arrays, and the ResNet classifier gives labels but no captions.

## Run locally

```powershell
uv sync
Copy-Item .env.example .env       # GROQ_API_KEY and/or GEMINI_API_KEY
uv run python scripts/create_api_key.py "my-app"
uv run uvicorn main:app --app-dir src --host 127.0.0.1 --port 8001 --reload
```

## Tests

```powershell
uv run pytest
```

Groq and Gemini are faked at the HTTP level with their response shapes.

## Cloudflare Workers + D1

```powershell
npx wrangler d1 create image-tagger-db                          # paste the database_id into wrangler.jsonc
npx wrangler d1 execute image-tagger-db --remote --file=./schema.sql
npx wrangler secret put GROQ_API_KEY
uv run python scripts/create_api_key.py "my-app" --sql > key.sql
npx wrangler d1 execute image-tagger-db --remote --file=./key.sql
Remove-Item key.sql
uv run pywrangler deploy                                         # needs uv >= 0.13.4
```
