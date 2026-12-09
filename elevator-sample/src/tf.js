// node tf.js <mod> <outdir> <frames...>   (test frames)
const { chromium } = require('playwright'); const fs = require('fs');
(async () => { const [mod, out, ...fr] = process.argv.slice(2); fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width: 1920, height: 1080 } }); p.on('pageerror', e => console.log('ERR', e.message)); p.on('console', m => { if (m.type() === 'error' || m.type()==='warning') console.log('CONSOLE', m.text()); });
  await p.goto(`http://127.0.0.1:8777/${process.env.DIR||"w2"}/index.html?mod=${mod}${process.env.FQ || ''}`); console.log(await p.evaluate(() => window.READY));
  for (const f of fr) { const t0 = Date.now(); const d = await p.evaluate(f => window.renderAt(f), +f); fs.writeFileSync(`${out}/t${String(f).padStart(5,'0')}.jpg`, Buffer.from(d.split(',')[1], 'base64')); console.log(f, Date.now() - t0, 'ms'); } await b.close(); })();
