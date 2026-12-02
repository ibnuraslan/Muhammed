// serve the three/ directory to the browser through request interception (no network port)
const fs = require('fs'), path = require('path');
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.woff2': 'font/woff2', '.jpg': 'image/jpeg', '.png': 'image/png', '.gltf': 'model/gltf+json', '.bin': 'application/octet-stream', '.hdr': 'application/octet-stream' };
module.exports = async (ctx) => ctx.route('http://film.local/**', route => {
  const u = new URL(route.request().url()); const f = path.join(__dirname, decodeURIComponent(u.pathname));
  if (!f.startsWith(__dirname) || !fs.existsSync(f)) return route.fulfill({ status: 404, body: 'nf' });
  route.fulfill({ status: 200, contentType: TYPES[path.extname(f)] || 'application/octet-stream', body: fs.readFileSync(f) });
});
