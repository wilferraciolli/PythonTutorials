# Uptime Monitor

Service #16 in [`../SERVICES.md`](../SERVICES.md) and step 9 of its build order.
It introduces Cron Triggers and composing services (alerts go through the
Notification Hub).

It watches your sites and APIs, and also the jobs that should run on time
(backups, cron scripts). When something goes down or comes back, it alerts
you. It runs on Cloudflare, **outside your house**, so it can still tell you
when the home server or your internet is down.

| Method | Path | Auth | Returns |
|---|---|---|---|
| POST | `/api/monitors` | `monitors:write` | `201`, the new monitor |
| GET | `/api/monitors` | `monitors:read` | every monitor |
| GET | `/api/monitors/template` | `monitors:write` | the create form with defaults and limits |
| GET | `/api/monitors/{id}` | `monitors:read` | one monitor plus its 24-hour uptime and average latency |
| PUT | `/api/monitors/{id}` | `monitors:write` | the updated monitor |
| DELETE | `/api/monitors/{id}` | `monitors:write` | `204` |
| GET | `/api/monitors/{id}/checks?limit=100` | `monitors:read` | recent checks (kept for 30 days) |
| POST | `/api/runs` | `monitors:run` | checks everything due **now**; the cron does this every minute |
| GET, POST, HEAD | `/ping/{token}` | public (the token is the secret) | `OK`, a heartbeat |
| GET | `/api/status` | public | the monitors marked `public`: name, status, 24-hour uptime |
| GET | `/api/health` | public | status, plus `checks.db` |

## Two kinds of monitor

**HTTP:** this service calls `url` every `interval_minutes` (`GET` or `HEAD`).
A check is **UP** when the status is in `expected_statuses` (by default any
2xx or 3xx), the answer arrives within `timeout_seconds`, and, if you set a
`keyword`, the body contains it.

```json
{ "name": "Website", "url": "https://example.com/health", "keyword": "healthy",
  "interval_minutes": 5, "failure_threshold": 2, "public": true }
```

**HEARTBEAT** (a "dead man's switch"): your job calls the monitor's `ping_url`
after every successful run. The monitor goes **DOWN** when no ping arrives
within `interval_minutes + grace_minutes`.

```json
{ "name": "Nightly backup", "kind": "HEARTBEAT", "interval_minutes": 1440, "grace_minutes": 60 }
```

```bash
backup.sh && curl -fsS https://uptime-monitor.<you>.workers.dev/ping/<token>
```

## Status and alerts

- A new monitor is `PENDING`. Its first good check makes it `UP` without an
  alert.
- An HTTP monitor goes `DOWN` only after `failure_threshold` (default 2)
  failed checks **in a row**, so one blip doesn't wake you. A heartbeat goes
  `DOWN` as soon as its deadline passes.
- Each change to `DOWN` sends one alert (`HIGH`): "🔴 Website is DOWN", with
  the reason (`HTTP 503, expected 2xx/3xx`, `No answer within 10s`,
  `Keyword 'healthy' not found`, `No ping for 75 minutes`). Each return to
  `UP` sends "✅ Website is back UP. It was down for 12 minutes." While a
  monitor stays down, no repeat alerts go out.
- Alerts go to the **Notification Hub** (`NOTIFY_URL` + `NOTIFY_API_KEY`).
  There they reach Telegram, ntfy and the rest. Each transition has its own
  `dedupe_key`, so a retried alert isn't sent twice but a new outage is. If
  the hub is down, the alert is logged and the status change is still saved.

## Scheduling

- **On Cloudflare:** a Cron Trigger fires every minute (`wrangler.jsonc`).
  `entry.py` adds a `scheduled()` method to the FastAPI entrypoint that runs
  the same `MonitorService.run()` as `POST /api/runs`.
- **Locally or in Docker:** call `POST /api/runs` from Task Scheduler, cron or
  by hand. A check counts as due once its interval has passed (with 30
  seconds of slack for cron jitter).
- **Limits:** each run checks at most 40 monitors, the ones waiting longest
  first, because the free plan allows 50 outgoing requests per invocation.
  It checks 6 at a time. Checks older than 30 days are deleted on every run.
- **Free-tier fit:** each check writes 2 rows, so 10 monitors every 5 minutes
  is about 5,800 rows a day, well inside D1's free 100,000.

## Run locally

```powershell
uv sync
Copy-Item .env.example .env          # NOTIFY_URL / NOTIFY_API_KEY for alerts
uv run python scripts/create_api_key.py "me"
uv run uvicorn main:app --app-dir src --host 127.0.0.1 --port 8001 --reload
# in another terminal, as often as you like:
curl.exe -X POST -H "X-Api-Key: wtk_..." http://127.0.0.1:8001/api/runs
```

## Tests

```powershell
uv run pytest
```

The monitored sites are faked with `httpx.MockTransport`, and the tests move
the clock by passing `now` to `run()`.

## Cloudflare Workers + D1

```powershell
npx wrangler d1 create uptime-monitor-db                      # paste the database_id into wrangler.jsonc
npx wrangler d1 execute uptime-monitor-db --remote --file=./schema.sql
npx wrangler secret put NOTIFY_API_KEY                         # a notification-hub key with notifications:send
uv run python scripts/create_api_key.py "me" --sql > key.sql
npx wrangler d1 execute uptime-monitor-db --remote --file=./key.sql
Remove-Item key.sql
uv run pywrangler deploy                                        # needs uv >= 0.13.4
```

**Not yet run on Cloudflare:** the `scheduled()` handler. The SDK's
`WorkerEntrypoint` supports it, but it can only run inside a Worker. Watch the
first runs with `npx wrangler tail`.
