# Notification Hub

Service #15 in [`../SERVICES.md`](../SERVICES.md) and step 8 of its build order.
It introduces several external APIs and their secrets.

One API to send a message to Telegram, Discord, Slack, ntfy (push to your
phone) and email. Other services, cron jobs and the home server use it for
alerts. The Uptime Monitor (step 9) sends its alerts through it.

| Method | Path | Auth | Returns |
|---|---|---|---|
| POST | `/api/notifications` | `notifications:send` | `201`, `notification` with each channel's outcome |
| GET | `/api/notifications?limit=50&offset=0` | `notifications:read` | recent notifications, newest first |
| GET | `/api/notifications/{id}` | `notifications:read` | one notification |
| GET | `/api/notifications/template` | `notifications:send` | the send form; `channels` lists only what's configured |
| GET | `/api/channels` | `notifications:read` | every channel and whether it's configured |
| GET | `/api/health` | public | status, plus `checks.db` |

```http
POST /api/notifications
X-Api-Key: wtk_...
Content-Type: application/json

{
  "title": "Backup done",
  "message": "NAS backup finished in 12m",
  "priority": "NORMAL",
  "url": "https://nas.local/backups",
  "tags": ["backup"],
  "channels": ["TELEGRAM", "NTFY"],
  "dedupe_key": "backup:nas",
  "dedupe_minutes": 60
}
```

```json
{
  "_data": {
    "notification": {
      "id": "…", "title": "Backup done", "message": "NAS backup finished in 12m",
      "priority": "NORMAL", "url": "https://nas.local/backups", "tags": ["backup"],
      "dedupe_key": "backup:nas", "status": "SENT",
      "deliveries": [{ "channel": "TELEGRAM", "status": "SENT", "error": null },
                     { "channel": "NTFY", "status": "SENT", "error": null }],
      "created_date": "2026-12-01T23:30:00Z",
      "links": { "self": { "href": "/api/notifications/…", "method": "GET" } }
    }
  },
  "_metadata": {}, "_metaLinks": {}, "_messages": []
}
```

## Behaviour

- **Channels:** every configured channel is used unless you pass `channels`.
  Naming one that isn't configured returns `422`. If none are configured at
  all, the response is `503`.
- **Sent in parallel:** total time is the slowest channel, not the sum.
- **Outcomes:** `SENT` when every channel took it. `PARTIAL` when some failed,
  with a `WARNING` and each failure's reason in `deliveries`. `FAILED` when all
  failed: that returns `502`, but the notification is **still saved**, and the
  error message names its id so you can look up why.
- **De-duplication:** with a `dedupe_key`, a notification that has the same
  key as one delivered within the last `dedupe_minutes` (1–1440, default 60)
  isn't sent again. It's saved as `SUPPRESSED` with an `INFO` message. Failed
  sends don't count, so a retry after an outage still goes out. This stops a
  flapping check from flooding your phone.
- **Priority:** `LOW` (Telegram sends it silently, ntfy priority 2), `NORMAL`,
  `HIGH` (⚠️), `URGENT` (🚨, ntfy priority 5).
- **Safety:** message text is escaped for Telegram HTML and Slack. Discord
  can't `@everyone` (`allowed_mentions` is empty). `url` must be `http(s)`.
  Errors never include the webhook URL or bot token. Emails carry an
  idempotency key, so a retry never sends twice.

## Channel setup

| Channel | Settings (all secrets) | Free |
|---|---|---|
| Telegram | `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID` | yes |
| Discord | `DISCORD_WEBHOOK_URL` | yes |
| Slack | `SLACK_WEBHOOK_URL` | yes |
| ntfy | `NTFY_TOPIC` (+ `NTFY_URL`, `NTFY_TOKEN`) | yes (ntfy.sh or self-hosted) |
| Email | `EMAIL_TO`, plus `EMAIL_MODE=resend`, `RESEND_API_KEY`, `EMAIL_FROM` | Resend free tier |

`.env.example` says where to get each one. On ntfy.sh anyone who knows the
topic name can read it, so pick a long random name or use a token. Email is
sent through `wiltech-labs-core`'s sender. With `EMAIL_MODE=log` it only logs,
so nothing leaves a laptop by accident.

## Run locally

```powershell
uv sync
Copy-Item .env.example .env        # fill in the channels you use
uv run python scripts/create_api_key.py "my-app"
uv run uvicorn main:app --app-dir src --host 127.0.0.1 --port 8001 --reload
```

## Tests

```powershell
uv run pytest
```

Every channel is faked at the HTTP level, and email uses `MemoryEmailSender`.

## Cloudflare Workers + D1

```powershell
npx wrangler d1 create notification-hub-db                     # paste the database_id into wrangler.jsonc
npx wrangler d1 execute notification-hub-db --remote --file=./schema.sql
npx wrangler secret put TELEGRAM_BOT_TOKEN                     # ...and the other channels you use
uv run python scripts/create_api_key.py "uptime-monitor" --sql > key.sql
npx wrangler d1 execute notification-hub-db --remote --file=./key.sql
Remove-Item key.sql
uv run pywrangler deploy                                        # needs uv >= 0.13.4
```

The send history grows by one row per notification. A cleanup (for example a
monthly cron `DELETE ... WHERE created_date < ...`) is a later improvement.
