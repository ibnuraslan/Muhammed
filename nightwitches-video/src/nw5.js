// ===================== NIGHT WITCHES 5: Popova's aircraft, the war's end, after the war, finale (cues 113-129) =====================
import * as L from './lib3.js';
import * as M from './maps.js';
import * as X from './nw.js';
import * as NM from './nwmaps.js';
import * as Z from './nwsets.js';
const { THREE, cam, U, V3, at, lerp, clamp, ease, look, show, fx, overlay, OV, pose, facing, SETS, R, S } = L;
const { hideChars, ct, wp, light, hide, plane, crewIn, standIn, headPos, fade, onPlane, chase, chaseLerp, camAt, nightLook } = Z;
const { tag, caption, stat } = NM;
export const RANGE = { from: 113, to: 129, fadeOut: 2.2 };
export const SHOTS = {};
export async function build() {
  Z.skies(); Z.airfieldSet(); Z.skySet(); Z.targetSet(); Z.clubSet(); Z.officeSet(); Z.engelsSet(); Z.homeSet(); Z.dayskySet(); Z.farmSet();
  U.helmetProp = new THREE.Group(); { const hm = L.mat(0x4a3020, .45, .1); const c = L.mesh(new THREE.SphereGeometry(.12, 18, 10, 0, Math.PI * 2, 0, Math.PI * .55), hm, [0, 0, 0], [0, 0, 0], U.helmetProp); c.scale.set(1.05, .9, 1); for (const s of [-1, 1]) L.mesh(new THREE.BoxGeometry(.09, .13, .02), hm, [0, -.06, s * .115], [0, 0, 0], U.helmetProp);
    const h = X.decal(.05, .05, (() => { const cv = document.createElement('canvas'); cv.width = cv.height = 64; const x = cv.getContext('2d'); x.fillStyle = '#c8b090'; x.beginPath(); x.arc(32, 32, 26, 0, 7); x.fill(); x.fillStyle = '#0a0604'; x.beginPath(); x.arc(32, 32, 14, 0, 7); x.fill(); return new THREE.CanvasTexture(cv); })()); h.position.set(.07, .07, .05); h.lookAt(.2, .2, .15); U.helmetProp.add(h); }
  SETS.af.add(U.helmetProp);
  U.kharlamov = X.person({ kit: 'officer', seed: 600, over: { top: 0x6a6648, low: 0x2c3448, hat: 'peaked', hatC: 0x2c3448, band: 0x3a6ab0 }, collar: 0x3a6ab0, medals: 3 }); SETS.club.add(U.kharlamov);
  U.student = X.person({ kit: 'civilM', seed: 610, over: { hat: 'leather', leather: true, top: 0x4e3424 } }); SETS.club.add(U.student);
  U.instrPopova = X.person({ kit: 'instructor', seed: 7, eye: '#4a6a7a', hairC: 0x3a2214, medals: 3, goldStar: true, collar: 0x3a6ab0 }); SETS.club.add(U.instrPopova);
  U.awardPopova = X.person({ kit: 'tunic', seed: 7, eye: '#4a6a7a', hairC: 0x3a2214, medals: 3, collar: 0x3a6ab0 }); SETS.af.add(U.awardPopova);
  U.awardOfficer = X.person({ kit: 'officer', seed: 620, mustache: true, medals: 4 }); SETS.af.add(U.awardOfficer);
  U.women = [...Array(8)].map((_, i) => { const m = X.person({ kit: i % 2 ? 'tunic' : 'tunicT', seed: 640 + i, medals: 1 + (i % 3), collar: 0x3a6ab0 }); SETS.af.add(m); return m; });
  U.goldStar = new THREE.Group(); L.mesh(new THREE.ConeGeometry(.05, .01, 5), L.mat(0xe8c040, .25, .9), [0, 0, 0], [Math.PI / 2, 0, 0], U.goldStar); SETS.af.add(U.goldStar);
  L.mergeChars();
}
const P = (v) => { const p = v.clone().project(cam); return [(p.x + 1) / 2 * L.W, (1 - p.y) / 2 * L.H, p.z]; };
const pw = p => p.position.clone().add(p.parent.position);
const crew2 = () => [U.popova, U.popNav];
const AFH = () => hide(U.afBombs, U.hose, U.lanterns, U.stands, U.ladder, U.helmetProp, U.awardPopova, U.awardOfficer, U.women, U.goldStar);
function afDawn() { hideChars(); show('af'); look('dawn', [0x9a8a90, .004], 1.3, 1.6, 0xffc8a0, [-80, 25, 60], [0, 0, 0], [0xd0b8c0, 0x4a4030]); U.afGround.material.color.set(0x7a8058); AFH(); [U.hp, U.hp2, U.pop].forEach(p => p.visible = false); U.flarePots.forEach(f => f.userData.glow.material.opacity = .35); }
function afDay() { hideChars(); show('af'); look('summer', [0xd8e0e8, .002], 1.55, 2.4, 0xfff0dc, [-60, 70, 40], [0, 0, 0], [0xdfe6f0, 0x6a7a4a]); U.afGround.material.color.set(0x8a9a62); AFH(); [U.hp, U.hp2, U.pop].forEach(p => p.visible = false); U.flarePots.forEach(f => f.userData.glow.material.opacity = 0); U.afLamps.forEach(l => l.userData.glow.material.opacity = 0); }
function afDusk() { hideChars(); show('af'); look('dusk', [0x6a5a6a, .004], 1.2, 1.6, 0xffb080, [-80, 30, -60], [0, 0, 0], [0xc0a0b0, 0x4a4030]); U.afGround.material.color.set(0x6a7650); AFH(); [U.hp, U.hp2, U.pop].forEach(p => p.visible = false); U.flarePots.forEach(f => f.userData.glow.material.opacity = .5); }
function afNight(o = {}) { hideChars(); U.afGround.material.color.set(0x6a7650); show('af'); nightLook({ sky: o.sky || 'nightLow', fogD: o.fogD ?? .006, hemi: o.hemi ?? .8, moon: o.moon ?? .9 }); AFH(); [U.hp, U.hp2, U.pop].forEach(p => p.visible = false); U.flarePots.forEach(f => f.userData.glow.material.opacity = .95); U.afLamps.forEach(l => l.userData.glow.material.opacity = .8); }
function skyNight(o = {}) { hideChars(); show('sky'); nightLook({ sky: o.sky || 'night', fogD: o.fogD ?? .0011, fogC: 0x0e1830, hemi: o.hemi ?? .85, moon: o.moon ?? 1.0, moonPos: [-80, 60, -100] }); U.skyP.forEach(p => p.visible = false); U.skyQ.forEach(p => p.visible = false); hide(U.fallBombs); U.skySnow.visible = false; }
function clubDay() { hideChars(); show('club'); look('summer', [0xd8e0e8, .0018], 1.55, 2.5, 0xfff0dc, [-60, 70, 40], [0, 0, 0], [0xdfe6f0, 0x6a7a4a]); hide(U.podium, U.flowers, U.kharlamov, U.student, U.instrPopova); U.clubPlanes.forEach(p => plane(p, 'club', 0, -500, 0, 0, 0, { ground: true })); }
// =========== 113 popova_plane: dawn, the damaged aircraft ===========
SHOTS[113] = (t, lt, d) => { afDawn(); const p = U.pop; plane(p, 'af', 0, 0, 0, 0, t, { ground: true, bombs: false, propA: .5 }); p.userData.holes.visible = true; standIn('af', U.popova, -2.6, 1.15, facing([0, -1])); pose(U.popova, t, { look: .2 }); X.act(U.popova, t, 'point', { up: -.5 }); U.popova.userData.rig.arms[1].sh.rotation.x = -.3;
  U.mech.slice(0, 2).forEach((m, i) => { standIn('af', m, -4.2 + i * 2.8, 2.0 + i * .3, facing([.2 - i * .4, -1])); pose(m, t + i, {}); X.act(m, t + i, 'lookDown'); });
  ct('af', lt, d, [-7.2, 1.7, 3.6, -2.4, 1.1, .6], [-6.6, 1.6, 3.2, -2.4, 1.1, .6], [40, 38]); overlay(c => caption(c, 'NADEZHDA POPOVA', 'PILOT · 46TH GUARDS NIGHT BOMBER REGIMENT', fade(lt, d, .5))); };
// =========== 114 holes_evidence: forty-two holes, circled ===========
SHOTS[114] = (t, lt, d) => { afDawn(); const p = U.pop; plane(p, 'af', 0, 0, 0, 0, t, { ground: true, bombs: false, propA: .5 }); p.userData.holes.visible = true; const a = 1.15 - lt * .06; ct('af', lt, d, [Math.cos(a) * 9 - .5, 5.5, Math.sin(a) * 9, -.5, .8, 0], [Math.cos(a - .1) * 8.5 - .5, 5.2, Math.sin(a - .1) * 8.5, -.5, .8, 0], [40, 40]);
  overlay(c => { const hs = p.userData.holes.children; const n = Math.floor(clamp((lt - .2) / (d - .8)) * hs.length); c.save(); c.strokeStyle = '#f2c050'; c.lineWidth = 3; for (let i = 0; i < n; i++) { const v = V3(); hs[i].getWorldPosition(v); const [x, y, z] = P(v); if (z > 1) continue; c.beginPath(); c.arc(x, y, 14, 0, 7); c.stroke(); } c.restore(); stat(c, String(Math.max(1, n)), 'BULLET HOLES', clamp(lt / .3), { x: L.W - 250, y: 230, size: 120, size2: 26 }); }); };
// =========== 115 close_call: the helmet she was wearing ===========
SHOTS[115] = (t, lt, d) => { afDawn(); plane(U.pop, 'af', 0, 0, 0, 0, t, { ground: true, bombs: false }); U.pop.userData.holes.visible = true; const st = U.stands[0]; at(st, -1.6, 0, 4.2, 0); U.helmetProp.position.set(-1.6, 1.04, 4.2); U.helmetProp.rotation.set(0, 2.2, 0);
  const A = U.awardPopova; standIn('af', A, -1.6, 5.15, facing([0, -1])); pose(A, t, { nod: lt > 2.6 ? 0 : -.45, look: lt > 2.6 ? .3 : 0 }); if (lt > 2.6) X.act(A, t, 'lookUp', { k: -.25 }); A.userData.rig.arms[1].sh.rotation.z = .7; A.userData.rig.arms[1].el.rotation.z = .5;
  const h = headPos(A); const k = ease(clamp(lt / d)); camAt(V3(h.x + 1.7 - k * .2, h.y + .1, h.z - 1.9 + k * .2), V3(h.x - .2, h.y - .2, h.z - .55), 42); };
// =========== 116 sorties_total: more than 23,000 sorties ===========
SHOTS[116] = (t, lt, d) => { skyNight({ sky: 'nightClear' }); const all = [...U.skyP, ...U.skyQ]; all.forEach((p, i) => { const q = lt - i * .6; plane(p, 'sky', -60 + q * 20, 330 + i * 2.5, -30 - i * 9, 0, t, { run: 1, glow: 1 }); p.visible = q > -1.5; }); camAt(wp('sky', -6, 324, 30), wp('sky', -6, 336, -40), 48);
  overlay(c => { const k = ease(clamp((lt - .3) / (d - 1.5))); stat(c, Math.round(23000 * k).toLocaleString('en') + (k > .99 ? '+' : ''), 'COMBAT SORTIES · 1942 – 1945', clamp(lt / .4), { y: L.H / 2 + 40, size: 160, size2: 34 }); }); };
// =========== 117 medals: decorations and recognition ===========
SHOTS[117] = (t, lt, d) => { afDay(); plane(U.hp, 'af', -6, 0, -8, -Math.PI / 2, t, { ground: true, bombs: false }); plane(U.hp2, 'af', 6, 0, -8, -Math.PI / 2, t, { ground: true, bombs: false });
  U.women.forEach((m, i) => { standIn('af', m, -4.2 + i * 1.2, 1.2, facing([0, -1])); pose(m, t + i, {}); }); standIn('af', U.awardPopova, 0, -1.4, facing([0, -1])); pose(U.awardPopova, t, {}); standIn('af', U.awardOfficer, 0, -2.4, facing([0, 1])); pose(U.awardOfficer, t, {}); X.act(U.awardOfficer, t, 'hold'); U.awardOfficer.userData.rig.arms.forEach(a => a.sh.rotation.z = 1.2);
  const hp = V3(); U.awardOfficer.userData.rig.arms[1].hand.getWorldPosition(hp); U.goldStar.position.copy(hp.sub(SETS.af.position)); U.goldStar.rotation.set(0, Math.PI / 2, 0);
  ct('af', lt, d, [5.4, 1.8, -.6, 0, 1.4, -1.9], [4.6, 1.7, -1.0, 0, 1.45, -1.9], [36, 32]); overlay(c => caption(c, 'HERO OF THE SOVIET UNION', 'POPOVA WAS AMONG THE REGIMENT\'S DECORATED AVIATORS', fade(lt, d, .5))); };
// =========== 118 disband: farewells; the women go their separate ways ===========
SHOTS[118] = (t, lt, d) => { afDusk(); U.parked.forEach(p => p.visible = true); const dirs = [[-1, .4], [-.6, 1], [.2, 1], [.8, .7], [1, .1], [-1, -.2], [.5, 1], [-.3, 1]];
  U.women.forEach((m, i) => { const [dx, dz] = dirs[i], n = Math.hypot(dx, dz), k = clamp((lt - 1.0 - i * .12) / (d - 1.2)); const x0 = -2 + (i % 4) * 1.3, z0 = -2 + Math.floor(i / 4) * 1.3; standIn('af', m, x0 + dx / n * k * 6, z0 + dz / n * k * 6, facing(k > 0 ? [dx, dz] : [x0 > -.1 ? -1 : 1, 0])); pose(m, t + i, { walk: k > 0, speed: 5 }); if (k <= 0 && i % 2) X.act(m, t, 'hug'); });
  ct('af', lt, d, [0, 3.5, 11, 0, .8, 1], [0, 4.5, 13, 0, .8, 2], [44, 44]); overlay(c => caption(c, 'DISBANDED · OCTOBER 1945', 'INTO POSTWAR LIFE', fade(lt, d, .5))); };
// =========== 119 popova_survived ===========
SHOTS[119] = (t, lt, d) => { afDay(); standIn('af', U.awardPopova, 0, 0, facing([0, 1])); pose(U.awardPopova, t, { look: .1 }); const h = headPos(U.awardPopova); camAt(V3(h.x + .35, h.y - .02, h.z + 1.25 - lt * .08), V3(h.x, h.y - .08, h.z), 32); };
// =========== 120 kharlamov: marriage, then teaching others to fly ===========
SHOTS[120] = (t, lt, d) => { clubDay(); if (lt < 2.6) { U.youth.forEach((m, i) => { standIn('club', m, -4 + i * .9, -.6 - (i % 2) * .7, facing([0, 1])); pose(m, t + i, {}); X.act(m, t + i, i % 3 ? 'cheer' : 'wave'); }); standIn('club', U.instrPopova, -.4, 2.2, facing([0, 1])); standIn('club', U.kharlamov, .4, 2.2, facing([0, 1])); pose(U.instrPopova, t, {}); pose(U.kharlamov, t, {}); X.act(U.instrPopova, t, 'hold'); U.instrPopova.userData.rig.arms[0].el.add(U.flowers); U.flowers.position.set(.05, -.34, 0);
    ct('club', lt, 2.6, [0, 1.6, 7, 0, 1.4, 2], [0, 1.55, 6, 0, 1.45, 2], [36, 34]); overlay(c => caption(c, 'POPOVA & SEMYON KHARLAMOV', 'BOTH AVIATORS', fade(lt, 2.6, .4))); return; }
  const q = lt - 2.6; const p = U.clubPlanes[0]; plane(p, 'club', 0, 0, 0, -Math.PI / 2 + .3, t, { ground: true, bombs: false, propA: 1.2 }); standIn('club', U.instrPopova, 3.8, 2.4, facing([-1, -.5])); pose(U.instrPopova, t, {}); X.act(U.instrPopova, t, 'point', { up: .25 }); standIn('club', U.student, 2.3, 3.6, facing([-.3, -1])); pose(U.student, t, { look: .4 });
  ct('club', q, d - 2.6, [7, 1.8, 7.5, 1.5, 1.4, 1], [6.2, 1.7, 6.6, 1.5, 1.4, 1], [40, 38]); overlay(c => caption(c, 'FLIGHT INSTRUCTOR', 'AFTER THE WAR', fade(q, d - 2.6, .4))); };
// =========== 121 old_memory: decades later, the photograph; back at the controls ===========
SHOTS[121] = (t, lt, d) => { if (lt < 4.2) { hideChars(); show('home'); look('day', null, 1.3, 1.0, 0xfff0dc, [10, 40, 60]); light(0, 'home', 2.0, 1.4, -1.8, 2.5, 0xffd8a0, 6); const o = U.oldPopova; o.position.set(-.6, 0, -.6); o.rotation.set(0, .3 + Math.PI / 2 * 0, 0); pose(o, t, { nod: -.35 }); X.act(o, t, 'sitBench'); X.act(o, t, 'hold'); o.userData.rig.pelvis.position.y = .45; o.userData.rig.spine.position.y = .45;
    const hp = V3(); o.userData.rig.arms[1].hand.getWorldPosition(hp); const hp2 = V3(); o.userData.rig.arms[0].hand.getWorldPosition(hp2); U.photo.position.copy(hp.add(hp2).multiplyScalar(.5).sub(SETS.home.position).add(V3(0, .06, 0))); U.photo.rotation.set(-1.0, .3 + Math.PI / 2, 0, 'YXZ');
    const h = headPos(o); const k = ease(clamp(lt / 4.2)); camAt(V3(h.x + lerp(1.6, 1.0, k), h.y + .1, h.z + lerp(.9, .5, k)), V3(h.x, h.y - .3, h.z), 38); overlay(c => caption(c, 'DECADES LATER', '', fade(lt, 4.2, .4))); return; }
  const q = lt - 4.2; skyNight({ sky: 'nightClear' }); const p = U.skyP[0]; plane(p, 'sky', q * 15, 300, 0, 0, t, { run: 1, glow: 1 }); crewIn(p, crew2(), t, { look: [0, 0] }); const hh = headPos(U.popova); light(0, 'sky', hh.x - SETS.sky.position.x + 1.2, hh.y + .8, hh.z + .3, 3, 0xb8c8f0, 6); camAt(V3(hh.x + 1.25, hh.y + .2, hh.z - .45), V3(hh.x, hh.y - .03, hh.z), 36);
  overlay(c => { const a = 1 - clamp(q / .6); if (a > 0) { c.fillStyle = `rgba(255,248,230,${a * .6})`; c.fillRect(0, 0, L.W, L.H); } }); };
// =========== 122 lasting: a lone Po-2 flies toward the dawn ===========
SHOTS[122] = (t, lt, d) => { hideChars(); show('dsky'); look('dawn', [0xc0a8a0, .0011], 1.3, 1.6, 0xffc8a0, [-80, 25, 60]); U.dskyPlanes.forEach(p => p.visible = false); const p = U.dskyPlanes[1]; plane(p, 'dsky', lt * 14, 220, 0, 0, t, { run: 1, bombs: false }); crewIn(p, [U.popova, U.popNav], t);
  camAt(wp('dsky', -24 + lt * 10, 216, 12), wp('dsky', lt * 14 + 10, 222, -6), 44); };
// =========== 123 ordinary: an ordinary machine in a summer field ===========
SHOTS[123] = (t, lt, d) => { hideChars(); show('farm'); look('summer', [0xd8e0e8, .0016], 1.55, 2.5, 0xfff0dc, [-60, 70, 40]); U.farmPlane.visible = false; U.dust.visible = false; const p = U.farmPlane2; p.visible = true; plane(p, 'farm', 4, 0, 40, -.4, t, { ground: true, bombs: false, propA: .6 });
  const a = .2 + lt * .07; ct('farm', lt, d, [4 + Math.cos(a) * 12, 2.4, 40 + Math.sin(a) * 12, 4, 1.4, 40], [4 + Math.cos(a + .2) * 11, 2.2, 40 + Math.sin(a + .2) * 11, 4, 1.4, 40], [38, 38]); overlay(c => caption(c, 'AN ORDINARY MACHINE', 'ADAPTED TO A DANGEROUS JOB', fade(lt, d, .5))); };
// =========== 124 effectiveness: training, coordination, maintenance, fear ===========
SHOTS[124] = (t, lt, d) => { const D = d / 4, seg = Math.min(3, Math.floor(lt / D)), q = lt - seg * D; const W2 = ['TRAINING', 'COORDINATION', 'MAINTENANCE', 'FEAR'][seg];
  if (seg === 0) { hideChars(); show('eng'); look('winter', [0xdfe4ea, .0035], 1.65, 1.8, 0xf0f4ff, [-40, 50, 40]); U.engSnow.userData.update(t); U.cadets.forEach((m, i) => { standIn('eng', m, -6 + q * 1.3 + Math.floor(i / 4) * 1.1, 8 + (i % 4), facing([1, 0])); pose(m, t, { walk: true, speed: 6.5 }); }); ct('eng', q, D, [2, 1.6, 15, -4, 1.4, 9], [3, 1.6, 15, -3, 1.4, 9], [40, 40]); }
  if (seg === 1) { skyNight(); const p = U.skyP[0]; plane(p, 'sky', q * 15, 300, 0, 0, t, { run: 1, glow: 1 }); crewIn(p, crew2(), t, { look: [.3, -.2] }); const N = U.popNav.userData.rig; N.arms[1].sh.rotation.z = 1.5; N.arms[1].el.rotation.z = .2; chase(p, [-3.4, 1.5, 1.9], [-.9, .6, 0], 38); }
  if (seg === 2) { afNight(); const p = U.hp; plane(p, 'af', 0, 0, 0, 0, t, { ground: true, propA: 0 }); const e = onPlane(p, 3.2, 0, 0).sub(SETS.af.position); const m = U.mech[0]; standIn('af', m, e.x + .2, e.z + 1.0, facing([0, -1])); pose(m, t, {}); X.act(m, t, 'work', { rate: 6, headZ: .25 }); light(0, 'af', e.x + 1.1, 1.2, e.z + 1.0, 3.5, 0xffc070, 6); ct('af', q, D, [e.x + 2.4, 1.7, e.z + 2.0, e.x, 1.6, e.z], [e.x + 2.0, 1.7, e.z + 1.8, e.x, 1.6, e.z], [36, 36]); }
  if (seg === 3) { hideChars(); show('tg'); nightLook({ fogD: .0025, hemi: .7, moon: .8 }); U.tgPlanes.forEach(p => p.visible = false); U.tgFires.forEach(f => f.visible = false); U.tgBlasts.forEach(b => b.userData.update(-1)); U.tracers.forEach(tr => tr.visible = false); U.bursts.forEach(b => b.userData.update(-1)); const p = U.tgPlanes[0]; plane(p, 'tg', q * 12, 130, 0, 0, t, { run: 1, glow: 1, roll: Math.sin(t * 2) * .12 }); crewIn(p, crew2(), t, { look: [-.5, .6] }); const w = pw(p); U.sl.forEach((s, i) => { s.userData.on(1); s.userData.aim(w.x + Math.sin(t * 3 + i) * 2, w.y, w.z); }); chase(p, [-3.3, 2.5, 1.7], [-.6, .6, 0], 40); overlay(c => { c.fillStyle = 'rgba(230,240,255,.12)'; c.fillRect(0, 0, L.W, L.H); }); }
  overlay(c => tag(c, W2, L.W / 2, L.H - 120, 52, '#fff4e0', clamp(q / .15))); };
// =========== 125 needed_argue: remembering Raskova's case for them ===========
SHOTS[125] = (t, lt, d) => { hideChars(); show('off'); look('day', null, 1.45, 1.3, 0xfff0dc, [10, 40, 60]); light(0, 'off', -.65, 1.35, -.75, 2.5, 0xffd8a0, 5); standIn('off', U.raskova, 0, -1.45, facing([0, 1])); pose(U.raskova, t, {}); X.act(U.raskova, t, 'point', { up: .1 + Math.sin(t * 2) * .05 }); U.visitor.forEach((m, i) => { standIn('off', m, -.5 + i * 1.0, .6, facing([0, -1])); pose(m, t + i, {}); }); U.letters.children.forEach(m => m.visible = true);
  ct('off', lt, d, [2.6, 1.7, 2.6, 0, 1.3, -.5], [2.2, 1.6, 2.2, 0, 1.35, -.8], [40, 38]); overlay(c => { const T = document.createElement('canvas'); NM.photo(c, 1, { scale: .82, rot: .015, text: 'Moscow, 1941' }); }); };
// =========== 126 answered: years of operational service - the regiment lined up ===========
SHOTS[126] = (t, lt, d) => { afDay(); U.parked.forEach((p, i) => { p.visible = true; p.userData.set(t, { ground: true, propA: i, bombs: false }); }); U.women.forEach((m, i) => { const p = U.parked[i % 6]; standIn('af', m, p.position.x + (i > 5 ? -1.6 : 1.6), p.position.z + 5.8, facing([0, 1])); pose(m, t + i, {}); });
  [...U.crew].forEach((m, i) => { const p = U.parked[i]; standIn('af', m, p.position.x, p.position.z + 5.8, facing([0, 1])); pose(m, t + i, {}); });
  ct('af', lt, d, [-32, 2.0, -18, -12, 1.4, -27], [-28, 2.2, -17, -8, 1.4, -27], [42, 42]); overlay(c => caption(c, 'ANSWERED IN SERVICE', '1942 – 1945', fade(lt, d, .5))); };
// =========== 127 returned: a bomber home, the ground crew rushes out ===========
SHOTS[127] = (t, lt, d) => { afNight(); const p = U.hp; plane(p, 'af', -8 + clamp(lt / 1.6) * 3, 0, 0, 0, t, { ground: true, run: lt < 1.6 ? .2 : 0, propA: .8, rollWheels: lt * 2 }); crewIn(p, crew2(), t, { look: [.6, .5] }); X.act(U.popova, t, 'wave');
  U.mech.slice(0, 3).forEach((m, i) => { const k = clamp(lt / 2.8); standIn('af', m, -2 - i * 1.2 + k * -2, 9 - k * 5 + i * .4, facing([-.4, -1])); pose(m, t + i, { walk: k < 1, run: true, speed: 9 }); if (k >= 1) X.act(m, t, 'cheer'); });
  light(0, 'af', -3, 2, 4, 3, 0xffc070, 10); U.lanterns[0].position.set(-2.5, 0, 4.6); ct('af', lt, d, [4, 1.4, 9, -5, 1.4, 0], [3, 1.6, 8, -4, 1.5, 0], [42, 40]); };
// =========== 128 found_way: two women walk from their aircraft at first light ===========
SHOTS[128] = (t, lt, d) => { afDawn(); plane(U.pop, 'af', 0, 0, 0, Math.PI * .8, t, { ground: true, bombs: false }); U.pop.userData.holes.visible = false; standIn('af', U.popova, 3 + lt * 1.0, 3 + lt * .6, facing([1, .6])); standIn('af', U.popNav, 3.4 + lt * 1.0, 2.4 + lt * .6, facing([1, .6])); pose(U.popova, t, { walk: true, speed: 4.5, look: -.4, armR: .3 }); pose(U.popNav, t + .4, { walk: true, speed: 4.5, look: .4, armL: .3 });
  U.popova.userData.rig.arms[0].sh.rotation.x = .6; U.popova.userData.rig.arms[0].sh.rotation.z = .3; U.popNav.userData.rig.arms[1].sh.rotation.x = -.6;
  ct('af', lt, d, [9.5, 1.5, 7.8, 4, 1.3, 3.2], [11, 1.6, 8.6, 6.5, 1.3, 4.6], [40, 38]); };
// =========== 129 again_final: while the night lasts, they go again ===========
SHOTS[129] = (t, lt, d) => { afNight({ sky: 'nightClear' }); const p = U.hp; const q = Math.max(0, lt - .8), x = -20 + q * q * 3.2 + q * 6, lift = clamp((x - 2) / 26); plane(p, 'af', x, lift > 0 ? p.userData.groundY + lift * lift * 22 : 0, 0, 0, t, lift > 0 ? { pitch: .14, run: 1, glow: 1 } : { ground: true, run: 1, glow: 1, rollWheels: x }); crewIn(p, crew2(), t);
  U.mech.slice(0, 3).forEach((m, i) => { standIn('af', m, -18 + i * 1.3, 9 + (i % 2) * .5, facing([.4, -1])); pose(m, t + i, {}); X.act(m, t + i, lt > 1.2 ? 'wave' : 'lookUp'); }); light(0, 'af', -16, 2, 9, 2.6, 0xffc070, 9);
  ct('af', lt, d, [-22, 1.6, 15, -12, 2, 0], [-26, 2.6, 18, 18, 9, 0], [42, 46]); };
