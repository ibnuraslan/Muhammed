// ===== 2D illustration kit: camera/parallax layers, painters, characters =====
export const W = 1920, H = 1080, FPS = 30;
export const lerp = (a, b, t) => a + (b - a) * t, clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const seg = (t, a, b) => clamp((t - a) / (b - a));
export const sm = t => { t = clamp(t); return t * t * (3 - 2 * t); };
export const eio = t => { t = clamp(t); return t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; };
export const eout = t => { t = clamp(t); return 1 - Math.pow(1 - t, 3); };
export const ein = t => { t = clamp(t); return t * t * t; };
export const eoutb = t => { t = clamp(t); const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2); };
export function rng(seed) { let s = (seed * 2654435761) >>> 0 || 1; return () => { s ^= s << 13; s >>>= 0; s ^= s >>> 17; s ^= s << 5; s >>>= 0; return s / 4294967296; }; }
export function noise1(t, seed = 1) { const i = Math.floor(t), f = t - i, r = n => { const x = Math.sin((n + seed * 57.13) * 127.1) * 43758.5453; return x - Math.floor(x); }; const u = f * f * (3 - 2 * f); return lerp(r(i), r(i + 1), u) * 2 - 1; }
export const INK = '#1a1614';
export function mkCanvas(w, h) { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; }

// ---------- camera with parallax layers ----------
// cam = {x, y, z (zoom), r (roll)}; layer(p): p=1 main plane, <1 far, >1 near.
const LB = mkCanvas(W / 2, H / 2), lbx = LB.getContext('2d');
export function layer(x, cam, p, fn, o = {}) {
  if (o.blur) { lbx.setTransform(1, 0, 0, 1, 0, 0); lbx.clearRect(0, 0, W / 2, H / 2); lbx.save(); lbx.scale(.5, .5); layer(lbx, cam, p, fn); lbx.restore(); x.save(); x.setTransform(1, 0, 0, 1, 0, 0); x.filter = `blur(${o.blur}px)`; x.drawImage(LB, -o.blur, -o.blur, W + o.blur * 2, H + o.blur * 2); x.restore(); return; }
  x.save();
  const z = 1 + (cam.z - 1) * p;
  x.translate(W / 2, H / 2); x.rotate((cam.r || 0) * p); x.scale(z, z); x.translate(-cam.x * p, -cam.y * p);
  fn(x); x.restore();
}
export function shake(t, amt = 6, seed = 1) { return [noise1(t * 1.7, seed) * amt, noise1(t * 1.5, seed + 9) * amt]; }

// ---------- painters ----------
export function lin(x, x0, y0, x1, y1, stops) { const g = x.createLinearGradient(x0, y0, x1, y1); stops.forEach((s, i) => Array.isArray(s) ? g.addColorStop(s[0], s[1]) : g.addColorStop(i / (stops.length - 1), s)); return g; }
export function rad(x, cx, cy, r0, r1, stops, ox = 0, oy = 0) { const g = x.createRadialGradient(cx + ox, cy + oy, r0, cx, cy, r1); stops.forEach((s, i) => Array.isArray(s) ? g.addColorStop(s[0], s[1]) : g.addColorStop(i / (stops.length - 1), s)); return g; }
export function rr(x, X, Y, w, h, r) { x.beginPath(); x.roundRect(X, Y, w, h, r); }
export function ell(x, cx, cy, rx, ry, fill) { x.beginPath(); x.ellipse(cx, cy, Math.abs(rx), Math.abs(ry), 0, 0, 7); if (fill) { x.fillStyle = fill; x.fill(); } }
export function glow(x, cx, cy, r, col, a = 1) { x.save(); x.globalCompositeOperation = 'lighter'; x.globalAlpha = a; x.fillStyle = rad(x, cx, cy, 0, r, [[0, col], [.25, col.replace(/[\d.]+\)$/, m => (parseFloat(m) * .45) + ')')], [1, col.replace(/[\d.]+\)$/, '0)')]]); x.fillRect(cx - r, cy - r, r * 2, r * 2); x.restore(); }
export function shadow(x, cx, cy, rx, ry, a = .35) { x.save(); x.fillStyle = rad(x, 0, 0, 0, 1, [[0, `rgba(20,12,8,${a})`], [.6, `rgba(20,12,8,${a * .55})`], [1, 'rgba(20,12,8,0)']]); x.translate(cx, cy); x.scale(rx, ry); x.beginPath(); x.arc(0, 0, 1, 0, 7); x.fill(); x.restore(); }
export function text(x, s, X, Y, o = {}) { x.save(); x.font = `${o.w || 900} ${o.size || 40}px ${o.font || 'Mont'}`; x.textAlign = o.align || 'center'; x.textBaseline = 'middle'; if (o.stroke) { x.lineJoin = 'round'; x.lineWidth = o.stroke; x.strokeStyle = o.sc || INK; x.strokeText(s, X, Y); } if (o.shadow) { x.shadowColor = o.shadow; x.shadowBlur = o.sb || 12; } x.fillStyle = o.color || '#fff'; x.fillText(s, X, Y); x.restore(); }
// sky with painted clouds
export function sky(x, X, Y, w, h, top, bot, seed = 1, o = {}) {
  x.fillStyle = lin(x, 0, Y, 0, Y + h, [top, bot]); x.fillRect(X, Y, w, h);
  if (o.sun) glow(x, o.sun[0], o.sun[1], o.sun[2] || 500, 'rgba(255,236,190,.9)');
  const r = rng(seed); const n = o.clouds ?? 6;
  for (let i = 0; i < n; i++) cloud(x, X + r() * w, Y + h * (.12 + r() * .45), 120 + r() * 160, seed * 7 + i, o.cloudC);
}
export function cloud(x, cx, cy, s, seed, col = ['#ffffff', '#e8eef6', '#c9d5e6']) {
  const r = rng(seed); const P = []; for (let i = 0; i < 9; i++) P.push([cx + (r() - .5) * s * 2.2, cy - r() * s * .45, s * (.28 + r() * .32)]);
  P.sort((a, b) => b[1] - a[1]);
  x.save(); x.fillStyle = col[2]; P.forEach(([a, b, rr0]) => { x.beginPath(); x.arc(a + rr0 * .08, b + rr0 * .14, rr0, 0, 7); x.fill(); });
  x.fillStyle = col[1]; P.forEach(([a, b, rr0]) => { x.beginPath(); x.arc(a, b, rr0 * .92, 0, 7); x.fill(); });
  x.fillStyle = col[0]; P.forEach(([a, b, rr0]) => { x.beginPath(); x.arc(a - rr0 * .2, b - rr0 * .25, rr0 * .6, 0, 7); x.fill(); }); x.restore();
}
// perspective floor tiles (checker / diamond marble) between y0 (horizon side) and y1 (front)
export function floorPersp(x, vx, vy, y0, y1, xl, xr, tile, c1, c2, o = {}) {
  // ground plane: screen y -> depth; vanishing point (vx,vy)
  const rows = o.rows || 18;
  x.save(); x.beginPath(); x.rect(xl, y0, xr - xl, y1 - y0); x.clip();
  x.fillStyle = c1; x.fillRect(xl, y0, xr - xl, y1 - y0);
  const dOf = y => 1 / (y - vy); // inverse depth
  const yAt = d => vy + 1 / d;
  const d0 = dOf(y0 + .5), d1 = dOf(y1);
  // world: X = (sx - vx) / (sy - vy) * K ; tiles in world units
  const K = o.K || 600; const zTile = tile;
  const Z0 = 1 / d0 / K, Z1 = 1 / d1 / K; // proportional "distance" (bigger near)
  x.fillStyle = c2;
  for (let zi = Math.floor(1 / Z0 * 0); zi < 400; zi++) {
    // depth bands: world depth w = K/(sy-vy); iterate world depth from far to near
    const wd0 = (K * zTile) / ((zi + 1) * zTile), wd1 = (K * zTile) / (zi * zTile || .001);
    const sy0 = vy + K / (wd0 * K / zTile) * 0; // unused (kept simple below)
    break;
  }
  // simpler: draw grid lines in world coords using projection sy = vy + H0/Z, sx = vx + X*H0/Z
  const H0 = (y1 - vy) * (o.near || 1); // Z=1 at front edge
  const proj = (X, Z) => [vx + X * H0 / Z, vy + H0 / Z];
  const zFar = H0 / (y0 - vy);
  for (let zi = 0; zi * tile < zFar + tile; zi++) {
    const za = 1 + zi * tile, zb = za + tile; if (za > zFar + tile) break;
    const xmax = (Math.max(Math.abs(xl - vx), Math.abs(xr - vx))) * zb / H0 + tile;
    for (let xi = -Math.ceil(xmax / tile); xi <= Math.ceil(xmax / tile); xi++) {
      if (((xi + zi) & 1) === 0) continue;
      const xa = xi * tile + (o.offX || 0), xb = xa + tile;
      const p1 = proj(xa, za), p2 = proj(xb, za), p3 = proj(xb, zb), p4 = proj(xa, zb);
      x.beginPath(); x.moveTo(...p1); x.lineTo(...p2); x.lineTo(...p3); x.lineTo(...p4); x.closePath(); x.fill();
    }
  }
  if (o.sheen) { x.fillStyle = lin(x, 0, y0, 0, y1, [o.sheen, 'rgba(255,255,255,0)']); x.fillRect(xl, y0, xr - xl, y1 - y0); }
  x.restore();
}
export function persp(vx, vy, y1) { const H0 = y1 - vy; return (X, Z) => [vx + X * H0 / Z, vy + H0 / Z, H0 / Z / H0]; }

// ---------- character ----------
const FACE = mkCanvas(512, 512), FX = FACE.getContext('2d');
export function drawFace(x, f, o) {
  const W5 = 512; x.clearRect(0, 0, W5, W5);
  const cx = 256 + (f.fx || 0), ey = 236 + (f.fy || 0), sep = (o.eyeSep || 64), lw = 11, ink = INK;
  x.lineCap = 'round'; x.lineJoin = 'round';
  if (f.blush) { x.fillStyle = `rgba(255,120,130,${.45 * f.blush})`; for (const s of [-1, 1]) { x.beginPath(); x.ellipse(cx + s * (sep + 34), ey + 62, 30, 16, 0, 0, 7); x.fill(); } }
  const lx = (f.look?.[0] || 0) * 10, ly = (f.look?.[1] || 0) * 8;
  const open = f.blink ? .08 : (f.eyeOpen ?? 1), es = (o.eyeSize || 1) * (f.eyeScale || 1);
  for (const s of [-1, 1]) {
    const ex = cx + s * sep * (f.sepK || 1);
    if (o.glasses) { x.lineWidth = 8; x.strokeStyle = ink; x.fillStyle = 'rgba(200,230,255,.25)'; x.beginPath(); x.arc(ex, ey, 42, 0, 7); x.fill(); x.stroke(); if (s > 0) { x.beginPath(); x.moveTo(ex - 42 - 2 * sep + 84, ey); x.lineTo(ex - 42, ey); x.stroke(); } }
    if (f.wink && s > 0) { x.strokeStyle = ink; x.lineWidth = 10; x.beginPath(); x.arc(ex, ey + 10, 18, Math.PI * 1.1, Math.PI * 1.9); x.stroke(); }
    else if ((f.eyes || o.eyes) === 'ring') {
      const rx = 30 * es, ry = 38 * es * Math.max(open, .1);
      x.fillStyle = '#fff'; x.strokeStyle = ink; x.lineWidth = 8; x.beginPath(); x.ellipse(ex, ey, rx, ry, 0, 0, 7); x.fill(); x.stroke();
      if (open > .2) { x.fillStyle = ink; x.beginPath(); x.ellipse(ex + lx * 1.3, ey + ly * 1.2, 12 * es, 14 * es * Math.min(1, open * 1.4), 0, 0, 7); x.fill(); }
    } else if ((f.eyes || o.eyes) === 'happy') { x.strokeStyle = ink; x.lineWidth = 10; x.beginPath(); x.arc(ex, ey + 8, 18, Math.PI * 1.1, Math.PI * 1.9); x.stroke(); }
    else if ((f.eyes || o.eyes) === 'x') { x.strokeStyle = ink; x.lineWidth = 9; x.beginPath(); x.moveTo(ex - 14, ey - 14); x.lineTo(ex + 14, ey + 14); x.moveTo(ex + 14, ey - 14); x.lineTo(ex - 14, ey + 14); x.stroke(); }
    else {
      const rx = 19 * es, ry = 25 * es * open;
      x.fillStyle = ink; x.beginPath(); x.ellipse(ex + lx, ey + ly, rx, Math.max(ry, 3.5), 0, 0, 7); x.fill();
      if (open > .3) { x.fillStyle = '#fff'; x.beginPath(); x.arc(ex + lx - 6 * es, ey + ly - 8 * es, 5.5 * es, 0, 7); x.fill(); }
      const lid = f.lid ?? o.lid ?? 0;
      if (lid > 0 && open > .2) { const ly0 = ey - 26 * es + 46 * es * lid * .6; x.fillStyle = o.skinHex || '#f3efe6'; x.fillRect(ex + lx - 30, ey - 48, 60, ly0 - (ey - 48)); x.strokeStyle = ink; x.lineWidth = 8; x.beginPath(); x.moveTo(ex + lx - 24, ly0); x.lineTo(ex + lx + 24, ly0 + s * (f.lidTilt || 0)); x.stroke(); }
    }
    const br = f.brow ?? 0, ang = f.browAng ?? 0;
    if (!o.noBrows) { x.strokeStyle = o.browC || ink; x.lineWidth = 12; x.beginPath(); const by = ey - 56 - br * 18; x.moveTo(ex - s * 26, by + ang * 14); x.lineTo(ex + s * 22, by - ang * 10); x.stroke(); }
  }
  if (f.sweat) { for (const [sx, sy, k] of [[cx + sep + 76, ey - 54, 1], [cx - sep - 80, ey - 14, .8]]) { if (f.sweat < k * .5) continue; x.fillStyle = '#8fd0ff'; x.strokeStyle = '#2a6c9c'; x.lineWidth = 5; x.beginPath(); x.moveTo(sx, sy - 24); x.quadraticCurveTo(sx + 15, sy + 4, sx, sy + 11); x.quadraticCurveTo(sx - 15, sy + 4, sx, sy - 24); x.fill(); x.stroke(); } }
  const my = ey + 96, mo = f.mouth || 'smile', op = clamp(f.open ?? 0), mx = cx + (f.mx || 0);
  x.strokeStyle = ink; x.lineWidth = lw; x.fillStyle = '#5a1f22';
  if (mo === 'smile') { const w = 34 + 12 * (f.wide || 0); if (op > .05) { x.beginPath(); x.moveTo(mx - w, my - 4); x.quadraticCurveTo(mx, my + 8 + 46 * op, mx + w, my - 4); x.closePath(); x.fill(); x.stroke(); } else { x.beginPath(); x.moveTo(mx - w, my - 6); x.quadraticCurveTo(mx, my + 22, mx + w, my - 6); x.stroke(); } }
  else if (mo === 'grin') { const w = 48, d = 38 + 20 * op; x.beginPath(); x.moveTo(mx - w, my - 10); x.lineTo(mx + w, my - 10); x.quadraticCurveTo(mx + w, my + d - 2, mx, my + d); x.quadraticCurveTo(mx - w, my + d - 2, mx - w, my - 10); x.closePath(); x.fill(); x.save(); x.clip(); x.fillStyle = '#fff'; x.fillRect(mx - w, my - 12, w * 2, 18); x.fillStyle = '#e46a78'; x.beginPath(); x.ellipse(mx, my + d + 2, 26, 15, 0, 0, 7); x.fill(); x.restore(); x.beginPath(); x.moveTo(mx - w, my - 10); x.lineTo(mx + w, my - 10); x.quadraticCurveTo(mx + w, my + d - 2, mx, my + d); x.quadraticCurveTo(mx - w, my + d - 2, mx - w, my - 10); x.closePath(); x.stroke(); }
  else if (mo === 'frown') { x.beginPath(); x.moveTo(mx - 32, my + 16); x.quadraticCurveTo(mx, my - 12 - 6 * op, mx + 32, my + 16); x.stroke(); }
  else if (mo === 'o') { x.beginPath(); x.ellipse(mx, my + 6, 14 + 9 * op, 17 + 18 * op, 0, 0, 7); x.fill(); x.stroke(); }
  else if (mo === 'flat') { x.beginPath(); x.moveTo(mx - 26, my + 2); x.lineTo(mx + 26, my + 2 + (f.tilt || 0) * 8); x.stroke(); }
  else if (mo === 'smirk') { x.beginPath(); x.moveTo(mx - 28, my + 4); x.quadraticCurveTo(mx + 6, my + 13, mx + 32, my - 9); x.stroke(); }
  else if (mo === 'wavy') { x.beginPath(); x.moveTo(mx - 34, my + 4); for (let i = 1; i <= 8; i++) x.lineTo(mx - 34 + i * 8.5, my + 4 + (i % 2 ? -7 : 7)); x.stroke(); }
  else if (mo === 'teeth') { const w = 42; x.fillStyle = '#fff'; x.beginPath(); x.roundRect(mx - w, my - 8, w * 2, 32, 9); x.fill(); x.stroke(); x.lineWidth = 4; x.beginPath(); x.moveTo(mx - w, my + 8); x.lineTo(mx + w, my + 8); for (let i = -2; i <= 2; i++) { x.moveTo(mx + i * 17, my - 8); x.lineTo(mx + i * 17, my + 24); } x.stroke(); }
  else if (mo === 'whistle') { x.beginPath(); x.ellipse(mx + 6, my + 4, 9, 11, 0, 0, 7); x.fill(); x.stroke(); }
  if (o.mustache) { x.fillStyle = o.mustacheC || ink; const yy = my - 24 - (mo === 'grin' ? 6 : 0); x.beginPath(); x.moveTo(cx, yy - 6); x.bezierCurveTo(cx - 22, yy - 24, cx - 54, yy - 14, cx - 68, yy + 12); x.bezierCurveTo(cx - 46, yy + 2, cx - 24, yy + 14, cx, yy + 4); x.bezierCurveTo(cx + 24, yy + 14, cx + 46, yy + 2, cx + 68, yy + 12); x.bezierCurveTo(cx + 54, yy - 14, cx + 22, yy - 24, cx, yy - 6); x.fill(); }
}
function shade(hex, k) { const n = parseInt(hex.slice(1), 16); let r = n >> 16, g = (n >> 8) & 255, b = n & 255; if (k < 0) { r *= 1 + k; g *= 1 + k; b *= 1 + k; } else { r += (255 - r) * k; g += (255 - g) * k; b += (255 - b) * k; } return `rgb(${r | 0},${g | 0},${b | 0})`; }
export { shade };
function ik(ax, ay, bx, by, l1, l2, bend) { let dx = bx - ax, dy = by - ay; let d = Math.hypot(dx, dy); const dd = clamp(d, 1, (l1 + l2) * .999); const a = (l1 * l1 - l2 * l2 + dd * dd) / (2 * dd), h = Math.sqrt(Math.max(0, l1 * l1 - a * a)); const ux = dx / (d || 1), uy = dy / (d || 1); const ex = ax + ux * dd, ey = ay + uy * dd; return [ax + ux * a - uy * h * bend, ay + uy * a + ux * h * bend, ex, ey]; }
// pose (all in character units; char height ~ 470 at s=1; ground at y=0, x=0 center)
// p: {dir(-1..1 facing: 0 front, 1 right), lean, bob, head:[tiltRad, dy], feet:[[x,y],[x,y]], hands:[[x,y],[x,y]] (relative to shoulders), face:{}, hold:fn}
export function drawChar(x, X, Y, s, o, p = {}) {
  const dir = p.dir ?? 0, HR = 92 * (o.headK || 1), TH = 132, LEG = 150, lw = 9;
  x.save(); x.translate(X, Y); x.scale(s * (p.flip ? -1 : 1), s);
  // ground shadow
  if (!p.noShadow) shadow(x, 0, 2, 120, 22, .32);
  const bob = p.bob || 0, lean = p.lean || 0;
  const hipY = -LEG + bob + (p.crouch || 0);
  const feet = p.feet || [[-30, 0], [30, 0]];
  const body = () => {
    // legs
    x.strokeStyle = INK; x.lineCap = 'round'; x.lineJoin = 'round'; x.lineWidth = lw;
    feet.forEach(([fx, fy], i) => { const hx = (i ? 22 : -22) * (1 - Math.abs(dir) * .55); const bnd = Math.abs(dir) > .3 ? (dir > 0 ? -1 : 1) : (i ? -.5 : .5); const [kx, ky, ex, ey] = ik(hx, hipY, fx, fy - 14, 72, 72, bnd); x.beginPath(); x.moveTo(hx, hipY); x.lineTo(kx, ky); x.lineTo(ex, ey); x.stroke(); });
    // shoes
    feet.forEach(([fx, fy], i) => { const sd = Math.abs(dir) > .3 ? Math.sign(dir) : (i ? 1 : -1) * .35; x.save(); x.translate(fx, fy - 11); x.rotate(p.footRot?.[i] || 0); const sc = o.shoe || '#2b1b12'; x.fillStyle = lin(x, 0, -14, 0, 12, [shade(sc, .25), sc]); x.beginPath(); x.ellipse(sd * 12, 0, 30 * (Math.abs(dir) > .3 ? 1.1 : .9), 14, 0, 0, 7); x.fill(); x.fillStyle = 'rgba(255,255,255,.18)'; x.beginPath(); x.ellipse(sd * 12 - 6, -6, 14, 4, 0, 0, 7); x.fill(); x.restore(); });
  };
  body();
  // torso
  x.save(); x.translate(0, hipY + 6); x.rotate(lean);
  const bc = o.body || '#c49a62', bw = (o.style === 'dress' ? 74 : 62) * (o.wide || 1), tw = 48 * (o.wide || 1);
  const shoulderY = -TH + 26;
  const handsP = p.hands || [[-44, 70], [44, 70]];
  const arm = (i, front) => { const sx = (i ? 1 : -1) * (tw - 6) * (1 - Math.abs(dir) * .5) + dir * 6, sy = shoulderY; const [hx, hy] = handsP[i]; const tx = sx + hx * (i ? 1 : 1), ty = sy + hy; const [ex, ey, ax, ay] = ik(sx, sy, tx, ty, 62, 62, (i ? -1 : 1) * (p.elbow?.[i] ?? 1)); x.strokeStyle = INK; x.lineWidth = lw; x.beginPath(); x.moveTo(sx, sy); x.lineTo(ex, ey); x.lineTo(ax, ay); x.stroke(); if (p.hold && p.hold[i]) { x.save(); x.translate(ax, ay); p.hold[i](x); x.restore(); } x.fillStyle = rad(x, ax, ay, 0, 20, ['#ffffff', '#f1ede6', '#cfc8bd'], -5, -6); x.beginPath(); x.arc(ax, ay, 19, 0, 7); x.fill(); x.fillStyle = '#e9e4dc'; x.beginPath(); x.arc(ax + (i ? -1 : 1) * 13 * (dir ? -Math.sign(dir) : 1), ay - 8, 8, 0, 7); x.fill(); };
  const backIdx = dir > .3 ? 0 : dir < -.3 ? 1 : -1;
  if (backIdx >= 0) arm(backIdx);
  // body shape
  x.beginPath(); x.moveTo(-bw, 0); x.bezierCurveTo(-bw - 4, -TH * .5, -tw - 6, -TH * .85, -tw + 12, -TH); x.quadraticCurveTo(0, -TH - 14, tw - 12, -TH); x.bezierCurveTo(tw + 6, -TH * .85, bw + 4, -TH * .5, bw, 0); x.quadraticCurveTo(0, 14, -bw, 0); x.closePath();
  x.fillStyle = lin(x, -bw, -TH, bw, 0, [shade(bc, .22), bc, shade(bc, -.28)]); x.fill();
  x.save(); x.clip();
  // clothing details
  if (p.back) { } else if (o.style === 'suit' || o.style === 'vest') { x.fillStyle = '#f7f4ee'; x.beginPath(); x.moveTo(-20, -TH - 4); x.lineTo(20, -TH - 4); x.lineTo(0, -TH + 52); x.closePath(); x.fill(); x.fillStyle = shade(bc, -.35); x.beginPath(); x.moveTo(-26, -TH); x.lineTo(-2, -TH + 60); x.lineTo(-34, -TH + 30); x.closePath(); x.fill(); x.beginPath(); x.moveTo(26, -TH); x.lineTo(2, -TH + 60); x.lineTo(34, -TH + 30); x.closePath(); x.fill(); if (o.tie) { x.fillStyle = o.tie; x.beginPath(); x.moveTo(-7, -TH + 6); x.lineTo(7, -TH + 6); x.lineTo(10, -TH + 64); x.lineTo(0, -TH + 76); x.lineTo(-10, -TH + 64); x.closePath(); x.fill(); } for (let i = 0; i < 2; i++) ell(x, 0 + dir * 10, -TH + 82 + i * 22, 4, 4, shade(bc, -.5)); }
  if (p.back && o.style === 'overalls') { x.strokeStyle = bc; x.lineWidth = 12; x.beginPath(); x.moveTo(-26, -TH + 40); x.lineTo(-tw + 4, -TH - 6); x.moveTo(26, -TH + 40); x.lineTo(tw - 4, -TH - 6); x.stroke(); }
  else if (o.style === 'overalls') { x.fillStyle = o.shirt || '#d8d2c4'; x.fillRect(-tw - 20, -TH - 20, tw * 2 + 40, 48); x.fillStyle = bc; rr(x, -38, -TH + 22, 76, 70, 8); x.fill(); x.fillStyle = shade(bc, -.18); rr(x, -22, -TH + 38, 44, 30, 5); x.fill(); x.strokeStyle = bc; x.lineWidth = 12; x.beginPath(); x.moveTo(-30, -TH + 26); x.lineTo(-tw + 4, -TH - 6); x.moveTo(30, -TH + 26); x.lineTo(tw - 4, -TH - 6); x.stroke(); ell(x, -30, -TH + 30, 6, 6, '#e8c24a'); ell(x, 30, -TH + 30, 6, 6, '#e8c24a'); }
  if (o.style === 'coat' && !p.back) { x.strokeStyle = shade(bc, -.35); x.lineWidth = 4; x.beginPath(); x.moveTo(dir * 14, -TH + 10); x.lineTo(dir * 14 + 4, 0); x.stroke(); for (let i = 0; i < 3; i++) ell(x, dir * 14 + 12, -TH + 40 + i * 30, 5, 5, shade(bc, -.55)); x.fillStyle = shade(bc, -.2); x.beginPath(); x.moveTo(-tw + 4, -TH); x.lineTo(dir * 14, -TH + 40); x.lineTo(tw - 4, -TH); x.lineTo(tw + 10, -TH + 18); x.lineTo(dir * 14, -TH + 54); x.lineTo(-tw - 10, -TH + 18); x.closePath(); x.fill(); }
  if (o.style === 'dress') { x.fillStyle = shade(bc, -.15); for (let i = 0; i < 6; i++) ell(x, -50 + i * 20, -40 + (i % 2) * 30, 5, 5); x.fillStyle = 'rgba(255,255,255,.5)'; for (let i = 0; i < 8; i++) ell(x, -60 + i * 17, -70 + (i % 3) * 28, 4, 4); x.fillStyle = 'rgba(255,255,255,.5)'; x.fill(); }
  if (o.vest) { x.fillStyle = o.vest; x.fillRect(-tw - 20, -TH + 40, tw * 2 + 40, 16); x.fillRect(-tw - 20, -TH + 80, tw * 2 + 40, 16); }
  if (o.belt) { x.fillStyle = o.belt; x.fillRect(-bw - 5, -30, bw * 2 + 10, 14); ell(x, dir * 12, -23, 9, 8, '#d9b347'); }
  if (o.apron) { x.fillStyle = o.apron; x.beginPath(); x.moveTo(-34, -TH + 40); x.lineTo(34, -TH + 40); x.lineTo(46, 4); x.lineTo(-46, 4); x.closePath(); x.fill(); }
  if (o.badge) { x.fillStyle = '#e6c24c'; x.beginPath(); for (let i = 0; i < 10; i++) { const a = i * Math.PI / 5 - Math.PI / 2, r0 = i % 2 ? 6 : 14; x.lineTo(-24 + Math.cos(a) * r0, -TH + 50 + Math.sin(a) * r0); } x.fill(); }
  // shading: bottom occlusion + rim
  x.fillStyle = lin(x, 0, -TH, 0, 8, ['rgba(0,0,0,.28)', 'rgba(0,0,0,0)', 'rgba(0,0,0,0)', 'rgba(0,0,0,.18)']); x.fillRect(-bw - 10, -TH - 20, bw * 2 + 20, TH + 40);
  x.restore();
  const raised = i => handsP[i][1] < -30;
  if (backIdx < 0) { if (!raised(0)) arm(0); if (!raised(1)) arm(1); } else if (!raised(1 - backIdx)) arm(1 - backIdx);
  // head
  const hd = p.head || [0, 0]; x.save(); x.translate(dir * 4, -TH - HR * .72 + (hd[1] || 0)); x.rotate(hd[0] || 0);
  shadow(x, 0, HR * .82, HR * .8, HR * .22, .25);
  if (o.hair === 'curly' || o.hair === 'bun') drawHairBack(x, o, HR);
  x.fillStyle = rad(x, 0, 0, HR * .1, HR, [[0, '#ffffff'], [.55, '#f4f1ea'], [.86, '#e6e0d5'], [1, '#cbc3b6']], -HR * .35, -HR * .4); x.beginPath(); x.arc(0, 0, HR, 0, 7); x.fill();
  // rim light
  x.save(); x.beginPath(); x.arc(0, 0, HR, 0, 7); x.clip(); x.strokeStyle = 'rgba(255,248,230,.55)'; x.lineWidth = 6; x.beginPath(); x.arc(-3, -3, HR - 2, Math.PI * 1.05, Math.PI * 1.55); x.stroke();
  if (!p.back) { const f = { ...(p.face || {}) }; f.fx = (f.fx || 0) + dir * 70; drawFace(FX, f, o);
  const fs = HR * 1.88; x.drawImage(FACE, -fs / 2 + dir * 4, -fs / 2 + 4, fs * (1 - Math.abs(dir) * .1), fs); } else if (o.hair) { x.fillStyle = o.hairC || '#5a3a22'; x.beginPath(); x.arc(0, 0, HR, Math.PI * 1.0, Math.PI * 2.0); x.lineTo(HR, -HR * .1); x.quadraticCurveTo(0, HR * .25, -HR, -HR * .1); x.fill(); }
  x.restore();
  drawHat(x, o, HR, dir);
  x.restore();
  for (const i of [0, 1]) if (raised(i) && i !== backIdx) arm(i);
  x.restore();
  x.restore();
}
function drawHairBack(x, o, HR) { const c = o.hairC || '#5a3a22'; x.fillStyle = c; if (o.hair === 'bun') { ell(x, 0, -HR * .95, HR * .32, HR * .28, c); } if (o.hair === 'curly') { for (let i = 0; i < 12; i++) { const a = Math.PI + i / 11 * Math.PI; ell(x, Math.cos(a) * HR * .95, Math.sin(a) * HR * .85 - HR * .05, HR * .24, HR * .24, c); } } }
function drawHat(x, o, HR, dir) {
  const c = o.hatC || '#3a3a46';
  if (o.hair === 'tuft') { x.fillStyle = o.hairC || '#5a3a22'; for (let i = 0; i < 4; i++) { x.beginPath(); x.ellipse(-20 + i * 14 + dir * 20, -HR * .96, 13, 22, (i - 1.5) * .4, 0, 7); x.fill(); } }
  if (o.hair === 'swoop') { x.fillStyle = lin(x, -HR, -HR, HR, -HR * .5, [shade(o.hairC || '#4a2c18', .2), o.hairC || '#4a2c18']); x.beginPath(); x.moveTo(-HR * .9, -HR * .35); x.bezierCurveTo(-HR * 1.05, -HR * 1.25, HR * .6, -HR * 1.45, HR * 1.0, -HR * .65); x.bezierCurveTo(HR * .6, -HR * .85, HR * .1, -HR * .7, -HR * .2, -HR * .62); x.bezierCurveTo(-HR * .5, -HR * .58, -HR * .75, -HR * .45, -HR * .9, -HR * .35); x.fill(); x.strokeStyle = 'rgba(255,255,255,.25)'; x.lineWidth = 5; x.beginPath(); x.moveTo(-HR * .6, -HR * .95); x.quadraticCurveTo(0, -HR * 1.25, HR * .6, -HR * .9); x.stroke(); }
  if (o.hair === 'curly') { const hc = o.hairC; for (let i = 0; i < 9; i++) { const a = Math.PI * 1.08 + i / 8 * Math.PI * .84; ell(x, Math.cos(a) * HR * .85, Math.sin(a) * HR * .85, HR * .26, HR * .24, i % 2 ? hc : shade(hc, .15)); } }
  if (o.hair === 'bun') { const hc = o.hairC; x.fillStyle = lin(x, 0, -HR, 0, -HR * .2, [shade(hc, .2), hc]); x.beginPath(); x.arc(0, 0, HR * 1.01, Math.PI * 1.06, Math.PI * 1.94); x.quadraticCurveTo(0, -HR * .5, -HR * .99, -HR * .2); x.fill(); }
  if (!o.hat) return;
  x.save(); x.rotate(o.hatTilt || 0);
  const G = (a, b) => lin(x, -HR, a, HR, b, [shade(c, .25), c, shade(c, -.3)]);
  if (o.hat === 'fedora') { x.fillStyle = G(-HR * 1.4, -HR * .6); x.beginPath(); x.moveTo(-HR * .62, -HR * .62); x.lineTo(-HR * .56, -HR * 1.28); x.quadraticCurveTo(0, -HR * 1.12, HR * .56, -HR * 1.28); x.lineTo(HR * .62, -HR * .62); x.closePath(); x.fill(); x.fillStyle = '#1f1d22'; x.fillRect(-HR * .62, -HR * .8, HR * 1.24, HR * .16); x.fillStyle = G(-HR * .7, -HR * .5); x.beginPath(); x.ellipse(0, -HR * .64, HR * 1.12, HR * .16, 0, 0, 7); x.fill(); }
  if (o.hat === 'top') { x.fillStyle = G(-HR * 2, -HR * .6); x.fillRect(-HR * .55, -HR * 1.75, HR * 1.1, HR * 1.1); x.fillStyle = o.bandC || '#8a1c1c'; x.fillRect(-HR * .55, -HR * .9, HR * 1.1, HR * .18); x.fillStyle = shade(c, .1); x.beginPath(); x.ellipse(0, -HR * 1.75, HR * .55, HR * .1, 0, 0, 7); x.fill(); x.fillStyle = G(-HR * .7, -HR * .5); x.beginPath(); x.ellipse(0, -HR * .7, HR * .92, HR * .14, 0, 0, 7); x.fill(); }
  if (o.hat === 'cap') { x.fillStyle = G(-HR * 1.1, -HR * .5); x.beginPath(); x.arc(0, -HR * .52, HR * .86, Math.PI, 0); x.closePath(); x.fill(); x.fillStyle = shade(c, -.25); x.beginPath(); x.ellipse(dir >= 0 ? HR * .45 : -HR * .45, -HR * .52, HR * .62, HR * .12, 0, 0, 7); x.fill(); ell(x, 0, -HR * 1.36, 9, 7, shade(c, .2)); }
  if (o.hat === 'hard') { const y = '#f2c230'; x.fillStyle = lin(x, -HR, -HR * 1.3, HR, -HR * .5, ['#ffe27a', y, '#c9961a']); x.beginPath(); x.arc(0, -HR * .5, HR * .9, Math.PI, 0); x.closePath(); x.fill(); x.fillStyle = '#d9a823'; x.beginPath(); x.ellipse(0, -HR * .5, HR * 1.1, HR * .13, 0, 0, 7); x.fill(); x.fillStyle = '#ffe58c'; x.fillRect(-HR * .08, -HR * 1.4, HR * .16, HR * .88); }
  if (o.hat === 'flower') { x.fillStyle = G(-HR * 1.3, -HR * .6); x.beginPath(); x.arc(0, -HR * .62, HR * .66, Math.PI, 0); x.fill(); x.beginPath(); x.ellipse(0, -HR * .62, HR * 1.3, HR * .17, 0, 0, 7); x.fill(); for (let i = 0; i < 5; i++) { const a = i / 5 * 6.28; ell(x, HR * .4 + Math.cos(a) * 14, -HR * .95 + Math.sin(a) * 14, 12, 12, '#ff6f8a'); } ell(x, HR * .4, -HR * .95, 9, 9, '#ffd24a'); }
  if (o.hat === 'chef') { x.fillStyle = '#fff'; x.fillRect(-HR * .6, -HR * 1.2, HR * 1.2, HR * .6); for (const a of [-.4, 0, .4]) ell(x, a * HR, -HR * 1.35, HR * .4, HR * .35, '#fff'); }
  if (o.hat === 'bowler') { x.fillStyle = G(-HR * 1.3, -HR * .6); x.beginPath(); x.arc(0, -HR * .62, HR * .7, Math.PI, 0); x.fill(); x.beginPath(); x.ellipse(0, -HR * .62, HR * 1.0, HR * .14, 0, 0, 7); x.fill(); }
  x.restore();
}
// ---------- pose helpers ----------
export const blinkAt = (t, seed = 0) => ((t + seed * 1.37) % 3.3) > 3.17;
export function standP(t, o = {}) { const b = Math.sin(t * 2.4 + (o.seed || 0)) * 2; return { dir: o.dir ?? 0, bob: b, lean: o.lean || 0, head: o.head || [noise1(t * .6, (o.seed || 0) + 3) * .05, 0], feet: o.feet || [[-34, 0], [34, 0]], hands: o.hands || [[-14, 116 + b], [14, 116 + b]], face: { blink: o.noBlink ? false : blinkAt(t, o.seed || 0), ...(o.face || {}) }, hold: o.hold, elbow: o.elbow, back: o.back, crouch: o.crouch }; }
// side walk (dir=1 right). dist in char units
export function walkP(dist, t, o = {}) {
  const st = o.stride || 90, ph = dist / st * Math.PI, d = o.dir ?? 1;
  const f = i => { const pp = ph + i * Math.PI; return [d * -Math.cos(pp) * st * .5, -Math.max(0, Math.sin(pp)) * (o.lift || 22)]; };
  const bob = -Math.abs(Math.cos(ph)) * 8;
  const sw = o.arm ?? 1;
  return { dir: d * .8, bob, lean: d * (o.lean ?? .06), head: o.head || [d * .03, 0], feet: [f(0), f(1)], hands: o.hands || [[d * Math.cos(ph) * 38 * sw, 112], [-d * Math.cos(ph) * 38 * sw, 112]], face: { blink: blinkAt(t, o.seed || 0), ...(o.face || {}) }, hold: o.hold, footRot: [0, 0] };
}
// shared offscreen canvas helper
export function withCanvas(w, h, fn) { const c = mkCanvas(w, h); fn(c.getContext('2d'), w, h); return c; }
