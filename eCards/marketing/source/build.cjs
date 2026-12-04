// Builds the marketing pieces from the HTML in this folder:
//   images/*.png  — every <section class="ad" id="..."> in ads.html, at its own size
//   pdf/*.pdf     — flyer.html, brochure.html, business.html (A4)
//
//   node marketing/source/build.cjs            (everything)
//   node marketing/source/build.cjs images     (or: pdf)
//   node marketing/source/build.cjs images ny  (only the images whose name starts with ny)
//
// Uses Playwright from ../../../showcase and the installed Microsoft Edge.
const path = require('path');
const fs = require('fs');
const { pathToFileURL } = require('url');
const { execFileSync } = require('child_process');
const { chromium } = require(require.resolve('@playwright/test', {
  paths: [path.resolve(__dirname, '../../../showcase')],
}));

const ROOT = path.resolve(__dirname, '..');
const only = process.argv[2];
const prefix = process.argv[3] || '';  // e.g. `images banter`: only the images whose name starts with it

async function open(browser, file, viewport, query = '') {
  const page = await browser.newPage({ viewport });
  page.on('pageerror', (error) => console.error(`  ! ${file}: ${error.message}`));
  await page.goto(pathToFileURL(path.join(__dirname, file)).href + query);
  await page.waitForFunction(() => window.__READY__ === true, null, { timeout: 60000 });
  await page.waitForTimeout(300);
  return page;
}

// The price-led images, again in euros for Ireland and the eurozone.
const EURO_IMAGES = [
  'ig-post-launch', 'ig-portrait-phone', 'ig-portrait-designs', 'carousel-5',
  'story-3-cta', 'facebook-ad', 'x-post', 'pinterest-pin',
  'ny-post-launch', 'ny-portrait-designs', 'ny-story', 'ny-facebook-ad',
  'banter-post-launch', 'banter-portrait-designs', 'banter-story', 'banter-facebook-ad',
];

async function images(browser) {
  for (const euro of [false, true]) {
    const out = path.join(ROOT, 'images', euro ? 'eur' : '');
    fs.mkdirSync(out, { recursive: true });
    const page = await open(browser, 'ads.html', { width: 2000, height: 1200 }, euro ? '?currency=eur' : '');
    const ids = await page.$$eval('section.ad', (sections) => sections.map((section) => section.id));
    for (const id of ids) {
      if (!id.startsWith(prefix)) continue;
      if (euro && !EURO_IMAGES.includes(id)) continue;
      await page.locator(`#${id}`).screenshot({ path: path.join(out, `${id}.png`), animations: 'disabled' });
      console.log(`  images/${euro ? 'eur/' : ''}${id}.png`);
    }
    await page.close();
  }
}

/** A QR code for the web address in brand.js, so printed pieces can be scanned. Needs uv (Python). */
function qrCode() {
  const brand = fs.readFileSync(path.join(__dirname, 'brand.js'), 'utf8');
  const site = /siteUrl:\s*'([^']+)'/.exec(brand)[1];
  const url = /^https?:\/\//.test(site) ? site : `https://${site}`;
  const script =
    'import sys, qrcode, qrcode.image.svg as svg\n' +
    'qrcode.make(sys.argv[1], image_factory=svg.SvgPathFillImage, border=1).save(sys.argv[2])';
  execFileSync('uv', ['run', '--no-project', '--with', 'qrcode', 'python', '-c', script, url, path.join(__dirname, 'lib', 'qr.svg')]);
  console.log(`  lib/qr.svg -> ${url}`);
}

async function pdfs(browser) {
  qrCode();
  const out = path.join(ROOT, 'pdf');
  fs.mkdirSync(out, { recursive: true });
  const jobs = [
    ['flyer', ''], ['brochure', ''], ['business', ''],
    ['flyer', '?currency=eur'], ['business', '?currency=eur'],
  ];
  for (const [name, query] of jobs) {
    const page = await open(browser, `${name}.html`, { width: 794, height: 1123 }, query);
    const file = `ecards-${name}${query ? '-eur' : ''}.pdf`;
    await page.pdf({ path: path.join(out, file), printBackground: true, preferCSSPageSize: true });
    console.log(`  pdf/${file}`);
    await page.close();
  }
}

(async () => {
  const browser = await chromium.launch({ channel: 'msedge' });
  try {
    if (!only || only === 'images') await images(browser);
    if (!only || only === 'pdf') await pdfs(browser);
  } finally {
    await browser.close();
  }
})().catch((error) => {
  console.error(error);
  process.exit(1);
});
