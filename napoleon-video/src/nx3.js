// ===================== NAPOLEON 3: going home, the demi-soldes, Marshal Ney (cues 53-85) =====================
import * as L from './lib3.js';
import * as M from './maps.js';
import * as N from './nap.js';
import * as Z from './napsets.js';
import * as B from './napbuild.js';
import * as G from './napmaps.js';
import * as F from './napfx.js';
const { THREE, cam, U, V3, at, lerp, clamp, ease, show, fx, overlay, OV, pose, facing, SETS, GRAD } = L;
const { ct, put, light, hide, hAt } = Z, { fade, lk, headPos, camAt, camHead, walk, stand, hideAll, flagUpd, sepia } = F;
export const RANGE = { from: 53, to: 85 };
export const SHOTS = {};
export async function build() { Z.skies(); B.villageSet(); B.roadSet(); B.cafeSet(); B.parisSet(); B.studySet(); B.peersSet(); B.execSet(); }
function villageLook(sky = 'summer', fog = [0xd8e0d8, .003], hemi = 1.5, sun = 2.4, sunCol = 0xfff0dc, sunPos = [-60, 70, 40], tx = 0, tz = 0) { show('village'); lk('village', sky, fog, hemi, sun, sunCol, sunPos, tx, tz);
  hideAll([U.wife, ...U.kids, U.vet, U.farmer, U.vHorse, U.oneArm, U.block, ...U.richFam, U.vTable, ...U.benches, U.poor, U.old, U.chV]); if (U.vBench) U.vBench.position.y = -60; U.plough.position.y = -60; U.cot.position.y = -60; U.coins.position.y = -60; }
function roadReset() { hideAll([...U.walkers, U.homeMan, U.sleeper]); U.napHorse.position.y = -60; U.rBlocks.forEach(b => b.position.y = -60); }
// 53 going home
SHOTS[53] = (t, lt, d) => { show('road'); lk('road', 'summer', [0xe0e0d0, .002], 1.6, 2.5, 0xfff0dc, [-60, 70, 40], 0, 0); roadReset(); const m = U.homeMan;
  put('road', m, 30 - lt * 1.4, -.6, Math.PI); pose(m, t, { walk: true, speed: 6, armR: .1 }); ct('road', lt, d, [20, .9, 3.2, 30, 1.4, -.6], [19, .95, 3.3, 26.5, 1.4, -.6], [36, 36]);
  overlay(c => G.caption(c, 'HOME', 'SUMMER–AUTUMN 1815', fade(lt, d + .3))); };
// 54 men taken away from home: a woman ploughs alone
SHOTS[54] = (t, lt, d) => { villageLook('grey', [0xc8c8c4, .004], 1.5, 1.6); const w = U.wife; put('village', w, -6, 34, facing([1, 0])); pose(w, t, {}); N.act(w, t, 'dig', { rate: 2.2 });
  if (!U.hoe2) { U.hoe2 = new THREE.Group(); L.mesh(new THREE.CylinderGeometry(.016, .016, 1.2, 8), L.mat(0x6a4a2a, .8), [0, -.1, 0], [0, 0, 0], U.hoe2); L.mesh(new THREE.BoxGeometry(.2, .03, .14), L.mat(0x4a4a4e, .5, .6), [.1, -.7, 0], [0, 0, 0], U.hoe2); B.inHand(U.wife, U.hoe2, 1, [0, -.32, 0]); }
  U.plough.position.set(4, 0, 32); U.plough.rotation.set(0, .6, .1); const k = U.kids[0]; put('village', k, -4.2, 32.6, facing([-1, .4])); pose(k, t, {});
  ct('village', lt, d, [-1, 1.5, 40, -4, .9, 33], [-2, 1.4, 39, -5, .9, 33], [40, 36]); };
// 55 peace: the veteran ploughs, children play
SHOTS[55] = (t, lt, d) => { villageLook('evening', [0xd8c0a0, .003], 1.4, 2.0, 0xffc890, [-120, 40, 60], 0, 30); const x = -10 + lt * 1.2;
  put('village', U.vHorse, x + 3.2, 34.2, 0); U.vHorse.userData.update(t, 1, .7); U.plough.position.set(x + 1.2, 0, 34.2); U.plough.rotation.set(0, 0, 0);
  put('village', U.vet, x, 34.2, 0); pose(U.vet, t, { walk: true, speed: 4.5, armL: .5, armR: .5, elL: .5, elR: .5, lean: .15 }); U.vPack.visible = false;
  U.kids.forEach((k, i) => { const a = t * 1.6 + i * Math.PI; put('village', k, -2 + Math.cos(a) * 2.2, 27 + Math.sin(a) * 1.2, facing([-Math.sin(a), Math.cos(a) * .5])); pose(k, t + i, { walk: true, run: true, speed: 10 }); });
  stand('village', U.wife, 4, 24.5, [-.4, 1], t); N.act(U.wife, t, 'wave');
  ct('village', lt, d, [8, 2.0, 45, -3, 1.0, 33], [6, 1.9, 44, -4, 1.0, 33], [40, 38]); };
// 56 no living: counting coins outside a poor house
SHOTS[56] = (t, lt, d) => { villageLook('grey', [0xc8c8c4, .004], 1.4, 1.3, 0xe8e8e8, [-60, 70, 40], -50, 10); const p = U.poor; const by = Z.hAt('village', -51, 8.2);
  if (!U.vBench) { U.vBench = Z.bench(1.6); SETS.village.add(U.vBench); } at(U.vBench, -51, 0, 8.4, 0); at(p, -51, 0, 8.4, facing([0, -1])); pose(p, t, { sit: true, nod: -.3, armL: .45, elL: 1.1, armR: .45, elR: 1.15 });
  U.coins.position.set(-50.85, .52, 8.05); U.coins.rotation.y = t * .2;
  ct('village', lt, d, [-51.2, 1.3, 5.6, -51, .8, 8.2], [-51.1, 1.15, 6.2, -51, .78, 8.2], [36, 32]); };
// 57 officer needs an income: petitions by candlelight
function studyLook(t, night = false) { show('study'); U.sChair.position.y = 0; if (U.letter2) U.letter2.visible = false; lk('study', 'interior', null, night ? .7 : 1.6, .3, 0xfff0dc, [-10, 20, 10], 0, 0, [0xf0ece0, 0x6a5a48]); light(0, 'study', -3.6, 2.6, -.4, night ? 4 : 14, 0xc8d4f0, 12); light(1, 'study', .2, 1.4, -1.2, night ? 16 : 6, 0xffb060, 6); light(2, 'study', 4.2, 1.0, 0, 10, 0xff9040, 8);
  U.fireF.userData.update(t); hideAll([U.louis, U.offS, U.napS, U.neyM]); U.trunk.position.y = -60; U.baton.position.y = -60; U.letter.position.y = -60; U.armchair.position.y = -60; U.sTri.position.y = -60; U.sBour.position.y = -60; U.decree.visible = false; }
SHOTS[57] = (t, lt, d) => { studyLook(t, true); const o = U.offS; at(o, 0, 0, -1.95, facing([0, 1])); pose(o, t, { sit: true, write: true, nod: -.18 }); o.position.y = 0; U.letter.position.set(0, .815, -1.15);
  ct('study', lt, d, [-1.6, 1.4, .9, 0, 1.0, -1.5], [-1.2, 1.3, .3, 0, 1.0, -1.5], [36, 32]); overlay(c => G.tag(c, '« Monseigneur, j\'ai l\'honneur de solliciter un emploi… »', L.W / 2, L.H - 80, 30, '#f2e8d2', fade(lt, d), 'center', 'DejaVu Serif, serif', 400)); };
// 58 a wounded man at work
SHOTS[58] = (t, lt, d) => { villageLook('summer', [0xd8e0d8, .003], 1.5, 2.4, 0xfff0dc, [-60, 70, 40], 30, 8); const m = U.oneArm; U.block.position.set(30, 0, 7); U.block.rotation.y = 0;
  stand('village', m, 28.95, 6.8, [1, 0], t, {}); const s = Math.sin(t * 3.2); const r = m.userData.rig; r.arms[1].sh.rotation.set(-.05, 0, 1.55 + s * .75); r.arms[1].el.rotation.z = .35 + s * .25; r.spine.rotation.z = -.15 - Math.max(0, -s) * .12; r.head.rotation.z = -.3; r.arms[0].sh.rotation.set(.1, 0, .05);
  ct('village', lt, d, [32.5, 1.5, 10.5, 29.6, 1.0, 7.1], [32, 1.4, 9.6, 29.6, 1.0, 7.1], [38, 36]); };
// 59 households able to support them
SHOTS[59] = (t, lt, d) => { villageLook('evening', [0xd8c0a0, .003], 1.5, 2.0, 0xffc890, [-120, 40, 60], 48, -2); const tx = 48, tz = -3.5; U.vTable.position.set(tx, 0, tz); U.benches[0].position.set(tx, 0, tz - .85); U.benches[1].position.set(tx, 0, tz + .85);
  const seats = [[tx - .7, tz - .85, [0, 1]], [tx + .5, tz - .85, [0, 1]], [tx - .7, tz + .85, [0, -1]], [tx + .5, tz + .85, [0, -1]]]; U.richFam.slice(0, 4).forEach((m, i) => { const [x, z, f] = seats[i]; at(m, x, 0, z, facing(f)); pose(m, t + i, { sit: true, nod: Math.sin(t + i) * .05 }); m.position.y = (i === 2 || i === 3) ? .14 : 0; if (i % 2) N.act(m, t + i, 'eat'); });
  at(U.vet, tx + 1.6, 0, tz - .2, facing([-1, 0])); U.vet.scale.setScalar(1.0); pose(U.vet, t, { sit: true }); U.vPack.visible = false; if (!U.chV) { U.chV = N.chairN(); SETS.village.add(U.chV); } at(U.chV, tx + 1.62, 0, tz - .2, Math.PI);
  stand('village', U.richFam[4], tx - 1.9, tz + .3, [1, 0], t, {}); N.act(U.richFam[4], t, 'cane');
  ct('village', lt, d, [tx - 3.5, 2.0, tz + 4.5, tx + .2, 1.0, tz], [tx - 2.8, 1.8, tz + 3.8, tx + .2, 1.0, tz], [40, 38]); };
// 60 a much less secure adjustment
SHOTS[60] = (t, lt, d) => { show('road'); lk('road', 'storm', [0x7a7c80, .01], 1.1, .8, 0xc8d0e0, [-60, 70, 40], -30, 8); roadReset(); const m = U.sleeper; put('road', m, -30, 5.75, facing([0, -1])); pose(m, t, { nod: -.4 }); N.act(m, t, 'groundSit'); m.userData.rig.head.rotation.z = -.45; m.userData.rig.arms[0].sh.rotation.z = .5; m.userData.rig.arms[1].sh.rotation.z = .5;
  if (!U.rain) { U.rain = L.snowfall(5000, [40, 20, 40]); U.rain.material.color.set(0xb8c4d8); U.rain.material.size = .05; SETS.road.add(U.rain); } U.rain.visible = true; U.rain.position.set(-30, 0, 8); U.rain.userData.update(t * 6);
  ct('road', lt, d, [-27.4, 1.3, 2.4, -30, .7, 5.6], [-27.9, 1.2, 2.9, -30, .7, 5.6], [38, 36]); };
// 61 waiting for a position
function parisLook(sky = 'day', fog = [0xd8dce0, .0025], hemi = 1.5, sun = 2.2) { show('paris'); lk('paris', sky, fog, hemi, sun, 0xfff0dc, [-60, 70, 50], 0, -20); U.winP.emissive.set(0); hideAll([...U.crowd, ...U.royals, ...U.prussP, ...U.mob, U.fugitive, U.spy, U.walker, ...U.gendarmes, U.coach, ...U.coachH, U.nCoach, ...U.nCoachH, U.neyP]); U.escort.forEach(h => h.position.y = -60); U.royalFlag.position.y = -60; U.prFlagP.position.y = -60; U.cBlock.position.y = -60; U.prBlockP.position.y = -60; U.pBench.position.y = -60; U.notice.position.y = -60; U.palace.userData.flag.visible = false; U.palBour.visible = true; flagUpd(U.palBour, 0); U.lamps.forEach(l => l.userData.glass.material.color.set(0x8a8a80)); }
SHOTS[61] = (t, lt, d) => { parisLook('grey', [0xc8cccc, .003], 1.6, 1.3); U.pBench.position.set(10, 0, -33.6); U.pBench.rotation.y = 0; U.notice.position.set(13.6, 0, -34.6); U.notice.rotation.y = 0;
  const men = [U.walker, U.crowd[0], U.crowd[3], U.crowd[5]]; [[9.2, -33.6], [10.0, -33.6], [10.8, -33.6]].forEach(([x, z], i) => { const m = men[i]; at(m, x, 0, z, facing([0, 1])); pose(m, t + i, { sit: true, nod: -.1, look: Math.sin(t * .5 + i) * .3 }); });
  stand('paris', men[3], 13.4, -33.2, [0, -1], t, { nod: .15 }); stand('paris', U.gendarmes[0], 4.4, -34.2, [0, 1], t, { still: true });
  ct('paris', lt, d, [7, 1.5, -28, 11, 1.2, -33.6], [8.5, 1.5, -28.4, 11.5, 1.2, -33.6], [40, 38]); };
// 62 fewer places
SHOTS[62] = (t, lt, d) => { OV.noGL = true; overlay(c => { c.fillStyle = '#1a140e'; c.fillRect(0, 0, L.W, L.H); G.paperTex(c, .3); const n = 60, kept = 18, k = clamp((lt - 1.2) / 2.2);
  M.label(c, 'EXPERIENCED SOLDIERS', 520, 220, 34, '#f2e8d2', clamp(lt / .4)); M.label(c, 'PLACES IN THE NEW ARMY', 1400, 220, 34, '#f2e8d2', clamp((lt - .8) / .4));
  for (let i = 0; i < n; i++) { const x = 250 + (i % 10) * 58, y = 330 + Math.floor(i / 10) * 100, a = clamp((lt - i * .012) / .3); c.globalAlpha = a; G.figure(c, x, y, 1.5, i < kept ? '#4a6ab8' : `rgba(${lerp(74, 110, k)},${lerp(106, 100, k)},${lerp(184, 96, k)},1)`); }
  c.globalAlpha = 1; for (let i = 0; i < kept; i++) { const x = 1200 + (i % 6) * 70, y = 360 + Math.floor(i / 6) * 120, a = clamp((lt - .8 - i * .05) / .3); c.globalAlpha = a; c.strokeStyle = '#c8a050'; c.lineWidth = 3; c.strokeRect(x - 26, y - 70, 52, 110); if (lt > 1.4 + i * .06) G.figure(c, x, y, 1.5, '#4a6ab8'); } c.globalAlpha = 1; M.vignette(c, .45); }); };
// 63 half-pay register
SHOTS[63] = (t, lt, d) => { OV.noGL = true; overlay(c => { c.fillStyle = '#1e1610'; c.fillRect(0, 0, L.W, L.H); const rows = [['Capitaine Moreau', '½ solde'], ['Lieutenant Garnier', '½ solde'], ['Chef d\'escadron Roux', '½ solde'], ['Capitaine Petit', '½ solde'], ['Sous-lieutenant Leroy', '½ solde'], ['Colonel Fournier', '½ solde']];
  G.doc(c, lt, [['OFFICIERS EN DEMI-SOLDE', 40, 'b'], ['Ministère de la Guerre — 1816', 24, 'i'], ['', 12], ...rows.map(([a, b]) => [a + '  ………  ' + b, 28, 'i'])], { cps: 150, w: 980, h: 720 }); M.vignette(c, .45); G.tag(c, 'HALF-PAY', L.W / 2, L.H - 60, 34, '#f2c050', clamp((lt - .6) / .4)); }); };
// cafe helpers
function cafeLook(t, night = false) { show('cafe'); lk('cafe', 'interior', null, night ? .55 : 1.1, .3, 0xffe0b0, [-10, 20, 20], 0, 0, [0xf0d8b8, 0x5a4030]); light(0, 'cafe', -3, 2.6, 0, night ? 6 : 14, 0xffc070, 10); light(1, 'cafe', 1, 2.6, 0, night ? 4 : 12, 0xffc070, 10); light(2, 'cafe', -3, 2.2, 3.6, night ? 2 : 10, 0xe8e0d0, 8);
  hideAll([...U.demis, U.cafeOff]); U.cStools.forEach(s => s.position.y = -60); U.spyC.position.y = -60; U.proclam.visible = false; U.door.rotation.y = 0; }
function seat(i, x, z, dir, t, p = {}) { const m = U.demis[i], s = U.cStools[i]; s.position.set(x, 0, z); at(m, x, 0, z, facing(dir)); pose(m, t + i, { sit: true, ...p }); m.position.y = 0; return m; }
function tableGroup(t, k = 0) { const T = U.tables; const tb = (j, ids) => { const p = T[j].position; const sp = [[-.7, 0, [1, 0]], [.7, 0, [-1, 0]], [0, -.6, [0, 1]], [0, .6, [0, -1]]]; ids.forEach((id, q) => { const [dx, dz, f] = sp[q]; seat(id, p.x + dx, p.z + dz, f, t, { nod: Math.sin(t * .8 + id) * .05, look: Math.sin(t * .5 + id) * .2, armR: .7, elR: 1.0 }); }); };
  tb(0, [0, 1, 2]); tb(1, [3, 4]); tb(2, [5, 6, 7]); tb(3, [8]); }
SHOTS[64] = (t, lt, d) => { cafeLook(t); tableGroup(t); stand('cafe', U.spyC, 4.6, 1.5, [-1, 0], t, {}); U.spyC.position.y = 0;
  ct('cafe', lt, d, [4.6, 2.0, 3.6, -2, 1.0, -.5], [3.2, 1.8, 3.6, -2.4, 1.0, -.6], [44, 42]); overlay(c => G.caption(c, 'LES DEMI-SOLDES', 'OFFICERS ON HALF-PAY', fade(lt, d + .3))); };
// 65 the popular image: a lithograph
SHOTS[65] = (t, lt, d) => { cafeLook(t); tableGroup(t); const m = U.demis[1]; camHead(m, lt, d, [1.4, .05, -.55], [1.2, .02, -.4], [32, 30], [0, -.18, 0]);
  overlay(c => { sepia(c, .75); c.save(); c.strokeStyle = '#f0e6cc'; c.lineWidth = 70; c.strokeRect(0, 0, L.W, L.H); c.strokeStyle = '#2a1e14'; c.lineWidth = 4; c.strokeRect(70, 70, L.W - 140, L.H - 140); c.fillStyle = '#2a1e14'; c.font = 'italic 30px DejaVu Serif, serif'; c.textAlign = 'center'; c.globalAlpha = clamp(lt / .5); c.fillText('« Le demi-solde »  —  lithographie', L.W / 2, L.H - 22); c.restore(); }); };
// 66 the worn coat and the emperor's print
SHOTS[66] = (t, lt, d) => { cafeLook(t); tableGroup(t); const m = U.demis[0]; const r = m.userData.rig; r.arms[1].sh.rotation.set(-.3, 0, 1.9); r.arms[1].el.rotation.z = .5; r.head.rotation.y = .35;
  if (!U.raiseGl) { U.raiseGl = L.mesh(new THREE.CylinderGeometry(.035, .03, .1, 10), L.mat(0xc8d8c8, .1, .2), [0, 0, 0], [0, 0, 0]); B.inHand(m, U.raiseGl, 1, [.02, -.36, 0], [0, 0, Math.PI / 2 - .4]); }
  if (lt < d * .5) ct('cafe', lt, d * .5, [-3.0, 1.5, -.2, -5.9, 2.0, -1.5], [-3.4, 1.55, -.6, -5.9, 2.1, -1.5], [36, 34]); else camHead(m, lt - d * .5, d * .5, [1.0, .02, -.55], [.85, .01, -.45], [30, 28], [0, -.05, 0]); };
// 67 a complicated population: pull back from one man to many
SHOTS[67] = (t, lt, d) => { parisLook('day', [0xd8dce0, .002], 1.6, 2.2); const ppl = [U.walker, U.crowd[0], U.crowd[3], U.gendarmes[0], U.crowd[6], U.crowd[9], U.royals[0], U.crowd[12], U.crowd[15], U.spy, U.crowd[1], U.crowd[18]];
  ppl.forEach((m, i) => { const x = -6 + (i % 6) * 2.4 + ((i * 7) % 3) * .3, z = 6 + Math.floor(i / 6) * 2.6; stand('paris', m, x, z, [((i * 5) % 3 - 1) * .3, 1], t + i, { look: Math.sin(t * .5 + i) * .3 }); if (m.userData.rifle) N.act(m, t, 'shoulder'); });
  const h = headPos(U.walker), k = ease(clamp(lt / d)); camAt(V3(h.x + lerp(.3, 3, k), h.y + lerp(0, .6, k), h.z + lerp(1.1, 12, k)), V3(lerp(h.x, Z.POS.paris[0] + 0, k), lerp(h.y - .05, 1.4, k), lerp(h.z, Z.POS.paris[1] + 7, k)), lerp(30, 44, k));
  overlay(c => sepia(c, (1 - clamp(lt / 1.4)) * .7)); };
// 68 politics: an argument at the table
SHOTS[68] = (t, lt, d) => { cafeLook(t); tableGroup(t); const a = U.demis[3], b = U.demis[4]; const ps = Math.abs(Math.sin(t * 4.5)); a.userData.rig.arms[1].sh.rotation.set(-.25, 0, .75 + ps * .6); a.userData.rig.arms[1].el.rotation.z = .5; a.userData.rig.spine.rotation.z = .15; N.act(b, t, 'armsCross'); b.userData.rig.head.rotation.y = -.2;
  ct('cafe', lt, d, [-.5, 1.4, 3.6, -.5, 1.1, 1.4], [.1, 1.35, 3.3, -.5, 1.1, 1.4], [38, 36]); };
// 69 not every veteran a Bonapartist: one turns away from the print
SHOTS[69] = (t, lt, d) => { cafeLook(t); tableGroup(t); const m = U.demis[8]; const p0 = [2.4, -2.0], pm = [.3, -2.3], p1 = [-.45, -4.0]; const k = clamp((lt - .6) / (d - .6)); if (lt < .6) { stand('cafe', m, p0[0], p0[1], [-1, -.1], t); m.position.y = 0; } else if (k < .55) walk('cafe', m, p0, pm, k / .55, t, { speed: 5, always: true }); else walk('cafe', m, pm, p1, (k - .55) / .45, t, { speed: 5 }); U.cStools[8].position.set(1.9, 0, -1.2); U.door.rotation.y = -clamp((lt - 2.5) / 1) * 1.2;
  ct('cafe', lt, d, [3.0, 1.6, 2.6, .6, 1.2, -2.4], [2.6, 1.6, 2.2, 0, 1.2, -3.0], [42, 40]); };
// 70 wants: command, or security (split screen)
SHOTS[70] = (t, lt, d) => { OV.split = [() => { studyLook(t); const o = U.offS; at(o, 0, 0, -1.95, facing([0, 1])); pose(o, t, { sit: true }); N.act(o, t, 'read'); o.position.y = 0; U.letter.position.set(-60, 0, 0); if (!U.letter2) { U.letter2 = L.mesh(new THREE.PlaneGeometry(.22, .3), new THREE.MeshToonMaterial({ map: N.TT(['Monseigneur,', '', 'J\'ai l\'honneur de', 'solliciter un', 'commandement…'], { w: 512, h: 700, size: 44, bg: '#f2ead4', fg: '#2a2a40' }), gradientMap: GRAD, side: THREE.DoubleSide }), [0, 0, 0], [0, 0, 0]); U.letter2.userData.noToon = true; B.inHand(o, U.letter2, 1, [.1, -.34, -.12], [0, -Math.PI / 2, 0]); } U.letter2.visible = true; ct('study', lt, d, [0, 1.45, .2, 0, 1.25, -1.9], [0, 1.4, -.1, 0, 1.25, -1.9], [40, 38]); },
  () => { villageLook('grey', [0xc8c8c4, .004], 1.4, 1.3, 0xe8e8e8, [-60, 70, 40], -50, 10); if (U.vBench) at(U.vBench, -51, 0, 8.4, 0); const p = U.poor; at(p, -51, 0, 8.4, facing([0, -1])); pose(p, t, { sit: true, nod: -.3, armL: .45, elL: 1.1, armR: .45, elR: 1.15 }); U.coins.position.set(-50.7, .78, 8.0); ct('village', lt, d, [-51, 1.25, 6.3, -51, .9, 8.3], [-51, 1.2, 6.5, -51, .9, 8.3], [40, 38]); }];
  overlay(c => { G.tag(c, 'A NEW COMMAND', L.W / 4, L.H - 70, 32, '#f2e8d2', fade(lt, d)); G.tag(c, 'FINANCIAL SECURITY', L.W * 3 / 4, L.H - 70, 32, '#f2e8d2', fade(lt - .6, d - .6)); }); };
// 71 accommodated: a former imperial officer salutes the white flag
SHOTS[71] = (t, lt, d) => { parisLook('day', [0xd8dce0, .002], 1.6, 2.2); const o = U.gendarmes[1]; stand('paris', o, 2, -28, [0, -1], t, { salute: lt > .6, still: true }); put('paris', U.royalFlag, 4.2, -31.5); flagUpd(U.royalFlag.userData.flag, t, .3);
  U.royals.slice(0, 6).forEach((m, i) => { stand('paris', m, -3 + i * 1.0, -31.6, [0, 1], t + i * .2, { still: true }); N.act(m, t, 'order'); });
  ct('paris', lt, d, [-2.2, 1.55, -25.6, 2.6, 1.7, -30.4], [-1.8, 1.55, -25.0, 2.8, 1.7, -30.4], [40, 38]); };
// 72 hostile: the proclamation crumpled
SHOTS[72] = (t, lt, d) => { cafeLook(t); tableGroup(t); const m = U.demis[5]; U.proclam.visible = true; if (U.proclam.parent !== m.userData.rig.arms[1].el) B.inHand(m, U.proclam, 1, [.12, -.36, -.06], [0, -Math.PI / 2, 0]); const k = clamp((lt - .8) / .8);
  m.userData.rig.arms[1].sh.rotation.set(-.4, 0, .9); m.userData.rig.arms[1].el.rotation.z = 1.2; U.proclam.scale.set(1, 1 - k * .7, 1 - k * .6); U.proclam.rotation.z = Math.PI + k * .8; m.userData.rig.head.rotation.z = -.15;
  camHead(m, lt, d, [1.1, .0, .55], [.95, -.02, .45], [32, 30], [0, -.2, 0]); };
// 73 conspiracy: whispering by candlelight, a listener at the door
SHOTS[73] = (t, lt, d) => { cafeLook(t, true); const p = U.tables[0].position; [[0, -.7, 0, [1, 0]], [1, .7, 0, [-1, 0]], [2, 0, -.6, [0, 1]]].forEach(([i, dx, dz, f]) => { const m = seat(i, p.x + dx, p.z + dz, f, t, { lean: .25, nod: -.15 }); });
  light(0, 'cafe', p.x, 1.1, p.z, 10, 0xffa040, 6); stand('cafe', U.spyC, -.3, -3.9, [-1, .4], t, { look: .4 }); U.spyC.position.y = 0; U.door.rotation.y = -.35;
  ct('cafe', lt, d, [p.x + 2.6, 1.5, p.z + 2.2, p.x - .2, 1.0, p.z - .6], [p.x + 2.2, 1.45, p.z + 1.8, p.x - .3, 1.0, p.z - .8], [40, 38]); };
// 74 living beneath suspicion: followed at night
SHOTS[74] = (t, lt, d) => { parisLook('night', [0x141c30, .01], .7, .4); U.winP.emissive.set(0x8a6020); U.lamps.forEach(l => l.userData.glass.material.color.set(0xffd890)); light(0, 'paris', 13, 3.2, 12, 20, 0xffc070, 14); light(1, 'paris', -13, 3.2, 1, 16, 0xffc070, 14); light(2, 'paris', 13, 3.2, -10, 14, 0xffc070, 14);
  walk('paris', U.walker, [10, 18], [10, 2], lt / (d + 2), t, { speed: 5.5 }); walk('paris', U.spy, [9, 30], [9, 14], lt / (d + 2), t, { speed: 5.5 });
  ct('paris', lt, d, [3, 1.7, 6, 10, 1.4, 18], [3.4, 1.7, 4.5, 10, 1.4, 14], [40, 38]); };
// 75 prominent commanders in danger
SHOTS[75] = (t, lt, d) => { OV.noGL = true; overlay(c => { c.fillStyle = '#1a140e'; c.fillRect(0, 0, L.W, L.H); G.paperTex(c, .3); const P = [['NEY', 'Marshal'], ['LABÉDOYÈRE', 'General'], ['BRUNE', 'Marshal'], ['MOUTON-DUVERNET', 'General'], ['DROUET D\'ERLON', 'General']];
  P.forEach(([n, r], i) => { const x = 260 + i * 350, y = 470, a = clamp((lt - .2 - i * .3) / .4); if (a <= 0) return; c.save(); c.globalAlpha = a; c.fillStyle = '#2a2018'; c.strokeStyle = i === 0 ? '#f2c050' : '#8a7a5a'; c.lineWidth = i === 0 ? 7 : 4; c.beginPath(); c.ellipse(x, y, 120, 150, 0, 0, 7); c.fill(); c.stroke(); c.restore();
    portrait(c, x, y, i, a); M.label(c, n, x, y + 200, n.length > 11 ? 24 : 32, i === 0 ? '#f2c050' : '#f2e8d2', a); M.label(c, r, x, y + 236, 22, '#c8b898', a); }); M.vignette(c, .45); }); };
function portrait(c, x, y, i, a) { c.save(); c.globalAlpha = a; c.beginPath(); c.ellipse(x, y, 112, 142, 0, 0, 7); c.clip(); const g = c.createRadialGradient(x, y - 30, 10, x, y, 160); g.addColorStop(0, '#6a5a44'); g.addColorStop(1, '#2a2018'); c.fillStyle = g; c.fillRect(x - 130, y - 160, 260, 320);
  c.fillStyle = ['#1c2a58', '#22386e', '#1c2a58', '#22386e', '#22386e'][i]; c.beginPath(); c.moveTo(x - 110, y + 150); c.quadraticCurveTo(x - 90, y + 40, x, y + 35); c.quadraticCurveTo(x + 90, y + 40, x + 110, y + 150); c.fill(); c.fillStyle = '#d8b04a'; c.fillRect(x - 85, y + 60, 40, 10); c.fillRect(x + 45, y + 60, 40, 10);
  c.fillStyle = '#d8a882'; c.beginPath(); c.ellipse(x, y - 25, 46, 58, 0, 0, 7); c.fill(); c.fillStyle = i === 0 ? '#a85a2a' : ['', '#2a1e16', '#4a3a2a', '#1a1410', '#5a4a3a'][i]; c.beginPath(); c.ellipse(x, y - 62, 50, 30, 0, Math.PI, 0); c.fill(); c.fillRect(x - 50, y - 64, 12, 40); c.fillRect(x + 38, y - 64, 12, 40);
  c.fillStyle = '#1a1410'; c.beginPath(); c.arc(x - 16, y - 28, 4, 0, 7); c.arc(x + 16, y - 28, 4, 0, 7); c.fill(); c.fillRect(x - 10, y + 5, 20, 3); c.fillStyle = '#f0e8d8'; c.fillRect(x - 22, y + 30, 44, 12); c.restore(); }
// 76 Marshal Ney
SHOTS[76] = (t, lt, d) => { studyLook(t); const n = U.neyM; stand('study', n, -.6, .6, [1, .8], t, { look: -.2 }); N.act(n, t, 'behind'); n.position.y = 0; U.sTri.position.set(-3.6, 0, -3.3);
  camHead(n, lt, d, [2.4, -.2, .7], [2.0, -.18, .5], [32, 30], [0, -.3, 0]);
  overlay(c => { G.caption(c, 'MARSHAL MICHEL NEY', '1769 – 1815', fade(lt, d + .3)); const a = clamp((lt - 2.2) / .4); G.tag(c, '1814 · SERVES THE KING', L.W - 380, 140, 28, '#f2e8d2', a); G.tag(c, '1815 · JOINS NAPOLEON', L.W - 380, 200, 28, '#f2c050', clamp((lt - 3.4) / .4)); }); };
// 77 arrest
SHOTS[77] = (t, lt, d) => { parisLook('dawn', [0xd8c0b0, .004], 1.3, 1.5); const k = clamp(lt / d); U.nCoach.position.set(-6, 0, 8); U.nCoach.rotation.y = facing([0, -1]); U.nCoach.userData.update(0); U.nCoachH.forEach((h, i) => { h.position.set(-6 + (i - .5) * .9, 0, 3.8); h.rotation.y = facing([0, -1]); h.userData.update(t + i, 0); });
  walk('paris', U.neyP, [4, 14], [-3.6, 9.2], k * .95, t, { speed: 4.5 }); U.gendarmes.forEach((gm, i) => walk('paris', gm, [4 + (i ? 1.0 : -.2), 14 + (i ? .9 : 1.4)], [-3 + (i ? 1.2 : 0), 9.4 + (i ? .8 : 1.5)], k * .95, t + i, { speed: 4.5 }));
  ct('paris', lt, d, [3.5, 1.7, 3.6, -.5, 1.4, 11], [2.2, 1.65, 4.4, -1.8, 1.4, 10.4], [40, 38]); overlay(c => G.caption(c, 'ARRESTED', 'AUGUST 1815', fade(lt, d + .3))); };
// peers helpers
function peersLook(t) { show('peers'); lk('peers', 'interior', null, 1.7, .3, 0xfff0dc, [-10, 20, 10], 0, 0, [0xf4ece0, 0x6a5a48]); light(0, 'peers', -6, 8, -2, 40, 0xfff0d8, 20); light(1, 'peers', 6, 8, -2, 40, 0xfff0d8, 20); light(2, 'peers', 0, 5, 6, 30, 0xffe8d0, 18);
  U.peerMen.forEach((m, i) => { pose(m, t + i, { sit: true, nod: Math.sin(t * .7 + i) * .04, look: Math.sin(t * .3 + i) * .15 }); m.position.y = m.userData.seatY; }); pose(U.presid, t, { sit: true, nod: -.05 }); U.presid.position.y = 1.2;
  pose(U.neyT, t, { still: true }); N.act(U.neyT, t, 'behind'); U.guardsT.forEach(g => { pose(g, t, { still: true }); N.act(g, t, 'order'); }); }
SHOTS[78] = (t, lt, d) => { peersLook(t); ct('peers', lt, d, [0, 4.5, 9, 0, 1.5, -6], [0, 3.6, 6, 0, 1.6, -6], [44, 40]); overlay(c => G.caption(c, 'THE CHAMBER OF PEERS', 'TRIAL FOR TREASON · DECEMBER 1815', fade(lt, d + .3))); };
// 79 verdict
SHOTS[79] = (t, lt, d) => { OV.noGL = true; overlay(c => { c.fillStyle = '#1e1610'; c.fillRect(0, 0, L.W, L.H); G.doc(c, lt, [['CHAMBRE DES PAIRS', 42, 'b'], ['Arrêt du 6 décembre 1815', 26, 'i'], ['', 16], ['Le maréchal Michel Ney', 32, 'i'], ['est déclaré coupable', 32, 'i'], ['de haute trahison,', 32, 'i'], ['et condamné à la peine de mort.', 32, 'i']], { cps: 120, w: 1000, h: 680, seal: [2.6, 340, 220, ''], sealCol: '#5a1a14', sealFleur: true }); M.vignette(c, .45); }); };
// 80 former comrades among the judges
SHOTS[80] = (t, lt, d) => { peersLook(t); const a = lerp(.6, 2.4, ease(clamp(lt / d))); ct('peers', 0, 1, [Math.cos(a) * 3.2, 2.0, -6 + Math.sin(a) * 3.2, Math.cos(a) * 8, 1.0, -6 + Math.sin(a) * 8], [Math.cos(a) * 3.2, 2.0, -6 + Math.sin(a) * 3.2, Math.cos(a) * 8, 1.0, -6 + Math.sin(a) * 8], [38, 38]); };
// execution helpers
function execLook(t) { show('exec'); U.neyE.position.set(0, 0, -4.6); lk('exec', 'winter', [0xc8ccd0, .025], 1.5, .8, 0xe8e8f0, [-30, 50, 40], 0, 0, [0xd8dce4, 0x6a6a68]); pose(U.neyE, t, { still: true }); N.act(U.neyE, t, 'heart'); pose(U.eOff, t, {}); U.onlook.forEach((m, i) => pose(m, t + i, {})); U.birds.forEach(b => b.position.y = -60); U.hatE.position.y = -60; }
SHOTS[81] = (t, lt, d) => { execLook(t); U.squad.forEach(m => { pose(m, t, {}); N.act(m, t, lt > .6 ? 'aim' : 'shoulder'); }); U.eOff.userData.rig.arms[1].sh.rotation.z = lt > 1.2 ? -2.4 : .2;
  ct('exec', lt, d, [12, 1.6, 1, 0, 1.3, -1], [11, 1.6, 1.6, 0, 1.3, -1], [42, 40]); overlay(c => G.caption(c, 'PARIS', '7 DECEMBER 1815', fade(lt, d + .3))); };
// 82 decades of campaigning
SHOTS[82] = (t, lt, d) => { OV.noGL = true; overlay(c => { const pr = G.view(14, 49, 22); G.europe(c, pr, { frA: .6 }); const B2 = [['ELCHINGEN 1805', 10.1, 48.45], ['JENA 1806', 11.6, 50.93], ['FRIEDLAND 1807', 21.0, 54.45], ['SPAIN 1808–11', -4.5, 40.6], ['BORODINO 1812', 35.8, 55.5], ['WATERLOO 1815', 4.4, 50.68]];
  B2.forEach(([n, lo, la], i) => { const a = clamp((lt - .3 - i * .55) / .35); if (a <= 0) return; const [x, y] = pr(lo, la); c.save(); c.globalAlpha = a; c.fillStyle = '#b8241c'; c.strokeStyle = '#f2e8d2'; c.lineWidth = 3; c.beginPath(); c.arc(x, y, 10, 0, 7); c.fill(); c.stroke(); c.restore(); G.tag(c, n, x, y - 26, 24, '#fff4e0', a); });
  M.vignette(c, .45); G.title(c, '"THE BRAVEST OF THE BRAVE"', 'MARSHAL NEY · IN SERVICE 1787 – 1815', clamp(lt / .4)); }); };
// 83 the settlement: smoke drifts along the empty wall
SHOTS[83] = (t, lt, d) => { execLook(t); U.neyE.position.y = -60; U.squad.forEach(m => { pose(m, t, {}); N.act(m, t, 'order'); });
  U.eSmoke.forEach((s, i) => { s.visible = true; s.userData.update(.9 + lt * .4, Z.wp('exec', -4 + i * .8, 1.3, 2 - (i % 3) * .5 - lt * .3), V3(.2, 0, -1)); });
  U.birds.forEach((b, i) => { const k = lt * (3 + i % 3); b.position.set(Z.POS.exec[0] - 20 + i * 4 + k * 2, 9 + k * 1.5 + (i % 3), Z.POS.exec[1] - 20 - i); b.children.forEach((w, j) => { if (j < 2) w.rotation.x = (j ? -1 : 1) * Math.sin(t * 18 + i) * .6; }); });
  ct('exec', lt, d, [-9, 1.8, 11, 0, 1.6, -3], [-8, 1.9, 10, 1, 1.9, -3], [42, 40]); };
// 84 exceptional among the marshals
SHOTS[84] = (t, lt, d) => { OV.noGL = true; overlay(c => { c.fillStyle = '#1a140e'; c.fillRect(0, 0, L.W, L.H); G.paperTex(c, .3); const n = 26;
  for (let i = 0; i < n; i++) { const x = 330 + (i % 9) * 158, y = 300 + Math.floor(i / 9) * 210, a = clamp((lt - i * .03) / .3), hl = i === 11; c.save(); c.globalAlpha = a * (hl || lt < 1.2 ? 1 : .45); c.fillStyle = hl && lt > 1.2 ? '#b8241c' : '#8a7a5a'; c.beginPath(); c.arc(x, y - 30, 26, 0, 7); c.fill(); c.beginPath(); c.moveTo(x - 50, y + 60); c.quadraticCurveTo(x, y - 10, x + 50, y + 60); c.fill(); c.restore(); if (hl) M.label(c, 'NEY', x, y + 100, 30, '#f2c050', clamp((lt - 1.2) / .4)); }
  M.label(c, 'NAPOLEON\'S MARSHALS', L.W / 2, 140, 44, '#f2e8d2', clamp(lt / .4)); M.vignette(c, .45); }); };
// 85 service became evidence: the baton by candlelight
SHOTS[85] = (t, lt, d) => { studyLook(t, true); U.baton.position.set(.1, .835, -1.25); U.baton.rotation.set(0, .5, 0); U.sBour.position.set(-.9, 0, -2.6); U.sBour.userData.flag.userData.update(t, .03); U.cands.forEach(c => c.position.y = .79); U.sChair.position.y = -60;
  ct('study', lt, d, [1.4, 1.45, .7, -.5, 1.3, -2.2], [1.05, 1.4, .35, -.5, 1.3, -2.2], [40, 36]); };
