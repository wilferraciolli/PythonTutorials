# Text to Speech

Service #9 in [`../SERVICES.md`](../SERVICES.md).

Text in, MP3 out. Use it for accessibility, spoken notifications, or reading
an article aloud. Each recording is stored and reused, so the same sentence
is only generated once.

| Method | Path | Auth | Returns |
|---|---|---|---|
| POST | `/api/speech` | `speech:create` | `speech` with `audio_url` (or the MP3 itself with `delivery: "AUDIO"`) |
| GET | `/audio/{hash}.mp3` | public | the stored MP3, cacheable forever |
| GET | `/api/health` | public | status, plus `checks.db` |

```http
POST /api/speech
{ "text": "Your backup finished in twelve minutes.", "language": "en", "voice": "orion" }
```

```json
{
  "_data": {
    "speech": {
      "audio_url": "https://text-to-speech.<you>.workers.dev/audio/9f2c….mp3",
      "content_type": "audio/mpeg", "size_bytes": 48211, "characters": 39,
      "language": "en", "voice": "orion", "provider": "CLOUDFLARE", "model": "@cf/deepgram/aura-2-en",
      "cached": false, "created_date": "2026-12-02T10:30:00Z"
    }
  },
  "_metadata": {}, "_metaLinks": {}, "_messages": []
}
```

```html
<audio controls src="https://text-to-speech.<you>.workers.dev/audio/9f2c….mp3"></audio>
```

## Engines

| `provider` | What | Languages | Voices |
|---|---|---|---|
| `CLOUDFLARE` | Workers AI **Deepgram Aura** (`@cf/deepgram/aura-2-en`, `aura-2-es`) | English, Spanish | en: `luna` (default), `orion`, `zeus`, `athena`, … (40); es: `aquila` (default), `celeste`, `javier`, … (10) |
| `OPENAI` | any OpenAI-compatible `POST /audio/speech`: openedai-speech or Kokoro-FastAPI with Piper voices on your **home server**, or a hosted provider | whatever its voices speak | `TTS_OPENAI_VOICE` or the request's `voice` |

`TTS_PROVIDERS` (default `CLOUDFLARE,OPENAI`) sets the order. Engines that
can't speak the requested language are skipped. A failure or rate limit moves
on to the next engine, and `_messages` says so. If every engine is
rate-limited the response is `429`; none configured is `503`; no engine for
the language is `422`.

**Why not MeloTTS?** SERVICES.md planned Workers AI MeloTTS, but Cloudflare
deprecated it on 20 November 2026. Aura replaces it. Note that Aura is billed
per character ($0.03 per 1,000 for Aura 2) rather than being clearly free, so
check how it counts against your plan. For fully free, private speech, run
Piper at home and use the `OPENAI` engine.

## Behaviour

- Whitespace is normalised. Text is limited to 2,000 characters per request;
  split longer articles into paragraphs.
- Each MP3 is stored in `wiltech-labs-core`'s `FileStore` (R2 in a Worker,
  a folder locally) under a SHA-256 of engine, model, language, voice and
  text. A repeat request returns the stored file (`cached: true`), and the
  audio URL can be cached forever.
- Aura answers raw MP3 rather than JSON, so it has its own small client
  instead of `wiltech-labs-ai`'s `get_ai`: the REST API locally, the `AI`
  binding (a stream read through a JS `Response`) in a Worker. **The binding
  path hasn't been run yet**; try it on the first `pywrangler dev`.

## Run locally

```powershell
uv sync
Copy-Item .env.example .env       # CF_AI_* for Aura and/or TTS_OPENAI_* for a home server
uv run python scripts/create_api_key.py "my-app"
uv run uvicorn main:app --app-dir src --host 127.0.0.1 --port 8001 --reload
```

## Tests

```powershell
uv run pytest
```

Both engines are faked at the HTTP level, and audio is stored in a temp
folder.

## Cloudflare Workers + D1 + R2

```powershell
npx wrangler r2 bucket create text-to-speech
npx wrangler d1 create text-to-speech-db                          # paste the database_id into wrangler.jsonc
npx wrangler d1 execute text-to-speech-db --remote --file=./schema.sql
uv run python scripts/create_api_key.py "my-app" --sql > key.sql
npx wrangler d1 execute text-to-speech-db --remote --file=./key.sql
Remove-Item key.sql
uv run pywrangler deploy                                           # needs uv >= 0.13.4
```
