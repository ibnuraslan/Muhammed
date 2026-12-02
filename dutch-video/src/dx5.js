// ===================== DUTCH 5: draining, the later water lines, the cost (cues 110-131) =====================
import * as L from './lib3.js';
import * as M from './maps.js';
import * as X from './dutch.js';
import * as D from './dmaps.js';
import * as Z from './dsets.js';
import * as K from './dshot.js';
const { THREE, cam, U, V3, at, lerp, clamp, ease, overlay, OV, pose, facing, SETS, mesh, mat } = L;
const { ct, wp, light, hide } = Z;
const { fade, cap, bigText, stand, column, walk, mapShot, pin } = K;
export const RANGE = { from: 110, to: 131 };
export const SHOTS = {};
const sh = (i, fn) => SHOTS[i] = (t, lt, d) => { fn(t, lt, d); Z.tick(t); };
export async function build() { Z.skies(); Z.polderSet(); Z.frontSet(); Z.winterSet(); Z.utrechtSet(); Z.modernSet(); Z.townSet();
  const mm = X.ptoon(0x6a5638); mm.polygonOffset = true; mm.polygonOffsetFactor = -6; mm.polygonOffsetUnits = -12;
  U.mudP = new THREE.Group(); for (let i = 0; i < 14; i++) { const r = M.mulberry(i + 5); const m = mesh(new THREE.CircleGeometry(1, 20), mm, [-30 + r() * 70, .06, 20 + r() * 60], [-Math.PI / 2, 0, 0], U.mudP); m.scale.set(4 + r() * 8, 3 + r() * 6, 1); m.userData.noToon = true; m.castShadow = false; } SETS.polder.add(U.mudP);
  U.newPosts = X.fencePosts(24, { h: 1.3 }); SETS.polder.add(U.newPosts); U.oldPosts = new THREE.Group(); for (let i = 0; i < 6; i++) mesh(new THREE.BoxGeometry(.12, 1.3, .12), X.toon(0x5a4a34), [i * 2.6, .08, (i % 2) * .4], [Math.PI / 2 - .1, i, 0], U.oldPosts); SETS.polder.add(U.oldPosts);
  U.plough = new THREE.Group(); mesh(new THREE.BoxGeometry(1.6, .12, .12), X.toon(0x6a4a2a), [0, .5, 0], [0, 0, -.35], U.plough); mesh(new THREE.BoxGeometry(.5, .06, .3), X.toon(0x5a5a5e), [-.7, .12, 0], [0, 0, .3], U.plough); for (const s of [-1, 1]) mesh(new THREE.BoxGeometry(.9, .05, .05), X.toon(0x6a4a2a), [-.9, .95, s * .25], [0, 0, .5], U.plough); mesh(new THREE.BoxGeometry(2.4, .04, .04), X.toon(0x3a2a1a), [1.6, .65, 0], [0, 0, -.12], U.plough); SETS.polder.add(U.plough);
  U.nlSol = [0, 1, 2].map(i => { const m = X.figure({ u: 'dutch', seed: 3300 + i, coat: 0x2a3450, low: 0x4a5060, hat: 'cap', hatC: 0x1e2430, musket: true, kit: { sash: undefined, bandolier: false, cuff: 0xc8241c } }); SETS.modern.add(m); return m; }); }
const p5 = () => { U.mudP.visible = false; U.newPosts.position.y = -80; U.oldPosts.position.y = -80; U.plough.position.y = -80; };
// ---------- 110 conditions ----------
sh(110, (t, lt, d) => { const A = lt < 3.2;
  if (A) { K.winter('grey', { thaw: true, target: [8000, 0, 4000] }); ct('winter', lt, 3.2, [-120, 50, 120, 0, 0, 0], [-100, 46, 110, 10, 0, 0], [46, 46]); }
  else { K.front('storm', { target: [8000, 0, 0] }); ct('front', lt - 3.2, d - 3.2, [20, 1.4, -24, -120, 4, 10], [14, 1.6, -22, -120, 4, 10], [44, 44], .01); overlay(c => K.rain(c, t, .3, 200)); }
  overlay(c => bigText(c, ['CONDITIONS NO ONE COULD FULLY COMMAND'], clamp((lt - .5) / .4) * (1 - clamp((lt - d + .4) / .4)), { y: 150, size: 40 })); });
// ---------- 111 factors ----------
sh(111, (t, lt, d) => mapShot(c => { c.fillStyle = '#16120e'; c.fillRect(0, 0, L.W, L.H); D.factorCards(c, lt, [['WATER LEVELS', D.ICON.water], ['WEATHER', D.ICON.weather], ['LABOUR', D.ICON.labour], ['READINESS', D.ICON.army]], { t0: .1, dt: .55 }); M.vignette(c, .5); }));
// ---------- 112 withdraw_1673 ----------
sh(112, (t, lt, d) => { K.front('day', { target: [7960, 0, 0] }); stand(U.du.slice(0, 4), t, [[-46.5, -2.5, [1, 0], 2.4, 'shoulder'], [-46.4, 2.5, [1, 0], 2.4, 'pikeUp'], [-41, -1, [1, 0], 3.8, 'shoulder'], [-41, 1, [1, .2], 3.8]]);
  ct('front', lt, d, [-30, 3.6, -9, -44, 3.4, 0], [-31, 3.6, -8, -44, 3.4, 0], [40, 38]); overlay(c => cap(c, '1673', 'THE LINE STAYS MANNED', fade(lt, d) * clamp((lt - .3) / .4))); });
// ---------- 113 withdraw_1673:2 ----------
sh(113, (t, lt, d) => { K.utrecht('grey'); hide(U.uFlagF); U.uFlagD.position.y = 16; const p = lt * 1.4;
  U.uFr.slice(0, 18).forEach((m, i) => { const r = Math.floor(i / 3), k = i % 3 - 1, x = 12 + p - r * 1.6, z = k * 1.2; at(m, x, Math.abs(x - 12) < 8 ? .45 : 0, z, facing([1, 0])); pose(m, t + i, { walk: true }); if (m.userData.pike) X.act(m, t, 'pikeUp'); else X.act(m, t, 'shoulder'); if (x < 7.2) m.position.y = -80; });
  stand(U.uCiv.slice(0, 5), t, [[26, 9, [-.3, -1], 0, 'cheer'], [28, 9.6, [-.4, -1]], [30, 8.8, [-.4, -1], 0, 'cheer'], [24.4, 10.4, [-.2, -1]], [32, 10, [-.5, -1], 0, 'handsHips']]);
  ct('utrecht', lt, d, [34, 2.6, 11, 14, 3, 0], [35, 2.8, 12, 16, 3.4, 0], [46, 46]); overlay(c => cap(c, 'NOVEMBER 1673', 'THE FRENCH LEAVE UTRECHT', fade(lt, d) * clamp((lt - .4) / .4))); });
// ---------- 114 drain ----------
sh(114, (t, lt, d) => { K.polder('morning', { target: [40, 0, 40] }); p5(); U.plug.visible = true; const k = ease(clamp(lt / d)); U.flood(400, lerp(.5, .09, k)); U.mill.userData.speed = 2.6; U.cows.forEach(c => c.visible = false);
  ct('polder', lt, d, [70, 4, 70, 45, 9, 38], [64, 3.4, 66, 45, 9, 38], [44, 44]); overlay(c => cap(c, 'DECEMBER 1673', 'DRAINING THE POLDERS', fade(lt, d) * clamp((lt - .4) / .4))); });
// ---------- 115 not_restore ----------
sh(115, (t, lt, d) => { K.polder('grey', { target: [0, 0, 40] }); p5(); U.mudP.visible = true; U.cows.forEach(c => c.visible = false); at(U.oldPosts, 2, 0, 46, .3);
  stand([U.fam[0]], t, [[-4, 44, [1, .3], 0, 'lookDown']]); ct('polder', lt, d, [-10, 2.2, 52, 4, .6, 44], [-11, 2.0, 50.5, 4, .6, 44], [42, 40]); overlay(c => cap(c, 'WHAT THE WATER LEFT', 'MUD, RUINED CROPS, BROKEN FENCES', fade(lt, d) * clamp((lt - .4) / .4))); });
// ---------- 116 recover ----------
sh(116, (t, lt, d) => { K.polder('day', { target: [0, 0, 46] }); p5(); U.mudP.visible = true; U.cows.forEach(c => c.visible = false); at(U.newPosts, 2, 0, 46, 0);
  if (U.crowd[3].userData.torch) U.crowd[3].userData.torch.visible = false; stand([U.fam[0], U.crowd[3]], t, [[-6.6, 46.8, [0, -1], 0, 'chop'], [-3, 46.9, [0, -1], 0, 'dig']], { ap: { rate: 3.5 } }); stand([U.fam[1]], t, [[-9, 48.6, [1, -.2], 0, 'carry']]);
  ct('polder', lt, d, [-4, 1.8, 53, -5, 1, 46], [-5, 1.7, 52.5, -6, 1, 46], [42, 40]); });
// ---------- 117 recover:2 ----------
sh(117, (t, lt, d) => { const A = lt < 3.6; K.polder(A ? 'day' : 'golden', { target: [0, 0, 60] }); p5(); U.cows.forEach(c => c.visible = !A);
  if (A) { const x = -10 + lt * 1.2; at(U.pHorse, x + 3.4, 0, 64, 0); U.pHorse.userData.update(t, 1, 4); at(U.plough, x + .4, 0, 64, 0); stand([U.fam[0]], t, [[x - .9, 64, [1, 0], 0, 'push']], { p: { walk: true, speed: 4 } }); X.act(U.fam[0], t, 'push'); U.mudP.visible = true;
    ct('polder', lt, 3.6, [x + 1, 1.8, 71, x + 1, 1, 64], [x + 2, 1.8, 70.5, x + 2, 1, 64], [44, 42]); }
  else { stand(U.fam, t, [[-22, 38.4, [0, 1]], [-20.8, 38.8, [-.3, 1]], [-21.4, 39.6, [0, 1]], [-20, 39.8, [.2, 1]]]); X.act(U.fam[0], t, 'handsHips'); ct('polder', lt - 3.6, d - 3.6, [-18, 1.9, 46, -21, 1.5, 38], [-17, 2.0, 47, -21, 1.6, 38], [42, 42]); }
  overlay(c => cap(c, A ? 'STARTING AGAIN' : 'ANOTHER STAGE OF WORK', '', A ? fade(lt, 3.6) * clamp((lt - .4) / .4) : fade(lt - 3.6, d - 3.6))); });
// ---------- 118 centuries ----------
sh(118, (t, lt, d) => mapShot(c => { c.fillStyle = '#1a140e'; c.fillRect(0, 0, L.W, L.H); const y = L.H / 2, x0 = 220, x1 = L.W - 220, p = clamp(lt / 2.6); c.save(); c.strokeStyle = '#c9a24d'; c.lineWidth = 6; c.beginPath(); c.moveTo(x0, y); c.lineTo(lerp(x0, x1, p), y); c.stroke(); c.restore();
  [[1672, 'OLD WATER LINE'], [1815, 'NEW DUTCH WATER LINE'], [1880, 'DEFENCE LINE OF AMSTERDAM'], [2021, 'UNESCO']].forEach(([yr, s], i) => { const x = lerp(x0, x1, (yr - 1672) / (2021 - 1672)), a = clamp((p - (yr - 1672) / 349 * .92) * 8 + .01); c.save(); c.globalAlpha = a; c.fillStyle = '#f2c050'; c.beginPath(); c.arc(x, y, 14, 0, 7); c.fill(); c.restore(); M.label(c, String(yr), x, y - 40, 44, '#f2e8d2', a); D.tag(c, s, x, y + (i % 2 ? 110 : 70), 24, '#fff4e0', a); });
  D.title(c, 'CENTURIES OF WATER DEFENCE', '', clamp(lt / .5)); M.vignette(c, .5); }));
// ---------- 119 new_line ----------
sh(119, (t, lt, d) => { const A = lt < 4.6;
  if (A) { K.modern('day'); hide(U.visitors, U.bikes, U.sign); stand(U.nlSol, t, [[2, 30, [0, 1], 0, 'shoulder'], [-2, 30.4, [0, 1], 0, 'shoulder'], [0, 33, [0, 1]]]); const a = .4 + lt * .07; ct('modern', 0, 1, [Math.cos(a) * 70, 30, Math.sin(a) * 70, 0, 2, 0], [Math.cos(a) * 70, 30, Math.sin(a) * 70, 0, 2, 0], [44, 44]);
    overlay(c => cap(c, 'THE NEW DUTCH WATER LINE', 'FROM 1815 · FORTS, SLUICES, INUNDATION FIELDS', fade(lt, 4.6) * clamp((lt - .4) / .4))); }
  else mapShot(c => { const l2 = lt - 4.6, pr = D.view(5.1, 52.08, 1.3); D.base(c, pr, {}); D.line(c, pr, D.NEWLINE, 'rgba(90,170,110,.8)', 30, clamp(l2 / 2.4), { glow: 'rgba(120,220,140,.7)' }); for (let i = 0; i < D.NEWLINE.length; i++) { const a = clamp((l2 - .3 - i * .3) / .3); const [x, y] = pr(...D.NEWLINE[i]); c.save(); c.globalAlpha = a; c.fillStyle = '#f2e8d2'; c.strokeStyle = '#2a1a10'; c.lineWidth = 3; c.beginPath(); c.arc(x, y, 9, 0, 7); c.fill(); c.stroke(); c.restore(); }
    D.city(c, pr, 'Utrecht', {}); D.tag(c, 'FORTS', L.W - 300, L.H - 140, 30, '#fff4e0', clamp((l2 - 1) / .4)); D.title(c, 'NEW DUTCH WATER LINE', 'EAST OF UTRECHT', clamp(l2 / .4)); M.vignette(c, .5); }); });
// ---------- 120 amsterdam ----------
sh(120, (t, lt, d) => mapShot(c => { const pr = D.view(4.95, 52.25, 1.4); D.base(c, pr, {}); D.line(c, pr, D.NEWLINE, 'rgba(90,170,110,.8)', 24, 1);
  const [ax, ay] = D.P(pr, 'Amsterdam'), [ex, ey] = pr(4.9 + .27, 52.37); const R = Math.abs(ex - ax), p = clamp((lt - .3) / 2.2); c.save(); c.strokeStyle = 'rgba(230,120,60,.9)'; c.lineWidth = 14; c.shadowColor = 'rgba(255,140,60,.8)'; c.shadowBlur = 16; c.beginPath(); c.arc(ax, ay, R, -Math.PI / 2, -Math.PI / 2 + p * Math.PI * 2); c.stroke(); c.restore();
  D.city(c, pr, 'Amsterdam', {}); D.tag(c, 'DEFENCE LINE OF AMSTERDAM', ax, ay - R - 30, 28, '#ffd0a0', clamp((lt - 1) / .4)); D.tag(c, 'NEW DUTCH WATER LINE', L.W - 380, L.H - 140, 28, '#c0f0c8', clamp((lt - 2) / .4)); D.title(c, 'A MILITARY LANDSCAPE', '', clamp(lt / .5)); M.vignette(c, .5); }));
// ---------- 121 unesco ----------
sh(121, (t, lt, d) => { K.modern('day'); hide(U.nlSol); U.sign.position.y = 0; U.visitors.forEach((m, i) => { if (i < 3) { const z = 70 - ((lt * 3.5 + i * 6) % 40); at(m, 1.5 + i * 1.2, .95 * 0 + .62, z, facing([0, -1])); pose(m, t, { sit: true }); U.bikes[i].position.set(m.position.x, 0, z); U.bikes[i].rotation.y = Math.PI / 2; m.userData.rig.legs.forEach((l, k) => { l.hip.rotation.z = 1.2 + Math.sin(t * 6 + k * Math.PI) * .4; l.knee.rotation.z = -1.4 + Math.sin(t * 6 + k * Math.PI) * .3; }); m.userData.rig.arms.forEach(a => { a.sh.rotation.z = 1.1; a.el.rotation.z = .3; }); m.position.y = .05; }
    else { at(m, 4 + (i - 3) * 1.2, 0, 61 + (i % 2), facing([-.3, -1])); pose(m, t + i, {}); if (i === 4) X.act(m, t, 'point', { up: .3 }); } });
  ct('modern', lt, d, [14, 2.4, 70, 0, 3, 40], [12, 2.6, 72, 0, 3, 40], [44, 44]); overlay(c => cap(c, 'DUTCH WATER DEFENCE LINES', 'UNESCO WORLD HERITAGE', fade(lt, d) * clamp((lt - .4) / .4))); });
// ---------- 122 insight ----------
sh(122, (t, lt, d) => { const A = lt < 3.5; K.polder('golden', { target: [50, 0, 0] }); p5();
  if (A) { U.mill.userData.speed = 2; ct('polder', lt, 3.5, [62, 1.4, 60, 45, 10, 38], [60, 1.6, 56, 45, 10, 38], [44, 44]); }
  else { U.sl.userData.update(1); U.slCasc.visible = true; U.slCasc.scale.x = 1; ct('polder', lt - 3.5, d - 3.5, [70, 5, -12, 60, 1.6, -30], [68, 5, -14, 60, 1.6, -30], [42, 42]); }
  overlay(c => bigText(c, [A ? 'THE KNOWLEDGE THAT KEPT LAND DRY…' : '…COULD MAKE IT IMPASSABLE'], A ? fade(lt, 3.5) : fade(lt - 3.5, d - 3.5), { y: 150, size: 44 })); });
// ---------- 123 ingenious ----------
sh(123, (t, lt, d) => { K.front('golden', { target: [7850, 0, 0], fogD: .001 }); ct('front', lt, d, [-40, 30, 140, -150, 2, 0], [-60, 34, 150, -150, 2, 0], [44, 44]); overlay(c => bigText(c, ['AN INGENIOUS NATIONAL DEFENCE'], fade(lt, d) * clamp((lt - .4) / .4), { y: 150, size: 46 })); });
// ---------- 124 who_cost ----------
sh(124, (t, lt, d) => { K.polder('dusk', { target: [-25, 0, 40] }); p5(); U.plug.visible = false; U.flood(400, .5); U.cows.forEach(c => c.visible = false); stand([U.fam[0], U.fam[1]], t, [[-20, 42, [-.2, -1], 0, 'lookDown'], [-19, 42.5, [-.3, -1], 0, 'mourn']]);
  ct('polder', lt, d, [-17.4, 1.75, 38.6, -19.6, 1.6, 42], [-17.6, 1.7, 38.9, -19.6, 1.6, 42], [38, 34]); overlay(c => bigText(c, ['WHO WOULD ABSORB THE COST?'], fade(lt, d) * clamp((lt - .6) / .4), { y: 150, size: 44 })); });
// ---------- 125 winners_losers ----------
sh(125, (t, lt, d) => { K.town('golden', { target: [4155, 0, 0] }); stand(U.merch, t, [[150.6, -12, [1, .3], 0, 'point'], [150.2, -10.8, [1, -.4]], [149.2, -4, [1, 0]], [150.8, 6, [-.3, 1]], [149, 7, [.5, -1]], [151, -20, [0, 1]]]);
  U.qBoats.forEach((b, i) => { b.position.y = -1.45 + Math.sin(t * 1.2 + i) * .03; b.position.z = -40 + i * 40 + lt * .6; });
  ct('town', lt, d, [165, 5, -40, 158, 1, -5], [165, 5.2, -36, 158, 1, 0], [44, 44]); overlay(c => cap(c, 'THE CITIES', 'PROTECTED BEHIND THE WATER', fade(lt, d) * clamp((lt - .3) / .4))); });
// ---------- 126 winners_losers:2 ----------
sh(126, (t, lt, d) => { K.polder('morning', { target: [10, 0, 60] }); p5(); U.plug.visible = false; U.flood(400, .5); U.cows.forEach((c, i) => c.visible = i < 3); stand([U.crowd[3]], t, [[14, 60, [-.4, 1], 0, 'handsHips']]); U.crowd[3].userData.torch && (U.crowd[3].userData.torch.visible = false);
  ct('polder', lt, d, [12, 1.5, 66, 14, 1.4, 60], [11.4, 1.5, 65.6, 14, 1.4, 60], [40, 36]); overlay(c => cap(c, 'THE FARMERS', 'THEIR FIELDS UNDER WATER', fade(lt, d) * clamp((lt - .3) / .4))); });
// ---------- 127 winners_losers:3 ----------
sh(127, (t, lt, d) => { const A = lt < 2.8;
  if (A) { K.town('day', { target: [4000, 0, -40] }); stand(U.tSol.slice(0, 3), t, [[-25.6, -43.4, [0, -1]], [-24.4, -42.8, [-.3, -1], 0, 'carry'], [-26.8, -42.6, [.2, -1], 0, 'shoulder']]); stand([U.tFolk[1]], t, [[-25.6, -45.4, [0, 1], 0, 'mourn']]); ct('town', lt, 2.8, [-20, 2.2, -36, -25.6, 1.6, -44], [-20.5, 2.2, -36.5, -25.6, 1.6, -44], [42, 40]); }
  else { K.polder('grey', { target: [-20, 0, -30] }); p5(); const l2 = lt - 2.8, x = -14 - l2 * 1.1; const v = U.crowd[0]; stand([v], t, [[x, -30, [-1, 0], 3]], { p: { walk: true, speed: 4 } }); const r = v.userData.rig; r.arms.forEach(a => { a.sh.rotation.z = -.5; a.el.rotation.z = .9; }); r.arms[0].sh.rotation.x = -.3; r.arms[1].sh.rotation.x = .3; r.head.rotation.z = -.3; if (v.userData.torch) v.userData.torch.visible = false;
    stand(U.diggers.slice(4, 6), t, [[x - .2, -31.1, [-1, 0], 3], [x + .3, -28.9, [-1, 0], 3]], { p: { walk: true, speed: 4 } }); ct('polder', l2, d - 2.8, [x - 8, 4.8, -25, x, 4, -30], [x - 9, 4.8, -25.5, x - 1, 4, -30], [42, 40]); }
  overlay(c => cap(c, A ? 'THE TOWNS' : 'THE VILLAGERS', A ? 'HOUSING THE TROOPS' : 'PUNISHED FOR KEEPING LAND DRY', A ? fade(lt, 2.8) * clamp((lt - .3) / .4) : fade(lt - 2.8, d - 2.8))); });
// ---------- 128 winter_civilians ----------
sh(128, (t, lt, d) => { K.winter('smoke', { target: [7700, 0, 4040] }); U.bFire.forEach(f => f.visible = true); U.bSmoke.forEach((s, i) => { s.visible = true; s.userData.update(t + i, wp('winter', -322 + i * 16, 8, 28 + (i % 2) * 18)); });
  U.wCiv.forEach((m, i) => { const z = 54 + lt * 2.6 + (i % 3) * 1.2, x = -280 + i * 1.6; at(m, x, 1.4, z, facing([.1, 1])); pose(m, t + i, { walk: true, run: i % 2 === 0 }); }); light(0, 'winter', -310, 5, 30, 30, 0xff8030, 40);
  ct('winter', lt, d, [-268, 3.2, 80, -300, 4, 40], [-269, 3.2, 82, -300, 4, 40], [44, 44]); overlay(c => cap(c, 'WHEN WINTER OPENED A ROUTE', 'CIVILIANS FACED THE INVADERS AGAIN', fade(lt, d) * clamp((lt - .4) / .4))); });
// ---------- 129 preserve_rep ----------
sh(129, (t, lt, d) => { K.front('golden', { target: [7850, 0, 0], fogD: .0009 }); ct('front', lt, d, [-150, 20, 90, -150, 2, 0], [-150, 70, 160, -150, 0, 0], [44, 48]); overlay(c => bigText(c, ['THE REPUBLIC SURVIVED'], fade(lt, d) * clamp((lt - .8) / .4), { y: 150, size: 50 })); });
// ---------- 130 map_success ----------
sh(130, (t, lt, d) => mapShot(c => { const pr = D.view(4.95, 52.1, 1.2); D.base(c, pr, { sea: '#5a6a6a', land: '#d8c8a0', provFill: { Holland: '#e8d8a8' } }); c.save(); c.globalAlpha = .25; c.fillStyle = '#8a6a3a'; c.fillRect(0, 0, L.W, L.H); c.restore(); D.belt(c, pr, 1, { w: 40 });
  ['Muiden', 'Nieuwerbrug', 'Gouda', 'Schoonhoven', 'Gorinchem'].forEach(n => D.city(c, pr, n, { square: true, dot: '#f2c050', size: 20, dx: 80, dy: 8 }));
  const k = clamp((lt - 1.2) / .25), sc = lerp(2, 1, k); c.save(); c.translate(L.W - 420, L.H - 260); c.rotate(-.15); c.scale(sc, sc); c.globalAlpha = k * .85; c.strokeStyle = '#b01a10'; c.lineWidth = 8; c.strokeRect(-200, -55, 400, 110); c.fillStyle = '#b01a10'; c.font = '900 56px DejaVu Serif, serif'; c.textAlign = 'center'; c.fillText('DEFENDED', 0, 20); c.restore();
  D.title(c, "A COMMANDER'S MAP", '', clamp(lt / .5)); M.vignette(c, .55); }));
// ---------- 131 home_end ----------
sh(131, (t, lt, d) => { K.polder('golden', { target: [0, 0, -20] }); p5(); U.cows.forEach(c => c.visible = true); stand(U.fam, t, [[-1.2, -28.6, [0, 1], 3], [0, -28.4, [.1, 1], 3], [-.6, -28.2, [0, 1], 3], [.8, -28.3, [-.1, 1], 3]]); X.act(U.fam[0], t, 'handsHips');
  ct('polder', lt, d, [0, 4.4, -35.5, 0, 3.6, 0], [10, 30, -60, 0, 0, 30], [40, 46]); OV.fade = clamp((lt - d + 1.6) / 1.4); overlay(c => bigText(c, ['FOR THE PEOPLE WHO LIVED THERE, IT WAS HOME'], clamp((lt - 1.5) / .5) * (1 - clamp((lt - d + 2.2) / .5)), { y: L.H - 160, size: 38 })); });
