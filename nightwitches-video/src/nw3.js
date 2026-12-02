// ===================== NIGHT WITCHES 3: searchlights, decoys, repeated sorties, the ground crews (cues 66-95) =====================
import * as L from './lib3.js';
import * as M from './maps.js';
import * as X from './nw.js';
import * as NM from './nwmaps.js';
import * as Z from './nwsets.js';
const { THREE, cam, U, V3, at, lerp, clamp, ease, look, show, fx, overlay, OV, pose, facing, SETS, R, S } = L;
const { frontOfWing, wingCrouch, hideChars, ct, wp, light, hide, plane, crewIn, standIn, headPos, fade, onPlane, chase, chaseLerp, camAt, nightLook } = Z;
const { tag, caption, stat } = NM;
export const RANGE = { from: 66, to: 95 };
export const SHOTS = {};
export async function build() {
  Z.skies(); Z.airfieldSet(); Z.skySet(); Z.targetSet(); Z.bunkerSet();
  U.patch = X.decal(.55, .42, (() => { const cv = document.createElement('canvas'); cv.width = 128; cv.height = 100; const x = cv.getContext('2d'); x.fillStyle = '#5e7a48'; x.fillRect(4, 4, 120, 92); x.strokeStyle = '#1a1a10'; x.lineWidth = 3; x.setLineDash([6, 4]); x.strokeRect(8, 8, 112, 84); const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; return t; })()); SETS.af.add(U.patch);
  U.bench = new THREE.Group(); L.mesh(new THREE.BoxGeometry(1.8, .06, .4), L.mat(0x5a4030, .9), [0, .44, 0], [0, 0, 0], U.bench); for (const x of [-.8, .8]) L.mesh(new THREE.BoxGeometry(.06, .44, .36), L.mat(0x5a4030, .9), [x, .22, 0], [0, 0, 0], U.bench); SETS.af.add(U.bench);
  U.spotL = new THREE.SpotLight(0xe8f0ff, 0, 400, .08, .4, 1); S.add(U.spotL); S.add(U.spotL.target);
  L.mergeChars();
}
const P = (v) => { const p = v.clone().project(cam); return [(p.x + 1) / 2 * L.W, (1 - p.y) / 2 * L.H, p.z]; };
function afNight(o = {}) { hideChars(); U.afGround.material.color.set(0x6a7650); show('af'); nightLook({ sky: o.sky || 'nightLow', fogD: o.fogD ?? .006, hemi: o.hemi ?? .8, moon: o.moon ?? .9 });
  hide(U.crew, U.mech, U.popova, U.popNav, U.afBombs, U.hose, U.lanterns, U.stands, U.ladder, U.patch, U.bench); [U.hp, U.hp2, U.pop].forEach(p => p.visible = false); U.spotL.intensity = 0; at(U.lorry, -66, 0, -46, .3); }
function skyNight(o = {}) { hideChars(); show('sky'); nightLook({ sky: o.sky || 'night', fogD: o.fogD ?? .0011, fogC: 0x0e1830, hemi: o.hemi ?? .85, moon: o.moon ?? 1.0, moonPos: [-80, 60, -100] }); U.skyP.forEach(p => p.visible = false); U.skyQ.forEach(p => p.visible = false); hide(U.fallBombs); U.skySnow.visible = false; U.spotL.intensity = 0; }
function tgNight(o = {}) { hideChars(); show('tg'); nightLook({ sky: o.sky || 'night', fogD: o.fogD ?? .0025, hemi: o.hemi ?? .7, moon: o.moon ?? .8 }); hide(U.ger); U.tgPlanes.forEach(p => p.visible = false); U.tgFires.forEach(f => f.visible = false); U.tgBlasts.forEach(b => b.userData.update(-1)); U.tracers.forEach(tr => tr.visible = false); U.bursts.forEach(b => b.userData.update(-1)); U.sl.forEach(s => s.userData.on(0)); U.fk.forEach(f => f.userData.mf.visible = false); U.spotL.intensity = 0; U.tgTrucks.forEach((tr, i) => at(tr, -20 + i * 9, 0, 6, .1 * i)); }
function sweep(t, k = 1, n = 4) { U.sl.forEach((s, i) => { if (i >= n) return; s.userData.on(1); const a = t * .35 * k + i * 1.7; const p = wp('tg', Math.sin(a) * 90 + (i - 1.5) * 30, 150 + Math.cos(a * 1.3) * 25, -40 + Math.cos(a) * 50); s.userData.aim(p.x, p.y, p.z); }); }
const crew2 = () => [U.popova, U.popNav];
const pw = p => p.position.clone().add(p.parent.position);
function lockOn(p, idx, t, wob = 1) { const w = pw(p); idx.forEach((i, k) => U.sl[i].userData.aim(w.x + Math.sin(t * 3 + k) * wob, w.y + Math.cos(t * 2.3 + k) * wob, w.z)); U.sl.forEach((s, i) => s.userData.on(1)); U.spotL.position.copy(wp('tg', U.sl[idx[0]].position.x, 3, U.sl[idx[0]].position.z)); U.spotL.target.position.copy(w); U.spotL.intensity = 900; }
function flakAt(p, t, on = 1) { U.tracers.forEach((tr, i) => { tr.visible = on > 0; const f = U.fk[i % 2]; const w = pw(p); tr.userData.update(t + i * .4, wp('tg', f.position.x + 1.5, 1.4, f.position.z), w.clone().add(V3(-14 + i * 12, -4 + i * 5, 6 - i * 5)), on, 1.2); }); U.fk.forEach((f, i) => { f.userData.aim(...pw(p).toArray()); f.userData.mf.visible = on > 0 && (Math.floor(t * 12 + i * 3) % 3 === 0); }); }
// =========== 66 beams: searchlights snap on, one by one ===========
SHOTS[66] = (t, lt, d) => { tgNight(); U.sl.forEach((s, i) => { const on = lt > .3 + i * .7; s.userData.on(on ? 1 : 0); const a = t * .4 + i * 1.7; const p = wp('tg', Math.sin(a) * 80 + (i - 1.5) * 25, 160, -50 + Math.cos(a) * 40); s.userData.aim(p.x, p.y, p.z); });
  ct('tg', lt, d, [-20, 2, 90, 0, 30, 0], [-10, 3, 85, 0, 45, 0], [52, 52]); };
// =========== 67 caught: a beam finds a bomber; the guns have a target ===========
SHOTS[67] = (t, lt, d) => { tgNight(); const p = U.tgPlanes[0]; plane(p, 'tg', -30 + lt * 13, 130, 10, 0, t, { run: 1, glow: 1, roll: Math.sin(t * 2) * .05 }); crewIn(p, crew2(), t); sweep(t, .6); if (lt > .7) lockOn(p, [0, 1], t, 1.5); if (lt > 1.6) flakAt(p, t);
  const w = pw(p); camAt(wp('tg', -10, 2.5, 70), w, lerp(30, 22, clamp(lt / d))); };
// =========== 68 coordinated: tactical sketch - one draws the lights, another attacks ===========
SHOTS[68] = (t, lt, d) => { OV.noGL = true; overlay(c => { c.fillStyle = '#10161f'; c.fillRect(0, 0, L.W, L.H); c.strokeStyle = 'rgba(150,170,210,.1)'; for (let x = 0; x < L.W; x += 60) { c.beginPath(); c.moveTo(x, 0); c.lineTo(x, L.H); c.stroke(); } for (let y = 0; y < L.H; y += 60) { c.beginPath(); c.moveTo(0, y); c.lineTo(L.W, y); c.stroke(); }
  const T = [1150, 560]; c.fillStyle = '#8a3a2a'; c.beginPath(); c.arc(...T, 60, 0, 7); c.fill(); M.label(c, 'TARGET', T[0], T[1] + 110, 30, '#f2e8d2', 1);
  [[1000, 640], [1290, 660], [1200, 430]].forEach(([x, y], i) => { c.save(); c.translate(x, y); c.rotate(-.7 + i * .6 + Math.sin(t + i) * .2); const g = c.createLinearGradient(0, 0, 0, -520); g.addColorStop(0, 'rgba(230,240,255,.45)'); g.addColorStop(1, 'rgba(230,240,255,0)'); c.fillStyle = g; c.beginPath(); c.moveTo(-8, 0); c.lineTo(-70, -520); c.lineTo(70, -520); c.lineTo(8, 0); c.fill(); c.restore(); });
  const k = ease(clamp((lt - .3) / (d - .8))); const A = [lerp(300, 820, k), lerp(260, 330, k)]; NM.planeIcon(c, A[0], A[1], .15, 1.5, '#f2c050'); tag(c, 'DRAWS THE LIGHTS', A[0], A[1] - 60, 28, '#fff4e0', clamp(lt / .4));
  const B = [lerp(1800, 1330, k), lerp(900, 640, k)]; NM.planeIcon(c, B[0], B[1], Math.PI + .5, 1.5, '#9ab8e0'); tag(c, 'ATTACKS IN THE DARK', B[0] + 40, B[1] + 90, 28, '#fff4e0', clamp((lt - 1) / .4));
  NM.title(c, 'WORKING IN PAIRS', 'DIVIDING THE DEFENDERS\' ATTENTION', clamp(lt / .4)); NM.vignette(c, .5); }); };
// =========== 69 decoy: one bomber twists in the beams while another glides in from the dark ===========
SHOTS[69] = (t, lt, d) => { tgNight(); const a = U.tgPlanes[0], b = U.tgPlanes[1]; plane(a, 'tg', -60 + lt * 12, 140 + Math.sin(t * 1.5) * 4, -30, Math.sin(t * .9) * .4, t, { run: 1, glow: 1, roll: Math.sin(t * 1.8) * .5 }); crewIn(a, crew2(), t); lockOn(a, [0, 1, 3], t, 3); flakAt(a, t);
  U.bursts.forEach((bb, i) => { const w = pw(a); at(bb, w.x - SETS.tg.position.x + (i - 4) * 8, w.y + ((i * 7) % 5 - 2) * 5, w.z + ((i * 3) % 4 - 2) * 8); bb.userData.update(((lt + i * .7) % 2.8) - .1); });
  plane(b, 'tg', 110 - lt * 12, 115 - lt * 2.5, 40, Math.PI, t, { run: 0, glow: 0, pitch: -.07, propA: 1 }); crewIn(b, [U.crew[0], U.crew[1]], t); U.sl[2].userData.on(1); U.sl[2].userData.aim(...wp('tg', -40, 160, -80).toArray());
  ct('tg', lt, d, [30, 5, 160, 0, 120, -10], [40, 6, 160, 30, 110, 0], [46, 46]);
  overlay(c => { const [x, y, z] = P(pw(b)); if (z < 1) tag(c, 'IN THE DARK', x, y - 50, 24, '#cfe0f8', clamp((lt - 1.5) / .4)); }); };
// =========== 70 noticed: the decoy crew in the glare ===========
SHOTS[70] = (t, lt, d) => { tgNight(); const a = U.tgPlanes[0]; plane(a, 'tg', lt * 12, 140, -30, .2, t, { run: 1, glow: 1, roll: Math.sin(t * 2.2) * .3 }); crewIn(a, crew2(), t, { look: [-.6, .8] }); X.act(U.popova, t, 'lookUp', { k: -.3 }); lockOn(a, [0, 1], t, .4); flakAt(a, t);
  light(0, 'tg', ...pw(a).clone().sub(SETS.tg.position).add(V3(2, -6, 4)).toArray(), 9, 0xeef4ff, 25);
  const h = headPos(U.popova); camAt(V3(h.x + .7, h.y + .3, h.z + 1.5), V3(h.x - .7, h.y - .1, h.z - .2), 40); overlay(c => { c.fillStyle = `rgba(230,240,255,${.12 + Math.sin(t * 9) * .04})`; c.fillRect(0, 0, L.W, L.H); }); };
// =========== 71 manoeuvre: a hard bank, a flak burst close by ===========
SHOTS[71] = (t, lt, d) => { tgNight(); const a = U.tgPlanes[0]; const q = clamp(lt / d); plane(a, 'tg', lerp(0, 40, q), 140 - Math.sin(q * Math.PI) * 18, lerp(-30, -60, q * q), q * 1.6, t, { run: 1, glow: 1, roll: -Math.sin(q * Math.PI) * .9, pitch: -Math.sin(q * Math.PI) * .2 }); crewIn(a, crew2(), t); lockOn(a, [0, 1], t, 6 + lt * 4); flakAt(a, t);
  const bb = U.bursts[0]; const w = pw(a).sub(SETS.tg.position); at(bb, w.x + 8, w.y + 3, w.z + 4); bb.userData.update(lt - 1.8); light(1, 'tg', w.x + 8, w.y + 3, w.z + 4, lt > 1.8 && lt < 2.2 ? 30 : 0, 0xffd090, 40);
  chaseLerp(a, [-14, 3, 10], [-10, 5, 14], [4, 0, 0], [0, 0, 0], ease(q), 44); };
// =========== 72 elegant: the image of a silent bomber drifting through the dark ===========
SHOTS[72] = (t, lt, d) => { skyNight({ sky: 'nightClear', fogD: .0018 }); const p = U.skyP[2]; plane(p, 'sky', -20 + lt * 9, 330 + Math.sin(t * .5) * 1, -30, -.15, t, { run: .15, glow: 0, propA: 1, roll: .05 }); crewIn(p, [U.skyCrew[2], U.skyCrew[3]], t);
  const k = ease(clamp(lt / d)); camAt(wp('sky', p.position.x - 6 + k * 3, 332, -14 + k * 2), wp('sky', p.position.x + 2, 330.5, -30), 40); overlay(c => { c.fillStyle = 'rgba(20,30,60,.12)'; c.fillRect(0, 0, L.W, L.H); }); };
// =========== 73 cockpit_truth: navigation, timing, evasion, trust ===========
SHOTS[73] = (t, lt, d) => { tgNight(); const a = U.tgPlanes[0]; plane(a, 'tg', -40 + lt * 13, 135, -20, Math.sin(t * .7) * .2, t, { run: 1, glow: 1, roll: Math.sin(t * 1.6) * .25 }); crewIn(a, crew2(), t); sweep(t, 1.2); flakAt(a, t, lt > 4.8 ? 1 : 0);
  if (lt > 4.8) lockOn(a, [1], t, 5);
  if (lt < 2.4) { X.act(U.popNav, t, 'lookDown'); const N = U.popNav.userData.rig; N.arms.forEach(r => { r.sh.rotation.z = .9; r.el.rotation.z = 1.1; }); const h = headPos(U.popNav); camAt(V3(h.x + .8, h.y + .45, h.z - .9), V3(h.x, h.y - .35, h.z), 42); overlay(c => tag(c, 'NAVIGATION', 300, 140, 32, '#fff4e0', fade(lt, 2.4))); return; }
  if (lt < 4.8) { const q = lt - 2.4; U.popova.userData.rig.head.rotation.y = Math.sin(q * 2.5) * .9; const h = headPos(U.popova); camAt(V3(h.x + 1.3, h.y + .1, h.z + .8), V3(h.x, h.y - .05, h.z), 36); overlay(c => tag(c, 'TIMING · EVASION', 340, 140, 32, '#fff4e0', fade(q, 2.4))); return; }
  const q = lt - 4.8; const N = U.popNav.userData.rig; N.arms[1].sh.rotation.z = 1.5; N.arms[1].el.rotation.z = .2; N.arms[1].sh.rotation.x = -.1; N.spine.rotation.z = .12;
  chase(a, [-3.8, 1.6, 2.2], [-.9, .6, 0], 38); overlay(c => tag(c, 'TRUST', 260, 140, 32, '#fff4e0', fade(q, d - 4.8))); };
// =========== 74 both_ground: landing between the flare pots ===========
SHOTS[74] = (t, lt, d) => { afNight(); const p = U.hp; const k = clamp(lt / 2.6), gy = p.userData.groundY;
  if (lt < 2.6) plane(p, 'af', lerp(-150, -95, k), lerp(14, gy, Math.pow(k, 1.2)), 0, 0, t, { run: .4, glow: .4, pitch: lerp(-.05, p.userData.groundA, k) }); else { const x = -95 + (1 - Math.pow(1 - clamp((lt - 2.6) / 3), 2)) * 28; plane(p, 'af', x, 0, 0, 0, t, { ground: true, run: .3, glow: .3, rollWheels: x }); }
  crewIn(p, crew2(), t); camAt(wp('af', -80, .6, 9), wp('af', p.position.x, 1.4, 0), 40); };
// =========== 75 not_over: crews run out with lanterns as the plane rolls in ===========
SHOTS[75] = (t, lt, d) => { afNight(); plane(U.hp, 'af', -40 + clamp(lt / 2) * 4, 0, 0, 0, t, { ground: true, run: .2, glow: .2, propA: 1, rollWheels: lt * 2 }); crewIn(U.hp, crew2(), t);
  U.mech.slice(0, 4).forEach((m, i) => { standIn('af', m, -32 - lt * 2.2 + i * .9, -10 + lt * 2.0 + (i % 2), facing([-1, 1])); pose(m, t + i, { walk: true, run: true, speed: 10 }); });
  U.lanterns.forEach((l, i) => { l.position.set(-32 - lt * 2.2 + i * .9 + .2, .55, -10 + lt * 2.0 + (i % 2) + .2); }); light(0, 'af', -34 - lt * 2, 1, -8 + lt * 2, 3, 0xffc070, 8);
  ct('af', lt, d, [-26, 1.6, -12, -40, 1.2, 0], [-28, 1.8, -12, -40, 1.2, 0], [44, 44]); };
// =========== 76 bomb_load: hoisting a bomb onto the rack ===========
SHOTS[76] = (t, lt, d) => { afNight(); const p = U.hp; plane(p, 'af', 0, 0, 0, 0, t, { ground: true, propA: 1 }); p.userData.bombs.forEach((b, i) => b.visible = i !== 1 || lt > d * .8); const r = onPlane(p, .57, -.82, 1.25), w = r.clone().sub(SETS.af.position);
  const ab = U.afBombs[0]; ab.visible = lt <= d * .8; ab.position.set(w.x, lerp(.45, w.y, ease(clamp(lt / (d * .8)))), w.z); ab.rotation.set(0, 0, 0);
  [0, 1].forEach(i => { const m = U.mech[3 + i]; const s = frontOfWing(p, 1.25 + (i ? .45 : -.45)); standIn('af', m, s.x, s.z, s.ry); pose(m, t, {}); wingCrouch(m, t, i); });
  U.lanterns[0].position.set(w.x + 1.5, 0, w.z + 1.2); light(0, 'af', w.x + 1.5, .8, w.z + 1.2, 3, 0xffc070, 6); ct('af', lt, d, [w.x + 3.4, 1.5, w.z + 2.4, w.x, .7, w.z], [w.x + 3.0, 1.4, w.z + 2.1, w.x, .75, w.z], [40, 38]); };
// =========== 77 repeated: the sortie log fills with tally marks ===========
SHOTS[77] = (t, lt, d) => { OV.noGL = true; overlay(c => NM.logbook(c, lt, d, 0, 18, { head: 'SORTIE LOG · ONE NIGHT', big: n => String(n), small: 'SORTIES' })); };
// =========== 78 cycle: land, refuel, reload, take off again ===========
SHOTS[78] = (t, lt, d) => { afNight(); const seg = Math.min(3, Math.floor(lt / (d / 4))), q = lt - seg * d / 4, D = d / 4; const p = U.hp;
  if (seg === 0) { plane(p, 'af', -96 + q * 10, 0, 0, 0, t, { ground: true, run: .3, glow: .3, rollWheels: q * 10 }); crewIn(p, crew2(), t); camAt(wp('af', -93 + q * 3, .45, 2.6), wp('af', -94 + q * 9, .5, .3), 36); }
  if (seg === 1) { plane(p, 'af', 0, 0, 0, Math.PI * .1, t, { ground: true, propA: 1 }); at(U.lorry, -4.5, 0, -6.5, .5); standIn('af', U.mech[0], -.6, -3.0, facing([0, 1])); pose(U.mech[0], t, {}); X.act(U.mech[0], t, 'work', { rate: 6 }); { const a = wp('af', -3.7, 1.6, -6.0), b = onPlane(p, .2, .55, 0); U.hose.position.copy(a.clone().add(b).multiplyScalar(.5).sub(SETS.af.position)); U.hose.scale.set(1, a.distanceTo(b), 1); U.hose.quaternion.setFromUnitVectors(V3(0, 1, 0), b.clone().sub(a).normalize()); } light(0, 'af', -1, 2.5, -2, 3, 0xffc070, 9); camAt(wp('af', -1.5 - q * .3, 2.4, 7.5), wp('af', -1.8, 1.3, -3), 40); }
  if (seg === 2) { plane(p, 'af', 0, 0, 0, 0, t, { ground: true, propA: 1 }); const w = onPlane(p, .57, -.82, -1.95).sub(SETS.af.position); p.userData.bombs.forEach((b, i) => b.visible = i !== 2); const ab = U.afBombs[0]; ab.visible = true; ab.position.set(w.x, lerp(.4, w.y, ease(clamp(q / D))), w.z); [0, 1].forEach(i => { const m = U.mech[3 + i]; const s = frontOfWing(p, -1.95 + (i ? .45 : -.45)); standIn('af', m, s.x, s.z, s.ry); pose(m, t, {}); wingCrouch(m, t, i); }); light(0, 'af', w.x, 1, w.z - 1.5, 3, 0xffc070, 6); camAt(wp('af', w.x + 1.4, .9, w.z - 2.6), wp('af', w.x, .75, w.z), 40); }
  if (seg === 3) { const x = -10 + q * 30, lift = clamp((x - 6) / 18); plane(p, 'af', x, lift > 0 ? p.userData.groundY + lift * 5 : 0, 0, 0, t, lift > 0 ? { pitch: .12, run: 1, glow: 1 } : { ground: true, run: 1, glow: 1, rollWheels: x }); crewIn(p, crew2(), t); camAt(wp('af', 14, .6, 9), wp('af', x, 1.5 + lift * 3, 0), 40); }
  overlay(c => { const W2 = ['LAND', 'REFUEL', 'RELOAD', 'TAKE OFF AGAIN'][seg]; tag(c, W2, L.W / 2, L.H - 120, 52, '#fff4e0', clamp(q / .15)); }); };
// =========== 79 dozen: more than a dozen sorties in twenty-four hours ===========
SHOTS[79] = (t, lt, d) => { OV.noGL = true; overlay(c => { c.fillStyle = '#0e1420'; c.fillRect(0, 0, L.W, L.H); const k = clamp((lt - .3) / (d - 1)); NM.clockFace(c, 600, 520, 300, k, 1); M.label(c, '24 HOURS', 600, 990, 34, '#f2e8d2', 1);
  const n = Math.floor(k * 13); for (let i = 0; i < 13; i++) { const an = (i + .5) / 13 * Math.PI * 2 * .98; if (i >= n) continue; NM.planeIcon(c, 600 + Math.sin(an) * 360, 540 - Math.cos(an) * 360, an, .8, '#f2c050'); }
  stat(c, n > 12 ? '12+' : String(n), 'SORTIES BY ONE CREW', clamp((lt - .3) / .4), { x: 1380, y: 520, size: 170, size2: 30 }); M.label(c, 'DURING INTENSE OPERATIONS', 1380, 700, 26, '#cfd8e8', clamp((lt - 1) / .4)); NM.vignette(c, .5); }); };
// =========== 80 central: a stream of bombers taking off one after another ===========
SHOTS[80] = (t, lt, d) => { afNight({ fogD: .003, hemi: 1.15, moon: 1.3 }); light(1, 'af', -6, 3, 6, 4, 0xffc070, 30); [U.hp, U.hp2, U.pop].forEach((p, i) => { const q = lt + i * 1.2 - .4, x = -24 + q * q * 7 + q * 7, lift = clamp((x - 6) / 26); plane(p, 'af', x, lift > 0 ? p.userData.groundY + lift * lift * 16 : 0, (i - 1) * 4, 0, t, lift > 0 ? { pitch: .12, run: 1, glow: 1 } : { ground: true, run: 1, glow: 1, rollWheels: x }); p.userData.holes.visible = false; });
  ct('af', lt, d, [2, 2.2, 16, -10, 2, 0], [5, 2.6, 16, 2, 4, 0], [46, 46]); };
// =========== 81 german_dark: troops and trucks move under cover of darkness ===========
SHOTS[81] = (t, lt, d) => { tgNight({ fogD: .004, hemi: 1.15, moon: 1.5 }); light(1, 'tg', -44 + lt * 4, 1.2, 60, 4, 0xffe0a0, 16); U.tgTrucks.forEach((tr, i) => { at(tr, -60 + lt * 4 + i * 11, 0, 60, 0); tr.userData.wheels.forEach(w => w.rotation.y = 0); }); U.ger.forEach((m, i) => { if (i > 9) return; standIn('tg', m, -70 + lt * 1.4 + (i % 5) * 1.2, 64 + Math.floor(i / 5) * 1.2, facing([1, 0])); pose(m, t + i * .2, { walk: true, speed: 6 }); });
  ct('tg', lt, d, [-46, 1.6, 71, -56, 1.3, 62], [-44, 1.8, 72, -50, 1.3, 62], [42, 42]); };
// =========== 82 disrupt: bombs fall among them ===========
SHOTS[82] = (t, lt, d) => { tgNight({ fogD: .004 }); U.tgTrucks.forEach((tr, i) => at(tr, -44 + i * 11, 0, 60, 0)); U.ger.forEach((m, i) => { if (i > 9) return; const dive = clamp((lt - 1.2 - i * .05) / .4); standIn('tg', m, -55 + (i % 5) * 1.6 + dive * (i % 2 ? 1 : -1), 64 + Math.floor(i / 5) * 1.4, facing([i % 2 ? 1 : -1, .5])); pose(m, t + i, { walk: dive < 1, run: true, speed: 10 }); if (dive >= 1) { X.act(m, t, 'crouch'); } });
  U.tgBlasts.forEach((b, i) => { at(b, -60 + i * 9, 0, 54 + (i % 2) * 5); b.userData.update(lt - 1.4 - i * .35); }); light(0, 'tg', -50, 6, 56, lt > 1.4 ? 14 * clamp(1 - ((lt - 1.4) % 1) * .6) : 0, 0xff9040, 50); U.tgFires.forEach((f, i) => { f.visible = lt > 2; at(f, -58 + i * 10, 0, 55); f.userData.update(t); });
  ct('tg', lt, d, [-40, 2.2, 78, -50, 2, 58], [-40, 2.4, 80, -50, 3, 58], [46, 46], lt > 1.4 && lt < 2.5 ? .08 : 0); };
// =========== 83 cost: a burning truck, men repairing, another bomber overhead ===========
SHOTS[83] = (t, lt, d) => { tgNight({ fogD: .004 }); const tr = U.tgTrucks[1]; at(tr, -30, 0, 62, .4); U.tgFires[0].visible = true; at(U.tgFires[0], -30, 1.2, 62); U.tgFires[0].userData.update(t); light(0, 'tg', -30, 3, 62, 10, 0xff8030, 30);
  U.ger.slice(0, 4).forEach((m, i) => { standIn('tg', m, -26 + i * 1.1, 58 + (i % 2), facing([-1, .6])); pose(m, t + i, {}); X.act(m, t + i, i % 2 ? 'work' : 'lookUp'); });
  const p = U.tgPlanes[2]; plane(p, 'tg', -80 + lt * 14, 90, 40, 0, t, { run: 0, glow: 0, pitch: -.07, propA: 1 }); crewIn(p, [U.crew[2], U.crew[3]], t);
  ct('tg', lt, d, [-14, 2, 72, -28, 3, 60], [-16, 2.5, 74, -28, 6, 56], [44, 44]); };
// =========== 84 sleep: a German dugout, the ceiling shakes ===========
SHOTS[84] = (t, lt, d) => { show('bk'); nightLook({ fog: false, hemi: .5, moon: .05, sky: 'nightClear' }); S.background = SKY_DARK(); const sh = lt > 2.5 && lt < 3.3 ? .03 : 0; light(0, 'bk', .2, 1.25, -1.6, 4 * (lt > 2.5 && lt < 2.7 ? .4 : 1), 0xffb060, 9);
  const B = U.bunks.map(b => b.position); U.sleepers.forEach((m, i) => { const b = B[i % 2], top = i > 1 ? 1.38 : .48; m.rotation.set(0, 0, Math.PI / 2); m.position.set(b.x + .9, top + .17, b.z); pose(m, t, {}); });
  const m = U.sleepers[0]; if (lt > 2.7) { const k = ease(clamp((lt - 2.7) / .5)); m.rotation.set(0, 0, Math.PI / 2 - .22 * k); m.position.set(B[0].x + .9, .48 + .17, B[0].z); m.userData.rig.head.rotation.z = .5 * k; m.userData.rig.arms.forEach(a => { a.sh.rotation.z = .6 * k; a.el.rotation.z = .8 * k; }); }
  if (lt > 2.5) { U.dustFall.visible = true; U.dustFall.userData.update(lt, wp('bk', -.6, 2.0, -1.4)); }
  ct('bk', lt, d, [1.6, 1.4, 1.6, -.6, .8, -1.4], [1.3, 1.3, 1.3, -.6, .9, -1.4], [52, 50], sh); };
let SKD = null; const SKY_DARK = () => SKD || (SKD = new THREE.Color(0x0a0806));
// =========== 85 routine: an exhausted pilot dozes against a wheel while the next crew climbs in ===========
SHOTS[85] = (t, lt, d) => { afNight(); plane(U.hp, 'af', 0, 0, 0, Math.PI / 2, t, { ground: true, propA: .9 }); plane(U.hp2, 'af', 9, 0, -4, Math.PI / 2, t, { ground: true, run: 1, glow: 1 }); crewIn(U.hp2, [U.crew[2], U.crew[3]], t);
  const s = U.crew[4]; U.bench.position.set(2.2, 0, 3.2); U.bench.rotation.y = .3; standIn('af', s, 2.2, 3.2, facing([.3, 1])); pose(s, t, { nod: -.5 }); X.act(s, t, 'sitBench'); s.userData.rig.spine.rotation.z = -.25; s.userData.rig.head.rotation.z = -.5;
  standIn('af', U.mech[1], 3.6, 2.8, facing([-1, .2])); pose(U.mech[1], t, {}); X.act(U.mech[1], t, 'work');
  U.lanterns[0].position.set(3.0, 0, 3.8); light(0, 'af', 3.0, .9, 3.8, 3.2, 0xffc070, 7); light(1, 'af', 9, 2, -2, 2, 0xffc070, 10);
  ct('af', lt, d, [6.5, 1.5, 7.5, 3, 1, 2], [5.5, 1.4, 7, 3, 1, 1.5], [40, 40]); };
// =========== 86 airfield_wide: the whole field at work ===========
SHOTS[86] = (t, lt, d) => { afNight({ fogD: .004, hemi: 1.1, moon: 1.3 }); U.parked.forEach((p, i) => p.userData.set(t, { ground: true, run: i % 2 ? 1 : 0, glow: i % 2 ? 1 : 0, propA: i })); U.mech.forEach((m, i) => { const p = U.parked[i % 6]; standIn('af', m, p.position.x + 2.6 + (i % 2) * .8, p.position.z + 4, facing([-1, -.5])); pose(m, t + i, { walk: i % 3 === 0, speed: 4 }); if (i % 3) X.act(m, t + i, 'work'); });
  U.crew.forEach((m, i) => { standIn('af', m, -40 + i * 15 + lt * 1.2, -14 - (i % 2) * 2, facing([1, -.2])); pose(m, t + i, { walk: true, speed: 5 }); });
  U.lanterns.forEach((l, i) => l.position.set(-30 + i * 22, 0, -26)); light(0, 'af', -30, 1, -26, 3, 0xffc070, 8); light(1, 'af', -8, 1, -26, 3, 0xffc070, 8);
  light(0, 'af', -12, 3, -26, 5, 0xffc070, 22); light(2, 'af', 20, 3, -26, 5, 0xffc070, 22); ct('af', lt, d, [-22, 4.5, -10, -4, 1.2, -30], [-17, 5, -9, 2, 1.2, -31], [48, 48]); };
// =========== 87 ground_wait: listening for engines in the dark ===========
SHOTS[87] = (t, lt, d) => { afNight({ sky: 'nightClear' }); U.mech.slice(0, 5).forEach((m, i) => { standIn('af', m, -8 + i * 1.4, 18 + (i % 2) * .6, facing([.2, -1])); pose(m, t + i, { look: (i - 2) * .12 }); X.act(m, t + i, 'lookUp', { k: -.15 }); }); U.lanterns[0].position.set(-6.5, 0, 18.6); U.lanterns[1].position.set(-2.2, 0, 18.8);
  light(0, 'af', -6.5, .9, 18.6, 3, 0xffc070, 7); light(1, 'af', -2.2, .9, 18.8, 3, 0xffc070, 7); ct('af', lt, d, [-4, 1.5, 13.5, -5, 1.9, 20], [-4.5, 1.4, 14.2, -5, 1.9, 20], [42, 40]); };
// =========== 88 repair: patching a torn wing by lamplight ===========
SHOTS[88] = (t, lt, d) => { afNight(); const p = U.pop; plane(p, 'af', 0, 0, 0, 0, t, { ground: true, bombs: false }); p.userData.holes.visible = true; const w = onPlane(p, .62, -.43, 3.6).sub(SETS.af.position); U.patch.position.copy(w); U.patch.rotation.set(-Math.PI / 2, 0, p.userData.groundA * 0); U.patch.visible = lt > 1.4; U.patch.material.opacity = 1;
  const fw = onPlane(p, 2.05, -1.0, 3.6).sub(SETS.af.position); const m = U.mech[2]; standIn('af', m, fw.x, fw.z, facing([w.x - fw.x, w.z - fw.z])); pose(m, t, {}); X.act(m, t, 'work', { rate: 7, headZ: -.35 });
  U.lanterns[0].position.set(fw.x + .3, 0, fw.z + .8); light(0, 'af', fw.x + .3, .9, fw.z + .8, 3.4, 0xffc070, 6);
  ct('af', lt, d, [fw.x - .6, 2.5, fw.z + 2.6, (w.x + fw.x) / 2, 1.1, (w.z + fw.z) / 2], [fw.x - .8, 2.4, fw.z + 2.2, (w.x + fw.x) / 2, 1.1, (w.z + fw.z) / 2], [40, 38]); };
// =========== 89 fuel_bombs: bombs on carts, fuel drums ready ===========
SHOTS[89] = (t, lt, d) => { afNight({ hemi: 1.1, moon: 1.2 }); U.carts.forEach((c, i) => c.position.set(-40 + i * 16, 0, -24)); U.mech.slice(3, 7).forEach((m, i) => { const c = U.carts[i]; standIn('af', m, c.position.x + (i % 2 ? .9 : -.9), c.position.z + .6, facing([i % 2 ? -1 : 1, 0])); pose(m, t + i, {}); X.act(m, t + i, i % 2 ? 'work' : 'carryLow'); });
  at(U.lorry, -56, 0, -38, .3); U.lanterns[0].position.set(-24, 0, -22.4); U.lanterns[1].position.set(-40, 0, -22.4); light(0, 'af', -24, 1.6, -21.5, 6, 0xffc070, 12); light(1, 'af', -31, 2.5, -20, 4, 0xffc070, 14); light(2, 'af', -40, 1.6, -21.5, 5, 0xffc070, 12); ct('af', lt, d, [-22, 1.8, -17, -30, .7, -24], [-20, 1.7, -17.5, -26, .7, -24], [42, 42]); };
// =========== 90 maintenance: the radial engine under a wrench ===========
SHOTS[90] = (t, lt, d) => { afNight(); const p = U.hp; plane(p, 'af', 0, 0, 0, 0, t, { ground: true, propA: 0 }); const e = onPlane(p, 3.2, 0, 0).sub(SETS.af.position); const m = U.mech[0]; standIn('af', m, e.x + .2, e.z + 1.0, facing([0, -1])); pose(m, t, {}); X.act(m, t, 'work', { rate: 6, headZ: .25 });
  standIn('af', U.mech[5], e.x + 1.2, e.z - .9, facing([-.5, 1])); pose(U.mech[5], t, {}); X.act(U.mech[5], t, 'hold');
  U.lanterns[0].position.set(e.x + 1.1, 0, e.z + .5); light(0, 'af', e.x + 1.1, 1.0, e.z + .5, 3.5, 0xffc070, 6); ct('af', lt, d, [e.x + 2.2, 1.8, e.z + 2.2, e.x, 1.6, e.z], [e.x + 1.8, 1.7, e.z + 1.8, e.x, 1.6, e.z], [36, 34]);
  overlay(c => caption(c, 'MAINTENANCE', 'THE GROUND CREWS SET THE PACE', fade(lt, d, .5))); };
// =========== 91 photo: a pilot beside her aircraft (a memorable photograph) ===========
function photoPose(t) { show('af'); look('day', [0xd8e0e8, .002], 1.5, 2.4, 0xfff0dc, [-60, 70, 40], [0, 0, 0], [0xdfe6f0, 0x6a7a4a]); U.afGround.material.color.set(0x8a9a62); hide(U.crew, U.mech, U.popNav, U.afBombs, U.hose, U.lanterns, U.stands, U.ladder, U.patch, U.bench); [U.hp, U.hp2].forEach(p => p.visible = false);
  plane(U.pop, 'af', 0, 0, 0, Math.PI * .85, t, { ground: true, bombs: false, propA: .3 }); U.pop.userData.holes.visible = false; const Pp = onPlane(U.pop, 2.7, 0, -2.3).sub(SETS.af.position), Cc = onPlane(U.pop, 7.6, 0, -7.2).sub(SETS.af.position); standIn('af', U.popova, Pp.x, Pp.z, facing([Cc.x - Pp.x, Cc.z - Pp.z])); pose(U.popova, 0, { armL: .1, elL: 1.6, armR: .05 }); U.popova.userData.rig.arms[0].sh.rotation.x = .5; camAt(wp('af', Cc.x, 1.6, Cc.z), wp('af', Pp.x * .7 + .3 * 0, 1.35, Pp.z * .7), 40); }
SHOTS[91] = (t, lt, d) => { photoPose(t); overlay(c => NM.photo(c, clamp(lt / .5), { text: 'Night bomber pilot beside her Po-2', scale: lerp(.74, .78, clamp(lt / d)) })); };
// =========== 92 not_shown: the photo slips away; behind it, the night's work ===========
SHOTS[92] = (t, lt, d) => { afNight(); U.afGround.material.color.set(0x6a7650); plane(U.pop, 'af', 0, 0, 0, Math.PI * .85, t, { ground: true, bombs: true }); U.pop.userData.holes.visible = false;
  U.mech.slice(0, 5).forEach((m, i) => { const pts = [[2, 2.6, 'work'], [-0.9, 4.0, 'carryLow'], [3.6, -.8, 'reachUp'], [-3.4, 2.2, 'crouch'], [1.0, 4.6, 'hold']]; const [x, z, a] = pts[i]; standIn('af', m, x, z, facing([-x, -z])); pose(m, t + i, {}); X.act(m, t + i, a); });
  U.lanterns[0].position.set(.5, 0, 3.8); U.lanterns[1].position.set(2.6, 0, .6); light(0, 'af', .5, .9, 3.8, 3, 0xffc070, 7); light(1, 'af', 2.6, .9, .6, 3, 0xffc070, 7); ct('af', lt, d, [3.5, 2.4, 10, -.4, 1.2, 1.5], [4.5, 3.4, 11, -.4, 1.2, 1.5], [42, 44]);
  overlay(c => { const k = ease(clamp(lt / (d * .7))); if (k >= 1) return; const sv = { pos: U.afGround.material.color.getHex() }; photoPose(t); R.render(S, cam); const tmp = TMPC(); tmp.getContext('2d').drawImage(R.domElement, 0, 0, L.W, L.H); U.afGround.material.color.set(0x6a7650);
    const x = tmp.getContext('2d'); x.filter = 'sepia(1) contrast(1.1)'; x.drawImage(tmp, 0, 0); x.filter = 'none'; const s = lerp(.74, .2, k); c.save(); c.translate(lerp(L.W / 2, L.W * .82, k), lerp(L.H / 2, L.H * .2, k)); c.rotate(-.025 - k * .2); c.globalAlpha = 1 - k * .3; const w = L.W * s, h = L.H * s; c.shadowColor = 'rgba(0,0,0,.7)'; c.shadowBlur = 30; c.fillStyle = '#efe6d2'; c.fillRect(-w / 2 - 26 * s / .74, -h / 2 - 26 * s / .74, w + 52 * s / .74, h + 90 * s / .74); c.shadowBlur = 0; c.drawImage(tmp, -w / 2, -h / 2, w, h); c.restore(); }); };
let TMP2 = null; const TMPC = () => { if (!TMP2) { TMP2 = document.createElement('canvas'); TMP2.width = L.W; TMP2.height = L.H; } return TMP2; };
// =========== 93 wheels_left: from wheel height, the wheels leave the ground ===========
SHOTS[93] = (t, lt, d) => { afNight(); const p = U.hp; const x = -12 + lt * lt * 2.2 + lt * 4, lift = clamp((x - 2) / 14); plane(p, 'af', x, lift > 0 ? p.userData.groundY + lift * lift * 6 : 0, 0, 0, t, lift > 0 ? { pitch: lerp(p.userData.groundA, .12, clamp(lift * 4)), run: 1, glow: 1 } : { ground: true, run: 1, glow: 1, rollWheels: x }); crewIn(p, crew2(), t);
  U.mech.slice(0, 3).forEach((m, i) => { standIn('af', m, -6 + i * 1.3, 9 + (i % 2) * .5, facing([.3, -1])); pose(m, t + i, {}); X.act(m, t + i, 'wave'); }); light(0, 'af', -4, 2, 9, 2.5, 0xffc070, 9);
  camAt(wp('af', 8, .35, 3.4), wp('af', p.position.x + 1.6, .6 + lift * 3, .86), 44); };
// =========== 94 multiplied: a few aircraft, many sorties - a stream across the moon ===========
SHOTS[94] = (t, lt, d) => { skyNight({ sky: 'nightClear' }); const all = [...U.skyP, ...U.skyQ]; all.forEach((p, i) => { const q = lt - i * .45; plane(p, 'sky', -50 + q * 22, 330 + i * 1.5, -12 - i * 5, 0, t, { run: 1, glow: 1 }); p.visible = q > -1; });
  crewIn(U.skyP[0], [U.skyCrew[0], U.skyCrew[1]], t); crewIn(U.skyP[1], [U.skyCrew[2], U.skyCrew[3]], t); camAt(wp('sky', -6, 328, 26), wp('sky', -6, 333, -20), 46);
  overlay(c => caption(c, 'A SMALL FLEET', 'MULTIPLIED BY THE WORK ON THE GROUND', fade(lt, d, .5))); };
// =========== 95 network: everything connected ===========
SHOTS[95] = (t, lt, d) => { OV.noGL = true; overlay(c => { c.fillStyle = '#121822'; c.fillRect(0, 0, L.W, L.H); const N = [['MECHANICS', 330, 330], ['ARMOURERS', 330, 750], ['FUEL & SUPPLY', 820, 230], ['PLANNERS', 820, 850], ['PILOT & NAVIGATOR', 1260, 540], ['THE TARGET', 1680, 540]];
  const E = [[0, 4], [1, 4], [2, 4], [3, 4], [4, 5], [0, 2], [1, 3]]; E.forEach(([a, b], i) => { const k = clamp((lt - .5 - i * .35) / .5); if (k <= 0) return; const A = N[a], B = N[b]; c.strokeStyle = i === 4 ? '#c8241c' : '#f2c050'; c.lineWidth = 5; c.beginPath(); c.moveTo(A[1], A[2]); c.lineTo(lerp(A[1], B[1], k), lerp(A[2], B[2], k)); c.stroke(); if (k >= 1) { const ph = (t * .6 + i * .3) % 1; c.fillStyle = '#fff4e0'; c.beginPath(); c.arc(lerp(A[1], B[1], ph), lerp(A[2], B[2], ph), 7, 0, 7); c.fill(); } });
  N.forEach(([s, x, y], i) => { const a = clamp((lt - i * .3) / .4); c.save(); c.globalAlpha = a; c.fillStyle = '#efe6d0'; c.beginPath(); c.arc(x, y, 26, 0, 7); c.fill(); c.restore(); tag(c, s, x, y + 78, 30, '#fff4e0', a); });
  NM.title(c, 'ONE ORGANISATION', 'EVERY FLIGHT DEPENDS ON WORK DONE BEFORE IT', clamp(lt / .4)); NM.vignette(c, .5); }); };
