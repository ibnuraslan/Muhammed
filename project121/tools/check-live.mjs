// Drives the live ExerciseFigure in Chromium: animation, controls, stills, compact, missing pose, 320px fit.
// Usage: node tools/check-live.mjs [exerciseId]
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { createServer } from 'vite';
import react from '@vitejs/plugin-react';
import { chromium } from 'playwright';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const id = process.argv[2] ?? 'pushup';
const server = await createServer({
  configFile: false,
  root: path.join(root, 'tools/harness'),
  plugins: [react()],
  logLevel: 'error',
  server: { port: 5198, strictPort: false, fs: { allow: [root] } },
});
await server.listen();
const url = server.resolvedUrls.local[0];
const browser = await chromium.launch();
const results = [];
const check = (name, ok, extra = '') => results.push(`${ok ? 'PASS' : 'FAIL'} ${name} ${extra}`);

for (const reduced of [false, true]) {
  const ctx = await browser.newContext({ viewport: { width: 400, height: 1400 }, reducedMotion: reduced ? 'reduce' : 'no-preference' });
  const page = await ctx.newPage();
  const errors = [];
  page.on('pageerror', (e) => errors.push(e.message));
  page.on('console', (m) => m.type() === 'error' && errors.push(m.text()));
  await page.goto(`${url}?mode=live&ids=${id}`);
  await page.waitForSelector('#live-anim svg');
  const snap = () => page.$eval('#live-anim svg', (s) => s.innerHTML);
  if (!reduced) {
    const a = await snap();
    await page.waitForTimeout(400);
    const b = await snap();
    check('animates (frame changes over time)', a !== b);
    const pause = page.getByRole('button', { name: /Pause demonstration/ });
    await pause.click();
    const c = await snap();
    await page.waitForTimeout(400);
    const d = await snap();
    check('pause stops animation', c === d);
    check('play button appears after pause', (await page.getByRole('button', { name: /Play demonstration/ }).count()) === 1);
    await page.getByRole('button', { name: /Replay/ }).click();
    await page.waitForTimeout(300);
    check('replay restarts and plays', (await snap()) !== d && (await page.getByRole('button', { name: /Pause demonstration/ }).count()) === 1);
    const speed = page.getByRole('button', { name: /Speed 1x/ });
    await speed.click();
    check('speed toggles to 0.5x', (await page.getByRole('button', { name: /Speed 0.5x/ }).getAttribute('aria-pressed')) === 'true');
    const sizes = await page.$$eval('#live-anim button', (bs) => bs.map((b) => [b.getBoundingClientRect().width, b.getBoundingClientRect().height]));
    check('buttons >= 44px', sizes.every(([w, h]) => w >= 44 && h >= 44), JSON.stringify(sizes));
    // Hidden document pauses the RAF loop.
    await page.evaluate(() => {
      Object.defineProperty(document, 'visibilityState', { configurable: true, get: () => 'hidden' });
      document.dispatchEvent(new Event('visibilitychange'));
    });
    const e1 = await snap();
    await page.waitForTimeout(400);
    check('pauses while document hidden', e1 === (await snap()));
    await page.evaluate(() => {
      Object.defineProperty(document, 'visibilityState', { configurable: true, get: () => 'visible' });
      document.dispatchEvent(new Event('visibilitychange'));
    });
    await page.waitForTimeout(300);
    check('resumes when visible again', e1 !== (await snap()));
    // Stills via prop.
    check('reducedMotion prop shows 2 stills', (await page.$$('#live-stills svg')).length === 2);
    check('stills have captions', (await page.$$eval('#live-stills figcaption', (f) => f.map((x) => x.textContent))).length === 2);
    check('stills have no buttons', (await page.$$('#live-stills button')).length === 0);
    check('compact: 1 svg, no buttons', (await page.$$('#live-compact svg')).length === 1 && (await page.$$('#live-compact button')).length === 0);
    const missing = await page.$eval('#live-missing', (n) => n.textContent);
    check('missing pose message', missing.includes('Illustration not available'), missing);
    check('missing pose has no buttons', (await page.$$('#live-missing button')).length === 0);
    const aria = await page.$eval('#live-anim svg', (s) => [s.getAttribute('role'), s.getAttribute('aria-label')]);
    check('svg role=img with aria-label', aria[0] === 'img' && aria[1].length > 20, aria[1]);
    // 320px container fit.
    const fit = await page.$$eval('.live', (els) => els.map((e) => [e.id, e.scrollWidth, e.clientWidth]));
    check('no horizontal overflow in 320px containers', fit.every(([, s, c]) => s <= c), JSON.stringify(fit));
    await page.screenshot({ path: path.join(root, 'tools/out/live.png'), fullPage: true });
  } else {
    check('OS reduced-motion shows stills in default player', (await page.$$('#live-anim svg')).length === 2 && (await page.$$('#live-anim button')).length === 0);
  }
  check(`no page errors (reduced=${reduced})`, errors.length === 0, errors.join(' | '));
  await ctx.close();
}
// Light theme screenshot of a few figures.
const page = await browser.newPage({ viewport: { width: 1200, height: 700 } });
await page.goto(`${url}?mode=sheet&ids=backpack-row-supported,bottle-shoulder-press,cat-cow&theme=light`);
await page.waitForSelector('.card');
await page.screenshot({ path: path.join(root, 'tools/out/light.png') });
await browser.close();
await server.close();
console.warn(results.join('\n'));
