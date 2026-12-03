# Webhook Inbox & Relay

Service #14 in [`../SERVICES.md`](../SERVICES.md).

Each inbox gives you a unique URL that accepts any webhook (Stripe, GitHub,
Clerk, IoT devices, anything). Every request is **stored** so you can inspect
it, its **signature is checked**, and it can be **relayed** to your app with
retries, or replayed by hand later. Point providers here instead of at your
app, and you never lose an event while your app is down or being debugged.

| Method | Path | Auth | Returns |
|---|---|---|---|
| POST, PUT, PATCH, GET | `/hooks/{token}` | public (the token is the secret) | `{"received": true, "event_id": …}` |
| POST | `/api/inboxes` | `webhooks:write` | `201`, the inbox with its `capture_url` |
| GET | `/api/inboxes` | `webhooks:read` | the caller's inboxes |
| GET / PUT / DELETE | `/api/inboxes/{id}` | read / write / write | one inbox; `DELETE` is `204` and removes its events |
| GET | `/api/inboxes/{id}/events?limit=50&offset=0` | `webhooks:read` | events, newest first, without bodies |
| GET | `/api/events/{id}` | `webhooks:read` | the full event: headers (credentials redacted) and body |
| POST | `/api/events/{id}/replays` | `webhooks:write` | relays it again now |
| POST | `/api/runs` | `webhooks:run` | retries relays that are due; the cron does this every minute |
| GET | `/api/health` | public | status, plus `checks.db` |

```http
POST /api/inboxes
{ "name": "Stripe payments", "verification": "STRIPE", "signing_secret": "whsec_…",
  "forward_url": "https://app.example.com/webhooks/stripe" }
```

The response includes `capture_url: https://…/hooks/9yJ3…`. Paste that into
Stripe's webhook settings. The secret is never returned, only
`has_signing_secret: true`, and on `PUT` you can leave it out to keep it.

## Signature verification

| `verification` | Checks | Used by |
|---|---|---|
| `NONE` | nothing | devices, simple tools |
| `HMAC_SHA256` | hex HMAC-SHA256 of the body in `signature_header` (default `X-Signature`, `sha256=` prefix allowed) | Shopify-style, custom senders |
| `GITHUB` | `X-Hub-Signature-256` | GitHub |
| `STRIPE` | `Stripe-Signature` (`t=…,v1=…`), timestamp within 5 minutes | Stripe |
| `SVIX` | `svix-id` / `svix-timestamp` / `svix-signature` (via `wiltech-labs-auth`) | Clerk, Resend and other Svix users |

A request with a **bad signature** is still stored, marked
`signature_valid: false` and `REJECTED`, so you can see what was sent. The
sender gets `401`, and the request is **never relayed or replayed**.

## Relay and retries

- Each event is saved **before** it's relayed, so nothing is lost if your app
  is down.
- It's relayed with the original body and content type, plus the provider's
  signature headers (`stripe-signature`, `x-hub-signature-256`, `svix-*`), so
  your app can verify it again. It also gets `X-Webhook-Event-Id` and
  `X-Webhook-Inbox-Id`.
- Any 2xx is `DELIVERED`. Anything else is `FAILED` and is retried after 1, 5,
  30 and 120 minutes (5 attempts over about 2.5 hours), then `GAVE_UP`. A
  replay resets the count.
- `forward_url` must be a public http(s) address. To reach the home server,
  use a Cloudflare Tunnel hostname. Redirects aren't followed.
- The relay happens inside the capture request, so the provider waits for your
  app (10-second timeout). Moving it to `ctx.waitUntil` or a Queue is a later
  improvement.

## Storage

Bodies up to 1 MB are stored as text, or base64 when they aren't UTF-8.
`Authorization`, `Cookie` and `X-Api-Key` headers are redacted. Events are
deleted after 30 days on each run. Signing secrets sit in D1 in plain text
(D1 encrypts at rest), so use a dedicated secret per inbox.

## Run locally

```powershell
uv sync
uv run python scripts/create_api_key.py "me"
uv run uvicorn main:app --app-dir src --host 127.0.0.1 --port 8001 --reload
# receive real webhooks on your laptop:
cloudflared tunnel --url http://127.0.0.1:8001     # then set PUBLIC_BASE_URL to the printed URL
```

Call `POST /api/runs` (or schedule it) to process retries locally.

## Tests

```powershell
uv run pytest
```

The tests sign payloads exactly as Stripe, GitHub and Svix do, fake the relay
target, and move the clock to step through the retry schedule.

## Cloudflare Workers + D1

```powershell
npx wrangler d1 create webhook-inbox-db                       # paste the database_id into wrangler.jsonc
npx wrangler d1 execute webhook-inbox-db --remote --file=./schema.sql
uv run python scripts/create_api_key.py "me" --sql > key.sql
npx wrangler d1 execute webhook-inbox-db --remote --file=./key.sql
Remove-Item key.sql
uv run pywrangler deploy                                       # needs uv >= 0.13.4
```
