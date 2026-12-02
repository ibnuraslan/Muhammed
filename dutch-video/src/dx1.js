// ===================== DUTCH 1: the dike, the Disaster Year, the idea of the line (cues 0-31) =====================
import * as L from './lib3.js';
import * as M from './maps.js';
import * as X from './dutch.js';
import * as D from './dmaps.js';
import * as Z from './dsets.js';
import * as K from './dshot.js';
const { THREE, cam, U, V3, at, lerp, clamp, ease, show, overlay, OV, pose, facing, SETS } = L;
const { ct, wp, light, hide } = Z;
const { fade, cap, bigText, stand, column, walk, mapShot, pin } = K;
export const RANGE = { from: 0, to: 31 };
export const SHOTS = {};
const sh = (i, fn) => SHOTS[i] = (t, lt, d) => { fn(t, lt, d); Z.tick(t); };
export async function build() { Z.skies(); Z.polderSet(); Z.frontSet(); Z.townSet(); Z.hqSet(); Z.seaSet(); Z.winterSet();
  Z.ensign(U.spain[1], X.flagsDraw.spain); U.spFlagHeld = U.spain[1];
  U.wSnow = L.snowfall(5000, [90, 30, 90]); SETS.winter.add(U.wSnow); }
const foam = (set, x, y, z, t) => { const f = U.casc.userData.foam; f.visible = true; f.userData.update(t, wp(set, x, y, z)); };
// ---------- 0 dike_mob ----------
sh(0, (t, lt, d) => { const A = lt < 4.3;
  if (A) { K.polder('dusk', { target: [-3, 0, -30] }); const spots = U.crowd.map((m, i) => [-13 + i * 1.55 + Math.sin(i * 3) * .3, -30 + Math.sin(i * 1.7) * 1.1, [Math.sin(i) * .3, 1], 3]);
    stand(U.crowd, t, spots); U.crowd.forEach((m, i) => X.act(m, t + i * .4, m.userData.torch || m.userData.fork ? (i % 2 ? 'shake' : 'raise') : 'fist'));
    light(0, 'polder', -6, 5, -29, 14, 0xffa040, 14); light(1, 'polder', 4, 5, -30, 12, 0xffa040, 12);
    ct('polder', lt, 4.3, [-2.5, 1.4, -12, -3, 4.6, -30], [-2.5, 1.9, -17.5, -3, 4.8, -30], [42, 40]);
    overlay(c => cap(c, 'NEAR SCHOONHOVEN', 'HOLLAND · 1672', fade(lt, 4.3, .5))); }
  else { const l2 = lt - 4.3; K.polder('dusk', { target: [-135, 0, 0] }); const hx = -196 + 8 * 7.6;
    stand(U.crowd.slice(0, 7), t, [[hx + .9, .8, [-.15, -1], 1.6], [hx - 1.5, 3.2, [0, -1], 1.6], [hx + 2.6, 3.6, [-.4, -1], 1.6], [hx - .2, 4.6, [0, -1], 1.6], [hx + 4, 2.6, [-.6, -1], 1.6], [hx - 3.2, 4.4, [.2, -1], 1.6], [hx + 1.8, 5.0, [0, -1], 1.6]]);
    X.act(U.crowd[0], t, 'raise', { rate: 3 }); U.crowd.slice(1, 7).forEach((m, i) => X.act(m, t + i, m.userData.torch || m.userData.fork ? 'raise' : 'fist'));
    light(0, 'polder', hx + .8, 2.8, .3, 16, 0xffa040, 10); light(1, 'polder', hx - 1, 3, 4, 8, 0xffa040, 8);
    ct('polder', l2, d - 4.3, [hx + 7.5, 3.3, 5.2, hx - .5, 3, -1.5], [hx + 6.2, 3.2, 4.8, hx - .5, 3.1, -1.5], [44, 40]); } });
// ---------- 1 dike_cutters ----------
sh(1, (t, lt, d) => { K.polder('dusk', { target: [0, 0, -30] }); U.plug.scale.y = 1 - clamp(lt / d) * .08;
  stand(U.diggers.slice(0, 4), t, [[-3, -30.7, [0, 1], 3], [-1, -29.5, [0, -1], 3], [1.2, -30.6, [0, 1], 3], [3.2, -29.4, [0, -1], 3]], { act: 'dig', ap: { rate: 4 } });
  stand(U.diggers.slice(4), t, [[-6.5, -31, [-1, 0], 3, 'present'], [-6.5, -29, [-1, 0], 3, 'present']]);
  stand(U.officials, t, [[5.5, -29, [-1, -.2], 3, 'point'], [6.4, -30.8, [-1, .2], 3]]);
  stand(U.crowd.slice(0, 8), t, [[-9.5, -30.6, [1, 0], 3], [-10, -29.2, [1, 0], 3], [-11.4, -31.3, [1, 0], 3], [-11.8, -30, [1, 0], 3], [-12.6, -28.9, [1, 0], 3], [-13.2, -31, [1, 0], 3], [-14.2, -29.8, [1, 0], 3], [-15, -30.8, [1, 0], 3]]);
  U.crowd.slice(0, 8).forEach((m, i) => X.act(m, t + i, i % 2 ? 'fist' : (m.userData.torch || m.userData.fork ? 'shake' : 'fist')));
  light(0, 'polder', -11, 5, -30, 14, 0xffa040, 12);
  ct('polder', lt, d, [12, 5.2, -24, -2, 3.4, -30.5], [10.5, 4.8, -25.5, -2, 3.4, -30.5], [40, 38]); });
// ---------- 2 fields_beyond ----------
sh(2, (t, lt, d) => { K.polder('golden', { target: [0, 0, 40] }); const F = U.fam;
  stand(F, t, [[-8, 26, [1, .3]], [-6.4, 27.5, [-.6, -1]], [-5, 25.8, [-1, .2]], [-7.2, 28.6, [.4, -1]]]); X.act(F[0], t, 'carry'); X.act(F[1], t, 'carry'); U.cows.forEach((c, i) => { c.userData.head.rotation.z = -.35 - Math.max(0, Math.sin(t * .8 + i)) * .5; });
  ct('polder', lt, d, [6, 4.6, -31.5, 6, 4.2, -12], [0, 15, -24, 0, 1, 50], [40, 46]);
  overlay(c => cap(c, 'THE POLDER', 'FIELDS · PASTURE · HOMES', fade(lt, d, .4) * clamp((lt - .8) / .4))); });
// ---------- 3 water_enters ----------
sh(3, (t, lt, d) => { K.polder('grey', { target: [0, 0, 0] }); U.plug.visible = false; U.plug.position.y = -80; U.casc.visible = true; foam('polder', 0, .6, Z.DZ + 6, t);
  U.flood(8 + ease(clamp(lt / d)) * 85, .45); U.cows.forEach((c, i) => { c.userData.head.rotation.z = .1; });
  ct('polder', lt, d, [18, 6.5, -6, 0, 1.6, -29], [15, 6, -9, 0, 1.6, -29], [42, 40]); });
// ---------- 4 officials_map ----------
sh(4, (t, lt, d) => { K.hq(); stand([U.clerk, U.officers[0], U.officers[1]], t, [[-.7, -1.3, [0, 1]], [.6, -1.25, [0, 1], 0, 'point'], [2.2, -.1, [-1, 0]]]); U.officers[0].userData.rig.arms[1].sh.rotation.z = 1.0; U.officers[0].userData.rig.spine.rotation.z = -.3;
  X.act(U.clerk, t, 'lookDown'); X.act(U.officers[1], t, 'handsHips');
  ct('hq', lt, d, [-1.6, 2.3, 2.3, .2, .9, -.3], [-1.2, 2.1, 1.9, .2, .9, -.3], [40, 38]); });
// ---------- 5 barrier_map ----------
sh(5, (t, lt, d) => mapShot(c => { const pr = D.viewLerp([5.5, 52.1, 3.0], [5.1, 52.05, 2.0], ease(clamp(lt / d))); D.base(c, pr, { provFill: { Holland: '#ead89a' } });
  D.line(c, pr, [[6.6, 51.75], ...[D.CITY.Lobith, D.CITY.Arnhem, D.CITY.Utrecht]], '#c8241c', 12, clamp(lt / 1.6), { glow: 'rgba(255,60,30,.7)' });
  const [ux, uy] = D.P(pr, 'Utrecht'); if (lt > 1.4) D.arrow(c, [ux, uy], [ux - 90, uy], clamp((lt - 1.4) / .5), '#c8241c', 12);
  D.belt(c, pr, clamp((lt - 1.6) / 1.8)); const [hx, hy] = pr(4.42, 52.3); D.tag(c, 'HOLLAND', hx, hy, 46, '#fff4e0', clamp((lt - .3) / .5)); D.city(c, pr, 'Utrecht', { a: clamp(lt / .5) });
  D.title(c, 'A BARRIER FOR HOLLAND', 'BETWEEN THE INVADER AND THE HEARTLAND', clamp(lt / .5)); M.vignette(c, .5); }));
// ---------- 6 sacrifice ----------
sh(6, (t, lt, d) => { K.polder('day', { target: [0, 0, 30] }); U.plug.visible = false; U.casc.visible = true; U.flood(40 + ease(clamp(lt / d)) * 260, .5); const a = lt * .05;
  ct('polder', lt, d, [Math.sin(a) * 30, 170, 70, 0, 0, 30], [Math.sin(a + .2) * 30 + 10, 150, 66, 0, 0, 30], [46, 44]); });
// ---------- 7 scales ----------
sh(7, (t, lt, d) => { K.polder('golden', { target: [-22, 0, 36] }); const F = U.fam;
  stand(F, t, [[-20, 38, [.3, -1]], [-18.8, 38.6, [.2, -1]], [-19.4, 39.4, [.1, -1]], [-18, 39.6, [.4, -1]]]); X.act(F[1], t, 'mourn'); X.act(F[0], t, 'lookUp');
  ct('polder', lt, d, [-12, 1.7, 46.5, -20, 1.8, 34], [-13.5, 1.6, 44.5, -20, 1.8, 34], [42, 40]);
  overlay(c => { const a = fade(lt, d, .4), tilt = Math.sin(lt * 1.6) * .16 * clamp((lt - .6) / .6); const cx = L.W * .64, cy = 230; c.save(); c.globalAlpha = a; c.strokeStyle = '#f2e8d2'; c.fillStyle = '#f2e8d2'; c.lineWidth = 6;
    c.beginPath(); c.moveTo(cx, cy - 60); c.lineTo(cx, cy + 120); c.stroke(); c.fillRect(cx - 50, cy + 116, 100, 10); c.save(); c.translate(cx, cy - 60); c.rotate(tilt); c.beginPath(); c.moveTo(-330, 0); c.lineTo(330, 0); c.stroke();
    for (const s of [-1, 1]) { c.beginPath(); c.moveTo(s * 330, 0); c.lineTo(s * 330 - 60, 90); c.moveTo(s * 330, 0); c.lineTo(s * 330 + 60, 90); c.stroke(); c.save(); c.translate(s * 330, 90); c.rotate(-tilt); c.beginPath(); c.ellipse(0, 0, 80, 16, 0, 0, Math.PI); c.fill(); c.restore(); } c.restore(); c.restore();
    const x1 = cx - 330 * Math.cos(tilt), y1 = cy - 60 - 330 * Math.sin(tilt) + 160, x2 = cx + 330 * Math.cos(tilt), y2 = cy - 60 + 330 * Math.sin(tilt) + 160;
    D.tag(c, 'DESTRUCTION NOW', x1, y1, 32, '#fff4e0', a * clamp((lt - .8) / .4)); D.tag(c, 'THE INVADERS LATER', x2, y2, 32, '#fff4e0', a * clamp((lt - 2.6) / .4)); }); });
// ---------- 8 storm_clouds ----------
sh(8, (t, lt, d) => { K.polder('storm', { target: [40, 0, 40] }); U.plug.visible = false; U.flood(500, .5); U.mill.userData.speed = 3.5; U.cows.forEach(c => c.visible = false);
  ct('polder', lt, d, [80, 1.6, 95, 45, 9, 38], [72, 2.2, 88, 45, 12, 38], [44, 42], .02); overlay(c => K.rain(c, t, .35)); });
// ---------- 9 ice_road ----------
sh(9, (t, lt, d) => { K.winter('wnight', { target: [8000, 0, 4000] }); const p = 60 - lt * 1.4; column(U.wFr.slice(0, 18), t, p, 0, [-1, 0], 0, { cols: 3, sp: 1.3, rs: 1.6, y: .5 }); U.wFr.slice(0, 18).forEach((m, i) => { if (m.userData.torch) X.act(m, t, 'hold'); });
  light(0, 'winter', p - 2, 2.5, 0, 12, 0xffa040, 14); light(1, 'winter', p + 4, 2.5, 0, 10, 0xffa040, 12);
  U.wSnow.visible = true; U.wSnow.userData.update(t); U.wSnow.position.set(60, 0, 0);
  ct('winter', lt, d, [44, 1.3, 13, 58, 2, 0], [46, 1.4, 12, 56, 2.2, 0], [40, 40]); overlay(c => bigText(c, ['WINTER COULD TURN WATER', 'INTO A ROAD'], fade(lt, d) * clamp((lt - .6) / .4), { y: 180, size: 44 })); });
// ---------- 10 rampjaar_title ----------
sh(10, (t, lt, d) => { K.hq({ amb: .25, i: 10 }); ct('hq', lt, d, [0, 3.2, .6, 0, .9, 0], [0, 2.9, .5, 0, .9, 0], [40, 40]);
  overlay(c => { c.fillStyle = 'rgba(0,0,0,.35)'; c.fillRect(0, 0, L.W, L.H); M.newspaper(c, lt, ['RAMPJAAR'], ['THE DISASTER YEAR', 'ANNO 1672'], { paper: 'HOLLANDSE MERCURIUS', date: 'HAARLEM · MDCLXXII', scale: .62 }); }); });
// ---------- 11 enemies_map ----------
sh(11, (t, lt, d) => mapShot(c => { const pr = D.viewLerp([4.2, 51.0, 11], [4.8, 51.6, 9], ease(clamp(lt / d))); M.paper(c, { sea: '#2c3e4a' }); M.baseLand(c, pr, { land: '#b8a888' });
  const fill = (n, col, a = 1) => { const f = M.byName(n); if (!f) return; c.save(); c.globalAlpha = a; M.pathFeature(c, pr, f); c.fillStyle = col; c.fill(); c.restore(); };
  fill('Netherlands', '#f0a040'); fill('France', '#8a9cc8', clamp((lt - .2) / .4)); fill('United Kingdom', '#c88080', clamp((lt - 1.0) / .4)); D.poly(c, pr, D.ZUIDERZEE, '#2c3e4a');
  for (const [n, lon, lat, t0] of [['MÜNSTER', 7.63, 51.96, 2.4], ['COLOGNE', 6.96, 50.94, 3.1]]) { const [x, y] = pr(lon, lat), a = clamp((lt - t0) / .4); c.save(); c.globalAlpha = a * .75; c.fillStyle = '#8a5aa8'; c.beginPath(); c.arc(x, y, 46, 0, 7); c.fill(); c.restore(); D.tag(c, n, x + 30, y + 70, 26, '#fff4e0', a); }
  const tgt = pr(5.3, 52.2); [[pr(2.35, 48.86), .2, 'FRANCE'], [pr(-1.5, 52.2), 1.0, 'ENGLAND'], [pr(7.63, 51.96), 2.4, ''], [pr(6.96, 50.94), 3.1, '']].forEach(([a, t0, n]) => { D.arrow(c, a, [lerp(a[0], tgt[0], .82), lerp(a[1], tgt[1], .82)], clamp((lt - t0) / .7), '#c8241c', 12, { bend: 30 }); if (n) D.tag(c, n, a[0], a[1] + 60, 34, '#fff4e0', clamp((lt - t0) / .4)); });
  D.tag(c, 'DUTCH REPUBLIC', tgt[0] - 10, tgt[1] - 70, 30, '#ffe0a0', 1); D.title(c, '1672 · WAR ON EVERY SIDE', '', clamp(lt / .5)); M.vignette(c, .5); }));
// ---------- 12 sea_battle ----------
sh(12, (t, lt, d) => { K.sea(); U.seaM.userData.update(t); const sail = t * 2;
  U.dShips.forEach((s, i) => { at(s, -70 + i * 70 + sail, 0, -32 - i * 3, 0); s.rotation.z = Math.sin(t * .8 + i) * .02; s.rotation.x = Math.sin(t * .6 + i) * .015; });
  U.eShips.forEach((s, i) => { at(s, -40 + i * 80 - sail, 0, 58 + i * 4, Math.PI); s.rotation.z = Math.sin(t * .7 + i) * .02; });
  U.fShip.position.set(120 - sail, 0, 70); U.fShip.rotation.y = Math.PI;
  const shots = [[U.dShips[1], 2], [U.dShips[0], 5], [U.eShips[0], 8], [U.dShips[2], 3]]; U.seaSmoke.forEach((s, i) => { const [ship, g] = shots[i % 4]; const p = ship.userData.guns[(g + i * 3) % 11].clone(); ship.localToWorld(p); s.visible = true; s.userData.update(t + i * .7, p); });
  U.flash.forEach((f, i) => { const [ship, g] = shots[i % 4]; const p = ship.userData.guns[(g + i * 2) % 11].clone(); p.z += 1.5; ship.localToWorld(p); f.position.copy(p).sub(SETS.sea.position); const ph = (lt * 1.3 + i * .37) % 1; f.material.opacity = ph < .12 ? 1 - ph / .12 : 0; f.scale.setScalar(5 + ph * 8); });
  ct('sea', lt, d, [-30, 3, 14, 30, 8, -20], [10, 3.5, 16, 60, 8, -24], [44, 44], .015); overlay(c => cap(c, 'AT SEA', 'THE DUTCH FLEET HOLDS', fade(lt, d) * clamp((lt - .4) / .4))); });
// ---------- 13 sea_battle:2 ----------
sh(13, (t, lt, d) => { K.front('golden', { target: [8430, 0, 60] }); U.fw.position.y = -2; const prog = 0 - lt * 1.5;
  column(U.fr.slice(0, 18), t, 422 + prog, 57.5, [-1, 0], 0, { cols: 3, sp: 1.2, rs: 1.6, y: 1.4 }); U.fr.slice(0, 18).forEach((m, i) => { if (m.userData.pike) X.act(m, t, 'pikeUp'); });
  at(U.frRider, 420 + prog - 5, 1.4, 57, Math.PI); U.frRider.userData.update(t, 1, 5); X.act(U.frRiderMan, t, 'ride');
  U.frFire.forEach(f => f.visible = true); U.frSmoke.visible = true; U.frSmoke.userData.update(t, wp('front', 430, 9, 70));
  ct('front', lt, d, [407, 2.4, 63.5, 428, 3, 57], [406, 2.3, 63, 430, 3.4, 57], [44, 42]); });
// ---------- 14 invasion_map ----------
sh(14, (t, lt, d) => mapShot(c => { const pr = D.viewLerp([5.9, 52.15, 2.8], [5.6, 52.15, 2.4], ease(clamp(lt / d))); D.base(c, pr, {});
  D.line(c, pr, [[6.9, 51.62], D.CITY.Lobith, D.CITY.Arnhem, [5.6, 52.0], D.CITY.Utrecht], '#c8241c', 12, clamp(lt / 3.2), { glow: 'rgba(255,60,30,.7)' });
  D.line(c, pr, [[7.63, 51.96], [7.0, 52.15], D.CITY.Deventer, D.CITY.Zwolle], '#8a5aa8', 10, clamp((lt - .8) / 2.4), { glow: 'rgba(200,120,255,.6)' });
  ['Lobith', 'Arnhem', 'Deventer', 'Zwolle', 'Utrecht'].forEach((n, i) => D.city(c, pr, n, { a: clamp((lt - .3 - i * .5) / .3), size: 22, dot: '#ffb0a0' }));
  const [lx, ly] = D.P(pr, 'Lobith'); D.tag(c, 'RHINE CROSSING · 12 JUNE', lx + 40, ly + 60, 24, '#fff4e0', clamp((lt - .6) / .4));
  D.title(c, 'THE FRENCH INVASION', 'JUNE 1672', clamp(lt / .5)); M.vignette(c, .5); }));
// ---------- 15 invasion_map:2 ----------
sh(15, (t, lt, d) => mapShot(c => { const pr = D.view(5.55, 52.2, 2.5); const occ = (n, t0) => clamp((lt - t0) / .6) * .7; D.base(c, pr, { provFill: { Holland: '#e8d498' } });
  [['Gelderland', .4, 5.95, 52.05], ['Overijssel', 1.3, 6.45, 52.45], ['Utrecht', 2.2, 5.3, 52.12]].forEach(([n, t0, lo, la]) => { const a = occ(n, t0); c.save(); c.globalAlpha = a; D.poly(c, pr, D.PROV[n], '#5a6aa8'); c.restore(); c.save(); c.globalAlpha = a * .5; D.poly(c, pr, D.PROV[n], null, '#e8ecff', 3); c.restore(); const [x, y] = pr(lo, la); D.tag(c, n.toUpperCase(), x, y, 30, '#fff4e0', clamp((lt - t0) / .4)); });
  const [hx, hy] = pr(4.55, 52.2); D.tag(c, 'HOLLAND', hx, hy, 34, '#fff4e0', 1); D.title(c, 'UNDER OCCUPATION', 'SUMMER 1672', clamp(lt / .5)); M.vignette(c, .5); }));
// ---------- 16 wealth ----------
sh(16, (t, lt, d) => { K.town('golden', { target: [4155, 0, 0] }); const cx = 160;
  stand(U.merch, t, [[150.6, -12, [1, .3]], [150.2, -10.8, [1, -.4]], [149.2, 6, [1, 0]], [150.8, 20, [-.3, 1]], [149, 21, [.5, -1]], [151, -26, [0, 1]]], { act: 'handsHips' }); X.act(U.merch[0], t, 'point');
  U.tFolk.slice(0, 6).forEach((m, i) => { const z = -40 + ((t * 1.3 + i * 13) % 70); at(m, 148 + (i % 2) * 1.2, 0, z, facing([0, 1])); pose(m, t + i, { walk: true }); X.act(m, t, 'carryHigh'); });
  U.qBoats.forEach((b, i) => { b.position.y = -1.45 + Math.sin(t * 1.2 + i) * .03; });
  ct('town', lt, d, [149, 6.5, -64, 161, -.5, -22], [149, 6.5, -30, 161, -.5, 12], [46, 46]); overlay(c => cap(c, 'THE RICHEST REPUBLIC IN EUROPE', 'TRADE · SHIPPING · FINANCE', fade(lt, d) * clamp((lt - .6) / .4))); });
// ---------- 17 holland_cities ----------
sh(17, (t, lt, d) => mapShot(c => { const pr = D.viewLerp([4.75, 52.15, 1.6], [4.65, 52.15, 1.2], ease(clamp(lt / d))); D.base(c, pr, { provFill: { Holland: '#ecd89a' } });
  [['Amsterdam', 'FINANCE', 60], ['Haarlem', ''], ['Leiden', ''], ['The Hague', 'GOVERNMENT'], ['Delft', ''], ['Rotterdam', 'TRADE'], ['Gouda', ''], ['Dordrecht', '']].forEach(([n, s, dx], i) => { const a = clamp((lt - .3 - i * .35) / .3); D.city(c, pr, n, { a, size: 24, dx: dx || 0 }); if (s) { const [x, y] = D.P(pr, n); D.tag(c, s, x, y + 50, 20, '#ffe0a0', a * clamp((lt - 2.8) / .4)); } });
  D.title(c, 'HOLLAND', 'THE HEART OF THE REPUBLIC', clamp(lt / .5)); M.vignette(c, .5); }));
// ---------- 18 heartland ----------
sh(18, (t, lt, d) => { K.front('golden', { target: [8262, 0, 0], fogD: .0012 }); U.fw.position.y = -2;
  at(U.frRider, 262, 1.4, -2, Math.PI - .1); U.frRider.userData.update(t, 0); X.act(U.frRiderMan, t, 'ride'); X.act(U.frRiderMan, t, 'point'); U.frRiderMan.userData.rig.arms[1].sh.rotation.z = 1.6;
  stand([U.frOfficer, ...U.fr.slice(0, 5)], t, [[264, 1.5, [-1, 0]], [266, -1, [-1, 0]], [267, 2.5, [-1, .1]], [268.5, .5, [-1, 0]], [269, -2.5, [-1, 0]], [270.5, 1.5, [-1, 0]]], { y: 1.4 }); X.act(U.frOfficer, t, 'spyglass');
  ct('front', lt, d, [276, 3.6, 5, 200, 3, -6], [272, 3.4, 3, 200, 3, -6], [40, 36]); overlay(c => bigText(c, ['THE HEARTLAND'], fade(lt, d) * clamp((lt - .8) / .4), { y: 150, size: 46 })); });
// ---------- 19 reorganise ----------
sh(19, (t, lt, d) => { K.town('day', { target: [4000, 0, 20] }); const k = ease(clamp(lt / 2.2));
  U.tSol.forEach((m, i) => { const r = Math.floor(i / 8), cI = i % 8, tx = -10 + cI * 1.4, tz = 18 + r * 1.6, sx = tx + Math.sin(i * 2.3) * 4, sz = tz + 3 + Math.cos(i * 1.7) * 3; const x = lerp(sx, tx, k), z = lerp(sz, tz, k); at(m, x, 0, z, facing(k < 1 ? [tx - sx, tz - sz] : [0, -1])); pose(m, t + i, { walk: k < 1 }); if (m.userData.pike) X.act(m, t, 'pikeUp'); else if (k >= 1) X.act(m, t, 'shoulder'); });
  const sgt = U.merch[0]; hide(U.merch); at(U.tSol[15], 2, 0, 14.5, facing([0, 1])); pose(U.tSol[15], t, {}); X.act(U.tSol[15], t, 'point', { up: .2 });
  ct('town', lt, d, [12, 2.0, 9, -2, 1.6, 19], [10, 2.2, 7.5, -2, 1.6, 19], [42, 40]); });
// ---------- 20 landscape ----------
sh(20, (t, lt, d) => { K.polder('golden', { target: [0, 0, 40], fogD: .0011 }); ct('polder', lt, d, [-120, 55, 190, 10, 0, 20], [-60, 50, 200, 40, 0, 20], [46, 46]); });
// ---------- 21 polder_wide ----------
sh(21, (t, lt, d) => { K.polder('day', { target: [55, 0, 50] }); ct('polder', lt, d, [62.6, 1.1, 104, 48, 8, 38], [62.6, 1.1, 92, 46, 9, 36], [44, 44]); });
// ---------- 22 dike_channel ----------
sh(22, (t, lt, d) => { K.polder('day', { target: [60, 0, -20] }); ct('polder', lt, d, [84, 8, 4, 52, 1.5, -32], [80, 7.5, 0, 52, 1.5, -32], [44, 42]);
  overlay(c => { const a = fade(lt, d, .3); K.pin(c, 'polder', [40, 1.8, -50], 'RIVER', a * clamp((lt - .2) / .3)); K.pin(c, 'polder', [44, 3, -30], 'DIKE', a * clamp((lt - .8) / .3), { up: 70 }); K.pin(c, 'polder', [60, .3, -14], 'DRAINAGE CHANNEL', a * clamp((lt - 1.6) / .3), { up: 60 }); }); });
// ---------- 23 dike_channel:2 ----------
sh(23, (t, lt, d) => mapShot(c => { D.section(c, lt, d, 'drain', { labels: c => { D.tag(c, 'MILLS PUMP WATER UP AND OUT', L.W / 2 + 260, 200, 34, '#fff4e0', clamp((lt - 1) / .4)); D.tag(c, 'FARMLAND BELOW THE RIVER', L.W - 420, 880, 30, '#ffe0a0', clamp((lt - 2.5) / .4)); } }); D.title(c, 'MANAGED WATER', 'HOW A POLDER STAYS DRY', clamp(lt / .5)); }));
// ---------- 24 reverse ----------
sh(24, (t, lt, d) => mapShot(c => { D.section(c, lt, d, 'flood', {}); D.tag(c, 'REVERSED', L.W / 2, 200, 54, '#9ad0f0', clamp(lt / .3)); }));
// ---------- 25 sluice_open ----------
sh(25, (t, lt, d) => { const A = lt < 3.4; K.polder('day', { target: [60, 0, -30] }); const open = clamp((lt - .4) / 3.5); U.sl.userData.update(open, t);
  if (open > .15) { U.slCasc.visible = true; U.slCasc.scale.x = clamp((open - .15) * 3); const f = U.casc.userData.foam; f.visible = true; f.userData.update(t, wp('polder', 60, .6, Z.DZ + 2.4)); }
  stand(U.diggers.slice(0, 2), t, [[63.4, -35.6, [-1, 0], 3, 'pole'], [57.2, -34.2, [0, 1], 3]]); X.act(U.diggers[1], t, 'point', { up: -.3 }); stand([U.officials[0]], t, [[56.6, -26, [.3, -1], 3.05]]);
  stand(U.diggers.slice(2, 4), t, [[64.6, -27, [-1, -.2], 3.05], [55.4, -27.5, [1, -.2], 3.05]]);
  if (A) ct('polder', lt, 3.4, [67, 5.2, -31.5, 61.5, 4.6, -35.5], [66.4, 5.4, -30.6, 61.5, 4.5, -35.5], [42, 42]);
  else ct('polder', lt - 3.4, d - 3.4, [72, 5, -10, 60, 1.6, -30], [70, 4.5, -13, 60, 1.6, -30], [44, 42]);
  overlay(c => { if (!A) cap(c, 'OPENING THE SLUICES', 'LETTING THE RIVER IN', fade(lt - 3.4, d - 3.4)); }); });
// ---------- 26 not_entire ----------
sh(26, (t, lt, d) => mapShot(c => { const pr = D.view(5.4, 52.25, 3.0); D.base(c, pr, {}); const nl = M.byName('Netherlands');
  const a1 = clamp(lt / .4) * (1 - clamp((lt - 1.6) / .4)); if (a1 > 0) { c.save(); c.globalAlpha = a1 * .55; M.pathFeature(c, pr, nl); c.fillStyle = '#4a90c8'; c.fill(); c.restore(); }
  if (lt > .9 && lt < 2.1) { const k = clamp((lt - .9) / .3) * (1 - clamp((lt - 1.7) / .4)); c.save(); c.globalAlpha = k; c.strokeStyle = '#c8241c'; c.lineWidth = 22; const [x, y] = pr(5.4, 52.25); c.beginPath(); c.moveTo(x - 200, y - 200); c.lineTo(x + 200, y + 200); c.moveTo(x + 200, y - 200); c.lineTo(x - 200, y + 200); c.stroke(); c.restore(); }
  D.belt(c, pr, clamp((lt - 1.9) / 1.4), { w: 26 }); D.title(c, 'NOT THE WHOLE COUNTRY', 'ONLY A CHOSEN BELT', clamp(lt / .5)); M.vignette(c, .5); }));
// ---------- 27 belt_map ----------
sh(27, (t, lt, d) => mapShot(c => { const pr = D.viewLerp([4.95, 52.08, 1.35], [4.9, 52.08, 1.15], ease(clamp(lt / d))); D.base(c, pr, { provFill: { Holland: '#ead89a' } });
  D.belt(c, pr, clamp((lt - .2) / 3.2), { w: 40 }); [['Muiden', 2.4], ['Nieuwerbrug', 3.1], ['Gouda', 3.8], ['Schoonhoven', 4.5], ['Gorinchem', 5.2]].forEach(([n, t0]) => D.city(c, pr, n, { a: clamp((lt - t0) / .3), square: true, dot: '#f2c050', size: 22, dx: n === 'Gouda' ? -70 : 70, dy: 8 }));
  const [ux, uy] = D.P(pr, 'Utrecht'); D.city(c, pr, 'Utrecht', { a: 1, dot: '#9aa8d8', size: 22 }); D.arrow(c, [ux + 10, uy], [ux - 130, uy + 5], clamp((lt - 5.8) / .6), '#c8241c', 12);
  D.tag(c, 'DEFENDED POSTS', L.W - 330, L.H - 140, 30, '#f2c050', clamp((lt - 2.6) / .4)); D.title(c, 'THE WATER LINE', 'FLOODED LAND + DEFENDED ROUTES', clamp(lt / .5)); M.vignette(c, .5); }));
// ---------- 28 waterline_title ----------
sh(28, (t, lt, d) => { K.front('day', { target: [7900, 0, 0], fogD: .0012 }); ct('front', lt, d, [40, 60, 110, -150, 0, 0], [20, 52, 100, -150, 0, 0], [44, 44]);
  overlay(c => bigText(c, ['THE OLD DUTCH WATER LINE'], fade(lt, d, .4), { y: L.H - 200, size: 58 })); });
// ---------- 29 spain_older ----------
sh(29, (t, lt, d) => { K.front('grey', { target: [7980, 0, -60] });
  U.spain.forEach((m, i) => { const x = -20 + lt * .7 + (i % 4) * 1.6 + Math.sin(i) * .4, z = -60 + Math.floor(i / 4) * 1.8 + (i % 2) * .5; at(m, x, -.55, z, facing([1, .1])); pose(m, t + i, { walk: true, speed: 4, amp: .5 }); X.act(m, t + i, m.userData.pike && m !== U.spFlagHeld ? 'pikeUp' : 'wade'); }); X.act(U.spFlagHeld, t, 'hold');
  U.splash.visible = true; U.splash.userData.update(t, wp('front', -16 + lt * .7, .6, -59)); ct('front', lt, d, [-8, 1.6, -50, -16, 1.2, -60], [-7, 1.7, -51.5, -15, 1.2, -60], [40, 40]);
  overlay(c => cap(c, 'LEIDEN · 1574', 'FLOODWATER AGAINST THE SPANISH ARMY', fade(lt, d) * clamp((lt - .3) / .4))); });
// ---------- 30 spain_older:2 ----------
sh(30, (t, lt, d) => { K.front('morning', { target: [7960, 0, -30] }); const bx = -10 - lt * 1.1;
  at(U.rowboat, bx, .1, -30, Math.PI); at(U.supply, bx + 10, .1, -24, Math.PI); U.rowboat.rotation.z = Math.sin(t * 1.5) * .02; U.supply.rotation.z = Math.sin(t * 1.3 + 1) * .02;
  const dk = b => b.position.y + b.userData.deck + .02; stand(U.beggars.slice(0, 3), t, [[bx - 1.6, -30, [-1, 0], dk(U.rowboat), 'present'], [bx + .4, -29.6, [-1, 0], dk(U.rowboat)], [bx + 1.6, -30.4, [-1, 0], dk(U.rowboat), 'present']]);
  stand(U.beggars.slice(3, 6), t, [[bx + 8, -24, [-1, 0], dk(U.supply), 'present'], [bx + 10, -23.6, [-1, 0], dk(U.supply)], [bx + 12, -24.4, [-1, 0], dk(U.supply), 'present']]); X.act(U.beggars[1], t, 'point'); hide(U.beggars.slice(6));
  ct('front', lt, d, [bx + 6, 2.2, -42, bx - 6, 1.6, -27], [bx + 3, 2.4, -41, bx - 9, 1.8, -27], [42, 40]); overlay(c => cap(c, 'THE RELIEF OF LEIDEN', 'BOATS OVER FLOODED FIELDS', fade(lt, d) * clamp((lt - .3) / .4))); });
// ---------- 31 front_race ----------
sh(31, (t, lt, d) => mapShot(c => { const pr = D.view(4.95, 52.1, 1.35); D.base(c, pr, { provFill: { Holland: '#ead89a' } }); D.belt(c, pr, clamp(lt / (d * .8)), { w: 38 });
  const [ux, uy] = D.P(pr, 'Utrecht'), p = clamp(lt / (d * .9)); D.city(c, pr, 'Utrecht', { dot: '#9aa8d8', size: 22 }); D.arrow(c, [ux, uy + 30], [ux - 200, uy + 20], p * .75, '#c8241c', 16); D.arrow(c, [ux - 20, uy - 40], [ux - 190, uy - 150], p * .7, '#c8241c', 12);
  c.save(); c.translate(L.W - 170, 230); D.ICON.time(c); c.restore(); c.save(); c.strokeStyle = '#c8241c'; c.lineWidth = 8; c.beginPath(); c.arc(L.W - 170, 230, 70, -Math.PI / 2, -Math.PI / 2 + p * Math.PI * 2); c.stroke(); c.restore();
  D.title(c, 'A RACE AGAINST TIME', 'FLOOD THE LINE BEFORE THE FRENCH ARRIVE', clamp(lt / .5)); M.vignette(c, .5); }));
