// ===================== dmaps.js: 2D maps, diagrams and cards for the 1672 film =====================
import * as L from './lib3.js';
import * as M from './maps.js';
const { W, H, lerp, clamp, ease } = L;
export const CITY = { Amsterdam: [4.9, 52.37], Haarlem: [4.64, 52.38], Leiden: [4.49, 52.16], 'The Hague': [4.3, 52.08], Delft: [4.36, 52.01], Rotterdam: [4.48, 51.92], Gouda: [4.71, 52.01], Utrecht: [5.12, 52.09], Woerden: [4.88, 52.085], Bodegraven: [4.75, 52.08], Zwammerdam: [4.72, 52.105], Schoonhoven: [4.85, 51.95], Muiden: [5.07, 52.33], Gorinchem: [4.97, 51.83], Naarden: [5.16, 52.3], Nijmegen: [5.85, 51.84], Arnhem: [5.9, 51.98], Deventer: [6.16, 52.25], Zwolle: [6.09, 52.51], 'Münster': [7.63, 51.96], Cologne: [6.96, 50.94], Paris: [2.35, 48.86], London: [-.12, 51.5], Lobith: [6.11, 51.86], Brussels: [4.35, 50.85], Dordrecht: [4.67, 51.81], Nieuwerbrug: [4.84, 52.08] };
export function view(lon, lat, span) { const k = Math.cos(lat * Math.PI / 180), hs = span / 2, ws = span * W / H / k / 2; return M.proj(lon - ws, lon + ws, lat - hs, lat + hs); }
export function viewLerp(a, b, p) { return view(lerp(a[0], b[0], p), lerp(a[1], b[1], p), Math.exp(lerp(Math.log(a[2]), Math.log(b[2]), p))); }
// 17th-century water bodies drawn over the modern coastline
export const ZUIDERZEE = [[4.76, 52.96], [5.03, 52.94], [5.17, 53.0], [5.41, 53.17], [5.35, 53.07], [5.36, 52.88], [5.55, 52.84], [5.71, 52.84], [5.85, 52.62], [5.91, 52.56], [5.78, 52.43], [5.62, 52.35], [5.45, 52.29], [5.3, 52.3], [5.07, 52.33], [4.95, 52.4], [5.05, 52.5], [5.08, 52.6], [5.27, 52.68], [5.29, 52.71], [5.11, 52.77], [5.05, 52.84], [4.98, 52.9]];
export const HAARLEMMERMEER = [[4.52, 52.36], [4.62, 52.38], [4.72, 52.34], [4.76, 52.28], [4.68, 52.24], [4.58, 52.25], [4.52, 52.3]];
export const PROV = {
  Holland: [[4.75, 52.96], [4.98, 52.9], [5.11, 52.77], [5.29, 52.71], [5.08, 52.6], [5.05, 52.5], [4.95, 52.4], [5.07, 52.33], [5.05, 52.25], [4.88, 52.2], [4.86, 52.1], [4.95, 52.05], [5.0, 51.95], [4.97, 51.83], [4.62, 51.72], [4.2, 51.72], [3.95, 51.85], [4.15, 52.05], [4.4, 52.22], [4.55, 52.45], [4.62, 52.7]],
  Utrecht: [[5.07, 52.33], [5.3, 52.3], [5.45, 52.29], [5.6, 52.2], [5.6, 52.0], [5.5, 51.95], [5.25, 51.96], [5.0, 51.95], [4.95, 52.05], [4.86, 52.1], [4.88, 52.2], [5.05, 52.25]],
  Gelderland: [[5.62, 52.35], [5.78, 52.43], [6.0, 52.45], [6.15, 52.38], [6.4, 52.2], [6.7, 52.05], [6.8, 51.9], [6.4, 51.8], [6.0, 51.73], [5.6, 51.78], [5.15, 51.78], [4.97, 51.83], [5.0, 51.95], [5.25, 51.96], [5.5, 51.95], [5.6, 52.0], [5.6, 52.2]],
  Overijssel: [[5.91, 52.56], [5.95, 52.75], [6.15, 52.85], [6.5, 52.75], [6.75, 52.65], [7.05, 52.45], [7.05, 52.25], [6.85, 52.12], [6.7, 52.05], [6.4, 52.2], [6.15, 52.38], [6.0, 52.45], [5.78, 52.43], [5.85, 52.62]] };
export const RIVERS = { Lek: [[6.11, 51.86], [5.9, 51.98], [5.66, 51.96], [5.34, 51.97], [5.09, 51.99], [4.85, 51.95], [4.65, 51.9], [4.48, 51.9], [4.25, 51.92], [4.05, 51.97]], Waal: [[6.11, 51.86], [5.85, 51.85], [5.43, 51.89], [5.25, 51.81], [4.97, 51.83], [4.67, 51.81], [4.4, 51.75]], IJssel: [[6.02, 51.95], [6.2, 52.14], [6.16, 52.25], [6.1, 52.45], [5.91, 52.56]], OudeRijn: [[5.12, 52.09], [4.88, 52.085], [4.75, 52.08], [4.6, 52.13], [4.49, 52.16], [4.4, 52.21]], Rhine: [[6.9, 51.6], [6.6, 51.75], [6.3, 51.83], [6.11, 51.86]] };
export const LINE = [[5.07, 52.33], [5.0, 52.22], [4.9, 52.14], [4.83, 52.08], [4.82, 52.02], [4.85, 51.95], [4.92, 51.89], [4.97, 51.83]];
export const NEWLINE = [[5.07, 52.33], [5.16, 52.3], [5.2, 52.2], [5.18, 52.1], [5.15, 52.03], [5.1, 51.93], [5.0, 51.85], [4.85, 51.77]];
const MAPSEA = '#2c3e4a', LAND = '#c8b890', HOLL = '#e0cc98';
export function poly(c, pr, pts, fill, stroke, lw = 2) { c.beginPath(); pts.forEach(([lo, la], i) => { const [x, y] = pr(lo, la); i ? c.lineTo(x, y) : c.moveTo(x, y); }); c.closePath(); if (fill) { c.fillStyle = fill; c.fill(); } if (stroke) { c.strokeStyle = stroke; c.lineWidth = lw; c.stroke(); } }
export function line(c, pr, pts, col, w, p = 1, o = {}) { if (p <= 0) return; const n = pts.length - 1, prog = p * n; c.save(); c.strokeStyle = col; c.lineWidth = w; c.lineCap = 'round'; c.lineJoin = 'round'; if (o.dash) c.setLineDash(o.dash); if (o.glow) { c.shadowColor = o.glow; c.shadowBlur = 18; } c.globalAlpha = o.a ?? 1; c.beginPath();
  for (let i = 0; i <= Math.floor(prog); i++) { const [x, y] = pr(...pts[i]); i ? c.lineTo(x, y) : c.moveTo(x, y); } const fi = Math.floor(prog); if (fi < n) { const a = pr(...pts[fi]), b = pr(...pts[fi + 1]), f = prog - fi; c.lineTo(lerp(a[0], b[0], f), lerp(a[1], b[1], f)); } c.stroke(); c.restore(); }
// base map of the Republic c. 1672
export function base(c, pr, o = {}) { M.paper(c, { sea: o.sea || MAPSEA }); M.baseLand(c, pr, { land: o.land || LAND });
  const nl = M.byName('Netherlands'); if (nl) { M.pathFeature(c, pr, nl); c.fillStyle = o.nl || '#d4c294'; c.fill(); }
  if (o.prov !== false) Object.entries(PROV).forEach(([n, p]) => poly(c, pr, p, o.provFill?.[n] || null, 'rgba(70,50,30,.45)', 2));
  poly(c, pr, ZUIDERZEE, o.sea || MAPSEA); poly(c, pr, HAARLEMMERMEER, '#4a6878');
  if (o.rivers !== false) Object.values(RIVERS).forEach(r => line(c, pr, r, '#5a7a8c', o.rw || 4)); }
export function city(c, pr, n, o = {}) { const [x, y] = pr(...CITY[n]); c.save(); c.globalAlpha = o.a ?? 1; c.fillStyle = o.dot || '#f2e8d2'; c.strokeStyle = '#2a1a10'; c.lineWidth = 3; c.beginPath(); if (o.square) c.rect(x - 8, y - 8, 16, 16); else c.arc(x, y, o.r || 8, 0, 7); c.fill(); c.stroke(); c.restore(); if (o.label !== false) tag(c, (o.name || n).toUpperCase(), x + (o.dx || 0), y + (o.dy ?? -20), o.size || 24, '#fff4e0', o.a ?? 1); }
export function tag(c, s, x, y, size = 30, col = '#fff4e0', a = 1, align = 'center') { if (a <= 0) return; c.save(); c.font = `700 ${size}px Cinzel, serif`; const w = c.measureText(s).width; const x0 = align === 'center' ? x - w / 2 : align === 'right' ? x - w : x; c.globalAlpha = a * .6; c.fillStyle = '#0c0806'; c.fillRect(x0 - size * .35, y - size * .95, w + size * .7, size * 1.3); c.restore(); M.label(c, s, x, y, size, col, a, align); }
export function title(c, s1, s2, a) { if (a <= 0) return; c.save(); c.globalAlpha = a * .62; c.fillStyle = '#0c0806'; c.font = '700 46px Cinzel, serif'; const w = Math.max(c.measureText(s1).width + 140, s2 ? (c.font = '28px Cinzel, serif', c.measureText(s2).width + 140) : 0); c.fillRect(0, 40, Math.max(560, w), s2 ? 140 : 92); c.restore(); M.label(c, s1, 70, 100, 46, '#f2e8d2', a, 'left'); if (s2) M.label(c, s2, 72, 150, 28, '#e8d8b8', a, 'left'); }
export function arrow(c, a, b, p, col, w = 14, o = {}) { const [x0, y0] = a, x1 = lerp(x0, b[0], p), y1 = lerp(y0, b[1], p); if (p <= 0) return; const ang = Math.atan2(y1 - y0, x1 - x0); c.save(); c.strokeStyle = col; c.fillStyle = col; c.lineWidth = w; c.lineCap = 'round'; c.shadowColor = 'rgba(0,0,0,.6)'; c.shadowBlur = 10; c.globalAlpha = o.a ?? 1;
  c.beginPath(); c.moveTo(x0, y0); const mx = (x0 + x1) / 2 + (o.bend || 0) * -Math.sin(ang), my = (y0 + y1) / 2 + (o.bend || 0) * Math.cos(ang); c.quadraticCurveTo(mx, my, x1, y1); c.stroke();
  const an2 = Math.atan2(y1 - my, x1 - mx); c.beginPath(); c.moveTo(x1 + Math.cos(an2) * w * 1.6, y1 + Math.sin(an2) * w * 1.6); c.lineTo(x1 + Math.cos(an2 + 2.3) * w * 1.8, y1 + Math.sin(an2 + 2.3) * w * 1.8); c.lineTo(x1 + Math.cos(an2 - 2.3) * w * 1.8, y1 + Math.sin(an2 - 2.3) * w * 1.8); c.fill(); c.restore(); }
export const P = (pr, n) => pr(...CITY[n]);
// the inundation belt as a thick translucent band along LINE
export function belt(c, pr, p, o = {}) { line(c, pr, LINE, `rgba(90,160,215,${o.a ?? .75})`, o.w || 34, p, { glow: 'rgba(120,190,240,.8)' }); line(c, pr, LINE, 'rgba(200,235,255,.7)', 4, p, { dash: [10, 12] }); }
export function card(c, lines, a = 1, o = {}) { c.save(); if (o.bg !== false) { c.fillStyle = `rgba(14,10,8,${(o.dim ?? .72) * a})`; c.fillRect(0, 0, W, H); } lines.forEach(([s, size, col], i) => M.label(c, s, W / 2, H / 2 + (o.y || 0) + (i - (lines.length - 1) / 2) * (size * 1.5), size, col || '#f2e8d2', a)); c.restore(); }
export function plate(c, x, y, w, h, a = 1) { c.save(); c.globalAlpha = a * .7; c.fillStyle = '#0c0806'; c.fillRect(x, y, w, h); c.restore(); }
// parchment
export function parchment(c, x, y, w, h, o = {}) { c.save(); c.translate(x, y); c.rotate(o.rot || 0); c.shadowColor = 'rgba(0,0,0,.6)'; c.shadowBlur = 30; c.fillStyle = o.bg || '#e8dcbc'; c.fillRect(-w / 2, -h / 2, w, h); c.shadowBlur = 0; const g = c.createRadialGradient(0, 0, Math.min(w, h) * .3, 0, 0, Math.max(w, h) * .7); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(110,70,30,.35)'); c.fillStyle = g; c.fillRect(-w / 2, -h / 2, w, h); c.strokeStyle = '#6a4a2a'; c.lineWidth = 3; c.strokeRect(-w / 2 + 16, -h / 2 + 16, w - 32, h - 32); c.restore(); }
export function serif(c, s, x, y, size, col = '#2a1a10', a = 1, align = 'center', font = 'DejaVu Serif, serif', bold = true) { c.save(); c.globalAlpha = a; c.fillStyle = col; c.font = `${bold ? '700 ' : ''}${size}px ${font}`; c.textAlign = align; c.fillText(s, x, y); c.restore(); }
// cross-section diagram: river high behind a dike, polder low, mill pumping; mode 'drain' | 'flood' | 'level'
export function section(c, lt, d, mode, o = {}) { c.save(); c.fillStyle = '#1a2026'; c.fillRect(0, 0, W, H); const gy = 760, k = ease(clamp(lt / (d * .7)));
  // sky gradient
  const sg = c.createLinearGradient(0, 0, 0, gy); sg.addColorStop(0, '#2a3a4c'); sg.addColorStop(1, '#5a6a78'); c.fillStyle = sg; c.fillRect(0, 0, W, gy);
  // river (left) water level
  const rl = 560; c.fillStyle = '#3e6a84'; c.fillRect(0, rl, 560, gy - rl + 60);
  // dike
  c.fillStyle = '#6a8a44'; c.beginPath(); c.moveTo(420, gy + 60); c.lineTo(600, 500); c.lineTo(700, 500); c.lineTo(880, gy); c.lineTo(880, gy + 60); c.closePath(); c.fill(); c.strokeStyle = '#2a3a1a'; c.lineWidth = 4; c.stroke();
  // polder ground (right)
  c.fillStyle = '#5a7a3a'; c.fillRect(860, gy, W - 860, 40); c.fillStyle = '#4a3a2a'; c.fillRect(0, gy + 40, W, H - gy - 40);
  // ditches
  for (const x of [1050, 1350, 1650]) { c.fillStyle = '#2a3a44'; c.fillRect(x, gy, 50, 70); }
  let pl = 0; if (mode === 'flood') pl = k * 70; if (mode === 'level') pl = 70;
  if (pl > 0) { c.fillStyle = 'rgba(70,120,150,.92)'; c.fillRect(880, gy - pl, W - 880, pl); for (const x of [1050, 1350, 1650]) c.fillRect(x, gy, 50, 70); }
  else for (const x of [1050, 1350, 1650]) { c.fillStyle = '#3e6a84'; c.fillRect(x, gy + 30, 50, 40); }
  // windmill on the dike foot
  const mx = 960, my = gy - 4; c.fillStyle = '#8a7448'; c.beginPath(); c.moveTo(mx - 40, my); c.lineTo(mx - 24, my - 170); c.lineTo(mx + 24, my - 170); c.lineTo(mx + 40, my); c.fill(); c.fillStyle = '#4a3a2a'; c.beginPath(); c.arc(mx, my - 176, 26, Math.PI, 0); c.fill();
  c.save(); c.translate(mx - 30, my - 176); c.rotate(mode === 'drain' ? lt * 1.6 : (mode === 'flood' ? .3 : lt * .3)); c.strokeStyle = '#e8e0c8'; c.lineWidth = 10; for (let i = 0; i < 4; i++) { c.rotate(Math.PI / 2); c.beginPath(); c.moveTo(0, 0); c.lineTo(0, 150); c.stroke(); } c.restore();
  // arrows
  if (mode === 'drain') { const ph = (lt * .6) % 1; for (let i = 0; i < 3; i++) { const q = (ph + i / 3) % 1; arrow(c, [1500 - q * 500, gy - 30 - q * 120], [1500 - q * 500 - 60, gy - 40 - q * 140], 1, '#9ad0f0', 10, { a: Math.sin(q * Math.PI) }); } arrow(c, [900, 520], [560, 520], clamp(lt / 1.2), '#9ad0f0', 12); }
  if (mode === 'flood') { arrow(c, [440, rl + 40], [1300, gy - 30], clamp(lt / 1.4), '#9ad0f0', 16, { bend: -160 }); }
  M.label(c, 'RIVER', 260, 520, 40, '#e8f2f8'); M.label(c, 'DIKE', 650, 470, 36, '#f2e8d2'); M.label(c, 'POLDER', 1450, 640, 44, '#f2e8d2');
  if (o.labels) o.labels(c); c.restore(); }
// four pieces of a puzzle / factor cards
export function factorCards(c, lt, items, o = {}) { const n = items.length, w = o.w || 360, gap = 40, x0 = W / 2 - (n * w + (n - 1) * gap) / 2; items.forEach(([s, icon], i) => { const a = clamp((lt - (o.t0 || .3) - i * (o.dt || .45)) / .35); if (a <= 0) return; const x = x0 + i * (w + gap), y = (o.y || H / 2 - 160) + (1 - ease(a)) * 40; c.save(); c.globalAlpha = a; c.fillStyle = 'rgba(14,10,8,.78)'; c.fillRect(x, y, w, 320); c.strokeStyle = o.col || '#c9a24d'; c.lineWidth = 4; c.strokeRect(x + 10, y + 10, w - 20, 300); c.restore(); if (icon) { c.save(); c.globalAlpha = a; c.translate(x + w / 2, y + 120); icon(c); c.restore(); } M.label(c, s, x + w / 2, y + 270, 30, '#f2e8d2', a); }); }
export const ICON = {
  water: c => { c.strokeStyle = '#8ac8f0'; c.lineWidth = 8; for (let i = 0; i < 3; i++) { c.beginPath(); for (let x = -70; x <= 70; x += 5) c.lineTo(x, -30 + i * 30 + Math.sin(x / 14) * 8); c.stroke(); } },
  weather: c => { c.fillStyle = '#d8dce4'; for (const [x, y, r] of [[-30, 0, 34], [10, -14, 42], [44, 4, 30]]) { c.beginPath(); c.arc(x, y, r, 0, 7); c.fill(); } c.strokeStyle = '#f2f6fa'; c.lineWidth = 5; for (let i = 0; i < 4; i++) { c.beginPath(); c.moveTo(-36 + i * 24, 44); c.lineTo(-44 + i * 24, 68); c.stroke(); } },
  labour: c => { c.strokeStyle = '#c8a06a'; c.lineWidth = 9; c.beginPath(); c.moveTo(-50, 60); c.lineTo(40, -50); c.stroke(); c.fillStyle = '#b8bcc4'; c.beginPath(); c.moveTo(20, -70); c.lineTo(70, -40); c.lineTo(50, -20); c.lineTo(10, -50); c.fill(); c.strokeStyle = '#c8a06a'; c.beginPath(); c.moveTo(50, 60); c.lineTo(-30, -40); c.stroke(); c.fillStyle = '#b8bcc4'; c.fillRect(-60, -70, 50, 30); },
  army: c => { c.strokeStyle = '#c8a06a'; c.lineWidth = 6; for (const s of [-1, 1]) { c.save(); c.rotate(s * .5); c.beginPath(); c.moveTo(0, 70); c.lineTo(0, -80); c.stroke(); c.fillStyle = '#d8dce4'; c.beginPath(); c.moveTo(-8, -80); c.lineTo(0, -100); c.lineTo(8, -80); c.fill(); c.restore(); } c.fillStyle = '#f07a12'; c.fillRect(-50, -10, 100, 18); },
  time: c => { c.strokeStyle = '#e8d8b8'; c.lineWidth = 8; c.beginPath(); c.arc(0, 0, 70, 0, 7); c.stroke(); c.beginPath(); c.moveTo(0, 0); c.lineTo(0, -48); c.moveTo(0, 0); c.lineTo(36, 14); c.stroke(); },
  allies: c => { c.fillStyle = '#d8c8a0'; c.beginPath(); c.arc(-26, 0, 34, 0, 7); c.fill(); c.beginPath(); c.arc(26, 0, 34, 0, 7); c.fill(); c.fillStyle = '#1e1a16'; c.font = '700 40px Cinzel, serif'; c.textAlign = 'center'; c.fillText('+', 0, 14); },
  talks: c => { c.fillStyle = '#e8dcbc'; c.fillRect(-60, -70, 120, 150); c.fillStyle = '#6a4a2a'; for (let i = 0; i < 6; i++) c.fillRect(-44, -48 + i * 20, 88 - (i % 2) * 20, 6); c.fillStyle = '#b81e1e'; c.beginPath(); c.arc(30, 56, 16, 0, 7); c.fill(); },
};
// stat card with people icons
export function people(c, x, y, n, per, col, size = 26) { c.save(); c.fillStyle = col; for (let i = 0; i < n; i++) { const px = x + (i % per) * size * 1.1, py = y + Math.floor(i / per) * size * 1.9; c.beginPath(); c.arc(px, py, size * .3, 0, 7); c.fill(); c.fillRect(px - size * .32, py + size * .38, size * .64, size * .9); } c.restore(); }
