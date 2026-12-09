// node cap.js <outdir> <workers> [from] [to]
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
(async () => {
  const [out, nw] = [process.argv[2], +(process.argv[3] || 3)]; fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const mk = async () => { const p = await b.newPage({ viewport: { width: 1920, height: 1080 } }); p.on('pageerror', e => console.log('PAGEERR', e.message)); await p.goto('http://127.0.0.1:8777/w2/index.html?mod=shots'); return [p, await p.evaluate(() => window.READY)]; };
  const [p0, info] = await mk(); const f0 = +(process.argv[4] || 0), f1 = +(process.argv[5] || info.frames);
  const frames = []; for (let f = f0; f < f1; f++) if (!fs.existsSync(path.join(out, String(f).padStart(5, '0') + '.jpg'))) frames.push(f);
  console.log(info, 'todo', frames.length);
  const pages = [p0]; for (let i = 1; i < nw; i++) pages.push((await mk())[0]);
  let idx = 0, done = 0; const t0 = Date.now();
  await Promise.all(pages.map(async p => { while (idx < frames.length) { const f = frames[idx++]; const d = await p.evaluate(f => window.renderAt(f), f); fs.writeFileSync(path.join(out, String(f).padStart(5, '0') + '.jpg'), Buffer.from(d.split(',')[1], 'base64')); if (++done % 200 === 0) console.log(done, ((Date.now() - t0) / 1000).toFixed(0) + 's'); } }));
  console.log('done', ((Date.now() - t0) / 1000).toFixed(0) + 's'); await b.close();
})();
