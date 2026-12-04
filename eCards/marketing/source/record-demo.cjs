// Records the real app as someone sends a Happy New Year card, start to
// finish, with captions, tap markers, a title and an end card, and an
// Auld Lang Syne soundtrack. Needs e-card-api (:8001, PAYMENT_MODE=fake) and
// e-card-ui (:4200) running, and ffmpeg on PATH.
//
//   node marketing/source/record-demo.cjs              (every edition)
//   node marketing/source/record-demo.cjs en           (one language: en | pt | el)
//   node marketing/source/record-demo.cjs vertical     (one format: vertical | landscape)
//
// Output: marketing/video/new-year/demo/ecards-new-year-demo-{lang}-{format}.mp4
//         marketing/source/screens/phone-open-{ny,banter}.png (for the promo videos)
//
// Speak to type is shown with a stand-in recogniser that "hears" the scripted
// message (a recording browser has no microphone); everything else is the app.
const path = require('path');
const fs = require('fs');
const os = require('os');
const { execFileSync } = require('child_process');
const { chromium, devices } = require(require.resolve('@playwright/test', {
  paths: [path.resolve(__dirname, '../../../showcase')],
}));
const { soundtrack } = require('./lib/soundtrack.cjs');

const UI = 'http://localhost:4200';
const API = 'http://localhost:8001';
const FPS = 30;
const OUT = path.resolve(__dirname, '..', 'video', 'new-year', 'demo');
const SITE = /siteUrl:\s*'([^']+)'/.exec(fs.readFileSync(path.join(__dirname, 'brand.js'), 'utf8'))[1];

const FORMATS = {
  // A phone, filmed at 1080×1920.
  vertical: { viewport: { width: 405, height: 720 }, scale: 8 / 3, mobile: true, size: [1080, 1920] },
  // A laptop, filmed at 1920×1080.
  landscape: { viewport: { width: 1280, height: 720 }, scale: 1.5, mobile: false, size: [1920, 1080] },
};

const LANGS = {
  en: {
    locale: 'en-GB',
    currency: 'GBP',
    title: 'How to send a<br>New Year card<br>that <em>opens in 3D</em> 🎆',
    steps: [
      'Pick a New Year design',
      'Say your message, or type it',
      'Add Auld Lang Syne 🎶',
      'Schedule it for midnight 🕛',
      'Pay securely in seconds',
      'At midnight, it opens in 3D 🥂',
    ],
    message: "Happy New Year! Here's to a wonderful 2027 together.",
    to: ['Grandma', 'grandma@example.com'],
    from: ['Sam', 'sam@example.com'],
    tagline: 'Happy New Year cards<br>that <em>open in 3D</em>',
    price: 'From £1.99 · €2.29',
  },
  pt: {
    locale: 'pt-BR',
    currency: 'EUR',
    title: 'Como enviar um<br>cartão de Ano Novo<br>que <em>se abre em 3D</em> 🎆',
    steps: [
      'Escolha um modelo de Ano Novo',
      'Fale sua mensagem, ou digite',
      'Adicione Auld Lang Syne 🎶',
      'Agende para a meia-noite 🕛',
      'Pague com segurança em segundos',
      'À meia-noite, ele se abre em 3D 🥂',
    ],
    message: 'Feliz Ano Novo! Que 2027 seja maravilhoso para nós.',
    to: ['Vovó', 'vovo@example.com'],
    from: ['Ana', 'ana@example.com'],
    tagline: 'Cartões de Feliz Ano Novo<br>que <em>se abrem em 3D</em>',
    price: 'A partir de € 2,29',
  },
  el: {
    locale: 'el-GR',
    currency: 'EUR',
    title: 'Πώς να στείλεις<br>πρωτοχρονιάτικη κάρτα<br>που <em>ανοίγει σε 3D</em> 🎆',
    steps: [
      'Διάλεξε πρωτοχρονιάτικο σχέδιο',
      'Πες το μήνυμά σου, ή γράψ’ το',
      'Πρόσθεσε το Auld Lang Syne 🎶',
      'Προγραμμάτισέ τη για τα μεσάνυχτα 🕛',
      'Πλήρωσε με ασφάλεια σε δευτερόλεπτα',
      'Τα μεσάνυχτα, ανοίγει σε 3D 🥂',
    ],
    message: 'Καλή χρονιά! Να έχουμε ένα υπέροχο 2027 μαζί.',
    to: ['Γιαγιά', 'giagia@example.com'],
    from: ['Νίκος', 'nikos@example.com'],
    tagline: 'Κάρτες για Καλή Χρονιά<br>που <em>ανοίγουν σε 3D</em>',
    price: 'Από 2,29 €',
  },
};

const JOBS = [
  { lang: 'en', format: 'vertical' },
  { lang: 'en', format: 'landscape' },
  { lang: 'pt', format: 'vertical' },
  { lang: 'el', format: 'vertical' },
];

// Runs in every page: the stand-in recogniser, and the captions, taps and
// title/end cards drawn over the app (they're part of the film, not the app).
function overlay() {
  class DemoRecognition {
    constructor() { window.__rec = this; }
    start() {}
    stop() { setTimeout(() => this.onend && this.onend(), 30); }
    abort() {}
  }
  window.SpeechRecognition = DemoRecognition;
  window.__say = (text, isFinal) =>
    window.__rec.onresult({ resultIndex: 0, results: [{ isFinal, 0: { transcript: text } }] });

  const css = `
    html { scrollbar-width: none; } ::-webkit-scrollbar { display: none; }
    .demo-layer { position: fixed; inset: 0; pointer-events: none; z-index: 2147483647; font-family: Nunito, Manrope, sans-serif; }
    .demo-caption { position: absolute; left: 50%; bottom: 4.5%; transform: translate(-50%, 20px); opacity: 0;
      display: flex; align-items: center; gap: 12px; width: max-content; max-width: 88vw; padding: 12px 20px 12px 12px;
      background: rgb(11 26 46 / 92%); color: #fff; border-radius: 999px; box-shadow: 0 10px 30px rgb(0 0 0 / 35%);
      font-weight: 800; font-size: var(--demo-text, 19px); line-height: 1.2; transition: opacity .35s, transform .35s; }
    .demo-caption.is-on { opacity: 1; transform: translate(-50%, 0); }
    .demo-caption b { flex: none; display: grid; place-items: center; width: 1.9em; height: 1.9em; border-radius: 50%;
      background: #f4c542; color: #0b1a2e; font-size: .9em; }
    .demo-tap { position: absolute; width: 46px; height: 46px; margin: -23px 0 0 -23px; border-radius: 50%;
      background: rgb(255 255 255 / 55%); border: 3px solid #fff; box-shadow: 0 0 0 2px rgb(0 0 0 / 25%);
      animation: demo-tap .6s ease-out forwards; }
    @keyframes demo-tap { 0% { transform: scale(.4); opacity: 1; } 100% { transform: scale(1.5); opacity: 0; } }
    .demo-card { position: absolute; inset: 0; display: grid; place-content: center; gap: 22px; text-align: center; padding: 8%;
      background: radial-gradient(ellipse at 50% 30%, #2b2a5e 0%, #0b1a2e 70%); color: #fff; opacity: 0; transition: opacity .5s; }
    .demo-card.is-on { opacity: 1; }
    .demo-card h1 { margin: 0; font: 700 var(--demo-title, 34px)/1.15 'Playfair Display', 'Noto Serif Display', serif; }
    .demo-card em { color: #f4c542; }
    .demo-logo { font: 700 var(--demo-logo, 40px) 'Playfair Display', 'Noto Serif Display', serif; }
    .demo-logo span { color: #f4c542; }
    .demo-price { font-weight: 800; font-size: var(--demo-text, 19px); }
    .demo-url { justify-self: center; padding: 10px 22px; border-radius: 999px; background: #f4c542; color: #0b1a2e; font-weight: 800; font-size: var(--demo-text, 19px); }
  `;
  const ready = () => {
    if (document.querySelector('.demo-layer')) return;
    const style = document.createElement('style');
    style.textContent = css;
    const layer = document.createElement('div');
    layer.className = 'demo-layer';
    layer.innerHTML = '<div class="demo-caption"></div><div class="demo-card"></div>';
    document.head.append(style);
    document.body.append(layer);
  };
  if (document.body) ready(); else document.addEventListener('DOMContentLoaded', ready);

  window.__demo = {
    caption(step, text) {
      const el = document.querySelector('.demo-caption');
      el.classList.remove('is-on');
      setTimeout(() => {
        el.innerHTML = text ? `<b>${step}</b><span>${text}</span>` : '';
        if (text) el.classList.add('is-on');
      }, text && el.textContent ? 250 : 0);
    },
    card(html) {
      const el = document.querySelector('.demo-card');
      if (html) { el.innerHTML = html; el.classList.add('is-on'); } else el.classList.remove('is-on');
    },
    tap(x, y) {
      const dot = document.createElement('div');
      dot.className = 'demo-tap';
      dot.style.left = `${x}px`;
      dot.style.top = `${y}px`;
      document.querySelector('.demo-layer').append(dot);
      setTimeout(() => dot.remove(), 700);
    },
  };
}

async function record({ lang, format }) {
  const text = LANGS[lang];
  const spec = FORMATS[format];
  const browser = await chromium.launch({
    channel: 'msedge',
    args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'],
  });
  const context = await browser.newContext({
    viewport: spec.viewport,
    deviceScaleFactor: spec.scale,
    isMobile: spec.mobile,
    hasTouch: spec.mobile,
    locale: text.locale,
  });
  await context.addInitScript(
    ([language, currency]) => {
      localStorage.setItem('ecards.language', language);
      localStorage.setItem('ecards.currency', currency);
    },
    [text.locale, text.currency],
  );
  await context.addInitScript(overlay);
  const page = await context.newPage();
  const errors = [];
  page.on('pageerror', (e) => errors.push(e.message));

  // Bigger type on the landscape film, which is watched from further away.
  const sizes = format === 'landscape' ? { text: '24px', title: '52px', logo: '56px' } : { text: '22px', title: '36px', logo: '44px' };
  const styleOverlay = () =>
    page.evaluate((s) => {
      document.documentElement.style.setProperty('--demo-text', s.text);
      document.documentElement.style.setProperty('--demo-title', s.title);
      document.documentElement.style.setProperty('--demo-logo', s.logo);
    }, sizes);

  // Film the page: Chrome sends a frame each time the screen changes.
  const framesDir = fs.mkdtempSync(path.join(os.tmpdir(), `ecards-demo-${lang}-${format}-`));
  const frames = [];
  const cdp = await context.newCDPSession(page);
  cdp.on('Page.screencastFrame', async ({ data, metadata, sessionId }) => {
    const file = path.join(framesDir, `${String(frames.length).padStart(5, '0')}.jpg`);
    fs.writeFileSync(file, Buffer.from(data, 'base64'));
    frames.push({ file, t: metadata.timestamp });
    await cdp.send('Page.screencastFrameAck', { sessionId }).catch(() => {});
  });

  const wait = (ms) => page.waitForTimeout(ms);
  const caption = (step, words) => page.evaluate(([s, w]) => window.__demo.caption(s, w), [step, words]);
  const card = (html) => page.evaluate((h) => window.__demo.card(h), html);
  const into = async (locator) => {
    await locator.evaluate((el) => el.scrollIntoView({ behavior: 'smooth', block: 'center' }));
    await wait(800);
  };
  const tap = async (locator) => {
    await into(locator);
    const box = await locator.boundingBox();
    await page.evaluate(([x, y]) => window.__demo.tap(x, y), [box.x + box.width / 2, box.y + box.height / 2]);
    await wait(280);
    await locator.click({ force: true }); // a floating label over an empty box takes the tap, as it does for a person
  };
  const type = async (locator, value) => {
    await tap(locator);
    await locator.pressSequentially(value, { delay: 55 });
  };

  // --- the film ---------------------------------------------------------------
  await page.goto(`${UI}/cards?occasion=NEW_YEAR`);
  await page.locator('.GalleryPage-tile').nth(1).waitFor();
  await styleOverlay();
  await card(`<h1>${text.title}</h1>`);
  await wait(1500); // fonts and the first paint, under the title card
  await cdp.send('Page.startScreencast', { format: 'jpeg', quality: 90, maxWidth: spec.size[0], maxHeight: spec.size[1], everyNthFrame: 1 });
  await wait(2600);
  await card(null);
  await wait(500);

  // 1. Pick a design
  await caption(1, text.steps[0]);
  await wait(1400);
  await tap(page.locator('.GalleryPage-tile').nth(1)); // Champagne Toast
  await page.locator('.TemplatePage-cta').waitFor();
  await wait(2600); // the 3D card turning
  await tap(page.locator('.TemplatePage-cta'));
  await page.waitForURL(/\/design\//);
  await page.locator('.DesignerPage-mic').first().waitFor();
  await wait(900);

  // 2. Speak the message
  await caption(2, text.steps[1]);
  const mic = page.locator('.DesignerPage-mic').nth(1);
  await tap(mic);
  await wait(500);
  const words = text.message.split(' ');
  for (let i = 1; i < words.length; i++) {
    await page.evaluate((said) => window.__say(said, false), words.slice(0, i).join(' '));
    await wait(170);
  }
  await page.evaluate((said) => window.__say(said, true), text.message);
  await wait(900);
  await tap(page.locator('.DesignerPage-mic').nth(1));
  await wait(400);
  // Back up to the card, open, with the message on it.
  await page.evaluate(() => window.scrollTo({ top: 0, behavior: 'smooth' }));
  await wait(3200);

  // 3. Music
  await caption(3, text.steps[2]);
  const music = page.locator('.SoundPicker-select');
  await tap(music);
  await music.selectOption('auld_lang_syne');
  await wait(2800);

  // 4. Who, and when
  await tap(page.locator('.DesignerPage-next'));
  await page.waitForURL(/\/send\//);
  await wait(700);
  await caption(4, text.steps[3]);
  const row = page.locator('.SendPage-recipient').first();
  await type(row.locator('input').nth(0), text.to[0]);
  await type(row.locator('input').nth(1), text.to[1]);
  await tap(page.locator('mat-button-toggle[value="later"] button'));
  await wait(400);
  await into(page.locator('input[type="time"]'));
  await wait(1600); // 1 January, 00:00, filled in by itself
  await type(page.locator('input[autocomplete="name"]'), text.from[0]);
  await type(page.locator('input[autocomplete="email"]'), text.from[1]);
  await wait(400);

  // 5. Pay
  await caption(5, text.steps[4]);
  await tap(page.locator('.SendPage-pay'));
  await page.waitForURL(/\/orders\//);
  // Local test payments say so on the order; that isn't for the film.
  await page.addStyleTag({ content: '.OrderPage-panel { display: none !important; }' });
  await page.locator('.OrderPage-hero.is-paid').waitFor();
  await wait(2400);

  // 6. The recipient
  const viewPath = await page.evaluate(async (api) => {
    const r = await fetch(`${api}/api/deliveries`, { headers: { 'X-Guest-Token': localStorage.getItem('ecards.guestToken') } });
    return (await r.json())._data.deliveries[0].viewPath;
  }, API);
  await page.goto(`${UI}${viewPath}?preview=true`);
  await page.locator('.ViewerPage-envelope').waitFor();
  await styleOverlay();
  await caption(6, text.steps[5]);
  await wait(1500);
  await tap(page.locator('.ViewerPage-envelope'));
  await wait(7500); // envelope, the card opening, the champagne
  await caption(6, '');

  // End card
  await card(
    `<div class="demo-logo"><span>✦</span> eCards</div><h1>${text.tagline}</h1>` +
      `<div class="demo-price">${text.price}</div><div class="demo-url">${SITE}</div>`,
  );
  await wait(3800);
  await cdp.send('Page.stopScreencast');
  await browser.close();
  if (errors.length) console.log(`  ! page errors: ${errors.join(' | ')}`);

  // --- edit -------------------------------------------------------------------
  const start = frames[0].t;
  const duration = frames[frames.length - 1].t - start + 0.5;
  const list = frames
    .map((f, i) => {
      const next = i + 1 < frames.length ? frames[i + 1].t : f.t + 0.5;
      return `file '${f.file.replace(/\\/g, '/')}'\nduration ${(next - f.t).toFixed(4)}`;
    })
    .join('\n');
  const listFile = path.join(framesDir, 'frames.txt');
  fs.writeFileSync(listFile, `${list}\nfile '${frames[frames.length - 1].file.replace(/\\/g, '/')}'\n`);
  const musicFile = path.join(framesDir, 'music.wav');
  soundtrack(duration, musicFile, 'auld_lang_syne');
  fs.mkdirSync(OUT, { recursive: true });
  const out = path.join(OUT, `ecards-new-year-demo-${lang}-${format}.mp4`);
  const [w, h] = spec.size;
  execFileSync('ffmpeg', [
    '-loglevel', 'error', '-y',
    '-f', 'concat', '-safe', '0', '-i', listFile,
    '-i', musicFile,
    '-vf', `scale=${w}:${h}:force_original_aspect_ratio=decrease,pad=${w}:${h}:(ow-iw)/2:(oh-ih)/2:color=0x0b1a2e,fps=${FPS},format=yuv420p`,
    '-c:v', 'libx264', '-preset', 'medium', '-crf', '19',
    '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart',
    out,
  ]);
  fs.rmSync(framesDir, { recursive: true, force: true });
  console.log(`  video/new-year/demo/${path.basename(out)}  (${duration.toFixed(1)} s, ${frames.length} frames)`);
}

// Phone screenshots of a card opening, for the promo videos' "opens on any phone" scene.
const STILLS = {
  'phone-open-ny.png': {
    slug: 'champagne-toast', to: 'Grandma', signature: 'Love, Sam', music: 'auld_lang_syne',
    message: "Happy New Year! Here's to a wonderful 2027 together.",
  },
  'phone-open-banter.png': {
    slug: 'festive-menace', to: 'Dan', signature: 'Your favourite sister, Sam', music: 'jingle_bells',
    message: 'Hope Santa brings you everything you deserve. So, coal. Lots of coal. Love you really.',
  },
};

async function phoneStill(name) {
  const shot = STILLS[name];
  const browser = await chromium.launch({
    channel: 'msedge',
    args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'],
  });
  const context = await browser.newContext({ ...devices['iPhone 13'], defaultBrowserType: undefined, locale: 'en-GB' });
  await context.addInitScript(() => localStorage.setItem('ecards.language', 'en-GB'));
  const page = await context.newPage();
  await page.goto(UI);
  // The card made straight through the API, as a fresh guest.
  const made = await page.evaluate(async ([api, shot]) => {
    const guest = crypto.randomUUID();
    const h = { 'Content-Type': 'application/json', 'X-Guest-Token': guest };
    const templates = (await (await fetch(`${api}/api/templates`)).json())._data.templates;
    const template = templates.find((t) => t.slug === shot.slug);
    const card = (await (await fetch(`${api}/api/cards`, { method: 'POST', headers: h, body: JSON.stringify({ templateId: template.id, language: 'en-GB' }) })).json())._data.card;
    await fetch(`${api}/api/cards/${card.id}`, {
      method: 'PUT', headers: h,
      body: JSON.stringify({ insideMessage: shot.message, signature: shot.signature, music: shot.music }),
    });
    await fetch(`${api}/api/cards/${card.id}/checkout`, {
      method: 'POST', headers: h,
      body: JSON.stringify({ currency: 'GBP', senderName: 'Sam', senderEmail: 'sam@example.com', recipients: [{ name: shot.to, email: 'friend@example.com' }] }),
    });
    const deliveries = (await (await fetch(`${api}/api/deliveries`, { headers: h })).json())._data.deliveries;
    return deliveries[0].viewPath;
  }, [API, shot]);
  await page.goto(`${UI}${made}?preview=true`);
  await page.locator('.ViewerPage-envelope').waitFor();
  await page.waitForTimeout(1200);
  await page.locator('.ViewerPage-envelope').click({ force: true });
  await page.waitForTimeout(9000);
  await page.screenshot({ path: path.join(__dirname, 'screens', name) });
  await browser.close();
  console.log(`  source/screens/${name}`);
}

(async () => {
  const which = process.argv[2];
  for (const job of JOBS) {
    if (which && which !== job.lang && which !== job.format && which !== 'still') continue;
    if (which === 'still') break;
    await record(job);
  }
  // `still`: just the phone screenshots.
  if (!which || which === 'still' || which === 'en') for (const name of Object.keys(STILLS)) await phoneStill(name);
})().catch((error) => {
  console.error(error);
  process.exit(1);
});
