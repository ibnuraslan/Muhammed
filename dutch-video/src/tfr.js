const { chromium } = require('playwright'); const fs = require('fs'); const serve = require('./serve.js');
const TL = process.env.TL || 'tl_dutch.json', PRE = process.env.PRE || 'dx';
(async () => { const [sec, out, ...fr] = process.argv.slice(2); fs.mkdirSync(out, { recursive: true }); const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width: 1920, height: 1080 } }); await serve(p); p.on('pageerror', e => console.log('ERR', e.message)); p.on('console', m => { if (m.type() === 'error' || /DBG/.test(m.text())) console.log('CONSOLE', m.text()); });
  await p.goto(`http://127.0.0.1:8765/film3.html?sec=${sec}&tl=${TL}&pre=${PRE}`); const info = await p.evaluate(() => window.READY); console.log(info);
  for (const f of fr) { const t0 = Date.now(); const d = await p.evaluate(f => window.renderAt(f), +f); fs.writeFileSync(`${out}/t${f}.jpg`, Buffer.from(d.split(',')[1], 'base64')); console.log(f, Date.now() - t0, 'ms'); } await b.close(); })();
