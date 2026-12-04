# eCards — Product & Feature Specification

> Status (2026-12-02): **phases 1–3 built**: the Christmas MVP (checklist in section 15),
> background music and the sender's own audio. Phase 4 is the backlog. Created 2026-12-01.
>
> Decisions so far: guests **and** signed-in users can use everything (same Clerk
> instance as showcase); prices in **GBP and EUR**.
>
> This folder is self-contained so it can be moved into its own repository later.

## 1. Vision

eCards lets anyone design an **electronic greeting card** and send it to someone by
email. What sets it apart is the card itself: an **interactive 3D card** that the
recipient opens in the browser. It carries a **custom message** and **custom,
ideally animated, images**.

The first launch targets **Christmas**. A user picks a Christmas card, makes it
their own, pays, and sends it to one or more email addresses, either straight away
or on a chosen date (for example, Christmas morning).

Later releases add **music**. First comes a library of tracks to choose from, then
the option for users to **upload or record their own audio**.

## 2. Projects

| Folder | Stack | Role |
|---|---|---|
| `e-card-ui/` | Angular (same setup as `showcase/`: standalone components, Angular Material, Transloco, Clerk auth, `@wiltech-labs/ngx-*` libs) | Card designer, checkout, sender dashboard, and the public **card viewer** that recipients open |
| `e-card-api/` | Python FastAPI (same conventions as `Tutorials/fastapi-template`: router → service → repository, UUIDs, UTC dates, `_data` / `_metadata` / `_metaLinks` / `_messages` envelopes, `204` on delete) | Templates, cards, media uploads, orders/payments, email delivery, open tracking |

## 3. Roles

| Role | Description |
|---|---|
| **Visitor** | Not signed in. Can browse templates and preview cards. |
| **Sender** | Signed-in user (Clerk). Designs, buys, sends, and tracks cards. |
| **Recipient** | Anyone who gets a card link by email. Needs no account and opens the card through a private, unguessable link. |
| **Admin** | Manages templates, media library, pricing, orders, and moderation. |

## 4. Release plan at a glance

| Phase | Theme | Headline |
|---|---|---|
| **1 — MVP (Christmas)** | 3D animated cards | Pick a 3D Christmas template, add a custom message and animated images, pay, and email it now or on a date |
| **2 — Music** | Sound | Choose a background track from a curated library |
| **3 — Your own audio** | Personal sound | Upload an audio file or record a voice message in the browser |
| **4 — Beyond Christmas** | Growth | More occasions, group cards, AI help, video, business accounts |

---

## 5. Phase 1 — MVP: 3D animated Christmas cards

### 5.1 Template gallery
- Browse Christmas templates as a grid of animated thumbnails.
- Filter by category (Classic, Funny, Religious, Kids, Corporate) and by price (free or premium).
- Click a template to open a **live 3D preview** that the user can rotate, open, and close.
- Each template sets:
  - the card shape and size (portrait, landscape, square);
  - the 3D model and opening animation (book fold, tri-fold, pop-up, envelope reveal);
  - the background scene and effects (falling snow, sparkles, twinkling lights);
  - **editable slots**: front image, inside image(s), message areas, signature;
  - the default fonts, colours, and price.

### 5.2 Card designer (the editor)
- Live 3D canvas that updates as the user edits.
- **Custom message**
  - Rich text with a limited set of options: font from the template's set, size, colour, alignment, and bold/italic.
  - Separate fields for the front tagline, the inside message, and the signature ("From …").
  - A character limit per slot so text always fits.
  - Emoji support.
- **Custom images**
  - Upload JPG, PNG, WebP, or **animated GIF / animated WebP / short MP4 (muted, looping)**.
  - Pick from a library of stock animated Christmas images (snowmen, trees, reindeer, and so on).
  - Crop, zoom, and position each image inside its slot.
  - Size and length limits (proposed: 10 MB per image and 10 seconds per clip; to be agreed).
- **Effects**: switch the template's effects on or off (snow, glitter) and choose the opening animation.
- **Autosave** to drafts. Signed-in users keep their drafts. Visitors keep theirs in local storage until they sign in.
- **Preview as recipient**: shows exactly what the recipient will see, including the opening animation.

### 5.3 Recipients & sending
- Add one or more recipients, each with a name and an email address. Proposed limit for the MVP: 25 per order.
- Optionally personalise the message for each recipient ("Dear {name}").
- Send **now** or **schedule** a date and time in the recipient's time zone (for example, 25 Dec 07:00).
- The sender can choose whether a copy is sent to themselves.

### 5.4 Checkout & payments
- Pricing per card, with a premium price for premium templates and optional bulk discounts.
- Checkout through **Stripe Checkout**, which also supports Apple Pay and Google Pay.
- The order is confirmed by a Stripe webhook, and only then are emails queued.
- Receipts are sent by email.
- **Free tier** (proposed): one free basic template per user, or free cards carrying an eCards watermark. To be decided.
- Refunds are handled by an admin. A card that has not been opened yet can be cancelled before delivery.

### 5.5 Email delivery
- A transactional email provider sends the card: "{Sender} sent you a Christmas card 🎄".
- Email clients **cannot run 3D or JavaScript**, so the email contains:
  - an **animated GIF or static preview** of the card front, rendered when the card is sent;
  - a big **"Open your card"** button that links to the card viewer.
- Supports scheduled delivery, retries, and bounce/complaint handling.
- Sender domain set up with SPF, DKIM, and DMARC to reach inboxes rather than spam.
- Delivery states: `scheduled → sent → delivered → opened`, or `bounced` / `failed`.

### 5.6 Recipient card viewer (public)
- URL shape: `/c/{token}`, where the token is long and random. The card's own id is never exposed.
- Shows an envelope on screen; the recipient taps it, the card opens in 3D, and the effects play.
- Works on mobile first (touch to rotate and open) and on desktop (mouse).
- **Fallback** for devices without WebGL support or with reduced-motion turned on: a 2D flip-through of the same content.
- "Reply with a thank-you" (a short message emailed back to the sender) and "Make your own card", which links to the gallery and brings in new users.
- No account required.

### 5.7 Sender dashboard
- Lists the sender's cards: drafts, scheduled, sent, and opened, showing when each card was opened.
- Shows thank-you replies.
- Lets the sender duplicate a card and send it to more people, or cancel a scheduled send.
- Order history and receipts.

### 5.8 Admin
- Manage templates (create, edit, publish/unpublish, set the price and category).
- Manage the stock media library.
- Search orders, issue refunds, and resend emails.
- Moderation queue for uploads that were flagged.
- Simple stats: cards sent per day, open rate, and revenue.

### 5.9 Trust, safety & privacy (MVP must-haves)
- Uploaded images go through automatic moderation, and flagged ones are held for review.
- Limits on sending per user and per day to prevent spam. An unsubscribe / "block this sender" link in every email.
- Recipient email addresses are used only to deliver the card and are never sold or shared.
- GDPR: export my data, delete my account, and a retention policy (proposed: card content deleted 12 months after delivery).
- Card links are unguessable, and senders can revoke them.

---

## 6. Phase 2 — Background music

**Built (2026-12-02):** five public-domain carols (Jingle Bells, Silent Night, We Wish You a
Merry Christmas, Deck the Halls, Joy to the World) played by a music-box synthesiser in the
browser (Web Audio), so there are no audio files to host or license. The sender chooses a track,
previews it and sets the volume; the recipient's tap on the envelope starts it, with a sound
on/off button. Not yet: trimming a start point, admin-uploaded tracks with licence details, and
premium tracks.

- A curated library of royalty-free Christmas tracks (instrumental carols, jingles).
- Choose a track per card, trim the start point, and set the volume.
- Preview the track in the designer.
- The viewer's **tap-to-open also starts the music**, because browsers block autoplay until the user interacts with the page. It also shows a mute button.
- Admin can upload tracks and record licence details for each one.
- Some tracks can be premium (paid).

## 7. Phase 3 — User audio

**Built (2026-12-02):** record a voice message in the browser (MediaRecorder, up to 60 seconds)
or upload MP3, M4A, OGG, WAV or WebM audio (up to 8 MB, checked by content). It plays once the
card opens, with a "Play their message" button, and the music softens underneath. Not yet:
server-side conversion and volume levelling (needs ffmpeg, so a container or the home server),
and a rights confirmation. Uploads can be taken down by an admin like pictures.

- **Upload** audio (MP3, M4A, WAV, OGG), with proposed limits of 60 seconds and 10 MB.
- **Record a voice message** in the browser using MediaRecorder.
- Server-side processing: convert to a single web format (AAC or Opus), even out the volume, and trim.
- Moderation, plus a confirmation from the user that they hold the rights to what they upload.
- Choose music, voice, or both: voice plays over quieter music (ducking).

## 7b. Happy New Year (built 2026-12-03)

- Four New Year designs, each with its own animated artwork: Midnight Fireworks
  (bursts over a city skyline), Champagne Toast (clinking flutes, rising bubbles),
  Stroke of Midnight (a clock counting down, then confetti) and Party Balloons.
- Auld Lang Syne added to the music box.
- The gallery has a Christmas / New Year switch, and opens on New Year from
  26 December to 10 January. The home page has a New Year section.
- New Year cards default to arriving at 00:00 on 1 January, and their emails say
  "sent you a New Year card 🎆".
- Any card can use any of the 12 artworks; the designer lists the card's own
  occasion first.

## 7c. Languages (built 2026-12-03)

- English, Brazilian Portuguese and Greek. The site starts in the browser's
  language (any Portuguese → pt-BR, any Greek → Greek, otherwise English); the
  globe menu in the header changes it and is remembered.
- Every design's name, description, default greeting and message are
  translated (`card_templates.translations`, migration 008).
- Each card has its own language (chosen in the designer, defaulting to the
  site's). It decides the words painted on the card ("Dear …", the back),
  the card email, the receipt and reply emails, and the recipient's page,
  whatever language the recipient's browser uses.
- Prices and dates follow the language (£2.49 · € 2,49 · 2,49 €).
- Greek text on cards falls back to Greek-capable fonts of a similar style
  (Noto Serif Display, Manrope, Playpen Sans).
- Not translated yet: the admin page and the API's own error messages (rare,
  e.g. limits reached), which stay in English.
- Adding a language: a dictionary in `e-card-ui/src/app/core/i18n/translations`,
  the value in `LANGUAGES` and the API's `Language`, a block in
  `deliveries/email_text.py`, and design translations in a migration. Tests
  fail until every key is present.

## 7d. Speak to type (built 2026-12-03)

- A microphone on the greeting, message and signature boxes in the designer.
  The sender speaks; the words show live under the box, then go into it, ready
  to edit by hand.
- It listens in the card's language (English, Portuguese or Greek).
- The first phrase replaces an empty box or the design's default text; later
  phrases are added on, so a message can be dictated a sentence at a time.
- Uses the browser's own speech recognition (Chrome, Edge, Safari; free, no
  key). Chrome and Edge send the audio to their speech service to transcribe
  it; nothing goes through eCards. Firefox has none, so the button is hidden
  there and the boxes work as before.

## 7e. Banter cards (built 2026-12-04)

A cheeky category, "Banter" (Zoeira / Πειράγματα), for people who'll get the
joke: rude-but-loving, in the spirit of a grumpy anti-Christmas character or a
famous film put-down, but with original designs and lines (no film characters
or quotes, which are trademarked and copyrighted).

| Design | Occasion | Cover (animated) | Default greeting |
|---|---|---|---|
| Bah Humbug | Christmas | grumpy storm cloud in a Santa hat, raining on itself | "Bah Humbug." |
| Festive Menace | Christmas | winking raccoon nicking a present | "Merry Christmas, you festive menace." |
| Naughty List | Christmas | long list, one name circled, red stamp | "Checked it twice. Still naughty." |
| Socks Again | Christmas | stripy socks swinging on a washing line | "Got you socks. Again." |
| Same You | New Year | resolutions crossed out one by one | "New year, same you. Thank goodness." |
| Party Animal | New Year | snoozing moon in a party hat, Zzz | "Happy New Year. Wake me at midnight." |

All six are translated (Portuguese and Greek names, greetings and messages),
and their artworks can be picked for any card in the designer.

## 8. Phase 4 — Future ideas (backlog)

- More occasions: birthdays, Valentine's Day, Mother's/Father's Day, weddings, new baby, Easter, Eid, Diwali, Hanukkah, Chinese New Year.
- **Group cards**: several people sign one card through a shared link (for example, for a leaving colleague).
- AI help: suggest messages from a tone and relationship, generate a custom animated image from a prompt, or "make my photo festive".
- Short video messages.
- SMS or WhatsApp delivery, or a shareable link only.
- Business accounts: company branding, bulk sending to customers or staff from a CSV, invoices.
- Gift add-ons such as gift cards or charity donations attached to the card.
- Subscription plan with unlimited cards each year.
- Several languages (Transloco is already part of the UI setup).
- Print-and-post physical version.

---

## 9. Proposed architecture

```
 Browser (e-card-ui, Angular + Three.js)
   │  REST/JSON (Clerk JWT)          public viewer /c/{token} (no auth)
   ▼
 e-card-api (FastAPI)
   ├── Postgres / SQLite (D1)    — templates, cards, recipients, orders
   ├── Object storage (R2/S3)    — uploads, rendered previews, audio
   ├── Job queue / scheduler     — scheduled sends, media processing
   ├── Stripe                    — checkout + webhooks
   ├── Email provider            — Resend / Postmark / SES
   └── Media worker (home server / container with ffmpeg)
         — transcode GIF/MP4, render email preview, normalise audio
```

Notes:
- The 3D rendering happens **in the browser** with Three.js, using templates stored as glTF models plus JSON config. The API stores data only and never renders 3D at runtime.
- Media processing (ffmpeg, image resizing, rendering a GIF preview of the card) needs native binaries. It therefore runs in a container or on the home server, not in a Python Worker. See `Tutorials/zero-to-hero/07 - cloudflare-microservices/SERVICES.md` for that edge + home server setup.
- Uploads go **straight from the browser to storage** using pre-signed URLs, so large files never pass through the API.

## 10. Core data model (first draft)

| Entity | Key fields |
|---|---|
| `users` | id, clerk_id, name, email, created_at |
| `templates` | id, name, occasion, category, model_url, config (json), thumbnail_url, price, is_premium, is_published |
| `media_assets` | id, owner_id (null = stock), kind (image/animation/video/audio), url, mime, size, duration, moderation_status |
| `cards` | id, owner_id, template_id, status (draft/ready/archived), content (json: slots → text/media), music_asset_id, voice_asset_id, created_at, updated_at |
| `orders` | id, user_id, card_id, amount, currency, stripe_session_id, status (pending/paid/refunded/failed) |
| `deliveries` | id, card_id, order_id, recipient_name, recipient_email, personal_message, scheduled_at, sent_at, opened_at, status, view_token |
| `replies` | id, delivery_id, message, created_at |

## 11. API outline (first draft)

| Method & path | Auth | Purpose |
|---|---|---|
| `GET /templates` | Public | List/filter templates |
| `GET /templates/{id}` | Public | Template details and 3D config |
| `GET /me` | Sender | Current user profile |
| `GET/POST /cards` | Sender | List / create draft cards |
| `GET/PATCH/DELETE /cards/{id}` | Sender | Read / update / delete a draft |
| `POST /media/uploads` | Sender | Get a pre-signed upload URL |
| `POST /media/{id}/complete` | Sender | Confirm upload and start processing/moderation |
| `POST /cards/{id}/checkout` | Sender | Create recipients and a Stripe Checkout session |
| `POST /webhooks/stripe` | Stripe signature | Mark the order paid and queue deliveries |
| `GET /deliveries` | Sender | Delivery statuses for the dashboard |
| `POST /deliveries/{id}/cancel` | Sender | Cancel a scheduled send |
| `GET /c/{token}` | Public (token) | Card content for the viewer; records `opened_at` |
| `POST /c/{token}/reply` | Public (token) | Send a thank-you reply |
| `/admin/...` | Admin | Templates, media library, orders, moderation |

## 12. UI routes (first draft)

| Path | Auth | Screen |
|---|---|---|
| `/` | Public | Landing page with Christmas hero and featured templates |
| `/templates` | Public | Gallery |
| `/templates/:id` | Public | 3D preview, plus "Personalise" |
| `/design/:cardId` | Sender | Card designer |
| `/send/:cardId` | Sender | Recipients, schedule, checkout |
| `/cards` | Sender | Dashboard (drafts, scheduled, sent, opened) |
| `/orders` | Sender | Order history and receipts |
| `/c/:token` | Public | Recipient viewer |
| `/admin/**` | Admin | Admin screens |

## 13. Non-functional requirements

- **Performance**: the viewer is interactive in under 3 seconds on 4G. 3D models are compressed with Draco, textures use KTX2/WebP, and the viewer is lazy-loaded.
- **Accessibility**: the 2D fallback, alt text on images, respect for `prefers-reduced-motion`, and full keyboard control.
- **Peak load**: traffic will spike in mid-to-late December and on Christmas morning, so scheduled sends go through a queue and are throttled.
- **Observability**: structured logs, email delivery metrics, and Stripe webhook failure alerts.
- **Testing**: unit tests in the API, Playwright tests in the UI (as in `showcase/`), and Stripe/email checked in test mode.

## 14. Open questions

1. Pricing: price per card? A free tier? Bulk packs?
2. ~~Can visitors check out as guests?~~ **Decided: yes.** Guests are identified by a browser token, and signing in adopts their cards.
3. Which email provider and sending domain?
4. Hosting: Cloudflare (Workers + D1 + R2) versus home server or a container platform for the API?
5. Will the 3D templates be designed in-house (Blender → glTF) or bought or commissioned?
6. How long are card links and media kept after delivery?
7. ~~Currencies?~~ **Decided: GBP and EUR**, each template priced in both.

## 15. MVP checklist (Christmas launch)

- [x] 8 Christmas templates: animated art drawn in code (not glTF) on a Three.js hinged card
- [x] Template gallery + 3D preview
- [x] Designer: message slots, image/animated GIF/WebP/MP4 upload, effects, 8 animated artworks to choose from
- [x] Drafts + autosave
- [x] Recipients + immediate/scheduled sending
- [x] Stripe checkout + webhook (fake mode for dev)
- [x] Email with still preview + "Open your card" link (server-rendered animated preview: not yet)
- [x] Recipient viewer (envelope, 3D + 2D fallback), open tracking, thank-you reply
- [x] Sender dashboard
- [x] Moderation (admin takes uploads down), daily limits per guest/user, opt-out link in every card email (one sender or all), senders can switch off a sent link
- [x] Privacy: download my data, delete drafts and unused uploads; retention job clears cards a year after delivery and stale guest drafts after 90 days
- [x] Bot check (Cloudflare Turnstile) on guest checkouts, off until a site key is set
- [x] Admin: templates, orders, refunds
