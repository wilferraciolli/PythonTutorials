// Renders the promo video from video.html, frame by frame, with a music-box
// Jingle Bells soundtrack synthesised from the app's own carol notes
// (lib/carols.cjs, bundled from the UI). Needs ffmpeg on PATH.
//
//   node marketing/source/render-video.cjs             (everything)
//   node marketing/source/render-video.cjs landscape   (one format: vertical, square, landscape)
//   node marketing/source/render-video.cjs short       (one cut: full, short)
//
// Output: marketing/video/ecards-promo-{vertical,square,landscape}.mp4 (24 s)
//         marketing/video/ecards-promo-15s-{vertical,square}.mp4
const path = require('path');
const fs = require('fs');
const os = require('os');
const { pathToFileURL } = require('url');
const { execFileSync } = require('child_process');
const { chromium } = require(require.resolve('@playwright/test', {
  paths: [path.resolve(__dirname, '../../../showcase')],
}));
const { soundtrack } = require('./lib/soundtrack.cjs');

const FPS = 30;
const FORMATS = {
  vertical: { width: 1080, height: 1920 }, // Reels, TikTok, Shorts, Stories
  square: { width: 1080, height: 1080 }, // feeds
  landscape: { width: 1920, height: 1080 }, // YouTube, in-stream, website
};
// Which cuts to render in which formats (see CUTS in video.html).
// `query` makes an edition: ?currency=eur (euro prices), ?audience=... (see AUDIENCES in video.html).
const JOBS = [
  { cut: 'full', format: 'vertical' },
  { cut: 'full', format: 'square' },
  { cut: 'full', format: 'landscape' },
  { cut: 'short', format: 'vertical' },
  { cut: 'short', format: 'square' },
  { cut: 'full', format: 'vertical', query: '?currency=eur', dir: 'eur' },
  { cut: 'full', format: 'square', query: '?currency=eur', dir: 'eur' },
  { cut: 'short', format: 'vertical', query: '?currency=eur', dir: 'eur' },
  { cut: 'short', format: 'vertical', query: '?audience=grandparents', dir: 'audiences', tag: 'grandparents' },
  { cut: 'short', format: 'vertical', query: '?audience=faraway', dir: 'audiences', tag: 'faraway' },
  { cut: 'short', format: 'square', query: '?audience=teams', dir: 'audiences', tag: 'teams' },
  // Happy New Year, with Auld Lang Syne
  { cut: 'full', format: 'vertical', query: '?audience=newyear', dir: 'new-year', tag: 'new-year', track: 'auld_lang_syne' },
  { cut: 'full', format: 'square', query: '?audience=newyear', dir: 'new-year', tag: 'new-year', track: 'auld_lang_syne' },
  { cut: 'full', format: 'landscape', query: '?audience=newyear', dir: 'new-year', tag: 'new-year', track: 'auld_lang_syne' },
  { cut: 'full', format: 'vertical', query: '?audience=newyear&currency=eur', dir: 'new-year', tag: 'new-year-eur', track: 'auld_lang_syne' },
  { cut: 'short', format: 'vertical', query: '?audience=newyear', dir: 'new-year', tag: 'new-year', track: 'auld_lang_syne' },
  { cut: 'short', format: 'square', query: '?audience=newyear', dir: 'new-year', tag: 'new-year', track: 'auld_lang_syne' },
  { cut: 'short', format: 'landscape', query: '?audience=newyear', dir: 'new-year', tag: 'new-year', track: 'auld_lang_syne' },
  { cut: 'short', format: 'vertical', query: '?audience=newyear&currency=eur', dir: 'new-year', tag: 'new-year-eur', track: 'auld_lang_syne' },
  // Banter: cheeky cards, for the friend who deserves it
  { cut: 'full', format: 'vertical', query: '?audience=banter', dir: 'banter', tag: 'banter' },
  { cut: 'full', format: 'square', query: '?audience=banter', dir: 'banter', tag: 'banter' },
  { cut: 'full', format: 'landscape', query: '?audience=banter', dir: 'banter', tag: 'banter' },
  { cut: 'short', format: 'vertical', query: '?audience=banter', dir: 'banter', tag: 'banter' },
  { cut: 'short', format: 'square', query: '?audience=banter', dir: 'banter', tag: 'banter' },
  { cut: 'short', format: 'vertical', query: '?audience=banter&currency=eur', dir: 'banter', tag: 'banter-eur' },
];
const OUT = path.resolve(__dirname, '..', 'video');

async function render(browser, { cut, format: name, query = '', dir = '', tag = '', track = 'jingle_bells' }, size) {
  const frames = fs.mkdtempSync(path.join(os.tmpdir(), `ecards-${cut}-${name}-`));
  const page = await browser.newPage({ viewport: size });
  page.on('pageerror', (error) => console.error(`  ! ${error.message}`));
  await page.goto(pathToFileURL(path.join(__dirname, 'video.html')).href + query);
  await page.waitForFunction(() => window.__READY__ === true, null, { timeout: 60000 });
  const duration = await page.evaluate((cut) => window.CUTS[cut].duration, cut);
  const count = Math.round(duration * FPS);
  for (let frame = 0; frame < count; frame++) {
    // Render, then let the browser paint twice so the screenshot never catches stale tiles
    // of the previous frame (fast-moving canvases otherwise tear).
    await page.evaluate(
      ([cut, u]) =>
        new Promise((resolve) => {
          window.render(window.timelineAt(cut, u), u);
          requestAnimationFrame(() => requestAnimationFrame(resolve));
        }),
      [cut, frame / FPS],
    );
    await page.screenshot({
      path: path.join(frames, `${String(frame).padStart(5, '0')}.jpg`),
      type: 'jpeg',
      quality: 92,
    });
    if (frame % 150 === 0) console.log(`  ${cut} ${name}: ${frame}/${count}`);
  }
  await page.close();

  const music = path.join(frames, 'music.wav');
  soundtrack(duration, music, track);
  const out = path.join(OUT, dir);
  fs.mkdirSync(out, { recursive: true });
  const length = cut === 'full' ? '' : '15s-';
  const file = path.join(out, `ecards-promo-${length}${tag ? tag + '-' : ''}${name}.mp4`);
  execFileSync('ffmpeg', [
    '-loglevel', 'error', '-y',
    '-framerate', String(FPS), '-i', path.join(frames, '%05d.jpg'),
    '-i', music,
    '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p',
    '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart',
    file,
  ]);
  fs.rmSync(frames, { recursive: true, force: true });
  console.log(`  video/${dir ? dir + '/' : ''}${path.basename(file)}`);
}

(async () => {
  const which = process.argv[2];
  const browser = await chromium.launch({ channel: 'msedge' });
  try {
    // Filter by format, cut or edition folder: vertical | square | landscape | full | short | eur | audiences | new-year
    for (const job of JOBS) {
      const matches = !which || [job.format, job.cut, job.dir || 'main'].includes(which);
      if (matches) await render(browser, job, FORMATS[job.format]);
    }
  } finally {
    await browser.close();
  }
})().catch((error) => {
  console.error(error);
  process.exit(1);
});
