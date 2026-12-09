// ===== painted environments =====
import { W, H, lin, rad, rr, ell, glow, shadow, text, sky, cloud, floorPersp, rng, mkCanvas, withCanvas, shade, INK, clamp, lerp } from './k.js';

// ---------- patterns ----------
let PAT = {};
function pat(x, key, w, h, fn) { if (!PAT[key]) PAT[key] = withCanvas(w, h, fn); return x.createPattern(PAT[key], 'repeat'); }
export function wallpaper(x, X, Y, w, h, base = '#1d5557', gold = 'rgba(226,186,98,.55)') {
  x.fillStyle = base; x.fillRect(X, Y, w, h);
  x.fillStyle = pat(x, 'wp' + base, 120, 140, (c) => { c.strokeStyle = gold; c.lineWidth = 2.5; for (const [ox, oy] of [[60, 70], [0, 0], [120, 0], [0, 140], [120, 140]]) { for (let i = 1; i <= 4; i++) { c.beginPath(); c.arc(ox, oy + 20, i * 11, Math.PI * 1.15, Math.PI * 1.85); c.stroke(); } c.beginPath(); c.moveTo(ox, oy + 20); c.lineTo(ox, oy - 30); c.stroke(); } c.fillStyle = gold; for (const [ox, oy] of [[60, 70], [0, 0], [120, 0], [0, 140], [120, 140]]) { c.beginPath(); c.arc(ox, oy + 22, 3.5, 0, 7); c.fill(); } });
  x.save(); x.translate(X, Y); x.fillRect(0, 0, w, h); x.restore();
  x.fillStyle = lin(x, 0, Y, 0, Y + h, ['rgba(0,0,0,.25)', 'rgba(0,0,0,0)', 'rgba(0,0,0,.2)']); x.fillRect(X, Y, w, h);
}
export function wood(x, X, Y, w, h, c = '#6b3f22', o = {}) {
  x.fillStyle = lin(x, X, Y, X, Y + h, [shade(c, .12), c, shade(c, -.2)]); x.fillRect(X, Y, w, h);
  const r = rng(o.seed || 3); x.strokeStyle = 'rgba(30,12,4,.18)'; x.lineWidth = 2;
  for (let i = 0; i < w / 9; i++) { const yy = Y + r() * h; x.beginPath(); x.moveTo(X, yy); x.bezierCurveTo(X + w * .3, yy + (r() - .5) * 10, X + w * .6, yy + (r() - .5) * 10, X + w, yy + (r() - .5) * 6); x.stroke(); if (i > h / 6) break; }
}
export function brass(x, X, Y, w, h, vert = true) { x.fillStyle = vert ? lin(x, X, Y, X + w, Y, ['#8a5f1c', '#f3d27a', '#c9952e', '#fbe7a6', '#9b6a20']) : lin(x, X, Y, X, Y + h, ['#fbe7a6', '#d8a640', '#8a5f1c']); x.fillRect(X, Y, w, h); }
export function marbleCol(x, cx, y0, y1, r) {
  x.fillStyle = lin(x, cx - r, 0, cx + r, 0, ['#cdbfa6', '#fbf6ea', '#efe6d3', '#b9a988']); x.fillRect(cx - r, y0, r * 2, y1 - y0);
  x.strokeStyle = 'rgba(140,120,95,.35)'; x.lineWidth = 2; const rn = rng(Math.round(cx)); for (let i = 0; i < 6; i++) { x.beginPath(); let px = cx - r + rn() * r * 2, py = y0 + rn() * (y1 - y0); x.moveTo(px, py); for (let k = 0; k < 5; k++) { px += (rn() - .5) * 30; py += 40 + rn() * 50; x.lineTo(clamp(px, cx - r, cx + r), Math.min(py, y1)); } x.stroke(); }
  for (let i = -2; i <= 2; i++) { x.fillStyle = 'rgba(120,100,70,.12)'; x.fillRect(cx + i * r * .38 - 3, y0, 6, y1 - y0); }
  brass(x, cx - r * 1.25, y0 - 34, r * 2.5, 34, true); brass(x, cx - r * 1.15, y0 - 50, r * 2.3, 18, true);
  brass(x, cx - r * 1.2, y1 - 30, r * 2.4, 30, true);
}
export function plant(x, cx, by, s = 1, seed = 1) {
  const r = rng(seed); x.save(); x.translate(cx, by); x.scale(s, s);
  // leaves
  for (let i = 0; i < 11; i++) { const a = -Math.PI / 2 + (r() - .5) * 2.6, L = 170 + r() * 120; x.save(); x.translate(0, -150); x.rotate(a + Math.PI / 2); const g = lin(x, 0, 0, 0, -L, ['#1f5a2a', '#3d8a3a', '#6fbf55']); x.fillStyle = g; x.beginPath(); x.moveTo(0, 0); x.quadraticCurveTo(46, -L * .5, 0, -L); x.quadraticCurveTo(-46, -L * .5, 0, 0); x.fill(); x.strokeStyle = 'rgba(20,50,20,.6)'; x.lineWidth = 3; x.beginPath(); x.moveTo(0, 0); x.lineTo(0, -L * .95); x.stroke(); for (let k = 1; k < 7; k++) { x.beginPath(); x.moveTo(0, -L * k / 7.5); x.lineTo(28 * Math.sin(k / 7 * Math.PI), -L * k / 7.5 - 22); x.moveTo(0, -L * k / 7.5); x.lineTo(-28 * Math.sin(k / 7 * Math.PI), -L * k / 7.5 - 22); x.stroke(); } x.restore(); }
  // pot
  x.fillStyle = lin(x, -70, 0, 70, 0, ['#7a2f1e', '#c8603a', '#8a3a22']); x.beginPath(); x.moveTo(-70, -160); x.lineTo(70, -160); x.lineTo(52, 0); x.lineTo(-52, 0); x.closePath(); x.fill(); brass(x, -78, -175, 156, 22, true);
  x.restore(); shadow(x, cx, by, 90 * s, 18 * s, .35);
}
// floor indicator dial: needle angle by floor (1..11)
export function dial(x, cx, cy, r, floor, o = {}) {
  x.save(); x.translate(cx, cy);
  x.fillStyle = lin(x, -r, 0, r, 0, ['#8a5f1c', '#f6d98a', '#a87428']); x.beginPath(); x.arc(0, 0, r + 16, Math.PI, 0); x.lineTo(r + 16, 14); x.lineTo(-r - 16, 14); x.closePath(); x.fill();
  x.fillStyle = o.face || '#f7efd8'; x.beginPath(); x.arc(0, 0, r, Math.PI, 0); x.closePath(); x.fill();
  x.fillStyle = INK; x.font = `800 ${r * .2}px Mont`; x.textAlign = 'center'; x.textBaseline = 'middle';
  for (let i = 1; i <= 11; i++) { const a = Math.PI + (i - 1) / 10 * Math.PI; x.fillText(String(i), Math.cos(a) * r * .78, Math.sin(a) * r * .78 + 4); }
  const a = Math.PI + (floor - 1) / 10 * Math.PI; x.strokeStyle = '#b02020'; x.lineWidth = r * .07; x.lineCap = 'round'; x.beginPath(); x.moveTo(0, 0); x.lineTo(Math.cos(a) * r * .62, Math.sin(a) * r * .62); x.stroke(); ell(x, 0, 0, r * .1, r * .1, '#3a2a14');
  x.restore();
}
export function clockFace(x, cx, cy, r, sec, o = {}) {
  x.save(); x.translate(cx, cy);
  x.fillStyle = lin(x, -r, -r, r, r, ['#fbe7a6', '#c9952e', '#7a4f14']); x.beginPath(); x.arc(0, 0, r * 1.12, 0, 7); x.fill();
  x.fillStyle = rad(x, 0, 0, 0, r, ['#fffdf5', '#f1e6cc']); x.beginPath(); x.arc(0, 0, r, 0, 7); x.fill();
  x.strokeStyle = INK; for (let i = 0; i < 60; i++) { const a = i / 60 * 6.283, l = i % 5 ? r * .06 : r * .14; x.lineWidth = i % 5 ? r * .015 : r * .035; x.beginPath(); x.moveTo(Math.cos(a) * (r * .92 - l), Math.sin(a) * (r * .92 - l)); x.lineTo(Math.cos(a) * r * .92, Math.sin(a) * r * .92); x.stroke(); }
  const hand = (a, l, w, c) => { x.strokeStyle = c; x.lineWidth = w; x.lineCap = 'round'; x.beginPath(); x.moveTo(-Math.sin(a) * l * .15, Math.cos(a) * l * .15); x.lineTo(Math.sin(a) * l, -Math.cos(a) * l); x.stroke(); };
  const m = o.min ?? 47; hand((o.hr ?? 10) / 12 * 6.283 + m / 720 * 6.283, r * .5, r * .07, INK); hand(m / 60 * 6.283 + sec / 3600 * 6.283, r * .75, r * .05, INK); hand(sec / 60 * 6.283, r * .85, r * .02, '#c42020'); ell(x, 0, 0, r * .06, r * .06, '#c42020');
  x.restore();
}
export function chandelier(x, cx, cy, s = 1, t = 0) {
  x.save(); x.translate(cx, cy); x.scale(s, s);
  x.strokeStyle = '#7a5a20'; x.lineWidth = 4; x.beginPath(); x.moveTo(0, -400); x.lineTo(0, -60); x.stroke();
  for (let tier = 0; tier < 2; tier++) { const R = tier ? 110 : 170, yy = tier ? -40 : 0; x.fillStyle = lin(x, -R, 0, R, 0, ['#8a5f1c', '#f6d98a', '#a87428']); x.beginPath(); x.ellipse(0, yy, R, 16, 0, 0, 7); x.fill(); const n = tier ? 6 : 9; for (let i = 0; i < n; i++) { const a = i / n * 6.283 + .2, px = Math.cos(a) * R, py = yy + Math.sin(a) * 14; x.fillStyle = '#fff6da'; x.beginPath(); x.ellipse(px, py - 26, 9, 16, 0, 0, 7); x.fill(); } for (let i = 0; i < 14; i++) { const a = i / 14 * 6.283, px = Math.cos(a) * R * .95, py = yy + 14 + Math.sin(a) * 12; x.fillStyle = 'rgba(230,245,255,.85)'; x.beginPath(); x.moveTo(px, py); x.lineTo(px - 5, py + 22); x.lineTo(px, py + 34); x.lineTo(px + 5, py + 22); x.closePath(); x.fill(); } }
  x.restore();
  const n = 9; for (let i = 0; i < n; i++) { const a = i / n * 6.283 + .2; glow(x, cx + Math.cos(a) * 170 * s, cy + (Math.sin(a) * 14 - 26) * s, 60 * s, 'rgba(255,214,140,.9)', .8); }
  glow(x, cx, cy, 380 * s, 'rgba(255,200,120,.35)', .9);
}
export function sconce(x, cx, cy, s = 1) { brass(x, cx - 8 * s, cy, 16 * s, 60 * s, true); x.fillStyle = lin(x, cx - 30 * s, cy - 40 * s, cx + 30 * s, cy, ['#fff1c8', '#f3c771']); x.beginPath(); x.moveTo(cx - 34 * s, cy); x.lineTo(cx + 34 * s, cy); x.lineTo(cx + 22 * s, cy - 44 * s); x.lineTo(cx - 22 * s, cy - 44 * s); x.closePath(); x.fill(); glow(x, cx, cy - 20 * s, 140 * s, 'rgba(255,205,130,.85)', .9); }

// elevator door unit. open: 0..1. inside: optional fn to paint car interior.
export function elevator(x, cx, by, w, h, open, floor, o = {}) {
  const fx = cx - w / 2, fy = by - h;
  // interior
  x.save(); x.beginPath(); x.rect(fx, fy, w, h); x.clip();
  x.fillStyle = lin(x, fx, fy, fx, by, ['#d9b783', '#a77a45', '#6e4a28']); x.fillRect(fx, fy, w, h);
  glow(x, cx, fy + 10, w * .9, 'rgba(255,230,170,.8)', .7);
  if (o.inside) o.inside(x, fx, fy, w, h);
  // doors
  const dw = w / 2 * (1 - open * .96);
  for (const s of [-1, 1]) { const X = s < 0 ? fx : fx + w - dw; x.fillStyle = lin(x, X, 0, X + dw, 0, ['#9a6c24', '#f0cf7a', '#c08a32', '#e8c068', '#8f611d']); x.fillRect(X, fy, dw, h); x.strokeStyle = 'rgba(90,55,10,.55)'; x.lineWidth = 3; for (let k = 1; k < 4; k++) { const lx = s < 0 ? X + dw - k * 22 : X + k * 22; if (lx > X && lx < X + dw) { x.beginPath(); x.moveTo(lx, fy + 30); x.lineTo(lx, by - 30); x.stroke(); } } x.fillStyle = 'rgba(255,255,255,.18)'; x.fillRect(X + dw * .1, fy, dw * .12, h); }
  x.restore();
  // frame
  x.fillStyle = lin(x, fx - 40, 0, fx, 0, ['#6e4a16', '#e8c46c', '#8a5f1c']); x.fillRect(fx - 34, fy - 34, 34, h + 34); x.fillStyle = lin(x, fx + w, 0, fx + w + 34, 0, ['#8a5f1c', '#e8c46c', '#6e4a16']); x.fillRect(fx + w, fy - 34, 34, h + 34);
  brass(x, fx - 34, fy - 34, w + 68, 34, false);
  // deco crest + dial
  x.fillStyle = lin(x, 0, fy - 200, 0, fy - 34, ['#2a1c10', '#3e2a16']); x.beginPath(); x.moveTo(fx - 10, fy - 34); x.lineTo(fx + 30, fy - 190); x.lineTo(fx + w - 30, fy - 190); x.lineTo(fx + w + 10, fy - 34); x.closePath(); x.fill();
  x.strokeStyle = 'rgba(232,196,108,.8)'; x.lineWidth = 3; for (let i = 0; i < 5; i++) { x.beginPath(); x.moveTo(cx, fy - 36); x.lineTo(cx + (i - 2) * w * .22, fy - 186); x.stroke(); }
  dial(x, cx, fy - 70, w * .3, floor);
}
export function callPanel(x, cx, cy, lit = 0) {
  brass(x, cx - 34, cy - 70, 68, 140, true); for (const [d, k] of [[-1, 0], [1, 1]]) { const yy = cy + d * 30; ell(x, cx, yy, 20, 20, '#5a3a12'); ell(x, cx, yy, 15, 15, k === 0 && lit ? '#ffcf5a' : '#e8dcc0'); if (k === 0 && lit) glow(x, cx, yy, 60, 'rgba(255,190,80,.9)', lit); x.fillStyle = INK; x.beginPath(); x.moveTo(cx - 7, yy + d * -4 + 3 * d); x.lineTo(cx + 7, yy + d * -4 + 3 * d); x.lineTo(cx, yy - d * 8); x.closePath(); x.fill(); }
}

// ---------- LOBBY (world: x -600..2520, back wall bottom at y=760) ----------
export const LOBBY = { floorY: 760, vx: 960, vy: 330 };
export function lobbyBack(x, t, s = {}) {
  const FY = LOBBY.floorY;
  wallpaper(x, -900, -400, 3720, FY + 400);
  // ceiling band
  x.fillStyle = lin(x, 0, -400, 0, 30, ['#efe3c6', '#d9c7a0']); x.fillRect(-900, -400, 3720, 400); brass(x, -900, 0, 3720, 26, false); x.fillStyle = '#2a1a0e'; x.fillRect(-900, 26, 3720, 6);
  // wainscot
  wood(x, -900, FY - 220, 3720, 220, '#5a3018'); brass(x, -900, FY - 228, 3720, 12, false);
  for (let i = -6; i < 22; i++) { x.strokeStyle = 'rgba(0,0,0,.25)'; x.lineWidth = 4; x.strokeRect(i * 180 + 20, FY - 196, 140, 170); x.strokeStyle = 'rgba(255,220,160,.12)'; x.lineWidth = 2; x.strokeRect(i * 180 + 24, FY - 192, 132, 162); }
  // sconces
  for (const sx of [-260, 460, 1460, 2180]) sconce(x, sx, 300, 1);
  // elevators
  elevator(x, 700, FY, 300, 440, s.openL ?? 0, s.floorL ?? 9, { inside: s.insideL });
  elevator(x, 1220, FY, 300, 440, s.openR ?? 0, s.floorR ?? 7, { inside: s.insideR });
  callPanel(x, 960, 560, s.lit ?? 1);
  // brass sign
  if (!s.noSign) { rr(x, 860, 160, 200, 64, 10); x.fillStyle = '#1b130b'; x.fill(); x.strokeStyle = '#e1b65a'; x.lineWidth = 4; x.stroke(); text(x, 'ELEVATORS', 960, 193, { size: 26, color: '#f0cd78', w: 800 }); }
  // columns
  marbleCol(x, 300, 70, FY, 58); marbleCol(x, 1620, 70, FY, 58);
  // reception (left)
  if (!s.noDesk) { x.fillStyle = lin(x, -560, 0, -60, 0, ['#4a2412', '#8a4a26', '#5a2c14']); x.fillRect(-560, FY - 250, 520, 250); brass(x, -570, FY - 262, 540, 16, false); for (let i = 0; i < 4; i++) { x.strokeStyle = 'rgba(232,196,108,.6)'; x.lineWidth = 3; x.strokeRect(-540 + i * 125, FY - 230, 105, 200); }
    for (let i = 0; i < 4; i++) for (let j = 0; j < 3; j++) { x.fillStyle = '#3a1e0c'; x.fillRect(-520 + i * 110, 220 + j * 70, 90, 56); ell(x, -475 + i * 110, 238 + j * 70, 6, 6, '#e4c070'); x.strokeStyle = '#d8b25a'; x.lineWidth = 2; x.beginPath(); x.moveTo(-475 + i * 110, 244 + j * 70); x.lineTo(-475 + i * 110, 262 + j * 70); x.stroke(); } }
  // right: tall window
  x.save(); rr(x, 1840, 120, 300, 520, 150); x.clip(); sky(x, 1840, 120, 300, 520, '#6fb0e8', '#f8e2b8', 4, { clouds: 3 }); x.fillStyle = 'rgba(255,255,255,.12)'; x.fillRect(1840, 120, 300, 520); x.restore(); x.strokeStyle = '#e1b65a'; x.lineWidth = 12; rr(x, 1840, 120, 300, 520, 150); x.stroke(); x.lineWidth = 6; x.beginPath(); x.moveTo(1990, 120); x.lineTo(1990, 640); x.moveTo(1840, 380); x.lineTo(2140, 380); x.stroke();
}
export function lobbyFloor(x, t, s = {}) {
  const FY = LOBBY.floorY;
  floorPersp(x, LOBBY.vx, LOBBY.vy, FY, 1700, -900, 2820, .3, '#efe6d2', '#24433f', { sheen: 'rgba(255,240,210,.0)' });
  // reflections of lights
  for (const cx of [700, 1220]) { x.save(); x.globalCompositeOperation = 'lighter'; x.translate(cx, FY); x.scale(190, 150); x.fillStyle = rad(x, 0, 0, 0, 1, [[0, 'rgba(255,200,110,.28)'], [1, 'rgba(255,200,110,0)']]); x.beginPath(); x.arc(0, 0, 1, 0, Math.PI); x.fill(); x.restore(); }
  x.fillStyle = lin(x, 0, FY, 0, FY + 60, ['rgba(20,10,0,.35)', 'rgba(20,10,0,0)']); x.fillRect(-900, FY, 3720, 60);
  // carpet runner to elevators
  x.fillStyle = lin(x, 0, FY, 0, 1700, ['#7a1420', '#a81f2c']); x.beginPath(); x.moveTo(890, FY); x.lineTo(1030, FY); x.lineTo(1500, 1700); x.lineTo(420, 1700); x.closePath(); x.fill(); x.strokeStyle = '#d6aa4c'; x.lineWidth = 5; x.beginPath(); x.moveTo(900, FY); x.lineTo(450, 1700); x.moveTo(1020, FY); x.lineTo(1470, 1700); x.stroke();
  x.fillStyle = 'rgba(0,0,0,.3)'; x.fillRect(-900, FY, 3720, 10);
}
