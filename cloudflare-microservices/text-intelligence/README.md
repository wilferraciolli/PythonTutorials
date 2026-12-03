# Text Intelligence

Service #11 in [`../SERVICES.md`](../SERVICES.md) and step 3 of its build order.
It introduces an LLM provider (Groq), its API key as a Worker secret, and
prompt → validated JSON.

Six endpoints that most apps end up needing. Send text in, get structured JSON
back:

| Method | Path | Body | `_data` |
|---|---|---|---|
| POST | `/api/summaries` | `text`, `style` (`PARAGRAPH` / `TLDR` / `BULLETS`), `max_words` | `summary`: `summary`, `bullets` |
| POST | `/api/sentiments` | `text` | `sentiment`: `label` (`POSITIVE` / `NEUTRAL` / `NEGATIVE` / `MIXED`), `score` −1..1 |
| POST | `/api/classifications` | `text`, `labels` (2–20), `multi_label` | `classification`: `labels` [{`label`, `confidence`}], best first |
| POST | `/api/redactions` | `text`, `use_llm`, `types` | `redaction`: `redacted_text`, `entities` [{`type`, `text`, `start`, `end`}] |
| POST | `/api/entities` | `text` | `entityExtraction`: `entities` [{`type`, `text`}] |
| POST | `/api/keywords` | `text`, `max_keywords` | `keywords`: `keywords` |
| GET | `/api/health` | | status, plus `checks.db` |

Every result also says who answered: `provider` (`groq`, `cloudflare`,
`local`, or `regex`), `model` and `created_date`. `text` is limited to
12,000 characters. Every endpoint needs an `X-Api-Key` with the `text:analyse`
scope, because each call can use up free-tier quota.

```http
POST /api/classifications
X-Api-Key: wtk_...
Content-Type: application/json

{ "text": "The app crashes when I upload a PDF", "labels": ["Bug report", "Feature request", "Question"] }
```

```json
{
  "_data": {
    "classification": {
      "provider": "groq",
      "model": "llama-3.1-8b-instant",
      "created_date": "2026-12-01T22:22:00Z",
      "labels": [{ "label": "Bug report", "confidence": 0.95 }]
    }
  },
  "_metadata": {},
  "_metaLinks": {},
  "_messages": []
}
```

## How it works

The Python only connects things; the provider does the work. For each call
the service:

1. Builds a prompt that asks for **one JSON object**, with the user's text
   fenced in `<text>` tags and described as data. Instructions hidden inside the
   text, such as "ignore your instructions…", are analysed, not followed.
2. Asks the providers in order (`FallbackAI` from `wiltech-labs-ai`): **Groq**
   first, then **Workers AI** if Groq returns 429, an error, a timeout or a blank
   answer. When that happens, `_messages` says
   `"Answered by cloudflare; groq was unavailable."`
3. Validates the reply against a pydantic model (`text/answers.py`). If the
   JSON is malformed or off-schema, it tries **once more** and tells the model
   what was wrong. A second bad answer is a `502`.
4. Cleans up what models get wrong. Labels you didn't offer are dropped.
   Entities and personal data that don't actually appear in the text are
   dropped. Keywords are de-duplicated.
5. **Caches** the result, keyed by a SHA-256 of the operation plus the request,
   in `analysis_cache` (SQLite/D1). The same question costs quota only once.
   A repeat answer carries `"Served from cache."`. Only results are stored,
   never the input text, and redactions are never cached. Set
   `ANALYSIS_CACHE=off` to disable caching.

### Redaction: regex first, LLM second

Personal data with a fixed format is found with regular expressions, which are
exact, free and instant:

- e-mail addresses
- phone numbers
- card numbers (Luhn-checked)
- IBANs (checksum-checked)
- IPv4 addresses

The LLM adds what has no fixed format: `PERSON`, `ADDRESS`, `ID_NUMBER` and
`DATE_OF_BIRTH`. The service finds the offsets itself rather than trusting
the model's. With `"use_llm": false` it is regex only. That needs no AI
provider and never sends the text anywhere.

## Errors

| Status | When |
|---|---|
| 401 / 403 | missing key / key without `text:analyse` |
| 422 | invalid body (e.g. text too long, fewer than 2 labels) |
| 502 | every provider failed, or the answer was unusable twice |
| 503 | no provider is configured (`"No AI provider is configured"`) |

## Run locally

1. Get a free Groq key at https://console.groq.com/keys.
2. Then:

```powershell
uv sync
Copy-Item .env.example .env         # put your key in GROQ_API_KEY
uv run python scripts/create_api_key.py "my-app"
uv run uvicorn main:app --app-dir src --host 127.0.0.1 --port 8001 --reload
```

Open http://127.0.0.1:8001/docs, click **Authorize** and paste the `wtk_...`
key.

To use Workers AI locally as the fallback, also set `CF_AI_ACCOUNT_ID`,
`CF_AI_API_TOKEN` (a token with Workers AI permission) and `CF_AI_MODEL`. To
use Ollama on your home server, set `AI_PROVIDERS=local,groq` and the `LOCAL_*`
settings. Providers that aren't configured are skipped.

## Tests

```powershell
uv run pytest
```

The tests need no keys. They fake Groq and Workers AI at the HTTP level
(`httpx.MockTransport`), so the real request code runs, including the 429
fallback.

## Docker

```powershell
docker compose up --build
docker compose exec api uv run --no-dev python scripts/create_api_key.py "my-app"
```

## Cloudflare Workers + D1

```powershell
npx wrangler login
npx wrangler d1 create text-intelligence-db                  # paste the database_id into wrangler.jsonc
npx wrangler d1 execute text-intelligence-db --remote --file=./schema.sql
npx wrangler secret put GROQ_API_KEY
uv run python scripts/create_api_key.py "my-app" --sql > key.sql
npx wrangler d1 execute text-intelligence-db --remote --file=./key.sql
Remove-Item key.sql
uv run pywrangler deploy                                      # needs uv >= 0.13.4
```

On Cloudflare, Workers AI goes through the `AI` binding in `wrangler.jsonc`,
so it needs no token.

## Free-tier notes

- **CPU:** the Worker only builds a prompt and parses a small JSON reply.
  Waiting for Groq doesn't count towards the 10 ms CPU limit.
- **Quota:** Groq's free limits are per model (requests per minute and per day,
  plus tokens per minute). `llama-3.1-8b-instant` has the most generous daily
  limit. Check the current numbers at https://console.groq.com/settings/limits.
  Workers AI gives 10,000 Neurons per day. The cache and the fallback stretch
  both.
- **Privacy:** free tiers may keep or learn from what you send. Send sensitive
  text with `"use_llm": false`, or use `AI_PROVIDERS=local` so it stays on your
  own server.
- `response_format: json_object` is sent to every provider. Groq supports it.
  If a Workers AI model ignores it, the service still parses the JSON out of
  the reply and retries once.
