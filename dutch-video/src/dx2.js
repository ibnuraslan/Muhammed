// ===================== DUTCH 2: how the water worked (cues 32-55) =====================
import * as L from './lib3.js';
import * as M from './maps.js';
import * as X from './dutch.js';
import * as D from './dmaps.js';
import * as Z from './dsets.js';
import * as K from './dshot.js';
const { THREE, cam, U, V3, at, lerp, clamp, ease, overlay, OV, pose, facing, SETS, mesh, mat } = L;
const { ct, wp, light, hide } = Z;
const { fade, cap, bigText, stand, column, walk, mapShot, pin } = K;
export const RANGE = { from: 32, to: 55 };
export const SHOTS = {};
const sh = (i, fn) => SHOTS[i] = (t, lt, d) => { fn(t, lt, d); Z.tick(t); };
export async function build() { Z.skies(); Z.polderSet(); Z.frontSet();
  const cv = document.createElement('canvas'); cv.width = 64; cv.height = 512; const x = cv.getContext('2d'); for (let i = 0; i < 16; i++) { x.fillStyle = i % 2 ? '#f2f0ea' : '#c8241c'; x.fillRect(0, 512 - (i + 1) * 32, 64, 32); } const gt = new THREE.CanvasTexture(cv); gt.colorSpace = THREE.SRGBColorSpace;
  U.gauge = new THREE.Group(); mesh(new THREE.BoxGeometry(.12, 1.6, .12), new THREE.MeshStandardMaterial({ map: gt }), [0, .8, 0], [0, 0, 0], U.gauge); SETS.front.add(U.gauge);
  Z.ensign(U.fr[20], X.flagsDraw.frenchReg); U.frEns = U.fr[20]; }
const frHide = () => hide(U.gauge);
// ---------- 32 shallow ----------
sh(32, (t, lt, d) => { K.front('morning', { target: [8030, 0, -50] }); frHide(); ct('front', lt, d, [64, 1.0, -36, 20, .7, -62], [56, .95, -42, 14, .7, -64], [44, 44]); });
// ---------- 33 half_metre ----------
sh(33, (t, lt, d) => { K.front('day', { target: [8020, 0, -30] }); at(U.gauge, 21.2, 0, -30); stand([U.du[1]], t, [[20, -30, [.3, 1]]]); X.act(U.du[1], t, 'shoulder');
  ct('front', lt, d, [24.5, 1.5, -24, 20.6, .9, -30], [23.6, 1.3, -25, 20.6, .8, -30], [40, 38]);
  overlay(c => { const a = fade(lt, d) * clamp((lt - .6) / .4); const [x, y] = K.scr('front', 21.2, .5, -30); const [x2, y2] = K.scr('front', 21.2, 0, -30); c.save(); c.globalAlpha = a; c.strokeStyle = '#f2e8d2'; c.lineWidth = 4; c.beginPath(); c.moveTo(x + 40, y); c.lineTo(x + 140, y); c.moveTo(x + 110, y); c.lineTo(x + 110, y2 + 20); c.stroke(); c.restore(); D.tag(c, '≈ HALF A METRE', x + 260, y + 14, 40, '#fff4e0', a); }); });
// ---------- 34 manageable ----------
sh(34, (t, lt, d) => { K.front('day', { target: [8060, 0, -40] }); frHide(); const p = lt * .7;
  stand(U.fr.slice(0, 3), t, [[70 - p, -40, [-1, .1], 0, 'wade'], [72 - p, -38.6, [-1, 0], 0, 'wade'], [73.5 - p, -41.2, [-1, -.1], 0, 'wade']], { p: { walk: true, speed: 4, amp: .5 } });
  stand([U.fr[3]], t, [[71 - p, -42.4, [-1, 0]]], { p: { walk: true, speed: 4, amp: .5 } }); X.act(U.fr[3], t, 'pikeLevel');
  ct('front', lt, d, [60 - p, 1.6, -33, 72 - p, 1, -40.5], [61 - p, 1.5, -34, 71 - p, 1, -40.5], [40, 40]); });
// ---------- 35 ditches_cut ----------
sh(35, (t, lt, d) => { K.polder('day', { target: [20, 0, 60] }); ct('polder', lt, d, [10, 110, 120, 10, 0, 70], [16, 100, 118, 16, 0, 70], [46, 44]);
  overlay(c => bigText(c, ['DRAINAGE DITCHES EVERYWHERE'], fade(lt, d) * clamp((lt - .4) / .4), { y: 150, size: 44 })); });
// ---------- 36 ditches_cut:2 ----------
sh(36, (t, lt, d) => { K.polder('day', { target: [20, 0, 60] }); const k = clamp(lt / (d * .75)); U.flood(500, .1 + k * .4); U.pw.material.transparent = true; U.pw.material.opacity = lerp(.25, 1, k); U.plug.visible = false; U.cows.forEach(c => c.visible = false);
  ct('polder', lt, d, [16, 100, 118, 16, 0, 70], [22, 92, 116, 22, 0, 70], [44, 44]); overlay(c => bigText(c, ['…NOW HIDDEN UNDER WATER'], fade(lt, d) * clamp((lt - 2.4) / .4), { y: 150, size: 44 })); });
// ---------- 37 soldier_falls ----------
sh(37, (t, lt, d) => { K.front('day', { target: [8040, 0, -20] }); frHide(); const f = clamp((lt - 1.5) / .35), p = Math.min(lt, 1.5) * .7;
  const m = U.fr[4]; at(m, 40 - p, lerp(0, -.95, ease(f)), -20, facing([-1, 0])); pose(m, t, { walk: f < 1, speed: 4, amp: .5 }); X.act(m, t, f > 0 ? 'flail' : 'wade');
  stand(U.fr.slice(5, 8), t, [[43.5 - Math.min(lt, 2) * .5, -18.6, [-1, 0], 0, 'wade'], [44 - Math.min(lt, 2) * .5, -21.4, [-1, 0], 0, 'wade'], [46.5 - Math.min(lt, 2) * .5, -20, [-1, 0], 0, 'wade']], { p: {} }); if (lt > 2) [5, 6, 7].forEach(i => X.act(U.fr[i], t, 'point'));
  if (f > 0) { U.splash.visible = true; U.splash.userData.update(lt - 1.5, wp('front', 39 - p, .6, -20)); }
  ct('front', lt, d, [36, 1.5, -14, 41, 1, -20.5], [35.5, 1.3, -14.5, 40, .7, -20.5], [40, 40], f > 0 && f < 1 ? .02 : 0); });
// ---------- 38 soldier_falls:2 ----------
sh(38, (t, lt, d) => { K.front('grey', { target: [8080, 0, -10] }); frHide(); const jerk = Math.sin(t * 3) * .05;
  at(U.frCannon, 84 + jerk, -.32, -12, Math.PI); U.frCannon.rotation.x = .06; U.frHorses.forEach((h, i) => { at(h, 79.2 + jerk, -.25, -12.6 + i * 1.2, Math.PI); h.userData.update(t, .6, 3.5); });
  at(U.frCart, 90, -.3, -18, Math.PI + .3); U.frCart.rotation.z = .12;
  stand(U.fr.slice(8, 12), t, [[86.6, -11.4, [-1, 0], -.2, 'push'], [86.8, -12.8, [-1, 0], -.2, 'push'], [92, -17.2, [-1, -.3], -.2, 'push'], [77.5, -11.2, [1, -.4], -.1, 'fist']]);
  ct('front', lt, d, [80, 2.6, -2, 84, .8, -13], [82, 2.4, -1.5, 85, .8, -13], [42, 40]); overlay(c => cap(c, 'GUNS, CARTS AND HORSES', 'BOGGED IN MUD AND HIDDEN DITCHES', fade(lt, d) * clamp((lt - .4) / .4))); });
// ---------- 39 boats_aground ----------
sh(39, (t, lt, d) => { K.front('day', { target: [8100, 0, -60] }); frHide(); at(U.supply, 100, .32, -60, .4); U.supply.rotation.z = .05;
  stand(U.fr.slice(0, 4), t, [[103.5, -60.4, [-1, .3], 0, 'push'], [103.2, -58.6, [-1, .4], 0, 'push'], [97, -62, [.3, 1], 0, 'point'], [99, -57.6, [.4, -1], 0, 'push']]);
  ct('front', lt, d, [94, 2.4, -50, 100.5, .8, -60], [92.5, 2.2, -51.5, 100.5, .8, -60], [42, 40]); overlay(c => cap(c, 'SHALLOW WATER', 'TOO SHALLOW FOR LOADED BOATS', fade(lt, d) * clamp((lt - .4) / .4))); });
// ---------- 40 supplies ----------
sh(40, (t, lt, d) => { K.front('golden', { target: [8100, 0, 0] }); frHide();
  stand(U.fr.slice(0, 4), t, [[98, -.8, [0, 1], 2.4, 'handsHips'], [100, .4, [-.3, 1], 2.4], [102.2, -.5, [.2, 1], 2.4, 'lookDown'], [103.6, .6, [0, 1], 2.4]]);
  const p = clamp(lt / d); stand(U.fr.slice(4, 6), t, [[99 - p, -7 + p * .8, [0, 1], 0, 'wade'], [104, -8.5 + p, [0, 1], 0, 'wade']], { p: { walk: true, speed: 4, amp: .5 } });
  ct('front', lt, d, [94, 2.2, -26, 101, 2.5, 0], [95, 3.4, -30, 101, 2.4, 0], [40, 46]); });
// ---------- 41 supplies:2 ----------
sh(41, (t, lt, d) => { K.front('day', { target: [8275, 0, 0] }); frHide();
  at(U.frCart, 272, 1.4, -6, Math.PI); at(U.frCart2, 280, 1.4, -6, Math.PI); at(U.frCannon, 276, 1.4, 4, Math.PI); U.frHorses.forEach((h, i) => { at(h, 268.6 - i * 0, 1.4, -6 + i * 10, Math.PI); h.userData.update(t, 0); });
  stand(U.fr.slice(0, 6), t, [[270, -2, [-1, 0]], [274, -1.5, [-1, .2]], [284, -8, [-1, 0]], [282, 6, [-1, 0], 1.4, 'handsHips'], [287, -2, [-1, 0]], [279, 9, [-1, -.2]]], { y: 1.4 });
  ct('front', lt, d, [252, 3, 10, 278, 2, -2], [254, 3.4, 12, 278, 2, -2], [44, 42]);
  overlay(c => { const items = ['WEAPONS', 'AMMUNITION', 'FOOD', 'ROUTES']; items.forEach((s, i) => D.tag(c, s, 300 + i * 440, 140, 40, '#fff4e0', fade(lt, d) * clamp((lt - .5 - i * .5) / .3))); }); });
// ---------- 42 disrupted ----------
sh(42, (t, lt, d) => mapShot(c => { const pr = D.view(4.95, 52.08, 1.0); D.base(c, pr, { provFill: { Holland: '#ead89a' } }); D.belt(c, pr, 1, { w: 46 });
  const [ux, uy] = D.P(pr, 'Utrecht'), [gx, gy] = D.P(pr, 'Gouda'); D.city(c, pr, 'Utrecht', { dot: '#9aa8d8' });
  const p = clamp(lt / 1.4); c.save(); c.strokeStyle = '#c8241c'; c.lineWidth = 12; c.setLineDash([28, 18]); c.lineDashOffset = -t * 80; c.beginPath(); c.moveTo(ux, uy); c.lineTo(lerp(ux, gx, p * .55), lerp(uy, gy, p * .55)); c.stroke(); c.restore();
  if (lt > 1.3) { const k = clamp((lt - 1.3) / .3), mx = lerp(ux, gx, .55), my = lerp(uy, gy, .55); c.save(); c.globalAlpha = k; c.strokeStyle = '#f2e8d2'; c.lineWidth = 14; c.beginPath(); c.moveTo(mx - 40, my - 40); c.lineTo(mx + 40, my + 40); c.moveTo(mx + 40, my - 40); c.lineTo(mx - 40, my + 40); c.stroke(); c.restore(); }
  D.title(c, 'SUPPLY LINES CUT', 'MEN, GUNS AND FOOD COULD NOT FOLLOW', clamp(lt / .5)); M.vignette(c, .5); }));
// ---------- 43 lost_org ----------
sh(43, (t, lt, d) => { K.front('grey', { target: [8140, 0, -100] }); frHide();
  U.fr.slice(0, 16).forEach((m, i) => { const r = M.mulberry(i + 40), x = 140 + r() * 14 - lt * .4, z = -100 + r() * 12, deep = r() < .25 ? -.6 : 0; at(m, x, deep, z, facing([-1, (r() - .5) * 1.6])); pose(m, t + i, { walk: r() < .6, speed: 3.5, amp: .45 }); X.act(m, t + i, i % 5 === 0 ? 'flail' : (m.userData.pike ? 'pikeUp' : 'wade')); });
  at(U.frEns, 146, 0, -94, facing([-1, .5])); pose(U.frEns, t, {}); X.act(U.frEns, t, 'hold'); U.frEns.userData.pike.rotation.z += .35;
  stand([U.frOfficer], t, [[138, -96, [1, -.3], 0, 'shake']]);
  ct('front', lt, d, [128, 3.4, -88, 146, .5, -100], [126, 3.0, -92, 146, .5, -102], [44, 44]); });
// ---------- 44 ways_through ----------
sh(44, (t, lt, d) => { K.front('day', { target: [8000, 0, 30], fogD: .001 }); frHide(); ct('front', lt, d, [140, 120, -160, 40, 0, 40], [130, 112, -150, 40, 0, 40], [46, 46]);
  overlay(c => { const a = fade(lt, d, .3); pin(c, 'front', [100, 2.4, 0], 'DIKE ROAD', a); pin(c, 'front', [40, 2.6, 70], 'RIVER DIKE', a * clamp((lt - .5) / .3)); }); });
// ---------- 45 raised_dikes ----------
sh(45, (t, lt, d) => { K.front('day', { target: [8150, 0, 0] }); frHide(); const x = 170 - lt * 1.6; at(U.frCart, x, 2.4, 0, Math.PI); U.frCart.userData.update(lt * 1.6); at(U.frHorses[0], x - 3.4, 2.4, 0, Math.PI); U.frHorses[0].userData.update(t, 1, 5);
  stand(U.fr.slice(0, 2), t, [[x - 2.6, 1.2, [-1, 0], 2.4], [x + 2, -1.2, [-1, 0], 2.4]], { p: { walk: true } });
  ct('front', lt, d, [152, 3.6, -5, 166, 2.8, 0], [153, 3.5, -5.5, 164, 2.8, 0], [42, 40]); });
// ---------- 46 raised_dikes:2 ----------
sh(46, (t, lt, d) => { const A = lt < 2.4; K.front('day', { target: A ? [7980, 0, 91] : [7870, 0, 0] });
  at(U.gunboat, -10 + lt * 2, 1.35, 90, 0); at(U.gunboat2, -60 + lt * 1.6, 1.35, 95, 0);
  if (A) ct('front', lt, 2.4, [8, 3.0, 82, -12, 2, 91], [9, 3.0, 82.5, -10, 2, 91], [42, 42]);
  else ct('front', lt - 2.4, d - 2.4, [-60, 14, 40, -150, 4, 0], [-62, 12, 36, -150, 4, 0], [42, 40]);
  overlay(c => cap(c, A ? 'RIVERS STILL CARRIED BOATS' : 'TOWNS ON HIGHER GROUND', '', A ? fade(lt, 2.4) : fade(lt - 2.4, d - 2.4))); });
// ---------- 47 defended ----------
sh(47, (t, lt, d) => { K.front('day', { target: [7960, 0, 0] });
  stand(U.du.slice(0, 7), t, [[-46.5, -2.5, [1, 0], 2.4], [-46.4, 2.5, [1, 0], 2.4], [-41, -1, [1, 0], 3.8, 'aimMusket'], [-41, 1, [1, 0], 3.8, 'aimMusket'], [-49, 0, [1, 0], 2.4, 'point'], [-48.5, -1.4, [1, 0], 2.4, 'pikeUp'], [-48.5, 1.4, [1, 0], 2.4, 'pikeUp']]);
  ct('front', lt, d, [-55, 4.4, 3, -30, 3, -1], [-54, 4.2, 2, -28, 3, -1], [42, 40]); });
// ---------- 48 fort_town ----------
sh(48, (t, lt, d) => { K.front('golden', { target: [7850, 0, 0], fogD: .0012 }); const a = -.6 + lt * .06;
  ct('front', 0, 1, [-150 + Math.cos(a) * 140, 60, Math.sin(a) * 140, -150, 0, 0], [-150 + Math.cos(a) * 140, 60, Math.sin(a) * 140, -150, 0, 0], [44, 44]);
  overlay(c => cap(c, 'FORTIFIED TOWNS', 'EARTH RAMPARTS · BASTIONS · MOATS', fade(lt, d) * clamp((lt - .3) / .4))); });
// ---------- 49 fort_town:2 ----------
sh(49, (t, lt, d) => { K.front('day', { target: [8000, 0, 91] }); const x = -6 + lt * 2.2; at(U.gunboat, x, 1.35, 90, 0); U.gunboat.rotation.z = Math.sin(t * 1.4) * .015;
  const dk = 1.35 + U.gunboat.userData.deck + .02; stand(U.du.slice(0, 4), t, [[x + 2.5, 89.2, [1, 0], dk, 'aimMusket'], [x + 1.5, 90.9, [1, .2], dk], [x - 2, 90, [1, 0], dk, 'pikeUp'], [x - 4, 89.4, [1, 0], dk, 'point']]);
  ct('front', lt, d, [x + 12, 3.6, 81, x, 2.6, 90], [x + 11, 3.2, 82, x, 2.6, 90], [42, 42]); overlay(c => cap(c, 'ARMED VESSELS', 'PATROLLING THE WATERWAYS', fade(lt, d) * clamp((lt - .3) / .4))); });
// ---------- 50 fort_town:3 ----------
sh(50, (t, lt, d) => { K.front('morning', { target: [8030, 0, 91] }); ct('front', lt, d, [44, 2.2, 82, 28, 1.8, 92], [43, 2.0, 84, 27, 1.8, 92], [40, 38]);
  overlay(c => cap(c, 'OBSTACLES', 'STAKES DRIVEN ACROSS THE CHANNELS', fade(lt, d) * clamp((lt - .3) / .4))); });
// ---------- 51 funnel_map ----------
sh(51, (t, lt, d) => mapShot(c => { c.fillStyle = '#d8c8a0'; c.fillRect(0, 0, L.W, L.H); const g = c.createLinearGradient(0, 0, L.W, 0); c.fillStyle = 'rgba(80,140,190,.85)'; c.beginPath(); c.moveTo(560, 0); c.bezierCurveTo(700, 300, 600, 700, 720, 1080); c.lineTo(1240, 1080); c.bezierCurveTo(1150, 700, 1260, 300, 1160, 0); c.closePath(); c.fill();
  for (const y of [360, 760]) { c.fillStyle = '#9a7a4a'; c.fillRect(560, y - 14, 760, 28); c.strokeStyle = '#5a4020'; c.lineWidth = 3; c.strokeRect(560, y - 14, 760, 28); }
  [[1700, 200, 360], [1750, 520, 360], [1720, 860, 760], [1680, 1000, 760]].forEach(([x0, y0, ty], i) => { const p = clamp((lt - .5 - i * .25) / 1.6); D.arrow(c, [x0, y0], [1340, ty], p, '#c8241c', 14, { bend: i % 2 ? -60 : 60 }); });
  for (const y of [360, 760]) { const a = clamp((lt - 2.8) / .4); c.save(); c.globalAlpha = a; c.fillStyle = '#f07a12'; c.fillRect(470, y - 40, 80, 80); c.strokeStyle = '#2a1a10'; c.lineWidth = 4; c.strokeRect(470, y - 40, 80, 80); c.restore(); D.tag(c, 'DEFENDED', 510, y + 90, 26, '#fff4e0', a); }
  D.tag(c, 'FLOODED', 900, 560, 44, '#e8f4fc', clamp((lt - .2) / .4)); D.tag(c, 'DIKE ROAD', 940, 320, 26, '#fff4e0', clamp((lt - 1.4) / .4)); D.title(c, 'THE WATER CHOOSES THE ROUTE', 'ATTACKERS FUNNELLED ONTO THE DIKES', clamp(lt / .5)); M.vignette(c, .45); }));
// ---------- 52 strength ----------
sh(52, (t, lt, d) => { K.front('golden', { target: [7960, 0, 0] }); stand(U.du.slice(0, 4), t, [[-46.5, -2.5, [1, 0], 2.4], [-46.4, 2.5, [1, 0], 2.4], [-41, -1, [1, 0], 3.8, 'shoulder'], [-41, 1, [1, 0], 3.8, 'shoulder']]);
  ct('front', lt, d, [10, 18, 40, -42, 2, 0], [4, 16, 36, -42, 2, 0], [40, 38]); });
// ---------- 53 reduced ----------
sh(53, (t, lt, d) => mapShot(c => { const pr = D.view(4.95, 52.08, 1.15); D.base(c, pr, { provFill: { Holland: '#ead89a' } }); const k = clamp((lt - .6) / 1.6);
  D.line(c, pr, D.LINE, `rgba(200,36,28,${1 - k})`, 10, 1, { dash: [14, 10] }); D.belt(c, pr, 1, { a: .3 + k * .45 });
  ['Muiden', 'Nieuwerbrug', 'Gouda', 'Schoonhoven', 'Gorinchem'].forEach((n, i) => D.city(c, pr, n, { a: clamp((lt - 1.2 - i * .3) / .3), square: true, dot: '#f2c050', size: 20, dx: 80, dy: 8 }));
  D.tag(c, 'A WHOLE FRONT TO HOLD…', L.W / 2 + 260, L.H - 130, 40, '#fff4e0', 1 - clamp(k * 2)); D.tag(c, '…OR A FEW CROSSINGS', L.W / 2 + 260, L.H - 130, 40, '#f2c050', clamp(k * 2 - 1)); D.title(c, 'LESS GROUND TO DEFEND', '', clamp(lt / .5)); M.vignette(c, .5); }));
// ---------- 54 gaps ----------
sh(54, (t, lt, d) => { K.polder('dusk', { target: [60, 0, -30] }); const open = clamp(lt / 3.5); U.sl.userData.update(open, t);
  if (open > .15) { U.slCasc.visible = true; U.slCasc.scale.x = clamp((open - .15) * 3); }
  stand([U.diggers[0]], t, [[63.4, -35.6, [-1, 0], 3, 'pole']]); ct('polder', lt, d, [48, 4.6, -18, 61, 3.4, -34], [40, 5.4, -14, 30, 3, -30], [42, 44]);
  overlay(c => bigText(c, ['OPENING THE SLUICES WAS ONLY PART OF IT'], fade(lt, d) * clamp((lt - .6) / .4), { y: 150, size: 40 })); });
// ---------- 55 gaps:2 ----------
sh(55, (t, lt, d) => { K.front('dusk', { target: [8100, 0, 70] }); frHide(); const p = lt * 1.3;
  U.fr.slice(0, 5).forEach((m, i) => { at(m, 150 - p - i * 1.8, 2.6, 70 + (i % 2 ? .5 : -.5), facing([-1, 0])); pose(m, t + i, { walk: true, speed: 5 }); X.act(m, t + i, 'crouch'); m.userData.rig.legs.forEach(l => l.hip.rotation.z *= .5); });
  U.fr.slice(0, 5).forEach(m => { const r = m.userData.rig; r.pelvis.position.y = .78; r.spine.position.y = .78; r.legs[0].hip.rotation.z = .5 + Math.sin(t * 5) * .3; r.legs[1].hip.rotation.z = .5 - Math.sin(t * 5) * .3; r.legs[0].knee.rotation.z = -.9; r.legs[1].knee.rotation.z = -.9; });
  ct('front', lt, d, [120, 3.6, 75, 150, 3, 70], [122, 3.6, 75.5, 145, 3, 70], [40, 40]); overlay(c => cap(c, 'AN UNGUARDED GAP', 'WHERE NO TROOPS STOOD, THE LINE WAS OPEN', fade(lt, d) * clamp((lt - .4) / .4))); });
