// Animated versions of the key posts: the same layouts as the still images in
// ads.html, with the cards' own animations running (twinkling lights, falling
// snow, the waving snowman...), as short MP4 loops with a music-box carol.
//
//   node marketing/source/render-loops.cjs
//
// Output: marketing/video/loops/<post>.mp4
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
const SECONDS = 8;
// Which posts, and which carol each one plays.
const LOOPS = [
  { id: 'ig-post-launch', track: 'jingle_bells' },
  { id: 'ig-portrait-designs', track: 'deck_the_halls' },
  { id: 'ig-post-music-voice', track: 'silent_night' },
  { id: 'ig-post-christmas-morning', track: 'we_wish_you' },
  { id: 'story-3-cta', track: 'jingle_bells' },
  { id: 'pinterest-pin', track: 'joy_to_the_world' },
  { id: 'ny-post-launch', track: 'auld_lang_syne' },
  { id: 'ny-portrait-designs', track: 'auld_lang_syne' },
  { id: 'ny-story', track: 'auld_lang_syne' },
];
const OUT = path.resolve(__dirname, '..', 'video', 'loops');

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const browser = await chromium.launch({ channel: 'msedge' });
  const page = await browser.newPage({ viewport: { width: 2000, height: 1200 } });
  page.on('pageerror', (error) => console.error(`  ! ${error.message}`));
  await page.goto(pathToFileURL(path.join(__dirname, 'ads.html')).href);
  await page.waitForFunction(() => window.__READY__ === true, null, { timeout: 60000 });

  try {
    const only = process.argv[2]; // e.g. `ny-` renders just the New Year loops
    for (const { id, track } of LOOPS.filter((loop) => !only || loop.id.startsWith(only))) {
      const frames = fs.mkdtempSync(path.join(os.tmpdir(), `ecards-loop-${id}-`));
      const section = page.locator(`#${id}`);
      await section.scrollIntoViewIfNeeded();
      for (let frame = 0; frame < SECONDS * FPS; frame++) {
        await page.evaluate(
          ([id, t]) =>
            new Promise((resolve) => {
              window.Marketing.paintAll(t, document.getElementById(id));
              requestAnimationFrame(() => requestAnimationFrame(resolve));
            }),
          [id, frame / FPS],
        );
        await section.screenshot({
          path: path.join(frames, `${String(frame).padStart(5, '0')}.jpg`),
          type: 'jpeg',
          quality: 92,
        });
      }
      const music = path.join(frames, 'music.wav');
      soundtrack(SECONDS, music, track);
      const file = path.join(OUT, `${id}.mp4`);
      execFileSync('ffmpeg', [
        '-loglevel', 'error', '-y',
        '-framerate', String(FPS), '-i', path.join(frames, '%05d.jpg'),
        '-i', music,
        // even dimensions for H.264
        '-vf', 'scale=trunc(iw/2)*2:trunc(ih/2)*2',
        '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p',
        '-c:a', 'aac', '-b:a', '128k', '-shortest', '-movflags', '+faststart',
        file,
      ]);
      fs.rmSync(frames, { recursive: true, force: true });
      console.log(`  video/loops/${id}.mp4`);
    }
  } finally {
    await browser.close();
  }
})().catch((error) => {
  console.error(error);
  process.exit(1);
});
