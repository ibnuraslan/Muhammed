// ===================== DUTCH 3: making the flood, resistance, the line holds, life beside the front (cues 56-89) =====================
import * as L from './lib3.js';
import * as M from './maps.js';
import * as X from './dutch.js';
import * as D from './dmaps.js';
import * as Z from './dsets.js';
import * as K from './dshot.js';
const { THREE, cam, U, V3, at, lerp, clamp, ease, overlay, OV, pose, facing, SETS, mesh, mat } = L;
const { ct, wp, light, hide } = Z;
const { fade, cap, bigText, stand, column, walk, mapShot, pin } = K;
export const RANGE = { from: 56, to: 89 };
export const SHOTS = {};
const sh = (i, fn) => SHOTS[i] = (t, lt, d) => { fn(t, lt, d); Z.tick(t); };
export async function build() { Z.skies(); Z.polderSet(); Z.frontSet(); Z.townSet(); Z.hqSet(); Z.utrechtSet();
  U.mud = [[-95, -46, 9], [-70, -52, 7], [-120, -58, 12], [-55, -44, 5]].map(([x, z, r]) => { const m = mesh(new THREE.SphereGeometry(r, 16, 8), X.toon(0x6a5a40), [x, 1.62, z], [0, 0, 0], SETS.polder); m.scale.set(1.6, .045, .7); return m; });
  U.emb = new THREE.Group(); const sh2 = new THREE.Shape(); sh2.moveTo(-3, 0); sh2.lineTo(-1, 1.6); sh2.lineTo(1, 1.6); sh2.lineTo(3, 0); sh2.closePath(); const eg = new THREE.ExtrudeGeometry(sh2, { depth: 40, bevelEnabled: false }); eg.translate(0, 0, -20); mesh(eg, X.toon(0x7a6244), [0, 0, 0], [0, 0, 0], U.emb); at(U.emb, -64, 0, 30); SETS.polder.add(U.emb);
  U.wHorse = X.horse({ col: 0xe8e2d8, cloth: 0xf07a12 }); SETS.town.add(U.wHorse); U.wRider = X.figure({ u: 'william', seed: 3001, musket: false, sword: true, boots: true, beard: 0, noMustache: false }); X.mount(U.wHorse, U.wRider);
  U.baskets = [...Array(4)].map(() => { const b = mesh(new THREE.CylinderGeometry(.22, .16, .3, 10), X.toon(0x9a7a44), [0, 0, 0], [0, 0, 0], SETS.polder); return b; });
  U.buckets = [...Array(3)].map(() => mesh(new THREE.CylinderGeometry(.15, .12, .3, 10), X.toon(0x7a6a5a), [0, -80, 0], [0, 0, 0], SETS.town));
  U.stores = new THREE.Group(); for (let i = 0; i < 18; i++) { const p = i % 3 === 0 ? X.crate() : X.barrel(); at(p, (i % 6) * .9, Math.floor(i / 6) > 1 ? 0 : 0, Math.floor(i / 6) * 1.0, i); if (i < 12 || i % 2) U.stores.add(p); } SETS.town.add(U.stores); }
const pReset = () => { U.mud.forEach(m => m.visible = false); U.emb.position.y = -80; U.baskets.forEach(b => b.position.y = -80); };
// ---------- 56 difficult ----------
sh(56, (t, lt, d) => { K.polder('grey', { target: [60, 0, -30] }); pReset(); U.sl.userData.update(1); U.slCasc.visible = true; U.slCasc.scale.x = .22;
  stand(U.diggers.slice(0, 3), t, [[57.2, -26.4, [.3, -1], 3.05, 'lookDown'], [62.8, -26.6, [-.3, -1], 3.05, 'handsHips'], [58.6, -20, [0, -1], .25]]); hide(U.diggers[2]);
  ct('polder', lt, d, [64, 4.2, -14, 60, 1, -27], [63, 4.0, -15.5, 60, 1, -27], [40, 38]); overlay(c => cap(c, 'A TRICKLE, NOT A FLOOD', '', fade(lt, d) * clamp((lt - .4) / .4))); });
// ---------- 57 from_somewhere ----------
sh(57, (t, lt, d) => mapShot(c => { D.section(c, lt, d, 'flood', {}); [['1 · A SOURCE', 300, 430, .5], ['2 · THE RIGHT POLDERS', 1200, 560, 1.8], ['3 · A USEFUL LEVEL', 1450, 900, 3.2]].forEach(([s, x, y, t0]) => D.tag(c, s, x, y, 34, '#fff4e0', clamp((lt - t0) / .4)));
  D.title(c, 'MOVING THE WATER', '', clamp(lt / .5)); }));
// ---------- 58 lek_low ----------
sh(58, (t, lt, d) => { K.polder('day', { target: [-90, 0, -40] }); pReset(); U.mud.forEach(m => m.visible = true); U.pBoat.position.set(-92, 1.72, -46); U.pBoat.rotation.set(.04, .5, .09);
  ct('polder', lt, d, [-40, 6, -33, -110, 1.5, -50], [-46, 5.6, -34, -116, 1.5, -50], [42, 40]); overlay(c => cap(c, 'THE RIVER LEK', 'LOW WATER NEAR SCHOONHOVEN', fade(lt, d) * clamp((lt - .3) / .4))); });
// ---------- 59 lek_low:2 ----------
sh(59, (t, lt, d) => { K.polder('day', { target: [-64, 0, 30] }); pReset(); const k = .35 + ease(clamp(lt / d)) * .65; U.emb.position.y = 0; U.emb.scale.y = k;
  stand(U.diggers.slice(0, 4), t, [[-61.8, 24, [-1, 0], 0, 'dig'], [-61.6, 28, [-1, .1], 0, 'dig'], [-66.2, 30, [1, 0], 0, 'dig'], [-66.4, 35, [1, -.2], 0, 'dig']], { ap: { rate: 3.5 } });
  U.crowd.slice(0, 4).forEach((m, i) => { const z = 15 + ((lt * 1.2 + i * 4) % 16); at(m, -58 + (i % 2) * 1.2, 0, z, facing([0, 1])); pose(m, t + i, { walk: true }); X.act(m, t, 'carryHigh'); U.baskets[i].position.set(m.position.x + .1, 2.05 * m.scale.y, z); });
  stand([U.officials[0]], t, [[-56, 40, [-1, -.4], 0, 'point']]);
  ct('polder', lt, d, [-76, 3.4, 44, -62, 1, 28], [-75, 3.2, 43, -62, 1, 28], [42, 40]); overlay(c => cap(c, 'RAISING AN EMBANKMENT', 'TO KEEP PART OF THE LAND DRY', fade(lt, d) * clamp((lt - .5) / .4))); });
// ---------- 60 opposition ----------
sh(60, (t, lt, d) => { K.polder('night', { target: [0, 0, -30] }); pReset(); U.plug.visible = false; U.casc.visible = true; U.flood(200, .5);
  stand(U.diggers.slice(4, 6).concat(U.diggers.slice(0, 2)), t, [[6.5, -31, [1, 0], 3, 'present'], [6.5, -29, [1, 0], 3, 'present'], [5, -30.2, [1, 0], 3], [4.5, -31.4, [1, .2], 3]]);
  stand(U.crowd.slice(0, 7), t, [[11.5, -30.4, [-1, 0], 3], [12.4, -29, [-1, 0], 3], [12.8, -31.4, [-1, 0], 3], [13.8, -30, [-1, .2], 3], [14.6, -31, [-1, 0], 3], [15.2, -29.4, [-1, 0], 3], [16, -30.6, [-1, 0], 3]]);
  U.crowd.slice(0, 7).forEach((m, i) => X.act(m, t + i, m.userData.torch ? 'raise' : 'fist')); light(0, 'polder', 13, 5, -30, 14, 0xffa040, 14);
  ct('polder', lt, d, [2, 4.8, -27.2, 13, 4, -30.4], [2.6, 4.7, -27.6, 13, 4, -30.4], [44, 42]); });
// ---------- 61 commander_view ----------
sh(61, (t, lt, d) => { K.front('morning', { target: [7900, 0, 0] }); const off = U.du[0]; stand([off], t, [[-86, 34, [.6, -.8], 4, 'spyglass']]);
  const sg = U.spy || (U.spy = mesh(new THREE.CylinderGeometry(.03, .045, .5, 8), X.toon(0xc9a24d), [0, 0, 0], [0, 0, 0], SETS.front)); off.updateMatrixWorld(true); const hp = V3(); off.userData.rig.arms[1].hand.getWorldPosition(hp); hp.sub(SETS.front.position); sg.position.copy(hp); sg.rotation.set(0, -Math.atan2(-.8, .6), Math.PI / 2);
  ct('front', lt, d, [-89.5, 6.2, 37.5, 10, 0, -40], [-89, 6.0, 37, 20, 0, -50], [42, 40]); overlay(c => cap(c, 'TO A COMMANDER', 'AN OBSTACLE IN FRONT OF THE ENEMY', fade(lt, d) * clamp((lt - .4) / .4))); });
// ---------- 62 owner_view ----------
sh(62, (t, lt, d) => { K.polder('grey', { target: [-20, 0, 34] }); pReset(); U.plug.visible = false; U.flood(400, .5); U.cows.forEach(c => c.visible = false);
  stand([U.fam[0]], t, [[-16, 38, [-.7, -.6], 0, 'mourn']]); ct('polder', lt, d, [-9, 1.7, 43, -18, 1.7, 33], [-10.5, 1.6, 42, -18, 1.7, 33], [40, 38]);
  overlay(c => cap(c, 'TO ITS OWNER', 'FOOD · INCOME · YEARS OF WORK', fade(lt, d) * clamp((lt - .4) / .4))); });
// ---------- 63 accept_damage ----------
sh(63, (t, lt, d) => { K.polder('grey', { target: [-20, 0, -30] }); pReset(); U.plug.visible = false; U.flood(400, .5); U.cows.forEach(c => c.visible = false); const x = -6 - lt * 1.3;
  at(U.pCart, x, 3, -30, Math.PI); U.pCart.userData.update(lt * 1.3); at(U.pHorse, x - 3.3, 3, -30, Math.PI); U.pHorse.userData.update(t, 1, 5);
  walk(U.fam[0], t, [x - 2.6, -31.3], [x - 2.7, -31.3], .5, { y: 3, always: true }); U.fam[0].rotation.y = Math.PI; walk(U.fam[1], t, [x + 2, -28.9], [x + 1.9, -28.9], .5, { y: 3, always: true }); U.fam[1].rotation.y = Math.PI; walk(U.fam[3], t, [x + 3, -29.3], [x + 2.9, -29.3], .5, { y: 3, always: true }); U.fam[3].rotation.y = Math.PI;
  at(U.fam[2], x - .2, 3 + .65 + .5, -30.2, Math.PI); pose(U.fam[2], t, { sit: true }); L.pose(U.fam[2], t, { sit: true });
  ct('polder', lt, d, [-22, 4.6, -24, -8, 3.6, -30], [-24, 4.4, -25, -12, 3.6, -30], [42, 40]); overlay(c => cap(c, 'NO ONE KNEW', 'HOW LONG THE WATER WOULD STAY', fade(lt, d) * clamp((lt - .8) / .4))); });
// ---------- 64 organised ----------
sh(64, (t, lt, d) => { K.town('dusk', { target: [4000, 0, 22] }); const ring = U.mob.map((m, i) => { const a = i / 16 * Math.PI * 1.4 + .9, r = 3 + (i % 3); return [Math.cos(a) * r, 24 + Math.sin(a) * r, [-Math.cos(a), -Math.sin(a)]]; });
  stand(U.mob, t, ring); U.mob.forEach((m, i) => X.act(m, t + i, m.userData.fork || m.userData.pike ? 'shake' : 'fist')); const ld = U.tFolk[0]; at(ld, 0, .55, 24, facing([0, 1])); pose(ld, t, {}); X.act(ld, t, 'fist');
  U.stores.position.set(-.4, -80, 23.6); const cr = U.crt || (U.crt = X.crate()); SETS.town.add(cr); cr.scale.set(1.2, 1, 1.4); at(cr, 0, 0, 24);
  ct('town', lt, d, [-3, 2.2, 33, 0, 1.6, 24], [-2, 2.0, 32, 0, 1.6, 24], [42, 40]); });
// ---------- 65 gouda_hall ----------
sh(65, (t, lt, d) => { K.town('day', { target: [4000, 0, 6] }); if (U.crt) U.crt.position.y = -80; const H = U.hall.userData;
  const spots = []; for (let i = 0; i < 6; i++) { const p = H.stairs(2 + i * 2); spots.push([p.x + (i % 2 ? 1.2 : -1.2), p.z, [0, 1], p.y]); } const lp = H.landing; spots.push([lp.x - 1.5, lp.z, [0, 1], lp.y], [lp.x + 1.5, lp.z, [0, 1], lp.y], [lp.x, lp.z + .3, [0, 1], lp.y]);
  for (let i = 0; i < 7; i++) spots.push([-4 + i * 1.4, 9 + (i % 2) * 1.2, [0, -1]]); stand(U.mob, t, spots); U.mob.forEach((m, i) => X.act(m, t + i, i < 9 ? (m.userData.pike || m.userData.fork ? 'raise' : 'fist') : 'fist'));
  ct('town', lt, d, [10, 3.5, 22, 0, 5, 2], [7, 3, 18, 0, 5, 2], [44, 44]); overlay(c => cap(c, 'GOUDA', 'ARMED VILLAGERS TAKE THE TOWN HALL', fade(lt, d) * clamp((lt - .4) / .4))); });
// ---------- 66 deputation ----------
sh(66, (t, lt, d) => { K.polder('golden', { target: [-40, 0, -30] }); pReset(); const x = -30 - lt * 1.4;
  [0, 3, 6].forEach((k, i) => { const m = U.crowd[k + 1]; walk(m, t, [x - i * 1.4, -30.6 + i * .6], [x - i * 1.4 - 1, -30.6 + i * .6], .5, { y: 3, always: true }); });
  hide(U.crowd.filter((m, i) => ![1, 4, 7].includes(i))); U.crowd[1].userData.fork && (U.crowd[1].userData.fork.visible = false); U.crowd[4].userData.fork && (U.crowd[4].userData.fork.visible = false); U.crowd[7].userData.fork && (U.crowd[7].userData.fork.visible = false);
  ct('polder', lt, d, [x - 14, 4.4, -26, x, 3.8, -30.4], [x - 15, 4.4, -26.5, x - 2, 3.8, -30.4], [40, 40]); overlay(c => cap(c, 'TO WILLIAM OF ORANGE', 'A DEPUTATION FROM THE VILLAGES', fade(lt, d) * clamp((lt - .4) / .4))); });
// ---------- 67 william_rejects ----------
sh(67, (t, lt, d) => { K.hq(); const A = lt < 3; stand([U.will], t, [[0, -1.35, [0, 1], 0, A ? 'pound' : 'handsHips']]); stand(U.dep, t, [[-.8, 1.75, [0, -1], 0, 'hatHands'], [.2, 1.9, [0, -1], 0, 'hatHands'], [1.1, 1.7, [-.2, -1], 0, 'hatHands']]); stand(U.guards, t, [[-4.2, 3, [1, 0], 0, 'pikeUp'], [4.2, 3, [-1, 0], 0, 'pikeUp']]);
  stand(U.officers, t, [[-1.6, -1.6, [.3, 1], 0, 'handsHips'], [1.7, -1.7, [-.3, 1]]]);
  if (A) ct('hq', lt, 3, [1.6, 2.4, 3.6, 0, 1.4, -1.35], [1.3, 2.3, 3.3, 0, 1.4, -1.35], [40, 38]); else ct('hq', lt - 3, d - 3, [.9, 1.75, .5, 0, 1.6, -1.35], [.8, 1.72, .35, 0, 1.6, -1.35], [38, 34]);
  overlay(c => cap(c, 'WILLIAM III OF ORANGE', 'CAPTAIN-GENERAL · AGED 21', A ? fade(lt, 3) * clamp((lt - .5) / .4) : 0)); });
// ---------- 68 secret_drain ----------
sh(68, (t, lt, d) => { K.polder('night', { target: [0, 0, -24] }); pReset(); U.flood(300, .5); U.plug.visible = true; U.plug.scale.y = .35 + clamp(lt / d) * .1; U.casc.visible = false; U.cows.forEach(c => c.visible = false);
  stand([U.crowd[1], U.crowd[4], U.crowd[7]], t, [[-2.5, -24.5, [0, -1], 0, 'dig'], [1, -25, [-.2, -1], 0, 'dig'], [3.6, -24.2, [-.4, -1], 0, 'dig']], { ap: { rate: 3 } });
  const lm = U.officials[1]; hide(U.officials); stand([U.crowd[2]], t, [[-.6, -22.6, [0, -1], 0, 'lookDown']]); light(0, 'polder', -.6, 1.6, -22.2, 10, 0xffb060, 9); light(1, 'polder', 1, 1.2, -25, 6, 0xffb060, 6);
  ct('polder', lt, d, [6, 2.4, -16, 0, 1, -25], [5, 2.2, -17, 0, 1, -25], [42, 40]); overlay(c => cap(c, 'IN SECRET, AT NIGHT', 'FARMERS TRY TO CLOSE THE BREACH', fade(lt, d) * clamp((lt - .5) / .4))); });
// ---------- 69 household ----------
sh(69, (t, lt, d) => { K.home(); const F = U.hFam; stand(F, t, [[-1.2, .3 + 40, [1, 0]], [1.2, .9 + 40, [-1, -.2]], [0, -.25 + 40, [0, 1]], [.2, .95 + 40, [0, -1]]].map(s => [s[0], s[1] - 40, s[2]]), {}); F.forEach((m, i) => { const r = m.userData.rig; L.pose(m, t + i, { sit: true }); X.act(m, t, 'sitSkirt'); });
  F[0].position.set(-1.6, -.05, .3); F[1].position.set(1.6, -.05, .55); F[2].position.set(-.5, -.05 + .1, -.3); F[3].position.set(.5, -.05 + .1, .9); [F[2], F[3]].forEach(m => m.position.y = -.24);
  ct('hq', lt, d, [2.6, 1.6, 43.6, -.2, .9, 40.2], [2.3, 1.5, 43.2, -.2, .9, 40.2], [42, 40]); });
// ---------- 70 reopen_route ----------
sh(70, (t, lt, d) => mapShot(c => { const pr = D.view(4.88, 52.06, .7); D.base(c, pr, { provFill: { Holland: '#ead89a' } }); D.belt(c, pr, 1, { w: 60 });
  const g = clamp((lt - .6) / .6), [bx, by] = pr(4.83, 52.05); c.save(); c.globalAlpha = g; c.fillStyle = '#d4c294'; c.beginPath(); c.ellipse(bx, by, 50, 34, -.3, 0, 7); c.fill(); c.restore(); D.tag(c, 'DRAINED BY FARMERS', bx - 230, by - 60, 26, '#fff4e0', g);
  D.arrow(c, [bx + 260, by + 10], [bx - 260, by - 10], clamp((lt - 1.4) / 1.4), '#c8241c', 16); D.title(c, 'A HOLE IN THE LINE', '', clamp(lt / .5)); M.vignette(c, .5); }));
// ---------- 71 coercion ----------
sh(71, (t, lt, d) => { K.polder('grey', { target: [0, 0, -30] }); pReset(); U.plug.visible = false; U.casc.visible = true; U.flood(300, .5); U.cows.forEach(c => c.visible = false);
  const f = U.casc.userData.foam; f.visible = true; f.userData.update(t, wp('polder', 0, .6, Z.DZ + 6));
  stand(U.diggers.slice(4, 6), t, [[-6.4, -30.8, [-1, 0], 3, 'present'], [6.4, -29.4, [1, 0], 3, 'present']]); stand(U.crowd.slice(0, 5), t, [[-16, -30.6, [1, 0], 3], [-17.2, -29.3, [1, 0], 3], [-18, -31.2, [1, 0], 3, 'mourn'], [-19.6, -30, [1, 0], 3], [-20.4, -31, [1, 0], 3]]);
  ct('polder', lt, d, [-28, 5.4, -25, -4, 3.2, -30], [-26.5, 5.2, -25.5, -4, 3.2, -30], [40, 38]); overlay(c => cap(c, 'ENFORCED BY SOLDIERS', '', fade(lt, d) * clamp((lt - .4) / .4))); });
// ---------- 72 coercion:2 ----------
sh(72, (t, lt, d) => { K.polder('grey', { target: [-25, 0, 38] }); pReset(); U.plug.visible = false; U.flood(400, .5); U.cows.forEach(c => c.visible = false); const A = lt < 3.2;
  stand(U.diggers.slice(4, 6), t, [[-26.4, 41, [.2, 1], 0, 'present'], [-31.4, 41, [-.2, 1], 0, 'present']]); stand([U.fam[0], U.fam[1]], t, [[-28.6, 44.6, [0, -1], 0, 'fist'], [-30, 45.4, [.2, -1], 0, 'mourn']]);
  if (A) ct('polder', lt, 3.2, [-22, 1.9, 48, -29, 1.5, 41], [-22.6, 1.85, 47.4, -29, 1.5, 41], [42, 40]); else ct('polder', lt - 3.2, d - 3.2, [-35.6, 1.75, 41.2, -28.6, 1.6, 44.6], [-35.3, 1.7, 41.5, -28.6, 1.6, 44.6], [38, 36]);
  overlay(c => cap(c, 'PROPERTY BORE THE COST', '', A ? fade(lt, 3.2) * clamp((lt - .4) / .4) : 0)); });
// ---------- 73 functioned ----------
sh(73, (t, lt, d) => { K.front('golden', { target: [7850, 0, 0], fogD: .0009 }); ct('front', lt, d, [-300, 40, -140, -80, 0, 40], [-280, 38, -150, -60, 0, 40], [46, 46]); overlay(c => bigText(c, ['THE BARRIER HELD'], fade(lt, d), { y: 160, size: 50 })); });
// ---------- 74 no_sweep ----------
sh(74, (t, lt, d) => { K.front('day', { target: [8260, 0, 0] });
  stand(U.fr.slice(0, 16), t, U.fr.slice(0, 16).map((m, i) => [272 + Math.floor(i / 4) * 1.6, -6 + (i % 4) * 1.4 + Math.floor(i / 4) * .3, [-1, 0], 1.4])); U.fr.slice(0, 16).forEach((m, i) => { if (m.userData.pike) X.act(m, t, 'pikeUp'); });
  at(U.frRider, 271, 1.4, 4, Math.PI); U.frRider.userData.update(t, 0); X.act(U.frRiderMan, t, 'ride'); U.frRider.userData.update(t, .0);
  ct('front', lt, d, [236, 4.2, 6, 272, 2.6, 0], [242, 4.0, 5, 272, 2.6, 0], [40, 40]); overlay(c => cap(c, 'HALTED AT THE WATER', 'NO SWEEP INTO HOLLAND', fade(lt, d) * clamp((lt - .4) / .4))); });
// ---------- 75 not_alone ----------
sh(75, (t, lt, d) => mapShot(c => { c.fillStyle = '#16120e'; c.fillRect(0, 0, L.W, L.H); D.factorCards(c, lt, [['WATER', D.ICON.water], ['TIME', D.ICON.time], ['TROOPS', D.ICON.army], ['ALLIES', D.ICON.allies]], { t0: .1, dt: .5 }); D.title(c, 'NOT WATER ALONE', '', clamp(lt / .4)); M.vignette(c, .5); }));
// ---------- 76 negotiations ----------
sh(76, (t, lt, d) => { K.utrecht('day'); hide(U.uFlagD); U.uFlagF.position.y = 16; const p = lt * 1.4;
  U.uFr.slice(0, 18).forEach((m, i) => { const r = Math.floor(i / 3), k = i % 3 - 1, x = 30 - p + r * 1.6, z = k * 1.2; at(m, x, Math.abs(x - 12) < 8 ? .45 : 0, z, facing([-1, 0])); pose(m, t + i, { walk: true }); if (m.userData.pike) X.act(m, t, 'pikeUp'); else X.act(m, t, 'shoulder'); if (x < 7.2) m.position.y = -80; });
  at(U.uEnsign, 27 - p, Math.abs(27 - p - 12) < 8 ? .45 : 0, 0, facing([-1, 0])); pose(U.uEnsign, t, { walk: true }); X.act(U.uEnsign, t, 'hold');
  ct('utrecht', lt, d, [38, 3, 14, 6, 6, 0], [36, 3.4, 15, 4, 8, 0], [46, 46]); overlay(c => cap(c, 'UTRECHT · JUNE 1672', 'THE CITY OPENS ITS GATES', fade(lt, d) * clamp((lt - .4) / .4))); });
// ---------- 77 negotiations:2 ----------
sh(77, (t, lt, d) => { K.front('day', { target: [7960, 0, 0] }); U.fw.position.y = lerp(.38, .5, ease(clamp(lt / d)));
  stand(U.du.slice(4, 10), t, [[-30, -6.6, [0, 1], 0, 'dig'], [-26, -6.4, [0, 1], 0, 'dig'], [-22, -6.8, [0, 1], 0, 'dig'], [-34, 6.4, [0, -1], 0, 'dig'], [-28, 6.6, [0, -1], 0, 'dig'], [-40, -1, [1, 0], 2.4, 'point']], { ap: { rate: 3.4 } });
  ct('front', lt, d, [-14, 4, -14, -32, 1.2, 0], [-16, 3.6, -15, -32, 1.2, 0], [42, 40]); overlay(c => cap(c, 'TIME TO PREPARE', 'MORE WATER · STRONGER POSITIONS', fade(lt, d) * clamp((lt - .4) / .4))); });
// ---------- 78 william_army ----------
sh(78, (t, lt, d) => { K.town('day', { target: [4000, 0, 22] }); stand(U.tSol, t, U.tSol.map((m, i) => [-11 + (i % 8) * 1.4, 20 + Math.floor(i / 8) * 1.5, [0, -1]])); U.tSol.forEach(m => X.act(m, t, m.userData.pike ? 'pikeUp' : 'present'));
  const x = -12 + lt * 1.5; at(U.wHorse, x, 0, 16.5, 0); U.wHorse.userData.update(t, 1, 4.5); X.act(U.wRider, t, 'ride'); U.wRider.userData.rig.head.rotation.y = -1.1;
  ct('town', lt, d, [x + 6, 2.6, 11, x, 2.3, 18], [x + 6.5, 2.6, 11.5, x + 1, 2.3, 18], [42, 42]); overlay(c => cap(c, "WILLIAM'S ARMY", 'REBUILT TO HOLD THE LINE', fade(lt, d) * clamp((lt - .4) / .4))); });
// ---------- 79 william_army:2 ----------
sh(79, (t, lt, d) => mapShot(c => { const pr = D.view(8.5, 51.0, 9); M.paper(c, { sea: '#2c3e4a' }); M.baseLand(c, pr, { land: '#b8a888' }); const fill = (n, col) => { const f = M.byName(n); if (f) { M.pathFeature(c, pr, f); c.fillStyle = col; c.fill(); } }; fill('Netherlands', '#f0a040'); fill('France', '#8a9cc8'); D.poly(c, pr, D.ZUIDERZEE, '#2c3e4a');
  [[[13.4, 52.5], 'BRANDENBURG', .3], [[16.37, 48.2], 'THE EMPEROR', 1.4], [[-3.7, 40.4], 'SPAIN', 2.6]].forEach(([p, n, t0]) => { const a = pr(...p), b = pr(6.8, 50.2); D.arrow(c, a, [lerp(a[0], b[0], .8), lerp(a[1], b[1], .8)], clamp((lt - t0) / .8), '#3a8a4a', 14, { bend: 30 }); D.tag(c, n, a[0], a[1] + 55, 30, '#fff4e0', clamp((lt - t0) / .4)); });
  const [fx, fy] = pr(4.5, 50.0); D.arrow(c, [fx, fy], [fx + 120, fy + 30], clamp((lt - 3.4) / .6), '#c8241c', 12); D.title(c, 'ALLIES', 'PULLING FRENCH STRENGTH AWAY', clamp(lt / .5)); M.vignette(c, .5); }));
// ---------- 80 effective ----------
sh(80, (t, lt, d) => { K.front('day', { target: [7980, 0, 0] });
  stand(U.du.slice(0, 6), t, [[-42, -1.4, [1, 0], 3.8, 'aimMusket'], [-42, -.2, [1, 0], 3.8, 'aimMusket'], [-42, 1, [1, 0], 3.8, 'aimMusket'], [-46.5, -2.5, [1, 0], 2.4], [-46.4, 2.5, [1, 0], 2.4], [-48, 0, [1, 0], 2.4, 'point']]);
  stand(U.fr.slice(0, 6), t, [[40, -.8, [-1, 0], 2.4], [41, .8, [-1, 0], 2.4], [43, -.5, [-1, 0], 2.4, 'crouch'], [44, .6, [-1, 0], 2.4], [46, 0, [-1, 0], 2.4], [47.5, -.6, [-1, 0], 2.4]]);
  U.gsmoke.forEach((s, i) => { s.visible = true; s.userData.update(lt * .9 + i * .6, wp('front', -40.2, 4.9, -1.4 + i * 1.2)); });
  ct('front', lt, d, [-50, 5.6, 5, -20, 3, -1], [-49, 5.4, 4.5, -10, 3, -1], [44, 42], lt % 1.1 < .1 ? .02 : 0); });
// ---------- 81 not_decided ----------
sh(81, (t, lt, d) => { K.hq({ amb: .35 }); U.hg.userData.update(clamp(lt / (d * 1.4)) * .7 + .1); ct('hq', lt, d, [-1.0, 1.2, 1.2, -1.4, .98, .55], [-1.1, 1.15, 1.1, -1.4, 1.0, .55], [36, 32]); });
// ---------- 82 delay ----------
sh(82, (t, lt, d) => mapShot(c => { c.fillStyle = '#1a140e'; c.fillRect(0, 0, L.W, L.H); const months = ['JUNE', 'JULY', 'AUGUST', 'SEPTEMBER', 'OCTOBER', 'NOVEMBER', 'DECEMBER']; const k = clamp(lt / (d * .85)) * (months.length - 1), i = Math.floor(k), f = k - i;
  for (let j = Math.min(i + 1, 6); j >= i; j--) { const lift = j === i ? ease(f) : 0; c.save(); c.translate(L.W / 2, L.H / 2 - lift * 300); c.rotate(-lift * .5); c.globalAlpha = 1 - lift; D.parchment(c, 0, 0, 520, 420, {}); D.serif(c, months[j], 0, 0, 72); D.serif(c, '1672', 0, 90, 44, '#6a4a2a'); c.restore(); }
  D.tag(c, 'EVERY MONTH OF DELAY WAS A GAIN', L.W / 2, L.H - 110, 40, '#ffe0a0', clamp((lt - 1) / .4)); M.vignette(c, .5); }));
// ---------- 83 active_front ----------
sh(83, (t, lt, d) => { K.town('day', { target: [4000, 0, 0] }); const p = lt * 1.4; U.tSol.forEach((m, i) => { const r = Math.floor(i / 2), k = i % 2; at(m, -2 + p - r * 1.6, 0, 30 + k * 1.3, facing([1, 0])); pose(m, t + i * .3, { walk: true }); if (m.userData.pike) X.act(m, t, 'pikeUp'); else X.act(m, t, 'shoulder'); });
  stand(U.tFolk.slice(0, 8), t, [[-6, 35.6, [0, -1]], [-4.4, 36, [.2, -1], 0, 'handsHips'], [0, 35.4, [0, -1]], [2.6, 36.2, [-.3, -1], 0, 'mourn'], [6, 35.6, [0, -1]], [-9, 34.6, [.4, -1]], [9.6, 35, [-.4, -1]], [4, 34.8, [0, -1]]]);
  ct('town', lt, d, [-14, 1.7, 23, 0, 1.5, 32], [-12, 1.7, 22.5, 4, 1.5, 32], [44, 42]); overlay(c => cap(c, 'LIVING BESIDE THE FRONT', '', fade(lt, d) * clamp((lt - .4) / .4))); });
// ---------- 84 billets ----------
sh(84, (t, lt, d) => { K.town('day', { target: [4000, 0, -40] }); const hx = i => -45 + i * 9.5, door = i => { const w = 7 + (i % 3) * .8, cols = Math.max(2, Math.floor(w / 1.8)), c = Math.floor(cols / 2); return hx(i) - w / 2 + (c + .5) * w / cols; };
  [2, 3, 4].forEach((h, k) => { const c = U.chalk[k]; c.position.set(door(h) + .8, 2.0, -45.9); c.material.opacity = clamp((lt - .5 - k * .8) / .3); }); const qm = U.merch[1]; at(qm, door(2) + .3 + Math.min(2, Math.floor(lt / .8)) * 9.5, 0, -45.1, facing([0, -1])); pose(qm, t, {}); X.act(qm, t, 'point', { up: .5 });
  stand(U.tSol.slice(0, 6), t, [[door(2) + 2, -42, [0, -1]], [door(2) + 3.4, -41.4, [-.3, -1]], [door(2) + 5, -42.2, [0, -1]], [door(3) + 3, -41, [0, -1]], [door(3) + 4.4, -41.8, [0, -1]], [door(4) + 2, -41.6, [0, -1]]]); U.tSol.slice(0, 6).forEach(m => X.act(m, t, m.userData.pike ? 'pikeUp' : 'shoulder'));
  ct('town', lt, d, [door(3) - 6, 2.4, -34, door(3), 1.8, -45], [door(3) - 3, 2.4, -34.5, door(3) + 3, 1.8, -45], [44, 42]); overlay(c => cap(c, 'BILLETED', 'SOLDIERS ASSIGNED TO PRIVATE HOMES', fade(lt, d) * clamp((lt - .4) / .4))); });
// ---------- 85 gouda_stats ----------
sh(85, (t, lt, d) => { K.town('golden', { target: [4000, 0, 0] }); ct('town', lt, d, [40, 40, 70, 0, 4, 0], [30, 38, 74, 0, 4, 0], [46, 46]);
  overlay(c => { const a = clamp(lt / .4) * (1 - clamp((lt - d + .4) / .4)); c.save(); c.globalAlpha = a * .78; c.fillStyle = '#0e0a08'; c.fillRect(0, 0, L.W, L.H); c.restore(); M.label(c, 'GOUDA · END OF 1672', L.W / 2, 130, 44, '#f2e8d2', a);
    const k1 = ease(clamp((lt - .8) / 1.4)), k2 = ease(clamp((lt - 3.4) / 1.8)); M.label(c, Math.round(3600 * k1).toLocaleString('en-US'), 480, 330, 120, '#f2a050', a * clamp((lt - .8) / .3)); M.label(c, 'SOLDIERS', 480, 400, 36, '#f2e8d2', a * clamp((lt - .8) / .3)); D.people(c, 300, 470, Math.round(18 * k1), 6, '#f2a050', 50);
    M.label(c, Math.round(12000 * k2).toLocaleString('en-US'), 1380, 330, 120, '#d8d0c0', a * clamp((lt - 3.4) / .3)); M.label(c, 'CIVILIANS', 1380, 400, 36, '#f2e8d2', a * clamp((lt - 3.4) / .3)); D.people(c, 1010, 470, Math.round(60 * k2), 15, '#d8d0c0', 46);
    M.label(c, 'ONE FIGURE = 200 PEOPLE', L.W / 2, L.H - 70, 26, '#b8a888', a * clamp((lt - 6) / .4)); }); });
// ---------- 86 lodged ----------
sh(86, (t, lt, d) => { K.home(); const F = U.hFam; stand(U.hSol, t, [[-.9, -1.9, [.3, 1]], [.9, -2.0, [-.3, 1]], [-2.2, -1.2, [.6, .6], 0, 'handsHips']]); [0, 1].forEach(i => { L.pose(U.hSol[i], t + i, { sit: true }); U.hSol[i].position.y = -.48; });
  stand(F, t, [[2.6, 1.6, [-.6, -.6]], [3.0, 1.0, [-.8, -.4], 0, 'mourn'], [3.4, 1.8, [-.6, -.6]], [2.2, 2.2, [-.5, -.7]]]);
  ct('hq', lt, d, [3.6, 1.8, 44.4, -.6, 1.0, 37.8], [3.3, 1.75, 44.2, -.6, 1.0, 37.8], [44, 42]); overlay(c => cap(c, 'LODGED IN HOMES', '', fade(lt, d) * clamp((lt - .3) / .4))); });
// ---------- 87 lodged:2 ----------
sh(87, (t, lt, d) => { const A = lt < 3.9; K.town('grey', { target: [4000, 0, 20] });
  if (A) { const z = 32 - lt * 1.1; at(U.stretch, 0, .9, z, Math.PI / 2); [U.tFolk[1], U.tFolk[2]].forEach((m, i) => { at(m, 0, 0, z + (i ? -1.5 : 1.5), facing([0, -1])); pose(m, t + i * 3, { walk: true }); X.act(m, t, 'carry'); });
    stand(U.tFolk.slice(4, 7), t, [[3, 26, [-1, .2], 0, 'mourn'], [3.8, 24.6, [-1, 0]], [-3.6, 33, [1, -.5], 0, 'mourn']]); ct('town', lt, 3.9, [-6.5, 2.0, 25, 0, 1.0, 29], [-6.5, 2.0, 24, 0, 1.0, 28], [42, 40]); }
  else { const l2 = lt - 3.9, x = 12 - l2 * 1.2; at(U.tCart, x, 0, 30, Math.PI); U.tCart.userData.update(l2 * 1.2); at(U.tHorse, x - 3.3, 0, 30, Math.PI); U.tHorse.userData.update(t, 1, 4); U.coffin.position.set(x + .1, .65 + .45 + .23, 30); U.coffin.rotation.set(0, 0, 0);
    walk(U.tFolk[3], t, [x + 2.4, 31.2], [x + 2.3, 31.2], .5, { always: true, speed: 4 }); U.tFolk[3].rotation.y = Math.PI; X.act(U.tFolk[3], t, 'mourn'); walk(U.tFolk[7], t, [x + 3.4, 29.4], [x + 3.3, 29.4], .5, { always: true, speed: 4 }); U.tFolk[7].rotation.y = Math.PI;
    ct('town', l2, d - 3.9, [x - 6, 2.2, 24, x, 1.3, 30], [x - 6.5, 2.2, 24.5, x - 1, 1.3, 30], [42, 40]); }
  overlay(c => cap(c, 'DISEASE AND DEATH', 'A CROWDED TOWN UNDER STRAIN', A ? fade(lt, 3.9) * clamp((lt - .4) / .4) : 0)); });
// ---------- 88 burden ----------
sh(88, (t, lt, d) => { K.polder('dusk', { target: [-20, 0, -30] }); pReset(); U.plug.visible = false; U.flood(400, .5); U.cows.forEach(c => c.visible = false); stand([U.fam[0]], t, [[-20, -28.5, [0, 1], 3, 'lookDown']]);
  ct('polder', lt, d, [-20.5, 4.2, -33, -20, 3, 20], [-20.5, 4.6, -35, -20, 2.5, 20], [42, 46]); });
// ---------- 89 reorganised_town ----------
sh(89, (t, lt, d) => { K.town('day', { target: [4000, 0, 20] }); U.stores.position.set(8, 0, 12); stand(U.tSol.slice(0, 8), t, U.tSol.slice(0, 8).map((m, i) => [-14 + (i % 4) * 1.4, 26 + Math.floor(i / 4) * 1.5, [1, 0]])); U.tSol.slice(0, 8).forEach((m, i) => X.act(m, t, Math.floor(t * 1.2) % 2 ? 'shoulder' : 'present'));
  U.tFolk.slice(0, 3).forEach((m, i) => { const z = 34 - ((lt * 1.1 + i * 5) % 16); at(m, 3 + i * 1.6, 0, z, facing([0, -1])); pose(m, t + i, { walk: true }); X.act(m, t, 'carry'); U.buckets[i].position.set(m.position.x + .45, .62 * m.scale.y, z); });
  stand(U.tSol.slice(8, 10), t, [[9, 17, [1, .4], 0, 'carry'], [12, 16.6, [-1, .3]]]);
  ct('town', lt, d, [18, 3.6, 34, 0, 1.5, 20], [16, 3.4, 36, -2, 1.5, 20], [44, 44]); overlay(c => cap(c, 'A TOWN REORGANISED', 'AROUND THE ARMY THAT DEFENDED IT', fade(lt, d) * clamp((lt - .5) / .4))); });
