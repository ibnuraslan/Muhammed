// ===================== powmaps.js: 2D maps, cards and documents for the Soviet POW film =====================
import * as L from './lib3.js';
import * as M from './maps.js';
import * as LM from './laomaps.js';
const { W, H, lerp, clamp, ease } = L;
export const view = LM.view, viewLerp = LM.viewLerp;
export const fade = (lt, d, a = .4) => clamp(lt / a) * (1 - clamp((lt - d + a) / a));
export const CITY = { Moscow: [37.62, 55.75], Leningrad: [30.32, 59.94], Kiev: [30.52, 50.45], Minsk: [27.56, 53.9], Smolensk: [32.05, 54.78], Vyazma: [34.3, 55.21], Bryansk: [34.36, 53.25], Uman: [30.22, 48.75], Kharkov: [36.23, 49.99], Stalingrad: [44.5, 48.7], Berlin: [13.4, 52.52], Warsaw: [21.0, 52.23], Brest: [23.7, 52.1], Bialystok: [23.16, 53.13], Torgau: [13.0, 51.56], Riga: [24.1, 56.95], Tallinn: [24.75, 59.44], Vilnius: [25.28, 54.69], Lvov: [24.03, 49.84], Odessa: [30.73, 46.48], Sevastopol: [33.52, 44.6], Paris: [2.35, 48.86], Vienna: [16.37, 48.21], Prague: [14.42, 50.08], Rostov: [39.7, 47.23] };
// readable caption with dark rounded backing plate (Cinzel)
export function tag(c, s, x, y, size = 30, col = '#f2e8d2', a = 1, align = 'center') { if (a <= 0) return; c.save(); c.font = `700 ${size}px Cinzel, serif`; const w = c.measureText(s).width, x0 = align === 'left' ? x : align === 'right' ? x - w : x - w / 2, r = size * .3, bx = x0 - size * .5, by = y - size * 1.0, bw = w + size, bh = size * 1.4;
  c.globalAlpha = a * .7; c.fillStyle = '#100a06'; c.beginPath(); c.roundRect(bx, by, bw, bh, r); c.fill(); c.restore(); M.label(c, s, x, y, size, col, a, align); }
// lower-third: title + subtitle with backing band
export function lower(c, s1, s2, a) { if (a <= 0) return; c.save(); const g = c.createLinearGradient(0, H - 300, 0, H); g.addColorStop(0, 'rgba(8,5,3,0)'); g.addColorStop(1, `rgba(8,5,3,${.75 * a})`); c.fillStyle = g; c.fillRect(0, H - 300, W, 300); c.restore();
  tag(c, s1, 90, H - 140, 46, '#f2e8d2', a, 'left'); if (s2) tag(c, s2, 92, H - 82, 28, '#e0cfa8', a, 'left'); }
// base map of Europe with optional country highlights; colours tuned for a wartime paper look
export function base(c, pr, o = {}) { LM.base(c, pr, { sea: o.sea || '#2c3a46', land: o.land || '#b4a484', hl: o.hl || [] }); }
export function city(c, pr, n, o = {}) { const [x, y] = pr(...CITY[n]); c.save(); c.globalAlpha = o.a ?? 1; c.fillStyle = o.dot || '#f2e8d2'; c.strokeStyle = '#2a1a10'; c.lineWidth = 3; c.beginPath(); c.arc(x, y, o.r || 8, 0, 7); c.fill(); c.stroke(); c.restore();
  tag(c, (o.name || n).toUpperCase(), x + (o.dx || 0), y + (o.dy ?? -20), o.size || 22, '#fff4e0', o.a ?? 1); }
export function name(c, pr, s, lon, lat, size = 34, a = 1, col = '#f2e8d2') { const [x, y] = pr(lon, lat); M.label(c, s, x, y, size, col, a); }
export const arrow = (c, a, b, p, col, w, o) => { if (p > .06) LM.arrow(c, a, b, p, col, w, o); };
// polyline arrow drawn progressively (p 0..1) through lon/lat points
export function pathArrow(c, pr, pts, p, col = '#c8302a', w = 16, o = {}) { if (p <= .02) return; const P2 = pts.map(q => pr(...q)); const seg = []; let tot = 0; for (let i = 1; i < P2.length; i++) { const d = Math.hypot(P2[i][0] - P2[i - 1][0], P2[i][1] - P2[i - 1][1]); seg.push(d); tot += d; }
  const lim = clamp(p) * tot; c.save(); c.globalAlpha = o.a ?? 1; c.strokeStyle = col; c.fillStyle = col; c.lineWidth = w; c.lineCap = 'round'; c.lineJoin = 'round'; c.shadowColor = 'rgba(0,0,0,.6)'; c.shadowBlur = 10; c.beginPath(); c.moveTo(...P2[0]);
  let acc = 0, end = P2[0], ang = 0; for (let i = 1; i < P2.length; i++) { const s = seg[i - 1]; if (acc + s <= lim) { c.lineTo(...P2[i]); end = P2[i]; ang = Math.atan2(P2[i][1] - P2[i - 1][1], P2[i][0] - P2[i - 1][0]); acc += s; } else { const f = (lim - acc) / s; end = [lerp(P2[i - 1][0], P2[i][0], f), lerp(P2[i - 1][1], P2[i][1], f)]; ang = Math.atan2(P2[i][1] - P2[i - 1][1], P2[i][0] - P2[i - 1][0]); c.lineTo(...end); break; } }
  c.stroke(); c.beginPath(); c.moveTo(end[0] + Math.cos(ang) * w * 1.7, end[1] + Math.sin(ang) * w * 1.7); c.lineTo(end[0] + Math.cos(ang + 2.3) * w * 1.8, end[1] + Math.sin(ang + 2.3) * w * 1.8); c.lineTo(end[0] + Math.cos(ang - 2.3) * w * 1.8, end[1] + Math.sin(ang - 2.3) * w * 1.8); c.fill(); c.restore(); }
// filled lon/lat polygon (fronts, pockets, territories)
export function area(c, pr, pts, col, a = 1, o = {}) { if (a <= 0) return; c.save(); c.globalAlpha = a; M.pathPoly(c, pr, pts); c.closePath(); c.fillStyle = col; c.fill(); if (o.stroke) { c.setLineDash(o.dash || []); c.strokeStyle = o.stroke; c.lineWidth = o.w || 4; c.stroke(); } c.restore(); }
export function line(c, pr, pts, p, col = '#f2e8d2', w = 5, o = {}) { if (p <= 0) return; const n = Math.max(2, Math.ceil(pts.length * clamp(p))); c.save(); c.globalAlpha = o.a ?? 1; c.setLineDash(o.dash || []); c.strokeStyle = col; c.lineWidth = w; c.lineJoin = 'round'; c.shadowColor = 'rgba(0,0,0,.6)'; c.shadowBlur = 8; c.beginPath(); pts.slice(0, n).forEach((q, i) => { const [x, y] = pr(...q); i ? c.lineTo(x, y) : c.moveTo(x, y); }); c.stroke(); c.restore(); }
// ---------- data (approximate, for illustration) ----------
// 22 June 1941 border (Baltic → Black Sea), the line reached ~Dec 1941, and the front of early 1945 (Jan)
export const BORDER41 = [[21.3, 55.3], [22.8, 54.4], [23.5, 53.9], [23.9, 52.7], [23.6, 51.6], [24.1, 50.9], [23.6, 50.4], [22.8, 49.6], [22.6, 49.1], [24.6, 48.0], [26.6, 48.2], [27.8, 47.3], [28.2, 46.3], [28.7, 45.3]];
export const FRONT_DEC41 = [[33.0, 59.9], [31.5, 59.0], [33.2, 57.9], [34.9, 56.9], [36.4, 55.6], [37.3, 54.8], [38.0, 53.9], [36.5, 52.6], [37.0, 51.3], [37.6, 49.8], [38.6, 48.6], [39.6, 47.3]];
export const FRONT_JAN45 = [[21.1, 55.7], [21.8, 54.4], [21.0, 53.4], [21.5, 52.5], [21.1, 51.8], [21.6, 50.6], [20.9, 49.7], [20.4, 48.9], [19.0, 48.0], [18.6, 47.4], [17.8, 46.2], [18.9, 45.0], [20.4, 44.6], [22.5, 44.0]];
export const FRONT_MAY45 = [[11.4, 53.9], [12.0, 53.1], [12.9, 52.6], [12.4, 51.9], [13.0, 51.5], [13.7, 51.0], [14.2, 50.4], [15.0, 49.6], [14.3, 48.6], [14.8, 47.6], [15.4, 46.7]];
// Barbarossa thrusts (Army Groups North, Centre, South)
export const THRUSTS41 = { north: [[21.5, 54.9], [24.1, 56.9], [27.5, 57.8], [30.3, 59.3]], centre: [[23.5, 53.0], [27.5, 53.9], [32.0, 54.8], [35.0, 55.3], [37.0, 55.6]], south: [[23.8, 50.6], [27.0, 50.3], [30.2, 50.3], [34.0, 49.9], [37.5, 48.8]] };
// encirclements of 1941 (approximate shapes; centre lon/lat, radius degrees lon, label, month)
export const POCKETS41 = { bialystok: [24.4, 53.3, 1.6, 'BIAŁYSTOK–MINSK', 'JUNE–JULY', 1], smolensk: [32.0, 54.8, 1.0, 'SMOLENSK', 'JULY–AUGUST', -1], uman: [30.6, 48.75, .75, 'UMAN', 'AUGUST', 1], kiev: [32.0, 50.2, 1.6, 'KIEV', 'SEPTEMBER', 1, 2.2], vyazma: [34.5, 55.0, 1.2, 'VYAZMA–BRYANSK', 'OCTOBER', 1, 1] };
export const RIVERS = { dnieper: [[30.6, 51.5], [30.5, 50.45], [31.5, 49.6], [32.1, 49.1], [33.4, 49.0], [34.5, 48.5], [35.1, 47.8], [34.2, 47.4], [33.2, 46.8], [32.6, 46.6]], bug: [[28.0, 49.4], [28.5, 49.2], [29.5, 48.8], [30.4, 48.3], [30.9, 47.8], [31.3, 47.2], [31.9, 46.9]] };
export function rivers(c, pr, a = 1) { Object.values(RIVERS).forEach(r => line(c, pr, r, 1, '#4a6a80', 5, { a: a * .9 })); }
// pincers drawn around a pocket: two curved arms closing behind it. p: 0..1. which: key of POCKETS41
export function pincers(c, pr, which, p, o = {}) { const [lon, lat, r, lbl, when, dir = 1, dx = 0] = POCKETS41[which]; const k = Math.cos(lat * Math.PI / 180); const R = r, Rl = r * k * 1.1;
  const pa = clamp(p * 1.25), close = clamp((p - .75) / .25);
  const arm = (s) => { const pts = []; for (let i = 0; i <= 14; i++) { const a = Math.PI + s * (-.15 - i / 14 * 2.1); pts.push([lon + Math.cos(a) * R * 1.35 + R * .8, lat + Math.sin(a) * Rl * 1.35]); } return pts; };
  if (close > 0) { const pts = []; for (let i = 0; i < 32; i++) { const a = i / 32 * Math.PI * 2; pts.push([lon + Math.cos(a) * R, lat + Math.sin(a) * Rl]); } area(c, pr, pts, o.fill || 'rgba(160,30,24,.55)', close, { stroke: '#f2e8d2', w: 3, dash: [10, 8] }); }
  for (const s of [-1, 1]) pathArrow(c, pr, arm(s), pa, o.col || '#4a5058', o.w || 18);
  if (o.label !== false && close > 0) { const [x, y] = pr(lon + dx, lat - dir * Rl * 1.5); const yy = dir > 0 ? y + 30 : y - 40; tag(c, o.name || lbl, x, yy, o.size || 30, '#fff4e0', close); if (o.when !== false) tag(c, when, x, yy + 40, 22, '#e0cfa8', close); } }
// ---------- composed maps ----------
// 22 June 1941: three thrusts across the border; p drives the arrows
export function barbarossa(c, lt, d, o = {}) { const pr = viewLerp(o.from || [28, 53, 20], o.to || [30, 53.5, 17], ease(clamp(lt / d))); base(c, pr, { hl: [['Germany', '#7a7a74'], ['Russia', '#c4ae86'], ['Belarus', '#c4ae86'], ['Ukraine', '#c4ae86'], ['Lithuania', '#c4ae86'], ['Latvia', '#c4ae86'], ['Estonia', '#c4ae86'], ['Moldova', '#c4ae86']] });
  line(c, pr, BORDER41, clamp(lt / .8), '#f2e8d2', 4, { dash: [10, 8] }); const p = clamp((lt - .6) / (d * .7));
  pathArrow(c, pr, THRUSTS41.north, p, '#4a5058', 22); pathArrow(c, pr, THRUSTS41.centre, p, '#4a5058', 26); pathArrow(c, pr, THRUSTS41.south, p, '#4a5058', 22);
  for (const n of ['Moscow', 'Leningrad', 'Kiev', 'Minsk']) city(c, pr, n, { a: clamp(lt / .6) });
  if (o.date !== false) tag(c, o.date || '22 JUNE 1941', W / 2, H - 70, 44, '#f2e8d2', clamp(lt / .5)); M.vignette(c, .5); }
// the 1941 cauldrons, revealed one by one (keys optional)
export function cauldrons(c, lt, d, keys = ['bialystok', 'smolensk', 'uman', 'kiev', 'vyazma'], o = {}) { const pr = view(...(o.view || [30, 52.5, 13])); base(c, pr, { hl: [['Russia', '#c4ae86'], ['Belarus', '#c4ae86'], ['Ukraine', '#c4ae86']] }); line(c, pr, BORDER41, 1, '#f2e8d2', 3, { dash: [10, 8], a: .6 });
  const step = d / (keys.length + .6); keys.forEach((k, i) => pincers(c, pr, k, clamp((lt - i * step) / (step * 1.1)), { size: 24, w: 12 })); for (const n of ['Moscow', 'Minsk']) city(c, pr, n); M.vignette(c, .5); }
// single pocket zoom, e.g. Uman (August 1941)
export function pocketZoom(c, lt, d, which = 'uman', o = {}) { const [lon, lat] = POCKETS41[which]; const pr = viewLerp([lon, lat, 9], [lon, lat, o.span || 4.2], ease(clamp(lt / (d * .5)))); base(c, pr, { hl: [['Ukraine', '#c4ae86'], ['Russia', '#c4ae86'], ['Belarus', '#c4ae86'], ['Moldova', '#c4ae86']] });
  rivers(c, pr); pincers(c, pr, which, clamp((lt - .3) / (d * .7)), { w: 22, size: 40 }); for (const n of o.cities || ['Uman', 'Kiev', 'Odessa']) city(c, pr, n, { dy: 40 });
  if (o.sub !== false && which === 'uman') { const [x, y] = pr(30.6, 48.75 + .75 * 1.6); tag(c, o.sub || 'SOVIET 6TH AND 12TH ARMIES', x, y - 10, 28, '#f2e8d2', clamp((lt - d * .6) / .5)); } M.vignette(c, .5); }
// fronts: '41 (border → Dec 41), '45 (Jan → May); mode 'fortyfive' sweeps Red Army arrows west to Berlin
export function front45(c, lt, d, o = {}) { const pr = viewLerp([22, 51.5, 17], [18, 51.5, 14], ease(clamp(lt / d))); base(c, pr, { hl: [['Germany', '#8a8a80'], ['Poland', '#c0b090']] });
  const p = clamp(lt / (d * .8)); area(c, pr, [...FRONT_JAN45, [40, 44], [40, 60], [21.1, 60]], 'rgba(170,40,30,.28)', 1);
  line(c, pr, FRONT_JAN45, 1, '#c8302a', 5); line(c, pr, FRONT_MAY45, p, '#c8302a', 5, { dash: [12, 8] });
  pathArrow(c, pr, [[21.0, 52.3], [17.5, 52.5], [14.5, 52.5]], p, '#c8302a', 24); pathArrow(c, pr, [[21.4, 50.3], [17.5, 51.0], [14.0, 51.4]], p * .95, '#c8302a', 20); pathArrow(c, pr, [[19.0, 47.6], [16.5, 48.2], [14.8, 48.5]], p * .9, '#c8302a', 18);
  pathArrow(c, pr, [[6.0, 50.8], [10.0, 51.3], [12.5, 51.5]], p * .9, '#3a5a9a', 20);
  for (const n of ['Berlin', 'Warsaw', 'Vienna', 'Prague', 'Torgau']) city(c, pr, n); if (o.date !== false) tag(c, o.date || '1945', W / 2, 90, 46, '#f2e8d2', clamp(lt / .5)); M.vignette(c, .5); }
// 1945 border changes: Poland shifted west; Baltic states annexed. mode: p 0..1 morph between before/after highlights
export const POLAND_EAST_LOST = [[23.9, 52.7], [23.6, 51.6], [24.1, 50.9], [23.6, 50.4], [22.8, 49.6], [22.6, 49.1], [24.8, 48.4], [26.5, 48.3], [27.0, 49.9], [27.6, 50.6], [27.7, 51.6], [26.6, 53.3], [26.8, 54.4], [25.7, 54.8], [23.5, 53.9]];
export const POLAND_WEST_GAIN = [[14.2, 53.9], [14.5, 53.3], [14.6, 52.6], [14.7, 51.9], [15.0, 51.1], [14.8, 50.9], [16.3, 50.6], [16.9, 50.2], [18.0, 50.1], [18.6, 50.0], [18.9, 50.5], [18.8, 51.4], [17.6, 51.8], [17.0, 52.6], [17.4, 53.4], [18.2, 54.0], [18.6, 54.4], [16.6, 54.6]];
export const EASTPRUSSIA = [[19.6, 54.4], [22.8, 54.4], [22.8, 55.1], [21.3, 55.3], [20.4, 54.95], [19.6, 54.6]];
export function borders45(c, lt, d, o = {}) { const pr = view(24, 53.5, o.span || 13); const p = ease(clamp((lt - .5) / (d * .5)));
  base(c, pr, { hl: [['Russia', '#c4ae86'], ['Belarus', '#c4ae86'], ['Ukraine', '#c4ae86'], ['Germany', '#8a8a80'], ['Poland', '#c8b890'], ['Lithuania', '#a8b888'], ['Latvia', '#a8b888'], ['Estonia', '#a8b888']] });
  area(c, pr, POLAND_EAST_LOST, '#b8301e', .55 * p, { stroke: '#f2e8d2', dash: [8, 6], w: 3 }); area(c, pr, POLAND_WEST_GAIN, '#d8b04a', .55 * p, { stroke: '#f2e8d2', dash: [8, 6], w: 3 }); area(c, pr, EASTPRUSSIA, '#b8301e', .45 * p);
  for (const n of ['Lithuania', 'Latvia', 'Estonia']) { const f = M.byName(n); c.save(); c.globalAlpha = .55 * p; M.pathFeature(c, pr, f); c.fillStyle = '#b8301e'; c.fill(); c.restore(); }
  arrow(c, pr(25.5, 51.5), pr(18.5, 51.6), p, '#f2e8d2', 12, { bend: -40 }); name(c, pr, 'POLAND', 18.6, 52.2, 40, 1); name(c, pr, 'USSR', 31, 54, 50, 1, '#f8e8d0');
  { const [ax, ay] = pr(25.0, 57.4); tag(c, 'ANNEXED BY THE USSR', ax, ay, 30, '#ffe8c8', p); } tag(c, o.title || 'NEW BORDERS, 1945', W / 2, 90, 44, '#f2e8d2', clamp(lt / .5)); M.vignette(c, .5); }
// repatriation flows: from Western zones / Germany / Norway / France back east (Soviet POWs, Ostarbeiter)
export const FLOWS = [[[2.35, 48.86], [8.0, 50.5], [13.0, 51.5], [21.0, 52.2], [27.5, 53.9], [37.6, 55.75]], [[8.5, 53.2], [13.4, 52.5], [21.0, 52.4], [30.0, 54.0], [37.6, 55.75]], [[10.7, 59.9], [12.0, 56.0], [14.0, 54.0], [21.0, 52.6], [37.6, 55.75]], [[11.5, 48.2], [16.4, 48.2], [24.0, 49.8], [30.5, 50.45]], [[9.2, 49.0], [14.4, 50.1], [21.0, 50.3], [30.5, 50.45]]];
export function repatFlows(c, lt, d, o = {}) { const pr = view(...(o.view || [20, 53, 22])); base(c, pr, { hl: [['Russia', '#c4ae86'], ['Belarus', '#c4ae86'], ['Ukraine', '#c4ae86'], ['Lithuania', '#c4ae86'], ['Latvia', '#c4ae86'], ['Estonia', '#c4ae86'], ['Germany', '#8a8a80']] });
  FLOWS.forEach((f, i) => pathArrow(c, pr, f, clamp((lt - i * .25) / (d * .7)), o.col || '#e8c050', 12 - i * .5, { a: .92 }));
  for (const n of ['Moscow', 'Berlin', 'Paris', 'Kiev']) city(c, pr, n); if (o.title !== false) tag(c, o.title || 'REPATRIATION, 1945', W / 2, 90, 44, '#f2e8d2', clamp(lt / .5)); M.vignette(c, .5); }
// ---------- cards ----------
// big stat: value string (no counting so nothing is invented mid-way), lines under it; o.count: numeric target to count up to (use only real figures)
export function statCard(c, lt, big, small, o = {}) { const a = clamp(lt / .35) * (o.a ?? 1); c.save(); if (o.bg !== false) { c.fillStyle = `rgba(14,10,8,${(o.dim ?? .74) * a})`; c.fillRect(0, 0, W, H); }
  let s = big; if (o.count) { const k = ease(clamp(lt / (o.dur || 1.6))); s = o.fmt(o.count * k); }
  const y = H / 2 + (o.y || 0), x = o.x ?? W / 2; c.globalAlpha = a; c.font = `700 ${o.size || 150}px Cinzel, serif`; const bw = Math.max(1040, c.measureText(s).width + 120); c.fillStyle = 'rgba(16,10,6,.6)'; c.beginPath(); c.roundRect(x - bw / 2, y - 170, bw, 300 + (Array.isArray(small) ? (small.length - 1) * 44 : 0), 24); c.fill();
  M.label(c, s, x, y, o.size || 150, o.col || '#f2c050', a); (Array.isArray(small) ? small : [small]).filter(Boolean).forEach((l, i) => M.label(c, l, x, y + 78 + i * 46, i ? 28 : 38, i ? '#d8c8a8' : '#f2e8d2', a)); c.restore(); }
export const STATS = {
  captured: ['5.7 MILLION', ['SOVIET SOLDIERS CAPTURED', '1941 – 1945']],
  died: ['3.3 MILLION', ['DIED IN GERMAN CAPTIVITY', '1941 – 1945']],
  half: ['MORE THAN HALF', ['OF ALL SOVIET PRISONERS', 'NEVER CAME HOME']],
};
// men as rows of tiny figures; frac of them turn dark (e.g. 3.3/5.7 = .58). n figures total
export function figureBar(c, lt, d, frac, o = {}) { const n = o.n || 100, cols = o.cols || 20, s = o.s || 56, x0 = W / 2 - cols * s / 2, y0 = o.y ?? H / 2 - (n / cols) * s * .7, a = clamp(lt / .4); const k = Math.round(n * frac * ease(clamp((lt - .6) / (d * .6))));
  c.save(); c.globalAlpha = a; for (let i = 0; i < n; i++) { const x = x0 + (i % cols) * s + s / 2, y = y0 + Math.floor(i / cols) * s * 1.35; c.fillStyle = i < k ? (o.dark || '#6a1c16') : (o.light || '#d8c8a8');
    c.beginPath(); c.arc(x, y, s * .16, 0, 7); c.fill(); c.beginPath(); c.roundRect(x - s * .2, y + s * .2, s * .4, s * .62, s * .1); c.fill(); } c.restore(); }
// Order No. 270 (16 August 1941): document card (Russian heading + English gloss)
export function orderDoc(c, lt, o = {}) { const a = clamp(lt / .4), s = ease(clamp(lt / .9)); c.save(); c.fillStyle = `rgba(12,8,6,${.8 * a})`; c.fillRect(0, 0, W, H); c.globalAlpha = a; c.translate(W / 2 + (o.dx || 0), H / 2 - 10 + (1 - s) * 60); c.rotate(o.tilt ?? -.025); c.scale(o.scale || .86, o.scale || .86);
  const w = 760, h = 980; c.shadowColor = 'rgba(0,0,0,.7)'; c.shadowBlur = 40; c.fillStyle = '#ece2c8'; c.fillRect(-w / 2, -h / 2, w, h); c.shadowBlur = 0;
  c.fillStyle = '#2a1a10'; c.textAlign = 'center'; c.font = '700 30px Cinzel, serif'; c.fillText('СОВЕРШЕННО СЕКРЕТНО', 0, -h / 2 + 70); c.font = '700 64px Cinzel, serif'; c.fillText('ПРИКАЗ № 270', 0, -h / 2 + 170);
  c.font = '28px serif'; c.fillText('Ставки Верховного Главного Командования', 0, -h / 2 + 222); c.fillText('16 августа 1941 г.', 0, -h / 2 + 262);
  c.strokeStyle = '#6a5a48'; c.lineWidth = 3; for (let i = 0; i < 9; i++) { const y = -h / 2 + 320 + i * 44, l = i === 8 ? 260 : 600 - (i % 3) * 40; c.beginPath(); c.moveTo(-300, y); c.lineTo(-300 + l, y); c.stroke(); }
  const hl = clamp((lt - .8) / .8); if (o.lines !== false) { c.fillStyle = `rgba(200,40,30,${.18 * hl})`; c.fillRect(-320, -h / 2 + 690, 640, 150); c.font = 'italic 700 30px serif'; c.fillStyle = '#2a1a10'; (o.quote || ['«…считать злостными дезертирами…»', '“…to be considered', 'malicious deserters…”']).forEach((q, i) => { c.globalAlpha = a * hl; c.fillText(q, 0, -h / 2 + 735 + i * 42); }); c.globalAlpha = a; }
  c.font = '26px serif'; c.textAlign = 'right'; c.fillText('И. СТАЛИН', 320, h / 2 - 70); c.save(); c.translate(-210, h / 2 - 110); c.rotate(-.2); c.strokeStyle = 'rgba(160,30,30,.75)'; c.lineWidth = 5; c.beginPath(); c.arc(0, 0, 70, 0, 7); c.stroke(); c.beginPath(); c.arc(0, 0, 52, 0, 7); c.stroke(); c.fillStyle = 'rgba(160,30,30,.75)'; c.font = '700 22px serif'; c.textAlign = 'center'; c.fillText('СТАВКА', 0, 8); c.restore();
  c.restore(); if (o.caption !== false) tag(c, o.caption || 'ORDER No. 270 — 16 AUGUST 1941', W / 2, H - 28, 32, '#f2e8d2', a); }
// outcome chart: where returning POWs were sent after filtration. Categories only, NO numbers.
// o.hl: index to highlight; o.items to override labels
export const OUTCOMES = ['SENT HOME', 'RETURNED TO THE ARMY', 'LABOUR BATTALIONS', 'NKVD CAMPS & GULAG'];
export function outcomeChart(c, lt, d, o = {}) { const items = o.items || OUTCOMES, a = clamp(lt / .4); c.save(); c.fillStyle = `rgba(14,10,8,${.82 * a})`; c.fillRect(0, 0, W, H); c.globalAlpha = a;
  tag(c, o.title || 'AFTER FILTRATION', W / 2, 150, 48, '#f2e8d2', a);
  // a branching diagram: one stream from the left splits into the categories
  const x0 = 360, y0 = H / 2 + 40, x1 = 900, cols = ['#8aa86a', '#c8a050', '#b87a3a', '#a0302a'];
  items.forEach((s, i) => { const p = clamp((lt - .4 - i * .45) / .8), y = y0 + (i - (items.length - 1) / 2) * 150; c.save(); c.strokeStyle = cols[i % 4]; c.lineWidth = o.hl === i ? 26 : 16; c.globalAlpha = a * (o.hl === undefined || o.hl === i ? 1 : .45); c.lineCap = 'round';
    c.beginPath(); c.moveTo(x0, y0); const xe = lerp(x0, x1, p), ye = lerp(y0, y, ease(p)); c.bezierCurveTo(lerp(x0, x1, .5 * p), y0, lerp(x0, x1, .5 * p), ye, xe, ye); c.stroke(); c.restore();
    if (p > .95) { c.save(); c.globalAlpha = a * (o.hl === undefined || o.hl === i ? 1 : .5); c.fillStyle = cols[i % 4]; c.beginPath(); c.arc(x1 + 10, y, 16, 0, 7); c.fill(); c.restore(); M.label(c, s, x1 + 50, y + 14, o.hl === i ? 44 : 38, '#f2e8d2', a * (o.hl === undefined || o.hl === i ? 1 : .55), 'left'); } });
  c.fillStyle = '#d8c8a8'; c.beginPath(); c.arc(x0, y0, 22, 0, 7); c.fill(); M.label(c, o.src || 'RETURNING', x0 - 40, y0 - 40, 30, '#f2e8d2', a, 'right'); M.label(c, o.src2 || 'PRISONERS', x0 - 40, y0 + 4, 30, '#f2e8d2', a, 'right'); c.restore(); }
// generic paper document (Russian/English lines); lines: [[text, size], ...]
export function doc(c, lt, lines, o = {}) { M.documentPage(c, lt, lines, o); }
// date / place stamp in a corner
export function stamp(c, s1, s2, a, o = {}) { tag(c, s1, o.x ?? 70, o.y ?? 92, 34, '#f2e8d2', a, 'left'); if (s2) tag(c, s2, (o.x ?? 70), (o.y ?? 92) + 46, 24, '#e0cfa8', a, 'left'); }
