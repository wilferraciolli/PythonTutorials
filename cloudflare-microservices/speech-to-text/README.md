# Speech to Text

Service #8 in [`../SERVICES.md`](../SERVICES.md) and step 7 of its build order.
It introduces audio uploads and Groq Whisper.

Upload a voice memo, meeting clip or podcast segment and get a transcript with
timestamps, as JSON or as a subtitle file.

| Method | Path | Auth | Returns |
|---|---|---|---|
| POST | `/api/transcriptions` | `audio:transcribe` | `transcription`, or the `.vtt` / `.srt` / `.txt` file itself |
| GET | `/api/health` | public | status, plus `checks.db` |

Form fields:

- `file` (required): mp3, m4a, mp4, wav, webm, ogg, opus or flac, up to 25 MB.
- `language` (optional): an ISO 639-1 hint such as `en`. It is detected when
  left out.
- `format`: `json` (default), `vtt`, `srt` or `txt`.
- `provider` (optional): `GROQ` or `CLOUDFLARE`.

```powershell
curl.exe -H "X-Api-Key: wtk_..." -F "file=@meeting.m4a" -F "format=srt" -o meeting.srt http://127.0.0.1:8001/api/transcriptions
```

```json
{
  "_data": {
    "transcription": {
      "id": "…", "name": "memo.m4a", "size_bytes": 482113, "sha256": "…",
      "provider": "GROQ", "model": "whisper-large-v3-turbo",
      "language": "english", "duration": 3.2,
      "text": "Hello there. General Kenobi.",
      "segments": [{ "start": 0.0, "end": 1.4, "text": "Hello there." }, …],
      "vtt": "WEBVTT\n\n00:00:00.000 --> 00:00:01.400\nHello there.\n…",
      "cached": false, "created_date": "2026-12-01T23:20:00Z"
    }
  },
  "_metadata": {}, "_metaLinks": {}, "_messages": []
}
```

## Providers

| `provider` | Model | Accepts | Credentials |
|---|---|---|---|
| `GROQ` | `whisper-large-v3-turbo` | up to 25 MB | `GROQ_API_KEY` |
| `CLOUDFLARE` | `@cf/openai/whisper-large-v3-turbo` | up to 10 MB here (sent base64 in JSON) | the `AI` binding in a Worker, `CF_AI_ACCOUNT_ID` + `CF_AI_API_TOKEN` elsewhere |

`STT_PROVIDERS` (default `GROQ,CLOUDFLARE`) sets the order. Providers whose
size limit the file exceeds are skipped. A rate limit or failure moves on to
the next provider, and `_messages` says so. If every provider is rate-limited
the response is `429` with `Retry-After`; if they all fail it's `502`; if none
is configured it's `503`.

Groq's free tier limits audio per hour as well as requests, so check
https://console.groq.com/settings/limits. Workers AI Whisper uses the free
daily Neurons.

Subtitles (`vtt`, `srt`) are built here from the segments, so both providers
produce identical files. Transcripts are cached by the audio's SHA-256 plus
the language hint. The audio itself is never stored.

**Long recordings:** split them into parts under 25 MB, for example with
`ffmpeg -i long.m4a -f segment -segment_time 600 -c copy part%03d.m4a`.
Splitting inside a Worker would exceed its CPU limit. A home-server provider
(faster-whisper through Cloudflare Tunnel) for long files is the next step from
SERVICES.md, and it isn't built yet.

## Run locally

```powershell
uv sync
Copy-Item .env.example .env        # GROQ_API_KEY
uv run python scripts/create_api_key.py "my-app"
uv run uvicorn main:app --app-dir src --host 127.0.0.1 --port 8001 --reload
```

## Tests

```powershell
uv run pytest
```

Groq and Workers AI are faked at the HTTP level with their documented
response shapes.

## Cloudflare Workers + D1

```powershell
npx wrangler d1 create speech-to-text-db                      # paste the database_id into wrangler.jsonc
npx wrangler d1 execute speech-to-text-db --remote --file=./schema.sql
npx wrangler secret put GROQ_API_KEY
uv run python scripts/create_api_key.py "my-app" --sql > key.sql
npx wrangler d1 execute speech-to-text-db --remote --file=./key.sql
Remove-Item key.sql
uv run pywrangler deploy                                       # needs uv >= 0.13.4
```
