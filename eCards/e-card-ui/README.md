# e-card-ui

Angular 22 front end for eCards. Guests and signed-in users can design a
**3D animated Christmas card**, pay in pounds or euros, send it by email and
see when it's opened. Recipients open it at `/c/:token` without an account.
See [`../FEATURES.md`](../FEATURES.md).

## Run it

```bash
npm install
npm start        # http://localhost:4200, talks to e-card-api on :8001
npm test         # vitest
npm run build
```

Start [`../e-card-api`](../e-card-api) first (port 8001).

## Routes

| Path | Who | Screen |
|---|---|---|
| `/` | anyone | Landing page with a live 3D card |
| `/cards` | anyone | Gallery: Christmas / New Year (`?occasion=NEW_YEAR`; New Year first from 26 Dec to 10 Jan), filter by style |
| `/templates/:id` | anyone | 3D preview, "Personalise" starts a draft |
| `/design/:cardId` | owner | Designer: greeting, message, signature, lettering, cover artwork, pictures/animations, music, voice message (record or upload), snow/sparkles, autosave |
| `/send/:cardId` | owner | Recipients (with a note each), now or a date and time, GBP/EUR, pay |
| `/orders/:orderId` | owner | Confirmation and each recipient's status |
| `/my-cards` | owner | Sent (opened, replies, cancel, switch off link, copy link), drafts, orders, download/delete my data |
| `/c/:token` | recipient | Envelope, then the 3D card opens with its music and voice message, a thank-you reply, and an opt-out (`?unsubscribe=1` from the email) |
| `/admin` | admins | Publish designs, set prices, refund |

"Owner" means whoever made it: a signed-in user, or a guest identified by a
random token in local storage (`core/guest`). Signing in moves guest cards to
the account.

## Languages

English, Português (Brasil) and Ελληνικά, with Transloco. The dictionaries are
in `core/i18n/translations` (English is the typed reference; a spec checks the
others have every key and placeholder). `LanguageStore` picks the language
from the browser, remembers the header choice, and formats dates;
`CurrencyStore` formats prices in it. A card's own `language` drives what is
painted on it and the recipient's page (`/c/:token` switches to it, then back).

## Speak to type

`shared/dictation`: `DictationStore` wraps the browser's `SpeechRecognition`
(one field at a time, in the card's language) and `mergeDictation` decides
whether a phrase replaces the text or is added to it. The designer shows a
microphone in each text box only where the browser supports it.

## How the 3D card works

- `shared/card3d/card-art.ts` paints the four faces (front, inside left, inside
  right, back) on canvases. Each design's artwork (tree, snowman, bauble,
  reindeer, star, wreath, gifts, cabin) is drawn and animated in code, so
  templates need no image files.
- `shared/card3d/card-scene.ts` is the Three.js scene: a cover hinged on a
  base panel, snow and sparkle particles, drag to turn, tap to open.
- `shared/card3d/media-source.ts` plays uploads on the card. Videos loop.
  Animated GIF/WebP play frame by frame through WebCodecs `ImageDecoder`;
  browsers without it (Safari) show the first frame.
- `shared/card-audio` is the sound: `carols.ts` holds five public-domain carols as notes, and
  `music-box.ts` plays them with Web Audio (no audio files). The viewer starts it on the
  envelope tap, because browsers only allow sound after a tap.
- `shared/card-stage` wraps all of this for pages. Without WebGL it shows the
  same faces flat, and it respects `prefers-reduced-motion`.

Auth is the same Clerk setup as `showcase` (`@wiltech-labs/ngx-auth`, JWT
template `wiltech-dev-api`), and calls go through
`@wiltech-labs/ngx-api-client`.

## Where this departs from `showcase/docs/ANGULAR_APP_CONVENTIONS.md`

- Forms use plain signals with `(input)` handlers, not Signal Forms or
  `ngx-forms`.
- Unit tests cover logic only (guest token, currency, scheduling, card art, carols); there are
  no per-component specs yet.
- Local date and time are converted with `Date`, not `Temporal`.
- The theme uses its own festive seeds (red and green), not the house palette.

## Gotcha: reading resources

`resource.value()` **throws** once a resource has failed (Angular 22), so a
404 would crash the page instead of showing its message. Pages read through
`valueOf(resource)` (`core/api/resource-value.ts`), which gives `undefined`
on error, and check `resource.error()` for the error screen.
