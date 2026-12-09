// ===== more painted environments =====
import { W, H, lin, rad, rr, ell, glow, shadow, text, sky, cloud, rng, shade, INK, clamp, lerp, noise1 } from './k.js';
import { wood, brass, wallpaper, dial, clockFace, plant, sconce } from './sets.js';

// ---------- EXTERIOR: street + art-deco hotel (ground y=880) ----------
export function extSky(x, t) { sky(x, -1200, -3400, 4300, 4400, '#3d86d6', '#ffe1ad', 11, { clouds: 0 }); for (let i = 0; i < 9; i++) { const r = rng(40 + i); cloud(x, -800 + r() * 3600 + t * 12 * (1 + r()), -2900 + r() * 2600, 160 + r() * 220, 50 + i); } }
export function extCity(x, t) {
  const r = rng(5); for (let i = 0; i < 16; i++) { const bx = -1100 + i * 260 + r() * 60, bw = 200 + r() * 120, bh = 900 + r() * 1700; if (bx > 250 && bx < 1500) continue; x.fillStyle = lin(x, 0, 880 - bh, 0, 880, ['#8fa7c9', '#a9b9d2']); x.fillRect(bx, 880 - bh, bw, bh); x.fillStyle = 'rgba(255,240,200,.35)'; for (let yy = 880 - bh + 40; yy < 860; yy += 70) for (let xx = bx + 20; xx < bx + bw - 30; xx += 46) if (r() < .5) x.fillRect(xx, yy, 22, 34); }
}
export function hotel(x, t) {
  const X0 = 380, X1 = 1540, TOP = -2300, G = 880; const r = rng(9);
  // crown / setbacks
  x.fillStyle = lin(x, X0, 0, X1, 0, ['#e6c9a0', '#f7e6c8', '#d4b084']);
  x.fillRect(X0 + 260, TOP - 380, X1 - X0 - 520, 400); x.fillRect(X0 + 130, TOP - 160, X1 - X0 - 260, 200);
  x.fillStyle = lin(x, 0, TOP - 900, 0, TOP - 380, ['#fff0b0', '#e1b04a', '#a0701c']); x.beginPath(); x.moveTo(960, TOP - 900); x.lineTo(1000, TOP - 380); x.lineTo(920, TOP - 380); x.closePath(); x.fill();
  for (let i = -3; i <= 3; i++) { x.fillStyle = lin(x, 0, TOP - 560, 0, TOP - 380, ['#f6d98a', '#a87428']); x.beginPath(); x.moveTo(960 + i * 70 - 14, TOP - 380); x.lineTo(960 + i * 70, TOP - 560 + Math.abs(i) * 50); x.lineTo(960 + i * 70 + 14, TOP - 380); x.fill(); }
  glow(x, 960, TOP - 880, 90, 'rgba(255,90,80,.9)', .6 + .4 * Math.sin(t * 4));
  // main shaft
  x.fillStyle = lin(x, X0, 0, X1, 0, ['#d9b98c', '#f6e4c6', '#f0dcb8', '#c49a68']); x.fillRect(X0, TOP, X1 - X0, G - TOP);
  // vertical piers
  for (let i = 0; i <= 8; i++) { const px = X0 + 20 + i * (X1 - X0 - 40) / 8; x.fillStyle = lin(x, px - 18, 0, px + 18, 0, ['#c9a77a', '#fff4dc', '#c49a68']); x.fillRect(px - 16, TOP, 32, G - TOP - 300); }
  // windows
  for (let fl = 0; fl < 22; fl++) { const wy = TOP + 60 + fl * 118; if (wy > G - 380) break; for (let i = 0; i < 8; i++) { const wx = X0 + 46 + i * (X1 - X0 - 40) / 8, ww = (X1 - X0 - 40) / 8 - 52; const lit = r() < .35; x.fillStyle = lit ? lin(x, 0, wy, 0, wy + 76, ['#ffe7a8', '#f4b860']) : lin(x, 0, wy, 0, wy + 76, ['#5f87b8', '#2e4a72']); x.fillRect(wx, wy, ww, 76); x.fillStyle = 'rgba(255,255,255,.25)'; x.fillRect(wx + 4, wy + 4, ww * .25, 68); x.fillStyle = '#9a7650'; x.fillRect(wx - 4, wy + 76, ww + 8, 8); } x.fillStyle = 'rgba(160,120,80,.35)'; x.fillRect(X0, wy + 98, X1 - X0, 4); }
  // base: dark stone + entrance
  x.fillStyle = lin(x, 0, G - 300, 0, G, ['#3a2a22', '#2a1c16']); x.fillRect(X0 - 20, G - 300, X1 - X0 + 40, 300); brass(x, X0 - 30, G - 312, X1 - X0 + 60, 16, false);
  // revolving door glow
  x.fillStyle = lin(x, 0, G - 240, 0, G, ['#ffe2a0', '#e8a650']); x.fillRect(880, G - 240, 160, 240); glow(x, 960, G - 120, 260, 'rgba(255,200,120,.7)', .8);
  x.strokeStyle = '#c99a3a'; x.lineWidth = 8; const a = t * 1.5; for (let k = 0; k < 2; k++) { const dx = Math.cos(a + k * Math.PI / 2) * 70; x.beginPath(); x.moveTo(960 + dx, G - 236); x.lineTo(960 + dx, G); x.stroke(); }
  for (const sx of [560, 760, 1160, 1360]) { x.fillStyle = lin(x, 0, G - 220, 0, G - 60, ['#ffd98c', '#d89040']); x.fillRect(sx - 60, G - 220, 120, 150); x.strokeStyle = '#2a1c16'; x.lineWidth = 6; x.beginPath(); x.moveTo(sx, G - 220); x.lineTo(sx, G - 70); x.stroke(); }
  // canopy
  x.fillStyle = lin(x, 0, G - 330, 0, G - 250, ['#c3283a', '#8a1424']); x.beginPath(); x.moveTo(760, G - 330); x.lineTo(1160, G - 330); x.lineTo(1210, G - 262); x.lineTo(710, G - 262); x.closePath(); x.fill(); brass(x, 706, G - 266, 508, 12, false);
  text(x, 'GRAND HOTEL', 960, G - 297, { size: 40, color: '#ffe8a8', w: 900, shadow: 'rgba(255,200,80,.9)', sb: 14 });
  // vertical blade sign with bulbs
  const SX = X1 - 30, SY = G - 2150; x.fillStyle = lin(x, SX, 0, SX + 130, 0, ['#7a0f1c', '#c32033', '#7a0f1c']); rr(x, SX, SY, 130, 900, 22); x.fill(); brass(x, SX - 30, SY + 150, 30, 14, false); brass(x, SX - 30, SY + 700, 30, 14, false);
  'HOTEL'.split('').forEach((ch, i) => text(x, ch, SX + 65, SY + 120 + i * 165, { size: 130, color: '#fff3c4', w: 900, shadow: 'rgba(255,210,120,1)', sb: 30 }));
  for (let i = 0; i < 30; i++) { const by = SY + 20 + i * 29; const on = ((i + Math.floor(t * 8)) % 6) !== 0; for (const bx of [SX + 14, SX + 116]) { ell(x, bx, by, 6, 6, on ? '#fff6c8' : '#8a6a3a'); if (on) glow(x, bx, by, 26, 'rgba(255,220,140,.9)', .7); } }
}
export function street(x, t) {
  const G = 880;
  x.fillStyle = lin(x, 0, G, 0, G + 90, ['#d8cbb6', '#b9a98f']); x.fillRect(-1200, G, 4300, 90); for (let i = -12; i < 30; i++) { x.fillStyle = 'rgba(90,70,50,.25)'; x.fillRect(i * 150, G, 3, 90); }
  x.fillStyle = '#8f8270'; x.fillRect(-1200, G + 90, 4300, 16);
  x.fillStyle = lin(x, 0, G + 106, 0, G + 600, ['#4a4c55', '#3a3c44']); x.fillRect(-1200, G + 106, 4300, 600);
  for (let i = -10; i < 30; i++) { x.fillStyle = '#f2e6b8'; x.fillRect(i * 220 - (t * 0) % 220, G + 300, 110, 12); }
  for (const lx of [200, 1720]) { x.fillStyle = '#2a2a30'; x.fillRect(lx - 7, G - 420, 14, 420); x.fillRect(lx - 18, G - 30, 36, 30); ell(x, lx, G - 440, 30, 36, '#fff3c8'); glow(x, lx, G - 440, 120, 'rgba(255,220,150,.8)', .7); brass(x, lx - 34, G - 410, 68, 10, false); }
}
export function car(x, cx, by, s, col = '#2f6db0', t = 0) {
  x.save(); x.translate(cx, by); x.scale(s, s); shadow(x, 0, 0, 300, 26, .45);
  x.fillStyle = lin(x, 0, -220, 0, -40, [shade(col, .3), col, shade(col, -.35)]); x.beginPath(); x.moveTo(-290, -60); x.quadraticCurveTo(-300, -140, -230, -150); x.lineTo(-140, -160); x.quadraticCurveTo(-90, -250, 20, -250); x.quadraticCurveTo(120, -250, 160, -160); x.lineTo(260, -150); x.quadraticCurveTo(310, -140, 300, -60); x.closePath(); x.fill();
  x.fillStyle = lin(x, 0, -240, 0, -160, ['#bfe0f6', '#6a9cc4']); x.beginPath(); x.moveTo(-110, -165); x.quadraticCurveTo(-70, -232, 10, -232); x.lineTo(10, -165); x.closePath(); x.fill(); x.beginPath(); x.moveTo(30, -165); x.lineTo(30, -232); x.quadraticCurveTo(110, -232, 140, -165); x.closePath(); x.fill();
  brass(x, -300, -70, 600, 14, false); ell(x, 290, -110, 16, 14, '#fff6d0');
  for (const wx of [-180, 180]) { const a = t * 8; ell(x, wx, -52, 56, 56, '#1b1b1e'); ell(x, wx, -52, 32, 32, '#d0d4da'); x.strokeStyle = '#8a8f98'; x.lineWidth = 5; for (let k = 0; k < 3; k++) { x.beginPath(); x.moveTo(wx, -52); x.lineTo(wx + Math.cos(a + k * 2.1) * 30, -52 + Math.sin(a + k * 2.1) * 30); x.stroke(); } }
  x.restore();
}
// ---------- falling paper card ----------
export function card(x, cx, cy, rot, s, txt, col = '#fffaf0') { x.save(); x.translate(cx, cy); x.rotate(rot); x.scale(s, s); x.shadowColor = 'rgba(0,0,0,.25)'; x.shadowBlur = 10; x.shadowOffsetY = 6; x.fillStyle = col; x.fillRect(-70, -48, 140, 96); x.shadowColor = 'transparent'; x.fillStyle = '#c42020'; x.font = '900 22px Mont'; x.textAlign = 'center'; x.fillText(txt, 0, -12); x.strokeStyle = 'rgba(60,60,90,.35)'; x.lineWidth = 2; for (let i = 0; i < 3; i++) { x.beginPath(); x.moveTo(-54, 10 + i * 13); x.lineTo(54 - (i == 2 ? 40 : 0), 10 + i * 13); x.stroke(); } x.restore(); }
export const COMPLAINTS = ['TOO SLOW!', 'ELEVATOR!!', 'WAITED 10 MIN', 'UNACCEPTABLE', 'SO SLOW', 'FIX IT!', 'NEVER AGAIN', '★☆☆☆☆'];
export function bell(x, cx, by, s = 1) { x.save(); x.translate(cx, by); x.scale(s, s); x.fillStyle = lin(x, -50, 0, 50, 0, ['#8a5f1c', '#fbe7a6', '#a87428']); x.beginPath(); x.ellipse(0, -4, 56, 12, 0, 0, 7); x.fill(); x.beginPath(); x.arc(0, -10, 42, Math.PI, 0); x.fill(); ell(x, 0, -56, 8, 8, '#d8a640'); x.fillStyle = 'rgba(255,255,255,.5)'; x.beginPath(); x.ellipse(-16, -34, 8, 14, -.5, 0, 7); x.fill(); x.restore(); }
// reception desk close (desk top at y=760)
export function deskClose(x, t) {
  wallpaper(x, -800, -600, 3520, 1400, '#1d5557');
  for (let i = 0; i < 8; i++) for (let j = 0; j < 4; j++) { const bx = 120 + i * 220, by = 40 + j * 160; x.fillStyle = lin(x, bx, by, bx, by + 130, ['#4a2410', '#2e1608']); x.fillRect(bx, by, 190, 130); x.strokeStyle = '#d8b25a'; x.lineWidth = 3; x.strokeRect(bx, by, 190, 130); x.strokeStyle = '#e0c070'; x.lineWidth = 3; x.beginPath(); x.moveTo(bx + 95, by + 20); x.lineTo(bx + 95, by + 60); x.stroke(); ell(x, bx + 95, by + 20, 7, 7, '#e4c070'); x.fillStyle = '#f5e7c4'; x.fillRect(bx + 80, by + 60, 30, 18); text(x, String(100 + j * 100 + i + 1), bx + 95, by + 105, { size: 22, color: '#e4c070', w: 800 }); }
}
export function deskTop(x, y = 760) { x.fillStyle = lin(x, 0, y, 0, y + 60, ['#b06a38', '#6e3a1a']); x.fillRect(-800, y, 3520, 60); brass(x, -800, y + 60, 3520, 14, false); x.fillStyle = lin(x, 0, y + 74, 0, 1300, ['#5a2a12', '#3a1a08']); x.fillRect(-800, y + 74, 3520, 800); for (let i = -4; i < 14; i++) { x.strokeStyle = 'rgba(232,196,108,.5)'; x.lineWidth = 3; x.strokeRect(i * 260 + 30, y + 110, 220, 400); } }
// ---------- STAIRWELL cutaway: floor f at baseY - f*FH ----------
export const STAIR = { FH: 420, X0: 380, X1: 1540, base: 900 };
export function stairY(f) { return STAIR.base - f * STAIR.FH; }
// path along stairs: u in floors (0..11). returns [x, groundY, dir]
export function stairPath(u) { const f = Math.floor(u), k = u - f, { X0, X1, FH } = STAIR; const half = k < .5; const kk = half ? k / .5 : (k - .5) / .5; const xa = half ? X0 + 140 : X1 - 140, xb = half ? X1 - 140 : X0 + 140; const xx = lerp(xa, xb, kk); const yy = stairY(f) - (half ? kk * FH / 2 : FH / 2 + kk * FH / 2); return [xx, yy, half ? 1 : -1]; }
export function stairwell(x, t, o = {}) {
  const { FH, X0, X1 } = STAIR; const nf = 10;
  x.fillStyle = lin(x, 0, stairY(nf), 0, STAIR.base, ['#9fc7b8', '#cfe3d6']); x.fillRect(-2000, stairY(nf + 5), 6000, STAIR.base - stairY(nf + 5) + 900);
  for (let f = 0; f <= nf; f++) {
    const y = stairY(f);
    // wall stripe + number
    x.fillStyle = '#5f9a86'; x.fillRect(-2000, y - 150, 6000, 150);
    if (f < nf) { text(x, String(f + 1), X0 - 160, y - 250, { size: 190, color: 'rgba(255,255,255,.85)', w: 900 }); text(x, String(f + 1), X1 + 160, y - 250, { size: 190, color: 'rgba(255,255,255,.85)', w: 900 }); }
    // door on left landing
    x.fillStyle = lin(x, 0, y - 250, 0, y, ['#c8553a', '#8a2f1c']); x.fillRect(X0 - 330, y - 250, 130, 250); ell(x, X0 - 220, y - 120, 7, 7, '#e8c24a');
    // slab
    x.fillStyle = '#d7d0c0'; x.fillRect(-2000, y, 6000, 26); x.fillStyle = '#a69e8c'; x.fillRect(-2000, y + 26, 6000, 14);
    if (f >= nf) continue;
    // flight A (left->right up to mid landing), flight B back (behind, darker)
    const steps = 10, run = (X1 - X0 - 280) / steps, rise = FH / 2 / steps;
    const ym = y - FH / 2;
    x.fillStyle = '#b9b2a2'; x.beginPath(); x.moveTo(X1 - 140, ym); for (let i = 0; i < steps; i++) { x.lineTo(X1 - 140 - i * run, ym + i * rise); x.lineTo(X1 - 140 - (i + 1) * run, ym + i * rise); } x.lineTo(X0 + 140, ym + FH / 2); x.lineTo(X0 + 140, ym + FH / 2 + 30); x.lineTo(X1 - 140, ym + 30); x.closePath(); x.fill();
    x.fillStyle = '#e6dfcf'; x.fillRect(X1 - 140, ym, 540, 22); x.fillStyle = '#b4ac9a'; x.fillRect(X1 - 140, ym + 22, 540, 12);
    x.fillStyle = '#efe8d8'; x.beginPath(); x.moveTo(X0 + 140, y); for (let i = 0; i < steps; i++) { x.lineTo(X0 + 140 + i * run, y - i * rise - rise); x.lineTo(X0 + 140 + (i + 1) * run, y - i * rise - rise); } x.lineTo(X1 - 140, ym + 36); x.lineTo(X0 + 140, y + 36); x.closePath(); x.fill();
    x.fillStyle = 'rgba(0,0,0,.1)'; for (let i = 0; i < steps; i++) x.fillRect(X0 + 140 + i * run, y - (i + 1) * rise, run, 4);
    // rails
    x.strokeStyle = '#2e4a54'; x.lineWidth = 7; x.beginPath(); x.moveTo(X0 + 140, y - 150); x.lineTo(X1 - 140, ym - 150); x.stroke(); x.lineWidth = 4; for (let i = 0; i <= steps; i += 2) { const px = X0 + 140 + i * run, py = y - i * rise; x.beginPath(); x.moveTo(px, py - 150 + 0); x.lineTo(px, py); x.stroke(); }
  }
  glow(x, 960, stairY(o.lightF ?? 5) - 300, 700, 'rgba(255,250,220,.4)', .6);
}
// ---------- OFFICE ----------
export function office(x, t, o = {}) {
  wood(x, -800, -400, 3520, 1300, '#6a3a1e', { seed: 4 }); for (let i = -4; i < 14; i++) { x.strokeStyle = 'rgba(0,0,0,.3)'; x.lineWidth = 6; x.strokeRect(i * 240 + 20, -300, 200, 1000); }
  // window with skyline
  x.save(); rr(x, 560, 40, 800, 560, 16); x.clip(); sky(x, 560, 40, 800, 560, '#ff9a5a', '#ffd9a0', 7, { clouds: 2, sun: [1100, 480, 260], cloudC: ['#fff1d8', '#ffd3b0', '#e8a888'] }); const r = rng(3); for (let i = 0; i < 12; i++) { const bx = 560 + i * 70 + r() * 20, bh = 120 + r() * 300; x.fillStyle = '#5a4a6a'; x.fillRect(bx, 600 - bh, 60, bh); x.fillStyle = 'rgba(255,220,150,.6)'; for (let yy = 600 - bh + 14; yy < 590; yy += 30) for (let xx = bx + 8; xx < bx + 52; xx += 16) if (r() < .4) x.fillRect(xx, yy, 8, 12); } x.restore();
  x.strokeStyle = '#3a200e'; x.lineWidth = 22; rr(x, 560, 40, 800, 560, 16); x.stroke(); x.lineWidth = 10; x.beginPath(); x.moveTo(960, 40); x.lineTo(960, 600); x.moveTo(560, 320); x.lineTo(1360, 320); x.stroke();
  // bookshelf left
  x.fillStyle = '#3a1e0c'; x.fillRect(80, 60, 360, 760); const rb = rng(8); for (let s = 0; s < 4; s++) { let bx = 96; while (bx < 420) { const bw = 18 + rb() * 18, bh = 110 + rb() * 50; x.fillStyle = ['#8a2a2a', '#2a5a7a', '#c8a050', '#3a6a3a', '#5a3a6a'][Math.floor(rb() * 5)]; x.fillRect(bx, 80 + s * 185 + 160 - bh, bw, bh); bx += bw + 3; } x.fillStyle = '#5a3018'; x.fillRect(80, 80 + s * 185 + 160, 360, 16); }
  // portrait right (owner)
  brass(x, 1480, 90, 300, 380, true); x.fillStyle = '#2a3a4a'; x.fillRect(1500, 110, 260, 340);
  // banker lamp & glow
  if (!o.noLamp) { x.fillStyle = '#c9a040'; x.fillRect(1530, 700, 10, 60); x.fillStyle = lin(x, 0, 640, 0, 700, ['#1f6a3a', '#0e3a1e']); x.beginPath(); x.moveTo(1460, 700); x.lineTo(1610, 700); x.lineTo(1580, 650); x.lineTo(1490, 650); x.closePath(); x.fill(); glow(x, 1535, 720, 260, 'rgba(255,220,140,.8)', .8); }
}
export function bigDesk(x, y = 780) { x.fillStyle = lin(x, 0, y, 0, y + 40, ['#9a5a2c', '#5e3216']); x.fillRect(200, y, 1520, 40); x.fillStyle = lin(x, 0, y + 40, 0, y + 420, ['#6a3a1c', '#3e1e0a']); x.fillRect(240, y + 40, 1440, 420); for (const dx of [300, 1340]) { x.strokeStyle = 'rgba(232,196,108,.55)'; x.lineWidth = 4; x.strokeRect(dx, y + 80, 280, 140); ell(x, dx + 140, y + 150, 10, 10, '#e4c070'); } }
export function blueprint(x, cx, cy, w, h, k = 1) {
  x.save(); x.translate(cx, cy); x.fillStyle = '#1f5fa8'; x.fillRect(-w / 2 * k, -h / 2, w * k, h); x.save(); x.beginPath(); x.rect(-w / 2 * k, -h / 2, w * k, h); x.clip();
  x.strokeStyle = 'rgba(255,255,255,.18)'; x.lineWidth = 1; for (let i = -w / 2; i < w / 2; i += 24) { x.beginPath(); x.moveTo(i, -h / 2); x.lineTo(i, h / 2); x.stroke(); } for (let j = -h / 2; j < h / 2; j += 24) { x.beginPath(); x.moveTo(-w / 2, j); x.lineTo(w / 2, j); x.stroke(); }
  x.strokeStyle = '#eaf4ff'; x.lineWidth = 4; x.beginPath(); x.arc(-w * .15, 0, h * .3, 0, 7); x.stroke(); x.beginPath(); x.arc(-w * .15, 0, h * .12, 0, 7); x.stroke(); for (let i = 0; i < 8; i++) { const a = i / 8 * 6.28; x.beginPath(); x.moveTo(-w * .15 + Math.cos(a) * h * .12, Math.sin(a) * h * .12); x.lineTo(-w * .15 + Math.cos(a) * h * .3, Math.sin(a) * h * .3); x.stroke(); }
  x.strokeRect(w * .05, -h * .3, w * .3, h * .5); x.beginPath(); x.moveTo(-w * .15 + h * .3, 0); x.lineTo(w * .05, 0); x.stroke(); text(x, 'MOTOR X-9000', w * .2, h * .34, { size: h * .09, color: '#eaf4ff', w: 800 }); text(x, '⚡ 3× FASTER', w * .2, -h * .38, { size: h * .08, color: '#ffe48a', w: 800 });
  x.restore(); x.restore();
}
export function invoice(x, cx, cy, s = 1, rot = 0) { x.save(); x.translate(cx, cy); x.rotate(rot); x.scale(s, s); x.shadowColor = 'rgba(0,0,0,.35)'; x.shadowBlur = 30; x.shadowOffsetY = 14; x.fillStyle = '#fffaf0'; x.fillRect(-260, -340, 520, 680); x.shadowColor = 'transparent'; text(x, 'INVOICE', 0, -270, { size: 54, color: INK, w: 900 }); x.fillStyle = '#c9b89a'; x.fillRect(-200, -225, 400, 4); const L = [['Motor X-9000', '$320,000'], ['Shaft drilling', '$110,000'], ['Labour (8 months)', '$70,000']]; L.forEach(([a, b], i) => { text(x, a, -200, -170 + i * 60, { size: 28, color: '#3a3a4a', w: 800, align: 'left' }); text(x, b, 200, -170 + i * 60, { size: 28, color: '#3a3a4a', w: 800, align: 'right' }); }); x.fillStyle = '#c9b89a'; x.fillRect(-200, 20, 400, 4); text(x, 'TOTAL', -200, 80, { size: 34, color: INK, w: 900, align: 'left' }); text(x, '$500,000', 200, 80, { size: 46, color: '#b01818', w: 900, align: 'right' }); x.restore(); }
export function calendar(x, cx, cy, s, page, flip) {
  const M = ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP'];
  x.save(); x.translate(cx, cy); x.scale(s, s);
  x.fillStyle = '#3a3a44'; x.fillRect(-160, -230, 320, 30); for (let i = 0; i < 6; i++) ell(x, -125 + i * 50, -215, 8, 8, '#bbb');
  const pg = (m, yk = 1) => { x.save(); x.scale(1, yk); x.fillStyle = '#fffaf0'; x.fillRect(-150, -200, 300, 380); x.fillStyle = '#c42020'; x.fillRect(-150, -200, 300, 90); text(x, M[m % 9], 0, -155, { size: 64, color: '#fff', w: 900 }); x.fillStyle = '#9a9aa8'; for (let i = 0; i < 5; i++) for (let j = 0; j < 7; j++) x.fillRect(-130 + j * 38, -90 + i * 52, 24, 30); x.restore(); };
  pg(page + 1); if (flip > 0) { x.save(); x.translate(0, -200); pg(page, 1 - flip); x.restore(); } else pg(page);
  x.restore();
}
// ---------- ELEVATOR INTERIOR (one-point perspective box) ----------
// view 'back' = looking at back wall; mirror optional. box screen rect for back wall.
export function carInterior(x, t, o = {}) {
  const bx0 = 560, bx1 = 1360, by0 = 120, by1 = 820; // back wall
  // side walls
  x.fillStyle = lin(x, 0, 0, bx0, 0, ['#4a220e', '#7a4420']); x.beginPath(); x.moveTo(-600, -500); x.lineTo(bx0, by0); x.lineTo(bx0, by1); x.lineTo(-600, 1700); x.closePath(); x.fill();
  x.fillStyle = lin(x, bx1, 0, 2520, 0, ['#7a4420', '#4a220e']); x.beginPath(); x.moveTo(2520, -500); x.lineTo(bx1, by0); x.lineTo(bx1, by1); x.lineTo(2520, 1700); x.closePath(); x.fill();
  // panel lines on sides
  x.strokeStyle = 'rgba(232,196,108,.35)'; x.lineWidth = 4; for (const k of [.3, .62]) { x.beginPath(); x.moveTo(lerp(bx0, -600, k), lerp(by0, -500, k)); x.lineTo(lerp(bx0, -600, k), lerp(by1, 1700, k)); x.stroke(); x.beginPath(); x.moveTo(lerp(bx1, 2520, k), lerp(by0, -500, k)); x.lineTo(lerp(bx1, 2520, k), lerp(by1, 1700, k)); x.stroke(); }
  // ceiling + light panel
  x.fillStyle = '#e8d9b8'; x.beginPath(); x.moveTo(-600, -500); x.lineTo(2520, -500); x.lineTo(bx1, by0); x.lineTo(bx0, by0); x.closePath(); x.fill();
  x.fillStyle = '#fff8e0'; x.beginPath(); x.moveTo(500, -200); x.lineTo(1420, -200); x.lineTo(1250, 60); x.lineTo(670, 60); x.closePath(); x.fill(); glow(x, 960, -40, 700, 'rgba(255,240,200,.6)', .7);
  // floor
  x.fillStyle = lin(x, 0, by1, 0, 1700, ['#7a1420', '#a81f2c']); x.beginPath(); x.moveTo(-600, 1700); x.lineTo(2520, 1700); x.lineTo(bx1, by1); x.lineTo(bx0, by1); x.closePath(); x.fill();
  x.strokeStyle = '#d6aa4c'; x.lineWidth = 5; x.beginPath(); x.moveTo(bx0 + 30, by1); x.lineTo(-300, 1700); x.moveTo(bx1 - 30, by1); x.lineTo(2220, 1700); x.stroke();
  // back wall
  x.fillStyle = lin(x, bx0, 0, bx1, 0, ['#6a3418', '#9a5a2c', '#6a3418']); x.fillRect(bx0, by0, bx1 - bx0, by1 - by0);
  for (let i = 0; i < 3; i++) { x.strokeStyle = 'rgba(232,196,108,.55)'; x.lineWidth = 4; x.strokeRect(bx0 + 30 + i * 250, by0 + 40, 220, 600); }
  // handrail
  brass(x, bx0, 560, bx1 - bx0, 18, false); x.strokeStyle = '#d6aa4c'; x.lineWidth = 16; x.beginPath(); x.moveTo(bx0, 569); x.lineTo(-400, 900); x.moveTo(bx1, 569); x.lineTo(2320, 900); x.stroke();
  if (o.mirror) mirrorFrame(x, 960, 410, 520, 560, o.mirror, o.mirrorAlpha ?? 1);
}
export function mirrorFrame(x, cx, cy, w, h, reflect, a = 1) {
  x.save(); x.globalAlpha = a;
  x.save(); x.beginPath(); x.roundRect(cx - w / 2, cy - h / 2, w, h, 24); x.clip(); x.fillStyle = lin(x, 0, cy - h / 2, 0, cy + h / 2, ['#cfe2ea', '#9db8c4']); x.fillRect(cx - w / 2, cy - h / 2, w, h); if (reflect) reflect(x, cx, cy, w, h); x.fillStyle = 'rgba(210,235,245,.18)'; x.fillRect(cx - w / 2, cy - h / 2, w, h); x.globalCompositeOperation = 'lighter'; x.fillStyle = lin(x, cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, ['rgba(255,255,255,0)', 'rgba(255,255,255,0)', 'rgba(255,255,255,.35)', 'rgba(255,255,255,0)', 'rgba(255,255,255,.18)', 'rgba(255,255,255,0)']); x.fillRect(cx - w / 2, cy - h / 2, w, h); x.restore();
  x.strokeStyle = lin(x, cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, ['#fbe7a6', '#b07a28', '#fbe7a6', '#8a5f1c']); x.lineWidth = 26; x.beginPath(); x.roundRect(cx - w / 2, cy - h / 2, w, h, 24); x.stroke();
  for (const [sx, sy] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) ell(x, cx + sx * (w / 2 - 2), cy + sy * (h / 2 - 2), 9, 9, '#f6d98a');
  x.restore();
}
// interior looking at the doors (dial above)
export function carDoors(x, t, o = {}) {
  carInterior(x, t, {});
  const bx0 = 560, bx1 = 1360; x.fillStyle = lin(x, bx0, 0, bx1, 0, ['#9a6c24', '#f0cf7a', '#c08a32', '#e8c068', '#8f611d']); x.fillRect(640, 250, 640, 570); x.strokeStyle = 'rgba(80,50,10,.6)'; x.lineWidth = 5; x.beginPath(); x.moveTo(960, 250); x.lineTo(960, 820); x.stroke();
  const da = o.dialA ?? 1; x.save(); x.globalAlpha = da; x.fillStyle = '#2a1c10'; x.fillRect(700, 110, 520, 130); x.restore(); if (da > 0) { x.save(); x.globalAlpha = da; x.translate(960, 225); x.scale(lerp(1.4, 1, da), lerp(1.4, 1, da)); x.translate(-960, -225); dial(x, 960, 225, 150, o.floor ?? 3, { face: o.dialFace }); x.restore(); }
  // button panel
  brass(x, 1300, 330, 46, 220, true); for (let i = 0; i < 6; i++) for (let j = 0; j < 2; j++) ell(x, 1314 + j * 18, 350 + i * 32, 6, 6, (i * 2 + j) === 10 ? '#ffcf5a' : '#f1e6cc');
}
// ---------- JAR ----------
export function jar(x, cx, by, s, fill, t = 0, seed = 2) {
  x.save(); x.translate(cx, by); x.scale(s, s);
  shadow(x, 0, 0, 170, 22, .35);
  const r = rng(seed); const n = Math.round(fill * 70);
  x.save(); x.beginPath(); x.roundRect(-140, -380, 280, 380, [30, 30, 50, 50]); x.clip();
  for (let i = 0; i < n; i++) { const yy = -18 - (i / 70) * 330 + (r() - .5) * 20, xx = (r() - .5) * 220; x.save(); x.translate(xx, yy); x.rotate((r() - .5) * 1.6); x.fillStyle = ['#fffaf0', '#ffe9a8', '#ffd0d0', '#d8ecff'][i % 4]; x.fillRect(-40, -26, 80, 52); x.fillStyle = '#c42020'; x.fillRect(-28, -12, 56, 7); x.fillStyle = '#9a9aa8'; x.fillRect(-28, 4, 46, 5); x.restore(); }
  x.restore();
  x.fillStyle = 'rgba(200,230,240,.18)'; x.beginPath(); x.roundRect(-140, -380, 280, 380, [30, 30, 50, 50]); x.fill(); x.strokeStyle = 'rgba(220,240,250,.85)'; x.lineWidth = 7; x.stroke();
  x.fillStyle = 'rgba(255,255,255,.55)'; x.beginPath(); x.roundRect(-110, -350, 22, 300, 11); x.fill(); x.beginPath(); x.roundRect(90, -330, 10, 120, 5); x.fill();
  x.fillStyle = lin(x, 0, -420, 0, -380, ['#d8b25a', '#8a5f1c']); x.beginPath(); x.roundRect(-110, -420, 220, 44, 8); x.fill();
  x.fillStyle = '#fff4dc'; x.fillRect(-120, -250, 240, 80); x.strokeStyle = '#8a1c1c'; x.lineWidth = 4; x.strokeRect(-114, -244, 228, 68); text(x, 'COMPLAINTS', 0, -210, { size: 34, color: '#8a1c1c', w: 900 });
  x.restore();
}
// ---------- CUTAWAY building with shaft ----------
export function cutaway(x, t, carY, o = {}) {
  const X0 = 360, X1 = 1560, nf = 11, FH = 160, G = 1000;
  sky(x, -800, -1400, 3520, 2500, '#4d93dc', '#cfe6f4', 21, { clouds: 5 });
  x.fillStyle = '#7ab35a'; x.fillRect(-800, G, 3520, 400); x.fillStyle = '#8a6a48'; x.fillRect(-800, G + 30, 3520, 400);
  // floors
  for (let f = 0; f < nf; f++) { const y = G - (f + 1) * FH; x.fillStyle = f % 2 ? '#f1e2c4' : '#ead8b6'; x.fillRect(X0, y, X1 - X0, FH); wallpaper(x, X0 + 20, y + 10, 450, FH - 30, f % 2 ? '#2a6a6c' : '#8a3a3a', 'rgba(255,220,150,.35)'); wallpaper(x, X1 - 470, y + 10, 450, FH - 30, f % 2 ? '#8a3a3a' : '#2a6a6c', 'rgba(255,220,150,.35)'); x.fillStyle = '#5a4630'; x.fillRect(X0, y + FH - 20, X1 - X0, 20); text(x, String(f + 1), X0 - 60, y + FH / 2, { size: 60, color: '#fff', w: 900, stroke: 10 }); if (o.people) o.people(x, f, y + FH - 20); }
  // roof + machine room
  x.fillStyle = '#c9a77a'; x.fillRect(X0 - 20, G - nf * FH - 30, X1 - X0 + 40, 30); x.fillStyle = '#b89870'; x.fillRect(820, G - nf * FH - 200, 280, 170); const wy = G - nf * FH - 120; ell(x, 960, wy, 60, 60, '#5a5a66'); ell(x, 960, wy, 44, 44, '#8a8a96'); x.strokeStyle = '#3a3a44'; x.lineWidth = 6; for (let k = 0; k < 4; k++) { const a = t * .6 + k * 1.57; x.beginPath(); x.moveTo(960, wy); x.lineTo(960 + Math.cos(a) * 44, wy + Math.sin(a) * 44); x.stroke(); }
  // shaft
  x.fillStyle = '#3a3a44'; x.fillRect(860, G - nf * FH - 30, 200, nf * FH + 30); x.fillStyle = '#4a4a56'; for (let k = 0; k < 2; k++) x.fillRect(872 + k * 170, G - nf * FH - 30, 6, nf * FH + 30);
  // cables
  x.strokeStyle = '#1a1a1e'; x.lineWidth = 4; x.beginPath(); x.moveTo(930, wy + 40); x.lineTo(930, carY - 170); x.moveTo(990, wy + 40); x.lineTo(990, carY - 170); x.stroke(); x.strokeStyle = '#1a1a1e'; x.beginPath(); x.moveTo(1018, wy); x.lineTo(1018, G - (carY > G - 900 ? 900 : 300)); x.stroke(); x.fillStyle = '#6a6a76'; x.fillRect(1008, G - (carY > G - 900 ? 900 : 300), 20, 80);
  // car
  x.fillStyle = lin(x, 880, 0, 1040, 0, ['#a87428', '#f0cf7a', '#a87428']); x.fillRect(880, carY - 170, 160, 170); x.fillStyle = '#ffe9b8'; x.fillRect(894, carY - 150, 132, 136); glow(x, 960, carY - 90, 150, 'rgba(255,220,150,.7)', .7); if (o.carPeople) o.carPeople(x, carY);
}
// ---------- MONEY ----------
export function moneyBag(x, cx, by, s, t = 0) { x.save(); x.translate(cx, by); x.scale(s, s); shadow(x, 0, 0, 90, 16, .35); x.fillStyle = rad(x, -20, -90, 10, 120, ['#e8d9a8', '#c8b078', '#8a7442']); x.beginPath(); x.moveTo(-30, -160); x.quadraticCurveTo(-110, -120, -95, -40); x.quadraticCurveTo(-85, 6, 0, 4); x.quadraticCurveTo(85, 6, 95, -40); x.quadraticCurveTo(110, -120, 30, -160); x.closePath(); x.fill(); x.fillStyle = '#8a7442'; x.beginPath(); x.moveTo(-34, -165); x.lineTo(34, -165); x.lineTo(46, -200); x.lineTo(-46, -200); x.closePath(); x.fill(); x.strokeStyle = '#6a4a1a'; x.lineWidth = 6; x.beginPath(); x.moveTo(-36, -165); x.lineTo(36, -165); x.stroke(); text(x, '$', 0, -72, { size: 96, color: '#2f7a3a', w: 900 }); x.restore(); }
export function coin(x, cx, cy, r, a) { x.save(); x.translate(cx, cy); x.scale(Math.abs(Math.cos(a)) * .9 + .1, 1); ell(x, 0, 0, r, r, '#b8862a'); ell(x, 0, 0, r * .84, r * .84, '#f2c94c'); text(x, '$', 0, 2, { size: r * 1.1, color: '#b8862a', w: 900 }); x.restore(); }
export function sparkle(x, cx, cy, r, a = 1) { x.save(); x.globalAlpha = a; x.translate(cx, cy); x.fillStyle = '#fffbe0'; x.beginPath(); for (let i = 0; i < 8; i++) { const rr0 = i % 2 ? r * .22 : r; const ang = i * Math.PI / 4; x.lineTo(Math.cos(ang) * rr0, Math.sin(ang) * rr0); } x.closePath(); x.fill(); x.restore(); glow(x, cx, cy, r * 1.6, 'rgba(255,240,180,.9)', a * .8); }
// mop + bucket
export function mop(x, len = 300, gold = false) { const c = gold ? ['#fff0a8', '#e0a830', '#8a5f1c'] : ['#e0c088', '#b08850', '#6a4a20']; x.strokeStyle = lin(x, -6, 0, 6, 0, c); x.lineWidth = 12; x.beginPath(); x.moveTo(0, -len * .45); x.lineTo(0, len * .55); x.stroke(); x.fillStyle = gold ? '#ffd65a' : '#e8e2d0'; for (let i = 0; i < 9; i++) { x.beginPath(); x.ellipse(-36 + i * 9, len * .55 + 34, 7, 36, (i - 4) * .08, 0, 7); x.fill(); } x.fillStyle = gold ? '#b8862a' : '#7a7a86'; x.fillRect(-42, len * .55 - 6, 84, 16); }
export function bucket(x, cx, by, s = 1) { x.save(); x.translate(cx, by); x.scale(s, s); shadow(x, 0, 0, 80, 14, .35); x.fillStyle = lin(x, -70, 0, 70, 0, ['#d9a820', '#ffd84a', '#c89418']); x.beginPath(); x.moveTo(-70, -130); x.lineTo(70, -130); x.lineTo(56, 0); x.lineTo(-56, 0); x.closePath(); x.fill(); ell(x, 0, -130, 70, 14, '#7ab8d8'); x.strokeStyle = '#555'; x.lineWidth = 5; x.beginPath(); x.arc(0, -130, 66, Math.PI, 0); x.stroke(); x.restore(); }
