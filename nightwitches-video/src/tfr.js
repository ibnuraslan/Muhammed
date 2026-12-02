// node tfr.js <sec> <outdir> <frames...>   (test frames)
const { chromium } = require('playwright'); const fs = require('fs'); const serve = require('./serve.js');
const TL = process.env.TL || 'tl_nw.json', PRE = process.env.PRE || 'nw';
(async () => { const [sec, out, ...fr] = process.argv.slice(2); fs.mkdirSync(out, { recursive: true }); const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const ctx = await b.newContext({ viewport: { width: 1920, height: 1080 } }); await serve(ctx); const p = await ctx.newPage(); p.on('pageerror', e => console.log('ERR', e.message)); p.on('console', m => { if (m.type() === 'error' || /mergeChars|LOG/.test(m.text())) console.log('CONSOLE', m.text()); });
  const t0 = Date.now(); await p.goto(`http://film.local/film3.html?sec=${sec}&tl=${TL}&pre=${PRE}` + (process.env.FQ || '')); const info = await p.evaluate(() => window.READY); console.log('ready', info, Date.now() - t0, 'ms');
  for (const f of fr) { const t1 = Date.now(); const d = await p.evaluate(f => window.renderAt(f), +f); fs.writeFileSync(`${out}/t${f}.jpg`, Buffer.from(d.split(',')[1], 'base64')); console.log(f, Date.now() - t1, 'ms'); } await b.close(); })();
