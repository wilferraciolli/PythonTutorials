# eCards: where things stand

Last updated 2026-12-04. Start here when picking the project back up.
For the full feature list see [FEATURES.md](FEATURES.md); for setup see
[README.md](README.md), [e-card-api/README.md](e-card-api/README.md),
[e-card-ui/README.md](e-card-ui/README.md) and [marketing/README.md](marketing/README.md).

## What's built

- **App:** Angular UI (`e-card-ui`) + FastAPI API (`e-card-api`). Guests can
  buy without an account; Clerk sign-in is optional. GBP and EUR. 3D cards
  that open, music-box carols, voice messages, photos/GIFs, scheduling,
  "see when it's opened", replies.
- **Occasions:** Christmas (8 designs) and Happy New Year (4 designs:
  Midnight Fireworks, Champagne Toast, Stroke of Midnight, Party Balloons),
  with Auld Lang Syne.
- **Banter category** (2026-12-04): 4 cheeky Christmas designs (Bah Humbug,
  Festive Menace, Naughty List, Socks Again) and 2 New Year ones (Same You,
  Party Animal). Original characters and lines on purpose; see FEATURES.md 7e.
- **Languages:** English (UK), Português (Brasil), Ελληνικά. The site follows
  the visitor's choice (globe menu); each card has its own language, which
  sets the words on the card, its emails and the recipient's page. Greek
  fonts fall back to Noto Serif Display, Manrope and Playpen Sans.
- **Speak to type:** a microphone on the greeting, message and signature
  boxes in the designer. Listens in the card's language; the first phrase
  replaces the default text, later phrases are added on; editable afterwards.
  Works in Chrome, Edge and Safari (hidden in Firefox).
- **Marketing** (`marketing/`): images, print PDFs, promo videos (24 s and
  15 s, Christmas and New Year, several audiences, euro editions), animated
  loops, captions and an ad plan in `marketing/copy/`.
- **New Year app demos** (`marketing/video/new-year/demo/`): about 1 minute
  each, recorded in the real app. English (vertical and landscape),
  Portuguese and Greek (vertical). Captions to post them with are in
  `marketing/copy/new-year-posts.md`.

## Tests (all passing on 2026-12-04)

| What | Command | Result |
|---|---|---|
| API | `cd e-card-api && uv run pytest -q` | 54 passed |
| API lint | `cd e-card-api && uvx ruff check src --select F` | clean |
| UI unit tests | `cd e-card-ui && npx ng test --watch=false` | 30 passed |
| UI build | `cd e-card-ui && npx ng build` | ~633 kB initial (1 MB budget) |

The browser (end-to-end) checks were throwaway scripts, not kept in the repo.
They covered the full guest journey, safety and privacy features, sound, New
Year, the three languages, speak to type, and every page at phone width
(390 px) in all three languages. Worth turning into proper Playwright tests in
`e-card-ui` at some point.

## Bugs fixed in the last sweep

- Designer page wider than a phone (worst in Greek); the music list's long
  song names forced the width. All grid columns now use `minmax(0, …)`.
- Recipient email box on the send page was 8 px wide on phones; each field
  now has its own line.
- "Open the card" button covered the card's greeting.
- Speak to type: a microphone error left "Listening…" on screen; after
  switching card language, dictation added to the new default text instead
  of replacing it.
- "Card can no longer be changed" and robot-check errors weren't translated.
- Phone sign-in button left an empty gap.

## Before going live (to do)

- [ ] **Real web address and social handle** in `marketing/source/brand.js`
      (now `www.your-ecards-site.com` / `@ecards`), then rebuild marketing:
      `node marketing/source/build.cjs`, `render-video.cjs`, `record-demo.cjs`.
- [ ] **Accounts and keys** (deferred earlier): Clerk, Stripe (switch
      `PAYMENT_MODE` from `fake`), the email provider (switch from the local
      `outbox`), Cloudflare Turnstile.
- [ ] **Privacy policy:** mention that speak to type uses the browser's speech
      service (Chrome/Edge send audio to Google/Microsoft to transcribe; nothing
      goes through eCards).
- [ ] **Deploy** the API and UI.

## Open questions / ideas

- Banter has promo videos (`marketing/video/banter/`), images
  (`marketing/images/banter-*`, euro versions too) and captions
  (`marketing/copy/banter-posts.md`). Not done: print (flyer/brochure page)
  and an app demo like the New Year one.
- **Brazilian reais (BRL) and Pix** as a third currency for Brazil? Not
  started; waiting on a decision.
- API error messages (rare ones like daily limits) are still English only;
  the UI translates its own messages.
- Try speak to type with a real microphone in Chrome, Edge and Safari (the
  automated tests used a stand-in recogniser).
- Python tests print a deprecation warning from Starlette's test client
  (`httpx` → `httpx2`); harmless, from a library.

## Running it locally

```bash
# API (port 8001); .env has PAYMENT_MODE=fake for local testing
cd eCards/e-card-api && uv run uvicorn main:app --app-dir src --host 127.0.0.1 --port 8001
# UI (port 4200)
cd eCards/e-card-ui && npx ng serve --port 4200
```

Emails land as HTML files in `e-card-api/outbox/`. Stop both servers when done;
the machine ran low on memory with everything running.

### Re-recording the New Year demos

Needs both servers running (fake payments) and ffmpeg on PATH:

```bash
node marketing/source/record-demo.cjs            # all four + the phone screenshot
node marketing/source/record-demo.cjs el         # one language: en | pt | el
node marketing/source/record-demo.cjs landscape  # one format: vertical | landscape
node marketing/source/render-video.cjs new-year  # the New Year promos (uses that screenshot)
```

A run occasionally fails on timing (a font or page load); just run that one
again.
