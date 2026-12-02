// ===================== NAPOLEON 1: 1857 registry, the defeat at Waterloo (cues 0-24) =====================
import * as L from './lib3.js';
import * as M from './maps.js';
import * as N from './nap.js';
import * as Z from './napsets.js';
import * as B from './napbuild.js';
import * as G from './napmaps.js';
import * as F from './napfx.js';
const { THREE, cam, U, V3, at, lerp, clamp, ease, show, fx, overlay, OV, pose, facing, SETS } = L;
const { ct, put, light, hide, hAt } = Z, { fade, lk, headPos, camAt, camHead, walk, stand, hideAll, flagUpd, sepia } = F;
export const RANGE = { from: 0, to: 24 };
export const SHOTS = {};
export async function build() { Z.skies(); B.officeSet(); B.fieldSet(); B.roadSet(); B.snowSet(); B.parisSet(); B.seaSet(); B.execSet(); B.villageSet(); B.cafeSet(); }
// ---------------- office 1857 ----------------
function office(t, o = {}) { show('office'); at(U.vet0, -1.5, 0, -.75, facing([0, -1])); U.queue.forEach((m, i) => { m.position.set(.2 + i * .85, 0, .1 + (i % 2) * .15); }); U.medalBox.position.set(-2.2, .79, -1.75); if (U.hMedal) U.hMedal.visible = false;  lk('office', 'interior', null, 1.7, .4, 0xfff0dc, [-10, 20, 20], 0, 0, [0xf4ece0, 0x7a6a58]);
  light(0, 'office', -3.6, 3, -3.2, 14, 0xfff0e0, 14); light(1, 'office', 3.6, 3, -3.2, 12, 0xfff0e0, 14); light(2, 'office', 2, 3.2, 2.5, 10, 0xffe8d0, 12);
  pose(U.off, t, { sit: true, write: o.write !== false, look: o.offLook ?? 0 }); U.off.position.y = 0;
  pose(U.vet0, t, { nod: o.vetNod ?? Math.sin(t * 1.3) * .03, armR: .1, elR: .3 }); N.act(U.vet0, t, 'cane');
  U.queue.forEach((m, i) => { pose(m, t + i, { look: Math.sin(t * .3 + i) * .2, armR: .1, elR: .3 }); if (m.userData.cane) N.act(m, t, 'cane'); if (i === 1) { m.userData.rig.arms[0].sh.rotation.z = .1; m.userData.rig.arms[0].el.rotation.z = .5; } });
  U.benchMen.forEach((m, i) => { pose(m, t + i * 2, { sit: true, nod: -.1 }); m.position.y = 0; });
  U.clerk.position.set(-3.6, 0, -3.2); pose(U.clerk, t, { armL: .1, armR: .1 }); N.act(U.clerk, t, 'read');
  U.oFlag.userData.flag.userData.update(t, .05); }
SHOTS[0] = (t, lt, d) => { office(t); ct('office', lt, d, [-.95, 1.5, -1.15, -1.55, .8, -2.1], [-1.1, 1.3, -1.45, -1.55, .8, -2.1], [38, 34]);
  overlay(c => G.title(c, 'FRANCE · 1857', null, fade(lt, d + .4))); };
SHOTS[1] = (t, lt, d) => { office(t); ct('office', lt, d, [6.2, 1.7, 3.6, 0, 1.3, -1.2], [3.8, 1.6, 3.6, -1.2, 1.3, -1.6], [42, 40]); };
SHOTS[2] = (t, lt, d) => { office(t, { write: false, offLook: 0 }); const h = headPos(U.vet0); ct('office', lt, d, [-1.95, 1.5, -3.35, -1.45, 1.55, -.75], [-1.85, 1.48, -3.15, -1.48, 1.58, -.75], [32, 28]);
  overlay(c => G.tag(c, '« Which regiment? »', L.W / 2, L.H - 90, 40, '#f2e8d2', fade(lt, d), 'center', 'DejaVu Serif, serif', 400)); };
SHOTS[3] = (t, lt, d) => { OV.noGL = true; overlay(c => { c.fillStyle = '#2a1e14'; c.fillRect(0, 0, L.W, L.H); G.form(c, lt + 2.5, [['RÉGIMENT', '45e de Ligne', 0], ['ENRÔLÉ', '1809', 2.6], ['CAMPAGNES', '', 9]], { focus: 1 }); M.vignette(c, .5); }); };
SHOTS[4] = (t, lt, d) => { office(t, { write: false, vetNod: -.05 }); camHead(U.vet0, lt, d, [1.05, .0, .3], [.85, -.02, .22], [30, 28], [0, -.08, 0]);
  overlay(c => { const camps = [['AUSTERLITZ 1805', 330, 240], ['WAGRAM 1809', 1560, 300], ['BORODINO 1812', 300, 820], ['LEIPZIG 1813', 1600, 780], ['WATERLOO 1815', 960, 1010]]; camps.forEach(([s, x, y], i) => G.tag(c, s, x, y, 34, '#f2e0b8', clamp((lt - .2 - i * .38) / .35) * .9)); }); };
SHOTS[5] = (t, lt, d) => { office(t); const m = U.queue[1]; m.position.z = .9; U.queue[2].position.z = 1.0; U.queue[0].position.z = -.7; const hp = F.handPos(m, 0); const k = ease(clamp(lt / d));
  camAt(V3(hp.x - 1.25 + k * .25, hp.y + .25, hp.z + .1), V3(hp.x, hp.y + .25, hp.z - .05), 38); };
SHOTS[6] = (t, lt, d) => { OV.noGL = true; overlay(c => { c.fillStyle = '#1e1610'; c.fillRect(0, 0, L.W, L.H);
  G.doc(c, lt, [['DÉCRET IMPÉRIAL', 50, 'b'], ['12 août 1857', 28, 'i'], ['', 20], ['Une médaille commémorative est donnée', 30], ['à tous les militaires français et étrangers', 30], ['qui ont combattu sous nos drapeaux', 30], ['de 1792 à 1815.', 30], ['', 20], ['NAPOLÉON', 34, 'b']], { cps: 110, w: 1000, h: 760, seal: [2.6, 330, 250, 'N'], sign: [2.9, -200, 290] });
  G.tag(c, 'NAPOLEON III · EMPEROR OF THE FRENCH', L.W / 2, L.H - 50, 30, '#f2e8d2', clamp((lt - .5) / .4)); M.vignette(c, .45); }); };
// ---------------- field helpers ----------------
function fieldLook(sky = 'battle', fog = [0xc8906a, .006], tx = 20, tz = 0) { show('field'); lk('field', sky, fog, 1.2, 1.9, 0xffb070, [-160, 50, 90], tx, tz, [0xf0c8a0, 0x5a4a38]);
  hideAll([...U.brits, ...U.guards, U.drummer, ...U.fren, U.fOff, ...U.pruss, ...U.wounded, ...U.prison, U.fieldHorse, ...U.cav]); U.eagle.position.y = -60; U.ukFlag.position.y = -60; U.prFlag.position.y = -60; U.lion.visible = false;
  [...U.fGuns, ...U.bGuns].forEach(c => c.position.y = -60); U.brokenGun.position.y = -60; U.bBlocks.forEach(b => b.position.y = hAt('field', 62, b.position.z)); U.gBlocks.forEach(b => b.position.y = -60); U.fBlocks.forEach(b => b.position.y = -60); U.pBlocks.forEach(b => b.position.y = -60); }
function smokeField(t, pts) { pts.forEach(([x, z], i) => { const s = U.fSmoke[i]; if (!s) return; s.visible = true; s.userData.update(t + i * 1.7, Z.wp('field', x, hAt('field', x, z) + .5, z)); }); }
function gunAt(c, x, z, ry) { put('field', c, x, z, ry); }
// 7 flashback: 1857 -> 1815
SHOTS[7] = (t, lt, d) => { if (lt < 2.6) { office(t, { write: false, vetNod: -.08 }); camHead(U.vet0, lt, 2.6, [.55, .0, .12], [.4, 0, .08], [30, 24], [0, -.02, 0]);
    overlay(c => { sepia(c, clamp(lt / 1.5) * .8); const yr = Math.round(lerp(1857, 1815, ease(clamp((lt - .3) / 2.0)))); F.darken(c, clamp((lt - 1.8) / .8) * .9); M.label(c, String(yr), L.W / 2, L.H / 2 + 50, 170, '#f2c050', clamp(lt / .3)); }); return; }
  const q = lt - 2.6; fieldLook(); const m = U.fren[1]; stand('field', m, 8, 4, [1, .2], t, { look: -.2 }); N.act(m, t, 'shoulder'); [2, 3, 5].forEach((k, i) => { stand('field', U.fren[k], 4 - i * 2.2, 7 + i * 1.6, [1, .1], t + i, {}); N.act(U.fren[k], t, 'shoulder'); });
  smokeField(t, [[30, -20], [40, 10], [10, -30], [55, 20], [-10, 30]]); camHead(m, q, d - 2.6, [2.4, .1, -1.6], [1.1, .05, -.6], [36, 30], [0, -.1, 0]);
  overlay(c => { F.darken(c, (1 - clamp(q / .5)) * .9); }); };
// 8 lost careers: officer lays down his epaulettes and sword
SHOTS[8] = (t, lt, d) => { cafeLook(t); const o = U.cafeOff; at(o, -3.6, 0, -2.35, facing([0, 1])); pose(o, t, { sit: true, armR: .7, elR: 1.2, armL: .6, elL: 1.1, nod: -.1 }); U.cStools[0].position.set(-3.6, 0, -2.35);
  if (!U.epaul) { U.epaul = new THREE.Group(); for (const s of [-1, 1]) { L.mesh(new THREE.CylinderGeometry(.075, .085, .03, 14), L.mat(0xd8b04a, .4, .8), [s * .12, 0, 0], [0, 0, 0], U.epaul); } L.mesh(new THREE.CylinderGeometry(.018, .014, .85, 8), L.mat(0x121212, .5), [0, .02, .2], [0, 0, Math.PI / 2 + .05], U.epaul); SETS.cafe.add(U.epaul); }
  U.epaul.position.set(-3.55, .81, -1.7); ct('cafe', lt, d, [-2.4, 1.5, .2, -3.6, 1.0, -2.0], [-2.7, 1.35, -.3, -3.6, .95, -2.0], [36, 32]); };
function cafeLook(t) { show('cafe'); lk('cafe', 'interior', null, 1.1, .3, 0xffe0b0, [-10, 20, 20], 0, 0, [0xf0d8b8, 0x5a4030]); light(0, 'cafe', -3, 2.6, 0, 14, 0xffc070, 10); light(1, 'cafe', 1, 2.6, 0, 12, 0xffc070, 10); light(2, 'cafe', -3, 2.2, 3.6, 10, 0xe8e0d0, 8);
  hideAll([...U.demis, U.cafeOff]); U.cStools.forEach(s => s.position.y = -60); pose(U.spyC, t, { sit: false }); U.spyC.position.y = -60; }
// 9 fled abroad
SHOTS[9] = (t, lt, d) => { seaLook('sunset', [0xd8907a, .0009]); U.brig.position.set(40 + lt * 3, .3, -20); U.brig.rotation.set(Math.sin(t * .8) * .02, -.5, Math.sin(t * .6) * .015); U.seaM.userData.update(t);
  ct('sea', lt, d, [-30, 2.2, 30, 40, 6, -20], [-28, 2.4, 28, 44, 6, -22], [40, 40]); };
function seaLook(sky = 'day', fog = [0xc8d8e0, .0012]) { show('sea'); lk('sea', sky, fog, 1.4, 2.2, sky === 'sunset' ? 0xffb070 : 0xfff0dc, sky === 'sunset' ? [-200, 40, -300] : [-60, 80, 40], 0, 0); flagUpd(U.brig.userData.flag, 0); }
// 10 executed
SHOTS[10] = (t, lt, d) => { execLook(t); U.squad.forEach(m => { pose(m, t, {}); N.act(m, t, 'aim'); }); F.volley(U.squad, U.eSmoke, null, lt, 1.1);
  ct('exec', lt, d, [-11, 1.7, 9, 0, 1.3, -.5], [-10, 1.7, 7.6, 0, 1.3, -.8], [40, 38]); };
function execLook(t) { show('exec'); U.neyE.position.set(0, 0, -4.6); lk('exec', 'winter', [0xc8ccd0, .025], 1.5, .8, 0xe8e8f0, [-30, 50, 40], 0, 0, [0xd8dce4, 0x6a6a68]); pose(U.neyE, t, { still: true }); N.act(U.neyE, t, 'heart'); pose(U.eOff, t, {}); U.onlook.forEach((m, i) => pose(m, t + i, {})); U.birds.forEach(b => b.position.y = -60); U.hatE.position.y = -60; }
// 11 families
SHOTS[11] = (t, lt, d) => { villageLook('summer'); const vet = U.vet, k = clamp(lt / 3.8); const door = [-3.3, -6.6];
  if (lt < 3.8) { walk('village', vet, [10, -2.2], [-1.6, -5.2], ease(k) * .98 + .01, t, { always: true }); N.act(vet, t, 'nogun');
    const kw = clamp((lt - 1.6) / 2.2); walk('village', U.wife, door, [-2.6, -5.0], kw, t, { speed: 7 }); U.kids.forEach((kd, i) => walk('village', kd, [door[0] + i * .4, door[1]], [-1.2 + i * .6, -4.2 + i * .5], clamp((lt - 1.3) / 1.8), t + i, { speed: 11, pose: { run: true } })); }
  else { stand('village', vet, -1.6, -5.2, [-1, -.1], t); N.act(vet, t, 'hug'); stand('village', U.wife, -2.25, -5.25, [1, 0], t); N.act(U.wife, t, 'hug'); U.kids.forEach((kd, i) => { stand('village', kd, -1.1 + i * .35, -4.55 + i * .2, [-.6, -1], t + i); N.act(kd, t, 'hug'); }); }
  if (lt < 3.8) ct('village', lt, 3.8, [11, 1.7, 1.2, 2, 1.2, -5], [8, 1.6, .6, -1, 1.2, -5.5], [38, 36]); else ct('village', lt - 3.8, d - 3.8, [-.4, 1.65, -1.2, -1.9, 1.35, -5.2], [-.8, 1.6, -2.2, -1.9, 1.35, -5.2], [34, 32]); };
export function villageLook(sky = 'summer', fog = [0xd8e0d8, .003]) { show('village'); lk('village', sky, fog, 1.5, 2.4, 0xfff0dc, [-60, 70, 40], 0, 0);
  hideAll([U.wife, ...U.kids, U.vet, U.farmer, U.vHorse, U.oneArm, U.block, ...U.richFam, U.vTable, ...U.benches, U.poor, U.old]); U.plough.position.y = -60; U.cot.position.y = -60; }
// 12 waterloo_end: the eagle in the smoke
SHOTS[12] = (t, lt, d) => { fieldLook('battle', [0xc8906a, .012]); const bx = 12, bz = 0; stand('field', U.fOff, bx, bz, [1, 0], t, { flag: true }); U.fOff.userData.rig.arms[1].sh.rotation.z = -.3;
  put('field', U.eagle, bx + .3, bz + .2); U.eagle.position.y += .2; flagUpd(U.eagleF, t, .35); smokeField(t, [[bx + 6, bz - 4], [bx + 10, bz + 5], [bx - 4, bz + 8], [bx + 2, bz - 10]]);
  [0, 1, 2, 3].forEach(i => { const m = U.fren[i]; stand('field', m, bx - 1.5 - i * 1.3, bz + 2 + (i % 2) * 1.5, [1, 0], t + i); N.act(m, t, 'shoulder'); });
  ct('field', lt, d, [bx + 3.5, hAt('field', bx + 3.5, 3) + .4, 3, bx, hAt('field', bx, 0) + 2.8, 0], [bx + 3, hAt('field', bx + 3, 2.4) + .35, 2.4, bx, hAt('field', bx, 0) + 3.0, 0], [40, 36]);
  overlay(c => G.caption(c, 'WATERLOO', '18 JUNE 1815', fade(lt, d + .3))); };
// 13 walked away
SHOTS[13] = (t, lt, d) => { fieldLook('battle', [0xc8906a, .01]); smokeField(t, [[-30, -10], [-45, 12], [-20, 20], [-60, -6]]);
  U.fren.slice(0, 10).forEach((m, i) => { const x0 = 10 - (i % 5) * 1.5, z0 = -5 + i * 1.1; walk('field', m, [x0, z0], [x0 - 30, z0 - 4], (lt + 1) / 30, t + i, { speed: 5 }); N.act(m, t, i % 3 ? 'trail' : 'nogun'); if (i === 4) N.act(m, t, 'limp'); });
  ct('field', lt, d, [18, hAt('field', 18, 0) + 1.7, 1, 0, 1.4, 0], [16, hAt('field', 16, 0) + 1.6, 1, -4, 1.3, 0], [42, 40]); };
// 14 evening attack: the Guard climbs toward the ridge
SHOTS[14] = (t, lt, d) => { fieldLook('battle', [0xc8906a, .005], 30, 0); smokeField(t, [[45, -15], [55, 8], [62, -30], [30, 25], [70, 18]]);
  const adv = lt * .9; U.guards.forEach((m, i) => { const r = Math.floor(i / 5), c = i % 5; const x = 16 + adv - r * 1.2, z = -2.4 + c * 1.2; put('field', m, x, z, 0); pose(m, t, { walk: true, speed: 5.5 }); N.act(m, t, 'shoulder'); });
  put('field', U.drummer, 17.4 + adv, -3.7, 0); pose(U.drummer, t, { walk: true, speed: 5.5, armR: .9 + Math.sin(t * 14) * .3, elR: 1.3, armL: .9 - Math.sin(t * 14) * .3, elL: 1.3 });
  put('field', U.eagle, 15.2 + adv, 3.8); flagUpd(U.eagleF, t, .3); put('field', U.fOff, 14.8 + adv, 3.3, 0); pose(U.fOff, t, { walk: true, speed: 5.5, flag: true });
  U.gBlocks.forEach((b, i) => { b.position.set(2 + adv - i * 2, 0, [-20, 16, 34][i]); b.position.y = hAt('field', b.position.x, b.position.z); b.userData.update(t, { march: true, set: 'field' }); });
  ct('field', lt, d, [24 + adv, hAt('field', 24, 9) + 1.4, 9, 14 + adv, hAt('field', 14, 0) + 1.6, -1], [26 + adv, hAt('field', 26, 8) + 1.5, 8, 15 + adv, hAt('field', 15, 0) + 1.7, -1], [40, 38]);
  overlay(c => G.caption(c, 'THE IMPERIAL GUARD ATTACKS', 'EVENING, 18 JUNE 1815', fade(lt, d))); };
// 15 Wellington's line holds
SHOTS[15] = (t, lt, d) => { fieldLook('battle', [0xc8906a, .006], 60, 0); smokeField(t, [[30, -8], [20, 14], [36, 25], [10, -20]]);
  const men = U.brits.slice(0, 10); men.forEach((m, i) => { const r = i % 2, c = Math.floor(i / 2); put('field', m, 60.5 + r * 1.0, -3 + c * 1.05 + r * .5, Math.PI); pose(m, t, {}); N.act(m, t, r === 0 ? 'aim' : 'shoulder'); });
  F.volley(men.filter((m, i) => i % 2 === 0), U.volley, U.flash, lt, .7); put('field', U.ukFlag, 63, 4.5); flagUpd(U.ukFlag.userData.flag, t, .3);
  U.bBlocks.forEach(b => b.userData.update(t, { set: 'field' }));
  ct('field', lt, d, [64.5, hAt('field', 64, -5) + 1.6, -6.5, 54, hAt('field', 54, 2) + 1.2, 3], [64, hAt('field', 64, -5) + 1.7, -7.2, 54, hAt('field', 54, 2) + 1.3, 3], [42, 40]); };
// 16 Prussians press into the battle
SHOTS[16] = (t, lt, d) => { fieldLook('battle', [0xc8906a, .004], -60, 110); const adv = lt * 1.3;
  U.pruss.forEach((m, i) => { const r = Math.floor(i / 4), c = i % 4; put('field', m, -58 + c * 1.1, 116 - adv + r * 1.3, facing([0, -1])); pose(m, t + i * .1, { walk: true, speed: 6 }); N.act(m, t, 'shoulder'); });
  put('field', U.prFlag, -59.4, 114.4 - adv); flagUpd(U.prFlag.userData.flag, t, .3);
  U.cav.forEach((h, i) => { put('field', h, -70 - i * 3, 124 - adv * 1.6 + i, facing([.2, -1])); h.userData.update(t + i, 1); pose(h.userData.rider, t, {}); N.act(h.userData.rider, t, 'ride'); });
  U.pBlocks.forEach((b, i) => { b.position.set(-48 + i * 22, 0, 140 - adv); b.rotation.y = facing([0, -1]); b.position.y = hAt('field', b.position.x, b.position.z); b.userData.update(t, { march: true, set: 'field' }); });
  ct('field', lt, d, [-50, hAt('field', -50, 104) + 1.2, 104, -60, hAt('field', -60, 120) + 1.8, 122], [-51, hAt('field', -51, 103) + 1.3, 103, -61, hAt('field', -61, 118) + 1.9, 120], [42, 40]); };
// 17 collapse (battle map)
SHOTS[17] = (t, lt, d) => { OV.noGL = true; overlay(c => { G.battle(c, lt, d, { k: lerp(.3, 1, clamp(lt / (d - .3))) }); G.title(c, 'THE COLLAPSE', 'EVENING · 18 JUNE 1815', clamp(lt / .4)); }); };
// 18 survival: the rout
SHOTS[18] = (t, lt, d) => { fieldLook('battle', [0xc8906a, .01], 0, 0); smokeField(t, [[14, -6], [20, 10], [8, 20], [26, -14], [2, -20]]);
  U.fren.forEach((m, i) => { const x0 = 14 - (i % 4) * 2.4 + (i * 7 % 5), z0 = -10 + i * .75; walk('field', m, [x0, z0], [x0 - 40, z0 - 2], (lt + .2 * (i % 3)) / 9, t + i, { speed: 10, pose: { run: true } }); N.act(m, t, i % 3 === 0 ? 'nogun' : 'trail'); });
  gunAt(U.brokenGun, 4, 2, .7); ct('field', lt, d, [-6, hAt('field', -6, 6) + 1.5, 6, 10, hAt('field', 10, 0) + 1.4, 0], [-9, hAt('field', -9, 6) + 1.5, 6, 4, hAt('field', 4, 0) + 1.3, 0], [44, 42], .03); };
// 19 escape route: night retreat on the road
SHOTS[19] = (t, lt, d) => { show('road'); lk('road', 'night', [0x141c30, .012], .9, .7, 0x9ab0e0, [60, 80, 60], 0, 0); roadReset();
  U.walkers.forEach((m, i) => { const x = 20 - lt * 1.1 - (i % 13) * 2.6 - (i * 1.7 % 3), z = -2.2 + (i % 4) * 1.4 + (i > 12 ? .5 : 0); put('road', m, x, z, Math.PI); pose(m, t + i * .7, { walk: true, speed: 5 }); N.act(m, t, i % 5 === 3 ? 'limp' : (i % 4 === 1 ? 'torch' : 'sling')); });
  U.torches.forEach((tc, i) => tc.userData.fire.userData.update(t + i)); U.rWagon.position.set(26 - lt * 1.1, 0, 1.6); U.rWagon.rotation.y = Math.PI; U.rWagon.userData.update(lt * 1.1); U.rWagonH.forEach((h, i) => { h.position.set(26 - lt * 1.1 - 4.4, 0, 1.6 + (i - .5) * .9); h.rotation.y = Math.PI; h.userData.update(t + i, 1, .8); });
  U.rBlocks.forEach((b, i) => { b.position.set(-30 - i * 30 - lt * 1.1, 0, 0); b.rotation.y = Math.PI; b.userData.update(t, { march: true }); });
  light(0, 'road', 20 - lt * 1.1 - 2.6, 2.6, -.8, 20, 0xffa040, 12); light(1, 'road', 20 - lt * 1.1 - 13, 2.6, 2, 20, 0xffa040, 12); light(2, 'road', 20 - lt * 1.1 - 23, 2.6, 0, 16, 0xffa040, 12);
  ct('road', lt, d, [12, 2.6, 4.6, -4, 1.2, -.5], [8, 2.5, 4.4, -8, 1.2, -.5], [46, 44]); };
export function roadReset() { hideAll([...U.walkers, U.homeMan, U.sleeper]); U.napHorse.position.y = -60; U.rWagon.position.set(-24, 0, 2.2); U.rWagon.rotation.y = .15; U.rWagonH.forEach((h, i) => { h.position.set(-19.8, 0, 1.6 + i * .9 - .45); h.rotation.y = .15; }); U.rBlocks.forEach(b => b.position.y = -60); }
// 20 wounded
SHOTS[20] = (t, lt, d) => { fieldLook('battle', [0xb88a6a, .012], 0, 0); gunAt(U.brokenGun, -12, 6, .3); const w = U.wounded[0]; put('field', w, -11.2, 7.3, facing([0, 1]), -.02); pose(w, t, {}); N.act(w, t, 'slumpSit');
  U.wounded[1].position.y = -60; smokeField(t, [[-2, -4], [-20, 0], [-8, -14]]);
  ct('field', lt, d, [-10, hAt('field', -10, 11) + 1.0, 11, -11, hAt('field', -11, 7) + .6, 7], [-10.4, hAt('field', -10.4, 10.4) + 1.0, 10.4, -11.1, hAt('field', -11, 7) + .6, 7.1], [36, 34]); };
// 21 captivity
SHOTS[21] = (t, lt, d) => { fieldLook('evening', [0xc8a080, .008], 40, 0); const adv = lt * 1.0;
  U.prison.forEach((m, i) => { const x = 36 + adv - (i % 3) * 1.3, z = -1.5 + Math.floor(i / 3) * 1.5 + (i % 3) * .4; put('field', m, x, z, 0); pose(m, t + i, { walk: true, speed: 4.5, handsUp: true, stride: .7 }); N.act(m, t, 'nogun'); });
  U.brits.slice(0, 3).forEach((m, i) => { put('field', m, 33.5 + adv - i * 2.2, -3.4 + i * 3.2, 0); pose(m, t + i, { walk: true, speed: 4.5, stride: .7 }); N.act(m, t, 'charge'); });
  smokeField(t, [[20, -10], [10, 15]]); ct('field', lt, d, [40 + adv, hAt('field', 40 + adv, 4.2) + 1.6, 4.2, 35 + adv, hAt('field', 35 + adv, 0) + 1.3, 0], [41 + adv, hAt('field', 41 + adv, 3.8) + 1.6, 3.8, 35.5 + adv, hAt('field', 35.5 + adv, 0) + 1.3, 0], [40, 40]); };
// 22 defeats before: 1812 and 1813 on the map
SHOTS[22] = (t, lt, d) => { OV.noGL = true; overlay(c => { const pr = G.viewLerp([18, 51, 22], [22, 52.5, 26], ease(clamp(lt / d))); G.europe(c, pr); const P = n => pr(...G.CITY[n]);
  G.pathLine(c, pr, [[37.6, 55.75], [33, 55], [28, 54.3], [23.9, 54.9], [20, 53.5]], clamp(lt / 1.4), '#22386e', 8, [2, 0]); G.city(c, pr, 'Moscow', { a: clamp(lt / .3) }); G.place(c, pr, 'RUSSIA · 1812', 34, 57.4, 30, clamp((lt - .3) / .4));
  G.city(c, pr, 'Leipzig', { a: clamp((lt - 1.4) / .3), name: 'Leipzig · 1813', size: 28 }); G.city(c, pr, 'Paris', { a: clamp((lt - 2) / .3) }); G.snowOverlay(c, clamp(lt / 1) * .5); M.vignette(c, .45); G.title(c, 'EARLIER DEFEATS', null, clamp(lt / .4)); }); };
// 23 retreats: 1812 snow
SHOTS[23] = (t, lt, d) => { show('snow'); lk('snow', 'winter', [0xd8dce4, .02], 1.6, 1.0, 0xe8ecf4, [-40, 50, 30], 0, 0, [0xe8ecf4, 0x8a8a90]); U.snowfall.userData.update(t);
  U.snowMen.forEach((m, i) => { const x = 6 - lt * .9 - (i % 7) * 2.2, z = -1.6 + Math.floor(i / 7) * 2.0 + (i % 2) * .5; put('snow', m, x, z, Math.PI, -.08); pose(m, t + i, { walk: true, speed: 3.6, stride: .7, lean: -.12, nod: -.25 }); N.act(m, t, i % 4 === 1 ? 'limp' : 'sling'); });
  U.sBlock.position.set(-40 - lt * .9, -.05, 0); U.sBlock.rotation.y = Math.PI; U.sBlock.userData.update(t, { march: true });
  ct('snow', lt, d, [10, 1.6, 7, -4, 1.2, 0], [8, 1.5, 6.5, -6, 1.2, 0], [42, 40]); overlay(c => G.caption(c, 'RUSSIA', 'WINTER 1812', fade(lt, d))); };
// 24 political collapse: Paris under storm
SHOTS[24] = (t, lt, d) => { parisLook('storm', [0x8a8c90, .004], 1.2, 1.0); U.palace.userData.flag.visible = true; U.palBour.visible = false; flagUpd(U.palace.userData.flag, t, .4);
  U.crowd.slice(0, 20).forEach((m, i) => { const x = -14 + (i % 7) * 4 + (i * 13 % 3), z = -26 + Math.floor(i / 7) * 3; put('paris', m, x, z, facing([0, -1]) + (i % 3 - 1) * .4); pose(m, t + i, { look: Math.sin(t + i) * .3 }); if (i % 4 === 0) N.act(m, t, 'fist'); });
  ct('paris', lt, d, [0, 1.6, 10, 0, 18, -50], [0, 1.8, 2, 0, 20, -55], [44, 40]); };
export function parisLook(sky = 'day', fog = [0xd8dce0, .0025], hemi = 1.5, sun = 2.2) { show('paris'); lk('paris', sky, fog, hemi, sun, 0xfff0dc, [-60, 70, 50], 0, -20); U.winP.emissive.set(0); hideAll([...U.crowd, ...U.royals, ...U.prussP, ...U.mob, U.fugitive, U.spy, U.walker, ...U.gendarmes, U.coach, ...U.coachH, U.nCoach, ...U.nCoachH]); U.escort.forEach(h => h.position.y = -60); U.royalFlag.position.y = -60; U.prFlagP.position.y = -60; U.cBlock.position.y = -60; U.prBlockP.position.y = -60; U.lamps.forEach(l => l.userData.glass.material.color.set(0x8a8a80)); }
