# Postman collection

One collection covers all 20 services: 110 requests, one folder per service,
generated from each app's own OpenAPI spec so it can't drift from the code.

| File | What |
|---|---|
| `cloudflare-microservices.postman_collection.json` | the collection: import it into Postman, or run it with the Postman CLI |
| `local.postman_environment.json` | every variable: `<service>_url` (default `http://127.0.0.1:8001`), `<service>_key` (empty), path variables like `link_id` |
| `openapi/<service>.json` | each service's OpenAPI spec, the source of the collection |
| `dump_openapi.py` | writes one service's spec (run it from that service's folder) |
| `build_collection.py` | builds the collection and environment from `openapi/` (standard library only) |

What each request gets:

- `{{<service>_url}}` as its base. Locally, every service runs on port 8001,
  one at a time. Deployed, set each one to its Worker URL.
- `X-Api-Key: {{<service>_key}}`, only on operations that need a key. Create a
  key with that service's `scripts/create_api_key.py`.
- A minimal example body or query: the required fields, plus a few overrides
  so every example is valid as sent.
- Tests: no 5xx, and the `_data` / `_metadata` / `_metaLinks` / `_messages`
  envelope on successful JSON API answers.
- Chaining: after a create, `_data.<name>.id` is saved as `<name>_id` (e.g.
  `link_id`, `monitor_id`), so the get, update and delete requests after it in
  the folder use the new resource.

## Run a service's folder

```powershell
# terminal 1: the service
cd ../url-shortener
uv run python scripts/create_api_key.py "postman"           # copy the key
uv run uvicorn main:app --app-dir src --host 127.0.0.1 --port 8001

# terminal 2
postman collection run cloudflare-microservices.postman_collection.json -i url-shortener `
  --env-var "url_shortener_key=wtk_..."
```

Verified this way against live local servers: `url-shortener` (9 requests,
14 assertions), `qr-service` (7 requests, 9 assertions) and `cv-parser`
(2 requests, 2 assertions), with no failures.
Services that need provider keys (Groq, Gemini, Cloudflare) answer
`503 ... not configured` without them. The "no server error" test lets exactly
that 503 through, since it's a missing setting rather than a bug; any other
5xx fails.

## Regenerate after changing an API

```powershell
# for each service you changed, from its folder:
uv run python ../postman/dump_openapi.py
# then here:
uv run --no-project python build_collection.py
```
