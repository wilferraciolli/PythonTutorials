// Captures clean product screenshots from the running app (API on :8001, UI on :4200)
// into marketing/source/screens/. Run it again after the UI changes.
//   node marketing/source/capture-screens.cjs
const path = require('path');
const fs = require('fs');
const { chromium, devices } = require(require.resolve('@playwright/test', {
  paths: [path.resolve(__dirname, '../../../showcase')],
}));

const UI = process.env.UI_URL || 'http://localhost:4200';
const OUT = path.join(__dirname, 'screens');
fs.mkdirSync(OUT, { recursive: true });

(async () => {
  const browser = await chromium.launch({
    channel: 'msedge',
    args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'],
  });
  const desktop = await browser.newContext({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 2 });
  const page = await desktop.newPage();
  const shot = (p, name, options = {}) => p.screenshot({ path: path.join(OUT, `${name}.png`), ...options });

  // Gallery
  await page.goto(`${UI}/cards`);
  await page.getByText('Northern Lights').waitFor();
  await page.waitForTimeout(2500);
  await shot(page, 'gallery');

  // Designer with a personalised card and music
  await page.getByText('Star of Wonder').click();
  await page.getByRole('button', { name: 'Personalise this card' }).click();
  await page.waitForURL(/\/design\//);
  await page.getByLabel('Front greeting').fill('Merry Christmas, Grandma!');
  await page.getByLabel('Your message inside').fill(
    'Wishing you a Christmas full of warmth, laughter and mince pies.\n\nWe miss you lots and can\'t wait to see you in the new year!',
  );
  await page.getByLabel('Signed').fill('Love, Sam, Alex & the twins');
  await page.locator('.SoundPicker-select').selectOption('silent_night');
  await page.getByText('Saved').waitFor({ timeout: 15000 });
  await page.evaluate(() => window.scrollTo(0, 0));
  await page.waitForTimeout(2500);
  await shot(page, 'designer');

  // Send it (test payments) so there's a real recipient link.
  await page.getByRole('button', { name: /Next: who's it for/ }).click();
  await page.waitForURL(/\/send\//);
  const row = page.locator('.SendPage-recipient').nth(0);
  await row.locator('input').nth(0).fill('Grandma');
  await row.locator('input').nth(1).fill('grandma@example.com');
  await row.locator('input').nth(2).fill('Hope you love the music!');
  await page.getByLabel('Your name').fill('Sam');
  await page.getByLabel(/Your email/).fill('sam@example.com');
  await page.waitForTimeout(800);
  await shot(page, 'send');
  await page.getByRole('button', { name: /^Pay / }).first().click();
  await page.waitForURL(/\/orders\//);
  const viewPath = await page.evaluate(async () => {
    const r = await fetch('http://localhost:8001/api/deliveries', {
      headers: { 'X-Guest-Token': localStorage.getItem('ecards.guestToken') },
    });
    return (await r.json())._data.deliveries[0].viewPath;
  });

  // The recipient, on desktop (preview so it doesn't count as opened)
  const viewer = await desktop.newPage();
  await viewer.goto(`${UI}${viewPath}?preview=true`);
  await viewer.getByText('For Grandma').waitFor();
  await viewer.waitForTimeout(1200);
  await shot(viewer, 'viewer-envelope');
  await viewer.getByRole('button', { name: /Open your card/ }).click({ force: true });
  await viewer.waitForTimeout(9000);
  await shot(viewer, 'viewer-open');

  // And on a phone
  const phone = await browser.newContext({ ...devices['iPhone 13'], defaultBrowserType: undefined });
  const mobile = await phone.newPage();
  await mobile.goto(`${UI}${viewPath}?preview=true`);
  await mobile.getByText('For Grandma').waitFor();
  await mobile.waitForTimeout(1200);
  await shot(mobile, 'phone-envelope');
  await mobile.getByRole('button', { name: /Open your card/ }).click({ force: true });
  await mobile.waitForTimeout(9000);
  await shot(mobile, 'phone-open');
  const home = await phone.newPage();
  await home.goto(UI);
  await home.getByText('Send a Christmas').waitFor();
  await home.waitForTimeout(2000);
  await shot(home, 'phone-home');

  await browser.close();
  console.log('screens saved to', OUT);
})().catch((error) => {
  console.error(error);
  process.exit(1);
});
