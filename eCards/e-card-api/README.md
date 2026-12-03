# e-card-api

FastAPI back end for eCards: card designs, drafts, picture uploads, checkout
in **pounds or euros**, email delivery (now or scheduled) and the public card
viewer. Built on the same conventions and `wiltech-labs-*` packages as
[`Tutorials/fastapi-template`](../../Tutorials/fastapi-template)
(router → service → repository, UUIDs, UTC dates, `_data` / `_metadata` /
`_metaLinks` / `_messages` envelopes, `204` on delete). See
[`../FEATURES.md`](../FEATURES.md) for the product spec.

## Run it

```powershell
uv sync
Copy-Item .env.example .env
uv run uvicorn main:app --app-dir src --host 127.0.0.1 --port 8001 --reload
```

API at `http://127.0.0.1:8001`, docs at `/docs`. Port 8001 like every API in
this repo: stop the others first. Migrations (including 8 seeded Christmas
designs) apply on first use of `local.db`; uploads go to `./files`.

Out of the box nothing leaves your machine: `PAYMENT_MODE=fake` marks orders
paid at once, and `EMAIL_MODE=outbox` saves every email as an `.html` file in
`./outbox` (open them in a browser) instead of sending it.

Docker: `docker compose up --build` (data in the `ecards-data` volume).

Tests: `uv run pytest`. They cover the guest flow end to end: create, upload,
pay, deliver, open, reply. They also cover scheduling, pricing in both
currencies, validation and Stripe signatures.

## Who can call what

| Caller | How | Can |
|---|---|---|
| Anyone | nothing | Browse `/api/templates`, open a card link `/api/c/{token}`, fetch `/api/media/{id}/content` |
| Guest | `X-Guest-Token: <32–128 random chars>` | Everything a signed-in user can, keyed to that token |
| Signed-in user | `Authorization: Bearer <Clerk JWT>` | Same Clerk instance and audience as showcase (`wiltech-dev-api`) |
| Admin | Clerk user with the ADMIN role | `/api/admin/...` |
| Stripe | `Stripe-Signature` | `/api/webhooks/stripe` |
| Scheduler | `X-Cron-Secret` | `/api/jobs/dispatch` (every minute), `/api/jobs/retention` (daily) |

Things a guest makes are owned by `guest:<sha256(token)>`. Signing in and
calling `POST /api/me/claim-guest` with the same `X-Guest-Token` moves them to
the account. An invalid bearer token is a 401, never silently a guest.

## Endpoints

| Method | Path | |
|---|---|---|
| GET | `/api/templates`, `/api/templates/{id}` | Gallery (`?language=en-GB\|pt-BR\|el-GR` translates names and default texts; `?occasion=CHRISTMAS\|NEW_YEAR`, `?category=CLASSIC\|FUN\|ELEGANT\|KIDS`); prices in GBP and EUR |
| GET/POST | `/api/cards` | My cards / start a draft from a template |
| GET/PUT/DELETE | `/api/cards/{id}` | Read / edit (drafts only; send only changed fields) / delete a draft |
| POST | `/api/cards/{id}/duplicate` | Copy any card into a new draft |
| POST | `/api/cards/{id}/checkout` | Recipients (≤25), `currency`, optional `sendAt` (UTC) → order |
| GET/POST/DELETE | `/api/media`, `/api/media/{id}` | Upload (multipart `file`, ≤8 MB, checked by content: pictures JPG/PNG/GIF/WebP/MP4/WebM, or `?purpose=AUDIO` for MP3/M4A/OGG/WAV/WebM) / list / delete |
| GET | `/api/orders`, `/api/orders/{id}` | My orders with each recipient's status |
| POST | `/api/orders/{id}/confirm` | Back from Stripe: ask Stripe if it's paid |
| GET | `/api/deliveries` | Dashboard: sent / scheduled / opened, with replies |
| POST | `/api/deliveries/{id}/cancel` | Stop a scheduled card |
| POST | `/api/deliveries/{id}/revoke` | Switch off a sent card's link |
| GET | `/api/c/{token}` | The recipient's card (`?preview=true` doesn't count as opened) |
| POST | `/api/c/{token}/replies` | Thank-you reply (≤3 per card), emailed to the sender |
| POST | `/api/c/{token}/block` | Recipient opts out: `scope` `SENDER` or `ALL`; stops unsent cards too (works after the link is switched off) |
| GET/POST | `/api/my-data`, `/api/my-data/erase` | Download everything kept about you / delete drafts and unused uploads |
| GET/POST | `/api/me`, `/api/me/claim-guest` | Signed-in profile / adopt guest items |
| GET/PUT | `/api/admin/templates[/{id}]` | Publish/unpublish, prices |
| GET/POST | `/api/admin/orders`, `/api/admin/orders/{id}/refund` | Recent orders, refund (cancels unsent cards) |
| GET/POST | `/api/admin/media`, `/api/admin/media/{id}/remove` | Recent uploads, take one down (gone from every card) |

A card's `PUT` also takes `frontArt` (one of 8 animated artworks, `null` for the template's),
`music` (`jingle_bells`, `silent_night`, `we_wish_you`, `deck_the_halls`, `joy_to_the_world` or
`null`), `musicVolume` (0–100) and `voiceMediaId` (an `AUDIO` upload).

Guest checkouts must pass Cloudflare Turnstile (`X-Turnstile-Token`) once
`TURNSTILE_SECRET_KEY` is set; signed-in users skip it.

Retention (`privacy/retention.py`): a bought card's content (texts, pictures, sound,
notes, replies) is cleared a year after its last delivery and its links show it
expired; the order is kept. Guest drafts untouched for 90 days are deleted.

Daily limits per guest or user (rolling 24 hours, `core/limits.py`): 60 uploads, 100 cards,
10 orders, 100 recipients; past them the API answers 429.

Paying locks the card (`ORDERED`), so every recipient sees what was bought.

## Payments, email and scheduling

- **Stripe** (`PAYMENT_MODE=stripe`, `STRIPE_SECRET_KEY`): Checkout Sessions
  through Stripe's HTTP API (no SDK, so it is Worker-friendly). Point a webhook
  at `/api/webhooks/stripe` for `checkout.session.completed`, `.expired`,
  `.async_payment_*` with `STRIPE_WEBHOOK_SECRET`. Locally,
  `stripe listen --forward-to localhost:8001/api/webhooks/stripe` works, and
  the UI's confirm call also covers a missing webhook.
- **Email** (`EMAIL_MODE=resend`, `RESEND_API_KEY`, `EMAIL_FROM`): the card
  email carries a still preview and an "Open your card" button, because email
  clients can't run 3D. Receipts and reply notifications go to the sender.
- **Scheduled sends**: locally, `DISPATCH_INTERVAL_SECONDS` runs a loop.
  Deployed, call `POST /api/jobs/dispatch` with `X-Cron-Secret` every minute
  or so. Deliveries are claimed before sending, so runs never double-send.

## Not done yet

Automatic moderation (taking uploads down is manual), an animated preview rendered server-side
for emails, audio conversion/levelling (needs ffmpeg), and Cloudflare deployment. `entry.py` and
`wrangler.jsonc` are in place but untested; the Worker would need D1 + R2
bindings and a cron trigger calling the dispatch job.
