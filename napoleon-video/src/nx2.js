// ===================== NAPOLEON 2: abdication, restoration, the Army of the Loire (cues 25-52) =====================
import * as L from './lib3.js';
import * as M from './maps.js';
import * as N from './nap.js';
import * as Z from './napsets.js';
import * as B from './napbuild.js';
import * as G from './napmaps.js';
import * as F from './napfx.js';
const { THREE, cam, U, V3, at, lerp, clamp, ease, show, fx, overlay, OV, pose, facing, SETS } = L;
const { ct, put, light, hide, hAt } = Z, { fade, lk, headPos, camAt, camHead, walk, stand, hideAll, flagUpd, sepia } = F;
export const RANGE = { from: 25, to: 52 };
export const SHOTS = {};
export async function build() { Z.skies(); B.parisSet(); B.studySet(); B.fieldSet(); B.roadSet(); B.loireSet(); B.studioSet(); }
function parisLook(sky = 'day', fog = [0xd8dce0, .0025], hemi = 1.5, sun = 2.2, sunCol = 0xfff0dc) { show('paris'); lk('paris', sky, fog, hemi, sun, sunCol, [-60, 70, 50], 0, -20); U.winP.emissive.set(0); hideAll([...U.crowd, ...U.royals, ...U.prussP, ...U.mob, U.fugitive, U.spy, U.walker, ...U.gendarmes, U.coach, ...U.coachH, U.nCoach, ...U.nCoachH]); U.escort.forEach(h => h.position.y = -60); U.royalFlag.position.y = -60; U.prFlagP.position.y = -60; U.cBlock.position.y = -60; U.prBlockP.position.y = -60; U.palace.userData.flag.visible = true; U.palBour.visible = false; flagUpd(U.palace.userData.flag, 0); }
function crowdAt(n, x0, z0, cols, sp, dir, t, o = {}) { U.crowd.slice(0, n).forEach((m, i) => { const x = x0 + (i % cols) * sp + ((i * 7) % 3) * .3, z = z0 + Math.floor(i / cols) * sp * 1.1 + ((i * 5) % 3) * .2; put('paris', m, x, z, facing(dir) + ((i * 3) % 5 - 2) * .12); pose(m, t + i, { look: Math.sin(t * .7 + i) * .3 }); if (o.wave && i % 3 === 1) N.act(m, t + i, 'wave'); }); }
// 25 Napoleon reaches Paris
SHOTS[25] = (t, lt, d) => { parisLook('dawn', [0xe0c8b0, .004], 1.3, 1.6, 0xffd0a0); const z = 25 - lt * 6.5; U.nCoach.position.set(-1.2, 0, z); U.nCoach.rotation.y = facing([0, -1]); U.nCoach.userData.update(lt * 6.5);
  U.nCoachH.forEach((h, i) => { h.position.set(-1.2 + (i - .5) * .9, 0, z - 4.2); h.rotation.y = facing([0, -1]); h.userData.update(t + i * .3, 2, .9); });
  ct('paris', lt, d, [7, 1.5, 30, -1, 1.8, 10], [6.5, 1.5, 28, -1, 2.0, 6], [44, 42]); overlay(c => G.caption(c, 'PARIS', '21 JUNE 1815', fade(lt, d + .3))); };
// 26 abdication
function studyLook(t, night = false) { show('study'); lk('study', 'interior', null, night ? .8 : 1.6, .3, 0xfff0dc, [-10, 20, 10], 0, 0, [0xf0ece0, 0x6a5a48]); light(0, 'study', -3.6, 2.6, -.4, night ? 8 : 14, 0xe8eef8, 12); light(1, 'study', .2, 1.4, -1.2, night ? 14 : 6, 0xffb060, 6); light(2, 'study', 4.2, 1.0, 0, 10, 0xff9040, 8);
  U.fireF.userData.update(t); hideAll([U.louis, U.offS]); U.trunk.position.y = -60; U.baton.position.y = -60; U.letter.position.y = -60; U.napS.position.y = -60; U.armchair.position.y = -60; U.sTri.position.y = 0; U.sBour.position.y = -60; U.decree.visible = true; }
SHOTS[26] = (t, lt, d) => { studyLook(t); U.napS.position.set(0, 0, -1.95); U.napS.rotation.y = facing([0, 1]); pose(U.napS, t, { sit: true, write: lt > .4, nod: -.15 }); U.napS.position.y = 0;
  ct('study', lt, d, [1.9, 1.5, 1.2, 0, 1.0, -1.6], [1.4, 1.35, .6, 0, 1.0, -1.6], [36, 32]); overlay(c => G.caption(c, 'ABDICATION', '22 JUNE 1815', fade(lt, d + .3))); };
// 27 orphan army: bivouac at dusk around the eagle
function loireLook(sky = 'summer', fog = [0xd8dcd0, .0018], hemi = 1.5, sun = 2.4, sunCol = 0xfff0dc, sunPos = [-60, 70, 40], tx = 0, tz = 0) { show('loire'); U.lEagle.rotation.set(0, 0, 0); lk('loire', sky, fog, hemi, sun, sunCol, sunPos, tx, tz);
  hideAll([...U.lMen, ...U.lOff, U.lDrum, ...U.royalLine]); U.lCourier.position.y = -60; U.lEagle.position.y = -60; U.lBour.position.y = -60; U.fires.forEach(f => f.userData.fire.userData.update(0)); U.lBlocks.forEach(b => b.userData.update(0)); }
function fireSmoke(t, idx) { idx.forEach(i => { const f = U.fires[i], s = U.lSmoke[i]; s.visible = true; s.userData.update(t + i, Z.wp('loire', f.position.x, 1, f.position.z)); f.userData.fire.userData.update(t + i); }); }
function sitRing(men, cx, cz, r, t, a0 = 0) { men.forEach((m, i) => { const a = a0 + i / men.length * Math.PI * 2, x = cx + Math.cos(a) * r, z = cz + Math.sin(a) * r; put('loire', m, x, z, facing([-Math.cos(a), -Math.sin(a)])); pose(m, t + i, { look: Math.sin(t * .4 + i) * .2 }); N.act(m, t, 'groundSit'); N.act(m, t, 'nogun'); }); }
SHOTS[27] = (t, lt, d) => { loireLook('evening', [0xc8a080, .004], 1.1, 1.4, 0xffb070, [-200, 40, 60], -10, -10); fireSmoke(t, [0, 3, 4]); const f = U.fires[0];
  sitRing(U.lMen.slice(0, 6), f.position.x, f.position.z, 1.6, t, .3); const st = U.lMen[6]; stand('loire', st, f.position.x + 2.6, f.position.z - 2.2, [-1, 1], t, {}); N.act(st, t, 'shoulder');
  put('loire', U.lEagle, f.position.x + 3.4, f.position.z - 1.4); flagUpd(U.lEagleF, t, .12); light(0, 'loire', f.position.x, 1.2, f.position.z, 18, 0xffa040, 10);
  const a = .6 + lt * .05; ct('loire', lt, d, [f.position.x + Math.cos(a) * 7, 2.3, f.position.z + Math.sin(a) * 7, f.position.x + 1, 1.0, f.position.z - .5], [f.position.x + Math.cos(a + .3) * 6, 2.0, f.position.z + Math.sin(a + .3) * 6, f.position.x + 1, 1.0, f.position.z - .5], [38, 36]); };
// 28 fighting continues: skirmish behind a low wall
SHOTS[28] = (t, lt, d) => { show('field'); lk('field', 'summer', [0xd8dcd0, .004], 1.5, 2.3, 0xfff0dc, [-60, 70, 40], -60, 40); fieldReset();
  if (!U.lowWall) { U.lowWall = new THREE.Group(); L.mesh(new THREE.BoxGeometry(.6, .9, 14), L.pbr('grey_plaster_02', [1, 6], { color: 0x9a9080 }), [0, .3, .5], [0, 0, 0], U.lowWall); for (let i = 0; i < 28; i++) L.mesh(new THREE.BoxGeometry(.66, .14, .5), L.mat(0x8a8274, .9), [0, .78, i * .5 - 6.25], [0, 0, (i % 3 - 1) * .05], U.lowWall); SETS.field.add(U.lowWall); }
  put('field', U.lowWall, -60, 40, 0); U.lowWall.position.y -= .1; const men = U.fren.slice(0, 6); men.forEach((m, i) => { put('field', m, -61.0, 36 + i * 1.3, 0); pose(m, t + i, { kneel: true }); N.act(m, t, i % 2 ? 'aim' : 'shoulder'); m.userData.rig.spine.rotation.z = .1; });
  F.volley(men.filter((m, i) => i % 2), U.volley, U.flash, lt, .9); stand('field', U.fOff, -63, 38.5, [1, .2], t, { point: true }); U.fieldHorse.position.y = -60;
  const sm = U.fSmoke[0]; sm.visible = true; sm.userData.update(t, Z.wp('field', -20, hAt('field', -20, 40) + 1, 40));
  ct('field', lt, d, [-58, hAt('field', -58, 46) + 1.2, 46.5, -61, hAt('field', -61, 38) + .9, 38], [-57.4, hAt('field', -57, 45) + 1.15, 45.2, -61, hAt('field', -61, 38) + .9, 38.2], [40, 38]); };
function fieldReset() { hideAll([...U.brits, ...U.guards, U.drummer, ...U.fren, U.fOff, ...U.pruss, ...U.wounded, ...U.prison, ...U.cav]); U.eagle.position.y = -60; U.ukFlag.position.y = -60; U.prFlag.position.y = -60; U.lion.visible = false; [...U.fGuns, ...U.bGuns, U.brokenGun].forEach(c => c.position.y = -60); U.gBlocks.forEach(b => b.position.y = -60); U.fBlocks.forEach(b => b.position.y = -60); U.pBlocks.forEach(b => b.position.y = -60); }
// 29 under arms: a formation at attention
SHOTS[29] = (t, lt, d) => { loireLook('summer', [0xd8dcd0, .002], 1.5, 2.4, 0xfff0dc, [-60, 70, 40], 0, -60); const men = U.lMen.slice(0, 16);
  men.forEach((m, i) => { const r = Math.floor(i / 8), c = i % 8; stand('loire', m, -6 + c * 1.0, -58 + r * 1.2, [0, 1], t + i * .2, { still: true }); N.act(m, t, 'order'); });
  const o = U.lOff[0]; walk('loire', o, [-8, -54.5], [4, -54.5], lt / d, t, { speed: 4.5 }); put('loire', U.lEagle, -7.5, -58.6); flagUpd(U.lEagleF, t, .2);
  ct('loire', lt, d, [6, 1.6, -50.5, -2, 1.5, -58], [4.8, 1.6, -50.8, -3, 1.5, -58], [40, 38]); };
// 30 coalition advance map
SHOTS[30] = (t, lt, d) => { OV.noGL = true; overlay(c => { const pr = G.viewLerp([4, 48.5, 9.5], [3.2, 47.6, 10.5], ease(clamp(lt / d))); G.europe(c, pr); const P = (lo, la) => pr(lo, la);
  G.arrow(c, P(4.4, 50.9), P(2.9, 49.3), ease(clamp((lt - .3) / 1.2)), '#b8241c', 16); G.tag(c, 'BRITISH & PRUSSIANS', ...P(4.6, 51.35), 26, '#ffd0c8', clamp((lt - .6) / .4));
  G.arrow(c, P(8.6, 49.4), P(5.6, 48.6), ease(clamp((lt - 1.4) / 1.2)), '#4a4a4a', 16); G.arrow(c, P(8.4, 47.6), P(5.8, 47.1), ease(clamp((lt - 1.8) / 1.2)), '#4a4a4a', 16); G.tag(c, 'AUSTRIANS & RUSSIANS', ...P(9.2, 50.1), 26, '#e8e8e8', clamp((lt - 2.0) / .4));
  G.city(c, pr, 'Paris', { a: clamp((lt - .1) / .3), size: 30 }); if (lt > 3.2) { const k = clamp((lt - 3.2) / .5), [x, y] = P(2.35, 48.86); c.save(); c.globalAlpha = k; c.strokeStyle = '#f2c050'; c.lineWidth = 4; c.setLineDash([10, 8]); c.beginPath(); c.arc(x, y, 60 + Math.sin(lt * 3) * 4, 0, 7); c.stroke(); c.restore(); G.tag(c, 'NEGOTIATIONS', x, y + 105, 28, '#f2c050', k); }
  M.vignette(c, .45); G.title(c, 'FRANCE · JUNE–JULY 1815', 'THE COALITION ADVANCES', clamp(lt / .4)); }); };
// 31 Paris capitulates: Prussian columns in the streets
SHOTS[31] = (t, lt, d) => { parisLook('grey', [0xc8cccc, .003], 1.6, 1.4); const adv = lt * 1.3;
  U.prussP.forEach((m, i) => { const r = Math.floor(i / 4), c = i % 4; put('paris', m, -2.2 + c * 1.1, 40 - adv + r * 1.3, facing([0, -1])); pose(m, t + i * .1, { walk: true, speed: 5.5 }); N.act(m, t, 'shoulder'); });
  put('paris', U.prFlagP, -3.4, 38.6 - adv); flagUpd(U.prFlagP.userData.flag, t, .25); U.prBlockP.position.set(0, 0, 55 - adv); U.prBlockP.rotation.y = facing([0, -1]); U.prBlockP.userData.update(t, { march: true });
  U.crowd.slice(0, 16).forEach((m, i) => { const s = i % 2 ? 1 : -1, z = 30 + Math.floor(i / 2) * 2.2; put('paris', m, s * (8.5 + (i % 3) * .7), z, facing([-s, 0])); pose(m, t + i, {}); });
  ct('paris', lt, d, [4.5, 1.8, 24, 0, 1.6, 40], [4, 1.8, 22.5, -1, 1.6, 37], [44, 42]); overlay(c => G.caption(c, 'PARIS CAPITULATES', 'EARLY JULY 1815', fade(lt, d + .3))); };
// 32 Louis XVIII returns
SHOTS[32] = (t, lt, d) => { parisLook('day', [0xd8dce0, .002], 1.6, 2.3); U.palace.userData.flag.visible = false; U.palBour.visible = true; flagUpd(U.palBour, t, .3); const z = 26 - lt * 4;
  U.coach.position.set(0, 0, z); U.coach.rotation.y = facing([0, -1]); U.coach.userData.update(lt * 4); U.coachH.forEach((h, i) => { h.position.set((i % 2 - .5) * .9, 0, z - 4.0 - Math.floor(i / 2) * 2.6); h.rotation.y = facing([0, -1]); h.userData.update(t + i * .2, 1); });
  U.escort.forEach((h, i) => { h.position.set((i % 2 ? 2.6 : -2.6), 0, z - 9 + Math.floor(i / 2) * 11); h.rotation.y = facing([0, -1]); h.userData.update(t + i, 1); pose(h.userData.rider, t, {}); N.act(h.userData.rider, t, 'ride'); });
  U.crowd.slice(0, 30).forEach((m, i) => { const s = i % 2 ? 1 : -1, z2 = 2 + Math.floor(i / 2) * 2.0; put('paris', m, s * (6.5 + (i % 3) * .8), z2, facing([-s, 0])); pose(m, t + i, { look: s * .3 }); if (i % 5 === 1) N.act(m, t + i, 'cheer'); else if (i % 3 === 0) N.act(m, t + i, 'wave'); });
  U.cBlock.position.set(-12, 0, 18); U.cBlock.rotation.y = 0; U.cBlock.userData.update(t);
  ct('paris', lt, d, [5.5, 2.4, 2, -1, 3, 22], [4.5, 2.2, -2, -1, 3, 18], [46, 44]); overlay(c => G.caption(c, 'LOUIS XVIII RETURNS', '8 JULY 1815', fade(lt, d + .3))); };
// 33 first restoration timeline
SHOTS[33] = (t, lt, d) => { OV.noGL = true; overlay(c => { G.timeline(c, lt, [['1814', 'FIRST ABDICATION', null, '#22386e', .2], ['1814', 'BOURBONS RESTORED', 'LOUIS XVIII', '#f2f0ea', 1.6], ['1815', 'ESCAPE FROM ELBA', 'THE HUNDRED DAYS', '#b8241c', 3.4]], { dur: 3.6, icon: (c2, i, x, y, a) => { c2.save(); c2.globalAlpha = a; if (i === 1) G.fleurGlyph(c2, x, y, 4.2, '#f2e8d2'); else G.eagleGlyph(c2, x, y, 3.6, '#d8b04a'); c2.restore(); } }); }); };
// 34 the flight of the eagle: Elba to Paris
SHOTS[34] = (t, lt, d) => { OV.noGL = true; overlay(c => { const pr = G.view(6.2, 45.6, 9.6); G.europe(c, pr); const route = [[10.3, 42.77], [8.8, 43.1], [7.07, 43.57], [6.2, 44.1], [5.72, 45.19], [4.83, 45.76], [3.6, 47.0], [2.35, 48.86]];
  G.pathLine(c, pr, route, ease(clamp((lt - .3) / 3.2)), '#b8241c', 7); G.city(c, pr, 'Elba', { a: 1, dot: '#22386e' }); G.city(c, pr, 'Golfe-Juan', { a: clamp((lt - .9) / .3), dy: 34 }); G.city(c, pr, 'Grenoble', { a: clamp((lt - 1.7) / .3), dx: -70, dy: 8 }); G.city(c, pr, 'Lyon', { a: clamp((lt - 2.3) / .3), dx: -50, dy: 8 }); G.city(c, pr, 'Paris', { a: clamp((lt - 3.3) / .3) });
  const q = ease(clamp((lt - .3) / 3.2)) * (route.length - 1), k = Math.min(route.length - 2, Math.floor(q)), f = q - k, a = pr(...route[k]), b = pr(...route[k + 1]); G.eagleGlyph(c, lerp(a[0], b[0], f), lerp(a[1], b[1], f) - 30, 2.6);
  M.vignette(c, .45); G.title(c, 'MARCH 1815', 'FROM ELBA TO PARIS', clamp(lt / .4)); }); };
// 35 soldiers rally to the emperor
SHOTS[35] = (t, lt, d) => { show('road'); lk('road', 'morning', [0xe0d8c8, .003], 1.5, 2.3, 0xffe8c8, [80, 50, 60], 0, 0); roadReset();
  put('road', U.napHorse, 6, 1.2, facing([-1, 0])); U.napHorse.userData.update(t, 0); pose(U.nap, t, { still: true }); N.act(U.nap, t, 'ride');
  U.walkers.slice(0, 18).forEach((m, i) => { const r = Math.floor(i / 6), c = i % 6; put('road', m, -1.5 - r * 1.3, -2.8 + c * 1.1, facing([1, 0])); pose(m, t + i * .3, {}); N.act(m, t + i * .4, lt > .5 + (i % 4) * .15 ? 'cheer' : 'shoulder'); });
  ct('road', lt, d, [1.0, 2.0, 9.0, 1.5, 1.6, 0], [1.6, 2.0, 8.4, 1.8, 1.6, 0], [46, 44]); overlay(c => G.caption(c, 'THE HUNDRED DAYS', 'MARCH 1815', fade(lt, d + .3))); };
function roadReset() { hideAll([...U.walkers, U.homeMan, U.sleeper]); U.napHorse.position.y = -60; U.rBlocks.forEach(b => b.position.y = -60); U.torches.forEach(tc => tc.visible = false); }
// 36 the king and his problem
SHOTS[36] = (t, lt, d) => { studyLook(t); U.decree.visible = false; U.sTri.position.y = -60; U.sBour.position.set(-3.6, 0, -3.3); U.sBour.userData.flag.userData.update(t, .05); U.armchair.position.set(3.2, 0, .6); U.armchair.rotation.y = facing([-1, -.2]);
  U.louis.position.set(3.15, 0, .6); U.louis.rotation.y = facing([-1, -.2]); pose(U.louis, t, { sit: true, look: -.2, nod: -.05, armL: .5, elL: .9, armR: .5, elR: .9 }); U.louis.position.y = .02;
  ct('study', lt, d, [-.6, 1.6, 2.8, 3.2, 1.2, .5], [.4, 1.45, 2.4, 3.2, 1.2, .5], [40, 34]); overlay(c => G.caption(c, 'LOUIS XVIII', 'KING OF FRANCE', fade(lt, d + .3))); };
// 37 loyalties: tricolour cockade beside the white one
function studioLook() { show('studio'); lk('studio', 'interior', null, .7, .4, 0xffe0b0, [10, 30, 20], 0, 0, [0xf0d8b8, 0x2a2018]); light(0, 'studio', 1, 1.6, .6, 6, 0xffc888, 6); light(1, 'studio', -1.2, 2, 1, 4, 0xd8e0ff, 6); U.hands.position.y = -60; U.cert.position.y = -60; U.medal.position.y = -60; U.shakoT.position.y = -60; }
SHOTS[37] = (t, lt, d) => { studioLook(); U.ckTri.position.set(-.18, .825, .1); U.ckWhite.position.set(.18, .825, .1); const k = ease(clamp(lt / d));
  ct('studio', lt, d, [-.5, 1.25, .75, -.05, .83, .1], [.45, 1.2, .7, .05, .83, .1], [30, 30]); }
// 38 challenge: a force capable of restoring Napoleon
SHOTS[38] = (t, lt, d) => { loireLook('storm', [0x8a8c90, .004], 1.2, 1.1, 0xd8dce8, [-60, 70, 40], 0, -60); const men = U.lMen.slice(0, 18);
  men.forEach((m, i) => { const r = Math.floor(i / 9), c = i % 9; stand('loire', m, -5 + c * 1.0, -60 + r * 1.2, [0, 1], t + i * .2, { still: true }); N.act(m, t, 'shoulder'); });
  put('loire', U.lEagle, 5, -59.6); flagUpd(U.lEagleF, t, .45); U.lBlocks.forEach(b => b.userData.update(t));
  ct('loire', lt, d, [-7, .5, -56.5, 2, 2.2, -60], [-4, .55, -56.0, 4, 2.4, -60], [40, 38]); };
// 39 the monarchy needs soldiers: royal infantry under the white flag
SHOTS[39] = (t, lt, d) => { parisLook('day', [0xd8dce0, .002], 1.6, 2.3); U.palace.userData.flag.visible = false; U.palBour.visible = true; flagUpd(U.palBour, t, .3); const adv = lt * 1.2;
  U.royals.forEach((m, i) => { const r = Math.floor(i / 4), c = i % 4; put('paris', m, -6 + adv + r * -1.3, -18 + c * 1.1, 0); pose(m, t + i * .1, { walk: true, speed: 5.8 }); N.act(m, t, 'shoulder'); });
  put('paris', U.royalFlag, -4.6 + adv, -19.2); flagUpd(U.royalFlag.userData.flag, t, .25);
  ct('paris', lt, d, [4, 1.3, -9, -4, 1.9, -17], [5.5, 1.3, -9.5, -2, 1.9, -17], [40, 38]); overlay(c => G.caption(c, 'THE ROYAL ARMY', '1815', fade(lt, d + .3))); };
// 40 trust: the purge list
SHOTS[40] = (t, lt, d) => { OV.noGL = true; overlay(c => { c.fillStyle = '#1e1610'; c.fillRect(0, 0, L.W, L.H); const names = ['Colonel Labédoyère', 'Général Drouet d\'Erlon', 'Capitaine Moreau', 'Chef de bataillon Roux', 'Lieutenant Garnier', 'Capitaine Lefèvre', 'Colonel Bernard'];
  G.doc(c, lt, [['ÉTAT NOMINATIF', 40, 'b'], ['des officiers — 1815', 24, 'i'], ['', 14], ...names.map(n => [n, 30])], { cps: 140, w: 900, h: 760, marks: (c2, l2, w, h) => { names.forEach((n, i) => { const tt = 1.2 + i * .32; if (lt < tt) return; const y = -h / 2 + 110 + 40 * 1.45 + 24 * 1.45 + 14 * 1.45 + i * 30 * 1.45 - 10, x = 330, ok = [1, 0, 1, 1, 0, 1, 0][i]; c2.save(); c2.globalAlpha = clamp((lt - tt) / .15); c2.strokeStyle = ok ? '#2a5a2a' : '#a81a10'; c2.lineWidth = 6; c2.lineCap = 'round'; c2.beginPath(); if (ok) { c2.moveTo(x - 14, y); c2.lineTo(x - 2, y + 12); c2.lineTo(x + 20, y - 16); } else { c2.moveTo(x - 14, y - 14); c2.lineTo(x + 14, y + 14); c2.moveTo(x + 14, y - 14); c2.lineTo(x - 14, y + 14); } c2.stroke(); c2.restore(); }); } });
  M.vignette(c, .45); }); };
// 41 the Loire map
SHOTS[41] = (t, lt, d) => { OV.noGL = true; overlay(c => { const pr = G.view(1.6, 47.2, 7.2); G.europe(c, pr, { frA: .5 }); G.river(c, pr, G.LOIRE, clamp(lt / 1.0), '#3a6a9a', 7); G.place(c, pr, 'LA LOIRE', .2, 47.75, 26, clamp((lt - .6) / .4), '#cfe8ff');
  G.city(c, pr, 'Paris', { a: 1 }); G.arrow(c, pr(2.3, 48.6), pr(2.2, 46.9), ease(clamp((lt - .9) / 1.4)), '#22386e', 18); G.city(c, pr, 'Bourges', { a: clamp((lt - 2.2) / .3), dy: 40 });
  if (lt > 2) { c.save(); M.pathFeature(c, pr, M.byName('France')); c.clip(); c.globalAlpha = clamp((lt - 2) / .5) * .25; c.fillStyle = '#22386e'; c.beginPath(); G.LOIRE.forEach((p, i) => { const [x, y] = pr(...p); i ? c.lineTo(x, y) : c.moveTo(x, y); }); const m0 = pr(...G.LOIRE[G.LOIRE.length - 1]), s0 = pr(...G.LOIRE[0]); c.lineTo(0, m0[1]); c.lineTo(0, L.H); c.lineTo(s0[0], L.H); c.closePath(); c.fill(); c.restore(); }
  M.vignette(c, .45); G.title(c, 'THE ARMY OF THE LOIRE', 'JULY 1815', clamp(lt / .4)); }); };
// 42 seventy thousand men; the order arrives
SHOTS[42] = (t, lt, d) => { loireLook('summer', [0xd8dcd0, .0016], 1.5, 2.4, 0xfff0dc, [-60, 70, 40], 0, -20); fireSmoke(t, [0, 1, 2, 3, 4, 5]); U.lBlocks.forEach(b => b.userData.update(t));
  U.lMen.slice(0, 12).forEach((m, i) => { const f = U.fires[i % 6]; const a = i * 1.7; stand('loire', m, f.position.x + Math.cos(a) * 1.7, f.position.z + Math.sin(a) * 1.7, [-Math.cos(a), -Math.sin(a)], t + i); N.act(m, t, 'nogun'); });
  const x = lerp(140, 40, clamp(lt / d)); put('loire', U.lCourier, x, 30, facing([-1, -.2])); U.lCourier.userData.update(t, 2); pose(U.lCourierR, t, {}); N.act(U.lCourierR, t, 'ride');
  ct('loire', lt, d, [120, 32, 70, 0, 0, -30], [100, 26, 60, 0, 0, -40], [46, 46]); overlay(c => { G.tag(c, '≈ 70,000 MEN', L.W - 330, 180, 64, '#f2c050', clamp((lt - .4) / .4)); G.tag(c, 'GATHERED SOUTH OF THE LOIRE · AUGUST 1815', L.W - 560, 245, 24, '#f2e8d2', clamp((lt - .7) / .4)); }); };
// 43 units to disappear: the eagle is lowered
SHOTS[43] = (t, lt, d) => { loireLook('evening', [0xc8a080, .003], 1.2, 1.5, 0xffb070, [-200, 40, 60], 0, -40); const o = U.lOff[0]; stand('loire', o, 0, -39.55, [0, 1], t, { still: true }); N.act(o, t, 'carry');
  const k = ease(clamp((lt - .3) / 1.8)); U.lEagle.position.set(.3, .95 - k * .2, -38.95); U.lEagle.rotation.set(0, 0, k * 1.15); flagUpd(U.lEagleF, t, .1 * (1 - k));
  U.lMen.slice(0, 8).forEach((m, i) => { stand('loire', m, -4.2 + (i % 4) * 1.0, -36.2 + Math.floor(i / 4) * 1.1, [0, -1], t + i, { still: true, nod: -.1 * k }); N.act(m, t, 'order'); });
  ct('loire', lt, d, [5.2, 1.6, -36.6, -.3, 1.5, -39.4], [4.6, 1.55, -37.2, -.3, 1.4, -39.4], [40, 38]); };
// 44 a regiment: drum, ranks, sergeant
SHOTS[44] = (t, lt, d) => { loireLook('summer', [0xd8dcd0, .002], 1.5, 2.4, 0xfff0dc, [-60, 70, 40], 0, -55); const men = U.lMen.slice(0, 16);
  men.forEach((m, i) => { const r = Math.floor(i / 8), c = i % 8; const x = -4 + c * 1.0 + lt * .9, z = -56 + r * 1.2; put('loire', m, x, z, 0); pose(m, t, { walk: true, speed: 5.8 }); N.act(m, t, 'shoulder'); });
  put('loire', U.lDrum, -5.4 + lt * .9, -57.2, 0); pose(U.lDrum, t, { walk: true, speed: 5.8, armR: .9 + Math.sin(t * 14) * .3, elR: 1.3, armL: .9 - Math.sin(t * 14) * .3, elL: 1.3 });
  put('loire', U.lEagle, -5.2 + lt * .9, -54.4); flagUpd(U.lEagleF, t, .25); put('loire', U.lOff[1], 4.8 + lt * .9, -54.6, 0); pose(U.lOff[1], t, { walk: true, speed: 5.8 });
  ct('loire', lt, d, [10, 1.2, -48, 0, 1.6, -56], [12, 1.3, -49, 3, 1.6, -56], [40, 40]); };
// 45 food, pay, companions: around the mess fire
SHOTS[45] = (t, lt, d) => { loireLook('evening', [0xc8a080, .003], 1.2, 1.4, 0xffb070, [-200, 40, 60], -2, -22); fireSmoke(t, [1]); const f = U.fires[1];
  sitRing(U.lMen.slice(0, 5), f.position.x, f.position.z, 1.6, t, 2.83); U.lMen.slice(0, 5).forEach((m, i) => { if (i % 2) N.act(m, t + i, 'eat'); });
  light(0, 'loire', f.position.x, 1.3, f.position.z, 20, 0xffa040, 9); const st = U.lMen[5]; stand('loire', st, f.position.x - 1.2, f.position.z - 1.9, [.6, 1], t); N.act(st, t, 'nogun'); N.act(st, t, 'carry');
  ct('loire', lt, d, [f.position.x + 2.8, 1.3, f.position.z + 3.0, f.position.x, .7, f.position.z], [f.position.x + 2.2, 1.2, f.position.z + 2.5, f.position.x, .7, f.position.z], [40, 36]); };
// 46 years of marching
SHOTS[46] = (t, lt, d) => { show('road'); lk('road', 'summer', [0xe0e0d0, .002], 1.6, 2.5, 0xfff0dc, [-60, 70, 40], 0, 0); roadReset();
  U.walkers.forEach((m, i) => { const r = i % 3, c = Math.floor(i / 3); put('road', m, 10 - c * 1.3 + lt * 1.3, -1.1 + r * 1.1, 0); pose(m, t, { walk: true, speed: 6 }); N.act(m, t, 'shoulder'); });
  U.rBlocks.forEach((b, i) => { b.position.set(-24 - i * 30 + lt * 1.3, 0, 0); b.rotation.y = 0; b.userData.update(t, { march: true }); });
  if (!U.dust) U.dust = fx(L.smoke(V3(), { n: 26, color: 0xd8c8a0, wind: [-.6, .4], rise: 1.6, size: 1.6, grow: 2, life: 4, opacity: .35 })); U.dust.visible = true; U.dust.userData.update(t, Z.wp('road', 4 + lt * 1.3, .3, 0));
  ct('road', lt, d, [24, 1.4, 4.4, 4, 1.4, 0], [22, 1.5, 4.0, 0, 1.4, 0], [40, 40]); };
// 47 disbandment: muskets surrendered
SHOTS[47] = (t, lt, d) => { loireLook('summer', [0xd8dcd0, .002], 1.5, 2.4, 0xfff0dc, [-60, 70, 40], 30, 22); regTable(t);
  const m = U.lMen[0]; const k = clamp(lt / 1.6); walk('loire', m, [36.5, 27], [33.6, 24.9], ease(k), t, { speed: 4 }); if (lt > 1.6) { stand('loire', m, 33.6, 24.9, [0, -1], t); N.act(m, t, 'nogun'); m.userData.rig.arms[1].sh.rotation.z = .6; } else N.act(m, t, 'order');
  U.lMen.slice(1, 5).forEach((q, i) => { stand('loire', q, 37 + i * 1.1, 26 + i * .3, [-1, -.3], t + i); N.act(q, t, 'order'); });
  ct('loire', lt, d, [37.5, 1.6, 19.5, 33, 1.0, 23.4], [37, 1.55, 20.2, 33.2, 1.0, 23.4], [38, 36]); };
function regTable(t) { U.clerks.forEach((m, i) => { pose(m, t + i, { sit: true, write: i === 0 }); m.position.y = 0; }); }
// 48 sorting: a queue before the officers
SHOTS[48] = (t, lt, d) => { loireLook('summer', [0xd8dcd0, .002], 1.5, 2.4, 0xfff0dc, [-60, 70, 40], 30, 22); regTable(t);
  U.lMen.slice(0, 18).forEach((m, i) => { const x = 30 + (i % 2) * .6, z = 24.4 + i * .95; stand('loire', m, x, z, [0, -1], t + i, { look: Math.sin(t + i) * .2 }); N.act(m, t, i % 3 ? 'sling' : 'nogun'); });
  ct('loire', lt, d, [24, 3.2, 40, 30, 1.2, 24], [26, 3.0, 38, 30, 1.2, 24], [40, 38]); overlay(c => G.caption(c, 'DEMOBILISATION', 'AUTUMN 1815', fade(lt, d + .3))); };
// 49 the reorganised army
SHOTS[49] = (t, lt, d) => { loireLook('summer', [0xd8dcd0, .002], 1.5, 2.4, 0xfff0dc, [-60, 70, 40], -20, -40); U.royalLine.forEach((m, i) => { stand('loire', m, -24 + i * 1.0, -42, [0, 1], t + i * .2, { still: true }); N.act(m, t, 'shoulder'); });
  put('loire', U.lBour, -25.4, -41.6); flagUpd(U.lBour.userData.flag, t, .25); const m = U.lMen[0]; walk('loire', m, [-14, -36], [-13.9, -41.2], ease(clamp(lt / 2.4)), t, { speed: 5 }); N.act(m, t, 'shoulder');
  ct('loire', lt, d, [-10, 1.5, -33, -18, 1.4, -42], [-11, 1.5, -34, -19, 1.4, -42], [40, 38]); overlay(c => G.caption(c, 'A NEW ROYAL ARMY', 'LÉGIONS DÉPARTEMENTALES · 1815', fade(lt, d + .3))); };
// 50 discharge paper
SHOTS[50] = (t, lt, d) => { OV.noGL = true; overlay(c => { c.fillStyle = '#1e1610'; c.fillRect(0, 0, L.W, L.H); G.doc(c, lt + .6, [['CONGÉ ABSOLU', 52, 'b'], ['', 14], ['Le nommé Dubois, Jean', 30, 'i'], ['fusilier au 45e régiment de ligne,', 30, 'i'], ['est autorisé à se retirer dans ses foyers.', 30, 'i'], ['', 20], ['Fait au quartier général, 1815', 24]], { cps: 160, w: 1000, h: 640, stamp: [1.6, 'LICENCIÉ', 270, 200], tilt: .015 }); M.vignette(c, .45); }); };
// 51 what mattered
SHOTS[51] = (t, lt, d) => { OV.noGL = true; overlay(c => { c.fillStyle = '#1a140e'; c.fillRect(0, 0, L.W, L.H); G.paperTex(c, .3); const items = [['AGE', 'young or old'], ['PHYSICAL CONDITION', 'fit or wounded'], ['SERVICE HISTORY', 'years and campaigns'], ['FAMILY', 'dependants at home']];
  items.forEach(([s1, s2], i) => { const a = clamp((lt - .2 - i * .7) / .4), x = 260 + i * 466, y = L.H / 2; if (a <= 0) return; c.save(); c.globalAlpha = a; c.fillStyle = 'rgba(242,232,210,.08)'; c.strokeStyle = '#c8a050'; c.lineWidth = 3; c.beginPath(); c.roundRect(x - 200, y - 200, 400, 400, 16); c.fill(); c.stroke();
    c.strokeStyle = '#f2e8d2'; c.lineWidth = 6; c.lineCap = 'round'; if (i === 0) { c.beginPath(); c.arc(x, y - 60, 60, 0, 7); c.stroke(); c.beginPath(); c.moveTo(x, y - 60); c.lineTo(x, y - 100); c.moveTo(x, y - 60); c.lineTo(x + 30, y - 50); c.stroke(); } if (i === 1) { c.fillStyle = '#b8241c'; c.fillRect(x - 15, y - 120, 30, 110); c.fillRect(x - 55, y - 80, 110, 30); } if (i === 2) { G.eagleGlyph(c, x, y - 60, 4); } if (i === 3) { G.figure(c, x - 50, y - 30, 2.2, '#f2e8d2'); G.figure(c, x + 40, y - 30, 2.0, '#d8c8a8'); G.figure(c, x, y - 10, 1.3, '#c8b898'); }
    c.restore(); M.label(c, s1, x, y + 70, s1.length > 12 ? 28 : 36, '#f2c050', a); M.label(c, s2, x, y + 120, 24, '#d8c8a8', a); }); M.vignette(c, .45); }); };
// 52 demobilisation reached far beyond the battlefield
SHOTS[52] = (t, lt, d) => { OV.noGL = true; overlay(c => { const pr = G.view(2.4, 46.8, 10.5); G.europe(c, pr, { frA: .55 }); const W0 = pr(4.4, 50.68); G.city(c, pr, 'Waterloo', { a: clamp(lt / .3), dot: '#f2c050', dy: -26 });
  const r = M.mulberry(11), n = Math.floor(ease(clamp((lt - .6) / 4.5)) * 260); const fr = M.byName('France'); c.save(); M.pathFeature(c, pr, fr); let k2 = 0; for (let i = 0; i < 2000 && k2 < n; i++) { const lo = -4.8 + r() * 13, la = 42.3 + r() * 8.8; if (la > 48 && lo < -1.2 && i % 2) continue; const [x, y] = pr(lo, la); if (!c.isPointInPath(x, y)) continue; const sv = pr; let inSav = false; { c.save(); M.pathPoly(c, pr, G.SAVOY); inSav = c.isPointInPath(x, y); c.restore(); M.pathFeature(c, pr, fr); } if (inSav) continue; k2++; c.fillStyle = 'rgba(184,36,28,.85)'; c.beginPath(); c.arc(x, y, 5, 0, 7); c.fill(); M.pathFeature(c, pr, fr); }
  c.restore(); M.vignette(c, .45); G.title(c, 'MEN RETURNING HOME', 'ACROSS ALL OF FRANCE', clamp(lt / .4)); }); };
