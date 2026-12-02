// ===================== dshot.js: per-shot helpers shared by the section files =====================
import * as L from './lib3.js';
import * as M from './maps.js';
import * as X from './dutch.js';
import * as Z from './dsets.js';
const { THREE, cam, U, V3, at, lerp, clamp, ease, look, show, pose, facing, SETS, overlay, OV } = L;
export const fade = (lt, d, a = .4) => clamp(lt / a) * (1 - clamp((lt - d + a) / a));
export const near = n => { cam.near = n; cam.updateProjectionMatrix(); };
// caption with dark backing plate (lower left)
export function cap(c, s1, s2, a) { if (a <= 0) return; c.save(); c.font = '700 46px Cinzel, serif'; const w1 = c.measureText(s1).width; c.font = '28px Cinzel, serif'; const w2 = s2 ? c.measureText(s2).width : 0; const w = Math.max(w1, w2) + 90;
  c.globalAlpha = a * .66; c.fillStyle = '#0c0806'; c.fillRect(50, L.H - 215, w, s2 ? 145 : 100); c.restore(); M.label(c, s1, 90, L.H - 150, 46, '#f2e8d2', a, 'left'); if (s2) M.label(c, s2, 92, L.H - 104, 28, '#e8d8b8', a, 'left'); c.save(); c.globalAlpha = a; c.fillStyle = '#c9a24d'; c.fillRect(92, L.H - 92 + (s2 ? 0 : -44), 300 * a, 3); c.restore(); }
// centred text plate (for short statements)
export function bigText(c, lines, a, o = {}) { if (a <= 0) return; c.save(); const sz = o.size || 54; c.font = `700 ${sz}px Cinzel, serif`; const w = Math.max(...lines.map(s => c.measureText(s).width)) + sz * 1.6, h = lines.length * sz * 1.35 + sz * .8, y0 = (o.y ?? L.H / 2) - h / 2;
  c.globalAlpha = a * (o.dim ?? .68); c.fillStyle = '#0c0806'; c.fillRect(L.W / 2 - w / 2, y0, w, h); c.restore(); lines.forEach((s, i) => M.label(c, s, L.W / 2, y0 + sz * 1.2 + i * sz * 1.35, sz, o.col || '#f2e8d2', a)); }
export const place = (m, set, x, z, dir = [1, 0], y = 0) => { at(m, x, y, z, facing(dir)); return m; };
// walk between two points (p 0..1), facing the direction of travel
export function walk(m, t, a, b, p, o = {}) { const x = lerp(a[0], b[0], p), z = lerp(a[1], b[1], p); at(m, x, o.y ?? 0, z, facing([b[0] - a[0], b[1] - a[1]])); pose(m, t, { walk: p > 0 && p < 1 || o.always, run: o.run, speed: o.speed, amp: o.amp }); return m; }
// march a block of men in rows along a direction
export function column(list, t, x0, z0, dir, prog, o = {}) { const cols = o.cols || 3, sp = o.sp || 1.3, rs = o.rs || 1.5, n = Math.hypot(...dir), ux = dir[0] / n, uz = dir[1] / n;
  list.forEach((m, i) => { const r = Math.floor(i / cols), k = i % cols - (cols - 1) / 2, x = x0 + ux * (prog - r * rs) - uz * k * sp, z = z0 + uz * (prog - r * rs) + ux * k * sp; at(m, x, o.y ?? 0, z, facing(dir)); pose(m, t + i * .37, { walk: o.walk !== false, speed: o.speed }); if (o.act) X.act(m, t + i, o.act); }); }
export function stand(list, t, spots, o = {}) { list.forEach((m, i) => { const s = spots[i]; if (!s) { m.position.y = -80; return; } at(m, s[0], s[3] ?? o.y ?? 0, s[1], facing(s[2] || o.dir || [1, 0])); pose(m, t + i * .7, o.p || {}); if (s[4]) X.act(m, t + i, s[4], o.ap || {}); else if (o.act) X.act(m, t + i, o.act, o.ap || {}); }); }
// ------- per-set looks (reset movable things to hidden) -------
export function polder(sky = 'day', o = {}) { show('polder'); near(o.near ?? .3); const sun = { day: [2.4, 0xfff0d8, [-60, 80, 40], 1.4], morning: [2.0, 0xffe0b8, [80, 40, 60], 1.3], golden: [2.2, 0xffc890, [90, 30, 50], 1.2], dusk: [1.1, 0xff9a60, [-90, 18, 40], .9], storm: [.6, 0xc8d0d8, [-60, 80, 40], 1.2], night: [.5, 0x8aa0d0, [60, 80, 60], .55], grey: [.9, 0xe8ecf0, [-60, 80, 40], 1.5] }[sky];
  look(sky, o.fog ?? [{ day: 0xc8d4dc, morning: 0xe0d8c8, golden: 0xe8d0b0, dusk: 0x8a6a6a, storm: 0x6a7078, night: 0x0a1020, grey: 0xb0b4b8 }[sky], o.fogD ?? .0016], sun[3], sun[0], sun[1], sun[2], o.target || [0, 0, 0]);
  U.flood(0); U.pw.material.transparent = false; U.pw.material.opacity = 1; U.casc.visible = false; U.slCasc.visible = false; U.sl.userData.update(0); U.plug.scale.y = 1; U.plug.position.y = 0; U.plug.visible = true; U.mill.userData.speed = 1; U.dikeL.visible = U.dikeR1.visible = true;
  Z.hide(U.crowd, U.officials, U.diggers, U.fam, U.pHorse, U.pCart, U.pBoat); U.cows.forEach(c => c.visible = true); }
export function front(sky = 'day', o = {}) { show('front'); near(o.near ?? .3); const sun = { day: [2.4, 0xfff0d8, [-60, 80, 40], 1.4], morning: [2.0, 0xffe0b8, [80, 40, 60], 1.3], golden: [2.2, 0xffc890, [-90, 30, 50], 1.2], grey: [.9, 0xe8ecf0, [-60, 80, 40], 1.5], storm: [.6, 0xc8d0d8, [-60, 80, 40], 1.2], dusk: [1.1, 0xff9a60, [90, 18, 40], .9] }[sky];
  look(sky, o.fog ?? [{ day: 0xc8d4dc, morning: 0xe0d8c8, golden: 0xe8d0b0, grey: 0xb0b4b8, storm: 0x6a7078, dusk: 0x8a6a6a }[sky], o.fogD ?? .0018], sun[3], sun[0], sun[1], sun[2], o.target || [8000, 0, 0]);
  Z.hide(U.fr, U.du, U.frOfficer, U.frHorses, U.frCannon, U.frCart, U.frCart2, U.spain, U.beggars, U.supply, U.rowboat, U.frRider, U.spFlag); U.fw.position.y = .5; }
export function town(sky = 'day', o = {}) { show('town'); near(o.near ?? .2); const sun = { day: [2.3, 0xfff0d8, [-50, 80, 40], 1.4], golden: [2.0, 0xffc890, [-80, 35, 60], 1.2], grey: [.9, 0xe8ecf0, [-60, 80, 40], 1.5], dusk: [1.0, 0xff9a60, [-90, 20, 40], .9] }[sky];
  look(sky, o.fog ?? [{ day: 0xc8d4dc, golden: 0xe8d0b0, grey: 0xb0b4b8, dusk: 0x8a6a6a }[sky], .002], sun[3], sun[0], sun[1], sun[2], o.target || [4000, 0, 0]); Z.hide(U.mob, U.tSol, U.tFolk, U.merch, U.tCart, U.tHorse, U.coffin, U.stretch); U.chalk.forEach(c => c.position.y = -80); }
const hqHide = () => Z.hide(U.will, U.officers, U.clerk, U.dep, U.guards, U.hFam, U.hSol);
export function hq(o = {}) { show('hq'); hqHide(); near(.05); look('night', null, o.amb ?? .45, 0, 0xfff0dc, [0, 60, 0], [0, 0, 4000], [0x9a7a5a, 0x2a1a10]); Z.light(0, 'hq', 0, 2.3, 0, o.i ?? 18, 0xffc080, 10); Z.light(1, 'hq', -5.2, 1, 0, 16, 0xff9040, 9); Z.light(2, 'hq', 2.5, 2.6, -3.6, 8, 0xc8d8f0, 8); }
export function home(o = {}) { show('hq'); hqHide(); near(.05); look('night', null, o.amb ?? .45, 0, 0xfff0dc, [0, 60, 0], [0, 0, 4040], [0x9a7a5a, 0x2a1a10]); Z.light(0, 'hq', 0, 1.3, 37.4, 22, 0xff9a50, 9); Z.light(1, 'hq', 0, 2.4, 40.5, 10, 0xffc080, 8); Z.light(2, 'hq', -2.8, 1.8, 37, 8, 0xc8d8f0, 6); }
export function utrecht(sky = 'day', o = {}) { show('utrecht'); near(.3); const s = { day: [2.3, 0xfff0d8, [60, 80, 40], 1.4], grey: [.9, 0xe8ecf0, [60, 80, 40], 1.5], golden: [2, 0xffc890, [90, 30, 50], 1.2] }[sky]; look(sky, [{ day: 0xc8d4dc, grey: 0xb0b4b8, golden: 0xe8d0b0 }[sky], .002], s[3], s[0], s[1], s[2], [4000, 0, 4000]); Z.hide(U.uFr, U.uCiv, U.uEnsign, U.uOff); }
export function winter(sky = 'winter', o = {}) { show('winter'); near(o.near ?? .3); const s = { winter: [1.6, 0xfff4e8, [80, 40, 60], 1.5], wnight: [.45, 0x9ab0e0, [60, 80, 60], .6], grey: [.8, 0xe8ecf0, [60, 80, 40], 1.4], dusk: [1.0, 0xff9a60, [-90, 20, 40], .9], smoke: [1.0, 0xffb080, [-60, 40, 40], 1.0] }[sky];
  look(sky, o.fog ?? [{ winter: 0xd8dee6, wnight: 0x101828, grey: 0xc0c4c8, dusk: 0x8a6a6a, smoke: 0x7a6058 }[sky], o.fogD ?? .0022], s[3], s[0], s[1], s[2], o.target || [8000, 0, 4000], [0xdfe6f0, 0x8a90a0]);
  Z.hide(U.wFr, U.wEns, U.lux, U.wWork, U.wDu, U.wOff, U.skaters, U.wCiv, U.wLoot, U.wSled); U.holes.forEach(h => h.position.y = -80); U.channel.visible = false; U.floes.forEach(f => f.position.y = -80); U.crack.position.y = -80;
  U.ice.material = U.iceM; U.iceM.map = o.thaw ? U.thawTex : U.iceTex; U.iceM.color.set(o.thaw ? 0xc8d4da : 0xffffff); U.ice.visible = o.ice !== false; U.iceDark.visible = o.ice === false; U.bFire.forEach(f => f.visible = false); U.ruin.forEach(r => r.position.y = -80); U.bHouses.forEach(h => h.visible = true); U.iceM.transparent = false; U.iceM.opacity = 1; }
export function sea(o = {}) { show('sea'); near(.5); look('sea', [0xc8d4dc, .0012], 1.4, 2.3, 0xfff0d8, [-60, 70, 40], [12000, 0, 0]); }
export function modern(sky = 'day') { show('modern'); near(.3); const s = { day: [2.4, 0xfff0d8, [-60, 80, 40], 1.4], golden: [2.2, 0xffc890, [90, 30, 50], 1.2] }[sky]; look(sky, [{ day: 0xc8d4dc, golden: 0xe8d0b0 }[sky], .0016], s[3], s[0], s[1], s[2], [12000, 0, 4000]); }
export const mapShot = fn => { OV.noGL = true; overlay(fn); };
// world point (set-relative) -> screen pixel
export function scr(set, x, y, z) { const v = Z.wp(set, x, y, z).project(cam); return [(v.x + 1) / 2 * L.W, (1 - v.y) / 2 * L.H, v.z < 1]; }
// label pinned to a 3D point with a leader line
export function pin(c, set, p, s, a = 1, o = {}) { const [x, y, ok] = scr(set, ...p); if (!ok || a <= 0) return; const ty = y - (o.up ?? 90); c.save(); c.globalAlpha = a; c.strokeStyle = '#f2e8d2'; c.lineWidth = 3; c.beginPath(); c.moveTo(x, y); c.lineTo(x, ty + 10); c.stroke(); c.fillStyle = '#f2e8d2'; c.beginPath(); c.arc(x, y, 6, 0, 7); c.fill(); c.restore(); M.label && tagText(c, s, x, ty, o.size || 32, a); }
function tagText(c, s, x, y, size, a) { c.save(); c.font = `700 ${size}px Cinzel, serif`; const w = c.measureText(s).width; c.globalAlpha = a * .66; c.fillStyle = '#0c0806'; c.fillRect(x - w / 2 - size * .4, y - size * 1.0, w + size * .8, size * 1.35); c.restore(); M.label(c, s, x, y, size, '#fff4e0', a); }
// rain streaks overlay
export function rain(c, t, a = .5, n = 260) { c.save(); c.strokeStyle = `rgba(210,220,235,${a})`; c.lineWidth = 1.6; c.beginPath(); for (let i = 0; i < n; i++) { const r = M.mulberry(i + 7), x0 = r() * (L.W + 300), sp = 1400 + r() * 600, y = ((r() * L.H + t * sp) % (L.H + 100)) - 50, x = x0 - y * .25; c.moveTo(x, y); c.lineTo(x - 10, y + 38); } c.stroke(); c.restore(); }
export function snow2d(c, t, a = .8, n = 320) { c.save(); c.fillStyle = `rgba(250,252,255,${a})`; for (let i = 0; i < n; i++) { const r = M.mulberry(i + 99), sz = 1.5 + r() * 3.5, sp = 60 + r() * 90 + sz * 20, x = (r() * L.W + Math.sin(t * .8 + i) * 30 + t * 40) % L.W, y = (r() * L.H + t * sp) % L.H; c.beginPath(); c.arc(x, y, sz, 0, 7); c.fill(); } c.restore(); }
