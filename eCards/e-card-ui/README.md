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
| `/cards` | anyone | Gallery, filter by style |
| `/templates/:id` | anyone | 3D preview, "Personalise" starts a draft |
| `/design/:cardId` | owner | Designer: greeting, message, signature, lettering, pictures/animations, snow/sparkles, autosave |
| `/send/:cardId` | owner | Recipients (with a note each), now or a date and time, GBP/EUR, pay |
| `/orders/:orderId` | owner | Confirmation and each recipient's status |
| `/my-cards` | owner | Sent (opened, replies, cancel, copy link), drafts, orders |
| `/c/:token` | recipient | Envelope, then the 3D card opens, then a thank-you reply |
| `/admin` | admins | Publish designs, set prices, refund |

"Owner" means whoever made it: a signed-in user, or a guest identified by a
random token in local storage (`core/guest`). Signing in moves guest cards to
the account.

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
- `shared/card-stage` wraps all of this for pages. Without WebGL it shows the
  same faces flat, and it respects `prefers-reduced-motion`.

Auth is the same Clerk setup as `showcase` (`@wiltech-labs/ngx-auth`, JWT
template `wiltech-dev-api`), and calls go through
`@wiltech-labs/ngx-api-client`.

## Where this departs from `showcase/docs/ANGULAR_APP_CONVENTIONS.md`

- Forms use plain signals with `(input)` handlers, not Signal Forms or
  `ngx-forms`.
- Unit tests cover logic only (guest token, currency, scheduling); there are
  no per-component specs yet.
- Local date and time are converted with `Date`, not `Temporal`.
- The theme uses its own festive seeds (red and green), not the house palette.
