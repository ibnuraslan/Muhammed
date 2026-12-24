// Renders contact sheets of every pose (all keyframes) to tools/out/*.png.
// Usage: node tools/render-poses.mjs [--ids a,b,c] [--mid] [--per 9] [--light]
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { createServer } from 'vite';
import react from '@vitejs/plugin-react';
import { chromium } from 'playwright';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const args = process.argv.slice(2);
const opt = (name, d) => {
  const i = args.indexOf(name);
  return i >= 0 ? args[i + 1] : d;
};
const per = Number(opt('--per', '9'));
const mid = args.includes('--mid') ? '&mid=1' : '';
const theme = (args.includes('--light') ? '&theme=light' : '') + `&cols=${opt('--cols', '3')}`;
const prefix = opt('--prefix', 'sheet');

const server = await createServer({
  configFile: false,
  root: path.join(root, 'tools/harness'),
  plugins: [react()],
  logLevel: 'error',
  server: { port: 5199, strictPort: false, fs: { allow: [root] } },
});
await server.listen();
const url = server.resolvedUrls.local[0];
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1500, height: 900 }, deviceScaleFactor: 1 });
page.on('pageerror', (e) => console.error('PAGE ERROR', e.message));
page.on('console', (m) => m.type() === 'error' && console.error('CONSOLE', m.text()));

let ids = opt('--ids', '');
if (!ids) {
  await page.goto(url + '?mode=sheet');
  await page.waitForSelector('.card');
  ids = (await page.$$eval('.card h3', (hs) => hs.map((h) => h.firstChild.textContent.trim()))).join(',');
}
const all = ids.split(',');
for (let i = 0; i < all.length; i += per) {
  const chunk = all.slice(i, i + per);
  await page.goto(`${url}?mode=sheet&ids=${chunk.join(',')}${mid}${theme}`);
  await page.waitForSelector('.card');
  const file = path.join(root, 'tools/out', `${prefix}-${String(i / per).padStart(2, '0')}.png`);
  await page.screenshot({ path: file, fullPage: true });
  console.warn('wrote', file, chunk.join(' '));
}
await browser.close();
await server.close();
