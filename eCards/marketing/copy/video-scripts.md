# Video

## The promo (ready to post)
- `video/ecards-promo-vertical.mp4`: 1080×1920, 24 s, for Reels, TikTok, YouTube Shorts and Stories
- `video/ecards-promo-square.mp4`: 1080×1080, 24 s, for Facebook and Instagram feeds and LinkedIn
- `video/ecards-promo-landscape.mp4`: 1920×1080, 24 s, for YouTube, in-stream ads and your website
- `video/ecards-promo-15s-vertical.mp4` / `-15s-square.mp4`: 15 s cut-downs for paid ads (same story, without the phone scene)
- `video/loops/*.mp4`: 8 s animated versions of the key posts, each with its own carol
- `video/eur/`: the promo with euro prices (24 s vertical and square, 15 s vertical)
- `video/audiences/`: 15 s versions told for grandparents, family far away, and teams. To add another audience, add an entry to `AUDIENCES` in `source/video.html` and a job in `source/render-video.cjs`

The promos use a music-box Jingle Bells (the loops use other carols), made from the same notes the app
plays. All the tunes are public domain and the recordings are ours, so you can use them in
paid ads without licensing worries. On TikTok and Reels you can also turn the
original sound down and add a trending sound.

**Scenes:** "This Christmas, send a card that opens" → the 3D card opens →
"Your words. Your photos. Your voice." → the 8 designs → on a phone →
"Send now, or on Christmas morning" → logo, price and web address.

To change the text, timings or web address, edit `source/video.html` (and
`source/brand.js`), then run `node marketing/source/render-video.cjs`.

## Scripts to film yourself (phone, 15–30 s)
Real people on camera usually beat polished ads on TikTok and Reels. Film these
on your phone; the app does the hard part.

### 1. "POV: Grandma opens your card"
1. *(0–2 s)* Text on screen: "POV: you sent Grandma a 3D Christmas card". Film her phone (or a willing relative) as the email arrives.
2. *(2–6 s)* She taps the envelope; it opens and the carol starts. Hold on her reaction.
3. *(6–10 s)* Your voice message plays. Reaction.
4. *(end)* Text: "From £1.99 · link in bio".

### 2. "Christmas cards in 60 seconds" (screen recording)
1. Record your phone screen: choose a design, type a message, record "Merry Christmas!" with the kids.
2. Add Grandma, choose 25 Dec at 07:00, pay.
3. Text on screen: "Done. Lands at 7am on Christmas morning. ☕🎄"

### 3. "Forgot the cards?" (from 18 December)
1. *(talking to camera)* "It's the 22nd and I haven't sent a single card…"
2. Screen recording of making one, with "Schedule: 25 Dec, 07:00".
3. "…and now I look incredibly organised." Text: "It's not too late. Link in bio."

### 4. The ASMR open (no talking)
A close-up of a phone on a cosy table, a mug and fairy lights. Tap the
envelope, the card opens, snow falls, the music box plays. Caption: "the most
satisfying Christmas card 🎄". Post it with the original sound.

## Want more?
More can be rendered the same way: one video per design, a euro edition of
the promo, or versions per audience (grandparents, long-distance friends,
teams).
