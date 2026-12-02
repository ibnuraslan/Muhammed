// ===================== DUTCH 4: winter, the ice, Luxembourg's attack (cues 90-109) =====================
import * as L from './lib3.js';
import * as M from './maps.js';
import * as X from './dutch.js';
import * as D from './dmaps.js';
import * as Z from './dsets.js';
import * as K from './dshot.js';
const { THREE, cam, U, V3, at, lerp, clamp, ease, overlay, OV, pose, facing, SETS, mesh, mat } = L;
const { ct, wp, light, hide } = Z;
const { fade, cap, bigText, stand, column, walk, mapShot, pin } = K;
export const RANGE = { from: 90, to: 109 };
export const SHOTS = {};
const sh = (i, fn) => SHOTS[i] = (t, lt, d) => { fn(t, lt, d); Z.tick(t); };
export async function build() { Z.skies(); Z.winterSet(); Z.hqSet();
  U.wSnow = L.snowfall(6000, [90, 30, 90]); U.wSnow.material.size = .16; SETS.winter.add(U.wSnow); U.lux.children.forEach(c => { if (c.material && c.material.color && c.material.color.getHex() === 0x2a1e16) c.material.color.set(0xd8d0c4); });
  U.hut = new THREE.Group(); mesh(new THREE.BoxGeometry(1.6, 2, 1.4), X.toon(0x6a5040), [0, 1, 0], [0, 0, 0], U.hut); const r = new THREE.Shape(); r.moveTo(-1, 0); r.lineTo(0, .8); r.lineTo(1, 0); r.closePath(); mesh(new THREE.ExtrudeGeometry(r, { depth: 1.8, bevelEnabled: false }), X.toon(0xeef2f6), [0, 2, -.9], [0, 0, 0], U.hut); mesh(new THREE.BoxGeometry(.05, 1.5, .8), X.toon(0x1a1410), [.81, .75, 0], [0, 0, 0], U.hut); SETS.winter.add(U.hut);
  U.lostAxe = new THREE.Group(); mesh(new THREE.CylinderGeometry(.02, .02, .85, 6), X.toon(0x9a7a4a), [0, .3, 0], [0, 0, .5], U.lostAxe); mesh(new THREE.BoxGeometry(.04, .16, .2), X.toon(0x5a5a5e), [-.2, .64, 0], [0, 0, .5], U.lostAxe); SETS.winter.add(U.lostAxe);
  U.sw = L.snowfall(3000, [60, 25, 60]); SETS.winter.add(U.sw); }
const snow = (t, x, z, k = 1) => { U.wSnow.visible = false; overlay(c => K.snow2d(c, t, .85 * k, Math.round(320 * k))); };
const gy = x => Math.max(.5, Math.min(1.4, (x - 150) / 12 * 1.4));   // ground height from the ice up onto the Woerden plateau
const ws = () => { U.hut.position.y = -80; U.lostAxe.position.y = -80; };
// ---------- 90 cold ----------
sh(90, (t, lt, d) => { K.winter('grey', { ice: false, target: [7980, 0, 4040] }); ws(); snow(t, -20, 40); stand([U.wDu[0]], t, [[-20, 40.4, [.3, -1], 1.6, 'pikeUp']]);
  ct('winter', lt, d, [-14, 2.2, 32, -20, 2, 40], [-15, 2.0, 33, -20, 2, 40], [40, 38]); });
// ---------- 91 freezing ----------
sh(91, (t, lt, d) => { K.winter('winter', { target: [7980, 0, 4000] }); ws(); U.iceDark.visible = true; U.iceM.transparent = true; U.iceM.opacity = ease(clamp(lt / d)); snow(t, -20, 0, .5);
  ct('winter', lt, d, [-20, 1.6, 6, -26, .4, -6], [-20, 1.4, 5, -26, .4, -6], [44, 40]); });
// ---------- 92 rijnland_order ----------
sh(92, (t, lt, d) => { K.hq({ amb: .25, i: 10 }); ct('hq', lt, d, [0, 3.2, .6, 0, .9, 0], [0, 3.0, .5, 0, .9, 0], [40, 40]);
  overlay(c => { c.fillStyle = 'rgba(0,0,0,.45)'; c.fillRect(0, 0, L.W, L.H); M.documentPage(c, lt, [['RIJNLAND WATER BOARD', 40, true], ['NOVEMBER 1672', 30], ['', 20], ['ORDERED: LIST THE MEN AND', 30], ['THE TOOLS NEEDED TO BREAK', 30], ['OPEN THE FROZEN WATERWAYS', 30]], { cps: 110, w: 980, h: 560 }); }); });
// ---------- 93 rijnland_order:2 ----------
sh(93, (t, lt, d) => { const A = lt < 3.9;
  if (A) { K.hq(); stand([U.clerk, U.officers[0]], t, [[-.4, -1.3, [0, 1]], [1.0, -1.5, [-.5, 1], 0, 'point']]); L.pose(U.clerk, t, { write: true }); X.act(U.clerk, t, 'lookDown');
    ct('hq', lt, 3.9, [-1.6, 2.0, 1.6, .2, 1.3, -1.3], [-1.4, 1.95, 1.4, .2, 1.3, -1.3], [40, 38]); overlay(c => cap(c, 'MEN AND EQUIPMENT', 'COUNTED FOR THE ICE', fade(lt, 3.9) * clamp((lt - .4) / .4))); }
  else { const l2 = lt - 3.9; K.winter('winter', { target: [8000, 0, 4040] }); ws(); snow(t, 0, 40, .4);
    stand(U.wWork, t, U.wWork.map((m, i) => [-8 + i * 1.5, 38.4, [0, 1], 1.6])); stand([U.wOff], t, [[-8 + Math.min(9, l2 * 2.6) * 1.5, 40.6, [0, -1], 1.6, 'point']]); U.wWork.forEach(m => { if (m.userData.axe) m.userData.axe.rotation.set(0, 0, 0); });
    ct('winter', l2, d - 3.9, [-4, 3.6, 48, 2, 2.2, 39], [-2, 3.4, 47, 4, 2.2, 39], [44, 42]); } });
// ---------- 94 ice_work ----------
sh(94, (t, lt, d) => { K.winter('winter', { target: [7980, 0, 4010] }); ws(); const H = [[-22, 10], [-18, 12], [-14, 9.5]]; H.forEach(([x, z], i) => { U.holes[i].position.set(x, .53, z); U.holes[i].scale.setScalar(.9 + i * .2); });
  stand(U.wWork.slice(0, 5), t, [[-23.6, 10.2, [1, 0], .5, 'chop'], [-20.6, 10.4, [-1, .2], .5, 'chop'], [-18, 14.4, [0, -1], .5, 'chop'], [-14, 11.4, [0, -1], .5, 'chop'], [-12.4, 9.4, [-1, 0], .5, 'chop']], { ap: { rate: 4 } });
  stand(U.wDu.slice(0, 2), t, [[-26, 14, [.6, -1], .5, 'pikeUp'], [-10, 15, [-.6, -1], .5, 'shoulder']]); U.floes.slice(0, 6).forEach((f, i) => f.position.set(-22 + (i % 3) * 3.6 + .5, .56, 10.5 + Math.floor(i / 3) * .9));
  ct('winter', lt, d, [-17, 2.6, 20, -18, 1, 10.5], [-18.5, 2.4, 19.5, -18, 1, 10.5], [42, 40]); overlay(c => cap(c, 'BREAKING THE ICE', 'WINTER WORK ON THE WATER LINE', fade(lt, d) * clamp((lt - .4) / .4))); });
// ---------- 95 labourers ----------
sh(95, (t, lt, d) => { K.winter('winter', { target: [7960, 0, 4000] }); ws(); U.channel.visible = true;
  stand(U.wWork, t, U.wWork.map((m, i) => [-41.9 - (i % 2) * .1 + (i % 2 ? 3.8 : 0), -40 + i * 8, [i % 2 ? -1 : 1, 0], .5, 'chop']), { ap: { rate: 3.6 } }); U.floes.forEach((f, i) => f.position.set(-40 + Math.sin(i) * .7, .56, -60 + i * 6));
  ct('winter', lt, d, [-36, 3, -64, -40, .6, 30], [-35, 3, -58, -40, .6, 36], [34, 34]); overlay(c => cap(c, 'LABOUR · TOOLS · ORGANISATION', 'REPEATED, MILE AFTER MILE', fade(lt, d) * clamp((lt - .5) / .4))); });
// ---------- 96 unattended ----------
sh(96, (t, lt, d) => { K.winter('grey', { target: [8060, 0, 3990] }); ws(); at(U.hut, 62, .5, -10, .4); at(U.lostAxe, 58, .5, -6, 1); snow(t, 60, -8, .8);
  ct('winter', lt, d, [48, 1.6, 4, 62, 1.4, -10], [50, 1.7, 2, 64, 1.4, -10], [42, 40]); overlay(c => bigText(c, ['THE ICE THICKENS WHEN NO ONE BREAKS IT'], fade(lt, d) * clamp((lt - 1) / .4), { y: 150, size: 40 })); });
// ---------- 97 preserve ----------
sh(97, (t, lt, d) => { K.winter('winter', { target: [7960, 0, 4000] }); ws(); U.channel.visible = true; U.floes.forEach((f, i) => f.position.set(-40 + Math.sin(i * 2) * .8, .56, -24 + i * 2.6 + Math.sin(t * .5 + i) * .2));
  stand(U.wWork.slice(0, 4), t, [[-42.4, -6, [1, 0], .5, 'pole'], [-37.6, -2, [-1, 0], .5, 'chop'], [-42.4, 4, [1, .2], .5, 'chop'], [-37.6, 8, [-1, 0], .5, 'pole']]);
  ct('winter', lt, d, [-33, 2.6, -14, -40, .6, 2], [-34, 2.4, -12, -40, .6, 4], [42, 40]); overlay(c => cap(c, 'KEEPING THE WATER OPEN', 'SO NO ARMY COULD WALK ACROSS', fade(lt, d) * clamp((lt - .6) / .4))); });
// ---------- 98 change_sides ----------
sh(98, (t, lt, d) => { K.winter('winter', { target: [7990, 0, 3990] }); ws(); U.skaters.forEach((m, i) => { const x = -30 + ((lt * 4.2 + i * 7) % 50), z = -12 + i * 1.8 + Math.sin(t + i) * .6; at(m, x, .5, z, facing([1, .05 * Math.cos(t + i)])); pose(m, t + i, {}); X.act(m, t + i * 1.3, 'skate'); });
  stand([U.wFr[0]], t, [[22, -20, [-1, .3], .5, 'pikeLevel']]); ct('winter', lt, d, [-6, 1.6, 4, 4, 1, -14], [-4, 1.6, 4.5, 8, 1, -16], [42, 42]);
  overlay(c => bigText(c, ['IF THE ICE HELD, IT WAS A ROAD'], fade(lt, d) * clamp((lt - .8) / .4), { y: 150, size: 42 })); });
// ---------- 99 luxembourg ----------
sh(99, (t, lt, d) => { K.winter('wnight', { target: [8190, 0, 4000] }); ws(); snow(t, 185, 0, .6);
  at(U.lux, 181.5, 1.4, 6.5, Math.PI * .85); U.lux.userData.update(t, 0); X.act(U.luxMan, t, 'ride'); X.act(U.luxMan, t, 'point'); U.luxMan.userData.rig.arms[1].sh.rotation.z = 1.7;
  stand(U.wFr.slice(0, 15), t, U.wFr.slice(0, 15).map((m, i) => [174 + Math.floor(i / 3) * 1.6, -6 + (i % 3) * 1.3 + (i > 8 ? 9 : 0), [-1, 0], 1.4])); U.wFr.slice(0, 15).forEach(m => { if (m.userData.torch) X.act(m, t, 'hold'); else if (m.userData.pike) X.act(m, t, 'pikeUp'); });
  light(0, 'winter', 176, 3, -3, 14, 0xffa040, 14); light(1, 'winter', 182, 3, 5, 12, 0xffa040, 12);
  ct('winter', lt, d, [170, 2.8, 14, 184, 2.4, 2], [171, 2.8, 13, 184, 2.6, 2], [46, 44]); light(2, 'winter', 179, 3.5, 8, 10, 0xffb060, 10); overlay(c => cap(c, 'THE DUKE OF LUXEMBOURG', 'WOERDEN · 27 DECEMBER 1672', fade(lt, d) * clamp((lt - .4) / .4))); });
// ---------- 100 woerden_out ----------
sh(100, (t, lt, d) => { K.winter('wnight', { target: [8160, 0, 4000] }); ws(); snow(t, 160, 0, .6); const p = lt * 1.4;
  U.wFr.slice(0, 24).forEach((m, i) => { const r = Math.floor(i / 3), k = i % 3 - 1, x = 168 - p + r * 1.6, z = k * 1.3; at(m, x, gy(x), z, facing([-1, 0])); pose(m, t + i * .3, { walk: true }); if (m.userData.torch) X.act(m, t, 'hold'); else if (m.userData.pike) X.act(m, t, 'pikeUp'); });
  light(0, 'winter', 165 - p, 3, 0, 14, 0xffa040, 14); light(1, 'winter', 175 - p, 3, 0, 12, 0xffa040, 14);
  ct('winter', lt, d, [150, 2.2, 12, 164, 1.6, 0], [151, 2.3, 11, 162, 1.6, 0], [44, 42]); overlay(c => cap(c, 'OUT ONTO THE ICE', 'FROM OCCUPIED WOERDEN', fade(lt, d) * clamp((lt - .4) / .4))); });
// ---------- 101 months_obstructed ----------
sh(101, (t, lt, d) => mapShot(c => { const pr = D.view(4.85, 52.07, .55); D.base(c, pr, { provFill: { Holland: '#ead89a' } }); const k = clamp(lt / 2);
  D.line(c, pr, D.LINE, `rgba(${lerp(90, 225, k)},${lerp(160, 240, k)},${lerp(215, 250, k)},.85)`, 40, 1); ['Woerden', 'Bodegraven', 'Zwammerdam'].forEach(n => D.city(c, pr, n, { size: 24, dot: n === 'Woerden' ? '#9aa8d8' : '#f2e8d2', dx: { Woerden: 80, Bodegraven: -80, Zwammerdam: -70 }[n], dy: n === 'Zwammerdam' ? -30 : 8 }));
  D.tag(c, k < .5 ? 'JUNE – NOVEMBER: WATER' : 'DECEMBER: ICE', L.W / 2, L.H - 120, 44, k < .5 ? '#9ad0f0' : '#ffffff', 1); D.title(c, 'MONTHS OF OBSTRUCTION', '', clamp(lt / .5)); M.vignette(c, .5); }));
// ---------- 102 crossing ----------
sh(102, (t, lt, d) => { K.winter('wnight', { target: [8080, 0, 4000] }); ws(); snow(t, 80, 0, .7); const p = lt * 1.5;
  column(U.wFr.slice(0, 24), t, 92 - p, 0, [-1, 0], 0, { cols: 4, sp: 1.3, rs: 1.6, y: .5 }); U.wFr.slice(0, 24).forEach(m => { if (m.userData.torch) X.act(m, t, 'hold'); else if (m.userData.pike) X.act(m, t, 'pikeUp'); }); at(U.wEns, 93.5 - p, .5, 3, facing([-1, 0])); pose(U.wEns, t, { walk: true }); X.act(U.wEns, t, 'hold');
  light(0, 'winter', 90 - p, 3, 0, 14, 0xffa040, 14); light(1, 'winter', 96 - p, 3, 0, 12, 0xffa040, 14);
  ct('winter', lt, d, [80 - p, 1.2, 8, 92 - p, 1.8, 0], [78 - p, 1.3, 7, 90 - p, 1.8, 0], [42, 42]); });
// ---------- 103 thaw ----------
sh(103, (t, lt, d) => { K.winter('grey', { thaw: true, target: [8060, 0, 4000] }); ws(); const k = ease(clamp(lt / d)); U.crack.position.set(60, .53, 0); U.crack.scale.set(.1 + k * 30, 1 + k * .5, 1); U.crack.rotation.z = .3;
  U.wFr.slice(0, 6).forEach((m, i) => { at(m, 64 + i * 1.6, .5, -3 + (i % 2) * 1.4, facing([-1, 0])); pose(m, t + i, {}); X.act(m, t, i % 2 ? 'lookDown' : 'shoulder'); });
  ct('winter', lt, d, [58, 2.4, 8, 64, .6, -1], [57, 2.2, 7, 63, .6, -1], [42, 40], k > .4 ? .008 : 0); overlay(c => { K.rain(c, t, .28, 160); cap(c, 'A THAW BEGINS', 'THE ICE TURNS UNSAFE', fade(lt, d) * clamp((lt - .4) / .4)); }); });
// ---------- 104 trapped ----------
sh(104, (t, lt, d) => { K.winter('grey', { thaw: true, target: [7980, 0, 4020] }); ws(); U.channel.visible = true; U.channel.position.set(30, .53, 0); U.channel.rotation.z = Math.PI / 2 * 0;
  column(U.wFr.slice(0, 18), t, -10, 0, [-1, 0], 0, { cols: 3, sp: 1.4, rs: 1.7, y: .5, walk: false }); U.wFr.slice(0, 18).forEach(m => { if (m.userData.pike) X.act(m, t, 'pikeUp'); });
  stand(U.wDu.slice(0, 6), t, [[-60, 38.6, [1, -.4], 1.6, 'aimMusket'], [-58, 38.8, [1, -.4], 1.6, 'aimMusket'], [-56, 39, [1, -.4], 1.6, 'aimMusket'], [-62, 41.4, [1, -.4], 1.6, 'pikeUp'], [-54, 41.2, [1, -.4], 1.6, 'pikeUp'], [-64, 39.2, [1, -.4], 1.6]]);
  U.wSmoke.forEach((s, i) => { s.visible = true; s.userData.update(lt + i, wp('winter', -58 + i * 2, 3.2, 38)); });
  ct('winter', lt, d, [-30, 34, 84, -26, 0, 20], [-26, 32, 82, -22, 0, 20], [52, 50]); overlay(c => { const a = fade(lt, d) * clamp((lt - .5) / .3); K.pin(c, 'winter', [-58, 2, 39], 'DUTCH TROOPS AHEAD', a, { up: 140 }); K.pin(c, 'winter', [12, .6, 20], 'ICE BREAKING BEHIND', a * clamp((lt - 1.6) / .3)); }); });
// ---------- 105 no_return ----------
sh(105, (t, lt, d) => { K.winter('grey', { thaw: true, target: [8030, 0, 4000] }); ws(); U.channel.visible = true; U.channel.position.set(40, .53, 0); U.floes.forEach((f, i) => f.position.set(40 + Math.sin(i * 2) * .7, .56, -20 + i * 2.2));
  const off = U.wFr[1]; stand([off], t, [[30, 0, [1, .1], .5, 'lookDown']]); stand(U.wFr.slice(2, 6), t, [[28, 2, [1, 0], .5], [27, -2, [1, .2], .5], [26, 1, [-1, 0], .5], [25, -1, [1, 0], .5]]);
  ct('winter', lt, d, [22.5, 2.3, 5.5, 34, .8, -2], [23, 2.3, 5.2, 34, .8, -3], [42, 40]); overlay(c => bigText(c, ['NO WAY BACK IF THE ICE WENT'], fade(lt, d) * clamp((lt - .8) / .4), { y: 150, size: 42 })); });
// ---------- 106 withdrew ----------
sh(106, (t, lt, d) => { K.winter('winter', { thaw: true, target: [8120, 0, 4000] }); ws(); const p = lt * 1.6; column(U.wFr.slice(0, 18), t, 150 + p, 0, [1, 0], 0, { cols: 3, sp: 1.3, rs: 1.7, y: .5 }); U.wFr.slice(0, 18).forEach(m => { if (m.userData.pike) X.act(m, t, 'pikeUp'); });
  ct('winter', lt, d, [134, 2.4, 8, 190, 6, 0], [136, 2.4, 7, 190, 6, 0], [42, 42]); overlay(c => cap(c, 'BACK TOWARD WOERDEN', '', fade(lt, d) * clamp((lt - .3) / .4))); });
// ---------- 107 plunder ----------
sh(107, (t, lt, d) => { K.winter('smoke', { target: [7700, 0, 4033] }); ws(); U.bFire.forEach(f => f.visible = true); U.bSmoke.forEach((s, i) => { s.visible = true; s.userData.update(t + i, wp('winter', -322 + i * 16, 8, 28 + (i % 2) * 18)); });
  U.wLoot.forEach((m, i) => { const x = -282 + ((lt * 1.3 + i * 2) % 12); at(m, x, 1.4, 30 + i * 1.5, facing([1, .1])); pose(m, t + i, { walk: true }); X.act(m, t, i % 2 ? 'carry' : 'carryHigh'); });
  U.wCiv.slice(0, 5).forEach((m, i) => { const x = -300 + ((lt * 3 + i * 4) % 20); at(m, x - 6, 1.4, 56 + i * 1.2, facing([-1, .2])); pose(m, t + i, { walk: true, run: true }); });
  light(0, 'winter', -310, 5, 30, 30, 0xff8030, 40); light(1, 'winter', -290, 5, 46, 24, 0xff8030, 30);
  ct('winter', lt, d, [-262, 4, 40, -300, 4, 36], [-264, 3.8, 42, -302, 4, 36], [46, 44]); overlay(c => cap(c, 'ZWAMMERDAM AND BODEGRAVEN', 'PLUNDERED AND DEVASTATED', fade(lt, d) * clamp((lt - .4) / .4))); });
// ---------- 108 no_breakthrough ----------
sh(108, (t, lt, d) => mapShot(c => { const pr = D.view(4.82, 52.08, .5); D.base(c, pr, { provFill: { Holland: '#ead89a' } }); D.line(c, pr, D.LINE, 'rgba(225,240,250,.85)', 40, 1);
  const w = D.P(pr, 'Woerden'), b = D.P(pr, 'Bodegraven'); D.arrow(c, w, [b[0] + 20, b[1] - 10], clamp(lt / 1.4), '#c8241c', 14, { bend: -60 }); D.arrow(c, [b[0] + 30, b[1] + 30], [w[0] - 10, w[1] + 30], clamp((lt - 1.6) / 1.4), '#c8241c', 10, { bend: -60, a: .8 });
  ['Woerden', 'Bodegraven', 'Zwammerdam'].forEach(n => D.city(c, pr, n, { size: 24, dot: n === 'Woerden' ? '#9aa8d8' : '#f2e8d2', dx: { Woerden: 80, Bodegraven: -80, Zwammerdam: -70 }[n], dy: n === 'Zwammerdam' ? -30 : 8 })); D.title(c, 'NO LASTING BREAKTHROUGH', 'OUT AND BACK IN DAYS', clamp(lt / .5)); M.vignette(c, .5); }));
// ---------- 109 little_comfort ----------
sh(109, (t, lt, d) => { K.winter('grey', { target: [7700, 0, 4022] }); ws(); [0, 2, 3].forEach((k, i) => { const h = U.bHouses[k]; h.visible = false; U.ruin[i].position.set(h.position.x, 1.4, h.position.z - 4); });
  U.bSmoke.forEach((s, i) => { s.visible = true; s.userData.update(t + i, wp('winter', U.bHouses[[0, 2, 3][i]].position.x, 3, 18)); s.children.forEach(p => p.material.opacity *= .5); }); snow(t, -310, 30, .5);
  stand(U.wCiv.slice(0, 5), t, [[-322, 30, [0, -1], 1.4, 'mourn'], [-320.6, 31, [-.3, -1], 1.4], [-308, 29.4, [0, -1], 1.4, 'mourn'], [-306.6, 30.6, [.3, -1], 1.4], [-314, 32, [0, -1], 1.4]]);
  ct('winter', lt, d, [-300, 3, 40, -318, 2.4, 20], [-302, 2.8, 41, -318, 2.4, 20], [42, 40]); overlay(c => bigText(c, ['LITTLE COMFORT FOR THOSE IN ITS PATH'], fade(lt, d) * clamp((lt - .8) / .4), { y: 150, size: 40 })); });
