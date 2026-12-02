// ===================== NIGHT WITCHES 1: prologue, Raskova, the regiments, the recruits (cues 0-34) =====================
import * as L from './lib3.js';
import * as M from './maps.js';
import * as X from './nw.js';
import * as NM from './nwmaps.js';
import * as Z from './nwsets.js';
const { THREE, cam, U, V3, at, lerp, clamp, ease, look, show, fx, overlay, OV, pose, facing, SETS } = L;
const { frontOfWing, wingCrouch, hideChars, ct, wp, light, hide, plane, crewIn, standIn, headPos, fade, onPlane, chase, chaseLerp, camAt, nightLook } = Z;
const { tag, caption, stat } = NM;
export const RANGE = { from: 0, to: 34 };
export const SHOTS = {};
export async function build() {
  Z.skies(); Z.airfieldSet(); Z.skySet(); Z.targetSet(); Z.clubSet(); Z.officeSet(); Z.hqSet(); Z.depotSet(); Z.engelsSet();
  // props for the prologue: hand lantern, the struck helmet and map
  U.handLantern = X.lantern(); U.popova.userData.rig.arms[1].el.add(U.handLantern); U.handLantern.position.set(.02, -.64, 0);
  U.helmetProp = new THREE.Group(); { const hm = L.mat(0x4a3020, .45, .1); const c = L.mesh(new THREE.SphereGeometry(.12, 18, 10, 0, Math.PI * 2, 0, Math.PI * .55), hm, [0, 0, 0], [0, 0, 0], U.helmetProp); c.scale.set(1.05, .9, 1); for (const s of [-1, 1]) L.mesh(new THREE.BoxGeometry(.09, .13, .02), hm, [.0, -.06, s * .115], [0, 0, 0], U.helmetProp);
    const h = X.decal(.05, .05, (() => { const cv = document.createElement('canvas'); cv.width = cv.height = 64; const x = cv.getContext('2d'); x.fillStyle = '#c8b090'; x.beginPath(); x.arc(32, 32, 26, 0, 7); x.fill(); x.fillStyle = '#0a0604'; x.beginPath(); x.arc(32, 32, 14, 0, 7); x.fill(); return new THREE.CanvasTexture(cv); })()); h.position.set(.07, .07, .05); h.lookAt(.2, .2, .15); U.helmetProp.add(h); }
  SETS.af.add(U.helmetProp);
  U.mapProp = L.plate(.62, .44, X.TT([''], { w: 512, h: 364, bg: '#dccfa8', draw: x => { x.strokeStyle = '#4a6a8a'; x.lineWidth = 4; x.beginPath(); x.moveTo(0, 250); x.bezierCurveTo(120, 200, 260, 300, 512, 180); x.stroke(); x.fillStyle = '#6a8a5a'; for (let i = 0; i < 14; i++) x.fillRect(20 + i * 35, 30 + (i * 53) % 150, 24, 16); x.strokeStyle = '#a82418'; x.lineWidth = 3; x.setLineDash([10, 6]); x.beginPath(); x.moveTo(60, 330); x.lineTo(400, 70); x.stroke(); x.setLineDash([]); x.fillStyle = '#2a1a10'; x.font = '20px serif'; x.fillText('КВ. 14-2', 360, 340);
    x.fillStyle = 'rgba(60,40,20,.85)'; x.beginPath(); x.arc(300, 150, 26, 0, 7); x.fill(); x.fillStyle = '#100a06'; x.beginPath(); x.arc(300, 150, 13, 0, 7); x.fill(); } }), SETS.af, [0, 0, 0], [-Math.PI / 2, 0, 0]);
  U.tgTitle = 0;
  // flying-club glider-free props: a certificate document
  L.mergeChars();
}
const all = t => { };
// ---------- shared looks ----------
function afNight(o = {}) { hideChars(); U.afGround.material.color.set(0x6a7650); show('af'); nightLook({ sky: o.sky || 'nightLow', fogD: o.fogD ?? .006, hemi: o.hemi ?? .8, moon: o.moon ?? .9 });
  hide(U.crew, U.mech, U.popova, U.popNav, U.afBombs, U.hose, U.lanterns, U.stands, U.ladder, U.helmetProp, U.mapProp); [U.hp, U.hp2, U.pop].forEach(p => p.visible = false); U.handLantern.visible = false;
  U.flarePots.forEach(f => f.userData.glow.material.opacity = .95); U.afLamps.forEach(l => l.userData.glow.material.opacity = .8); U.sock.userData.sock.rotation.y = .3; }
function lampLight(k, set, p, i = 3.5, dist = 9, col = 0xffc070) { light(k, set, p[0], p[1], p[2], i, col, dist); }
const P2 = (m, set) => { if (m.parent !== SETS[set]) SETS[set].add(m); };
function clubDay() { hideChars(); show('club'); look('summer', [0xd8e0e8, .0018], 1.55, 2.5, 0xfff0dc, [-60, 70, 40], [0, 0, 0], [0xdfe6f0, 0x6a7a4a]); hide(U.youth, U.instr, U.aviatrix, U.podium, U.flowers); U.clubPlanes.forEach(p => plane(p, 'club', 0, -500, 0, 0, 0, { ground: true })); U.clubFlag.userData.update && 0; }
function officeDay() { show('off'); look('day', null, 1.45, 1.3, 0xfff0dc, [10, 40, 60]); hide(U.raskova, U.visitor); light(0, 'off', -.65, 1.35, -.75, 2.5, 0xffd8a0, 5); }
function engDay() { hideChars(); show('eng'); look('winter', [0xdfe4ea, .0035], 1.65, 1.8, 0xf0f4ff, [-40, 50, 40], [0, 0, 0], [0xe8eef8, 0x9aa0a8]); hide(U.cadets, U.engInstr); }
// =========== 0 holes_count: Popova walks her shot-up bomber by lantern light, counting ===========
SHOTS[0] = (t, lt, d) => { afNight({ sky: 'nightClear' }); plane(U.pop, 'af', 0, 0, 0, 0, t, { ground: true, propA: .5, bombs: false });
  const x = lerp(-4.7, -2.5, clamp(lt / (d * .95))); standIn('af', U.popova, x, 1.1, facing([1, 0])); pose(U.popova, t, { walk: lt < d * .95, speed: 3.5, look: .75, armR: .25, elR: .2 }); U.handLantern.visible = true; U.popova.userData.rig.arms[1].sh.rotation.z = .9; U.popova.userData.rig.arms[1].sh.rotation.x = .5; U.popova.userData.rig.arms[1].el.rotation.z = .4;
  standIn('af', U.popNav, -6.2 + lt * .3, 2.6, facing([1, -.3])); pose(U.popNav, t, { walk: true, speed: 3.5, look: .6 });
  const lp = V3(); U.handLantern.getWorldPosition(lp); light(0, 'af', lp.x, lp.y + .3, lp.z, 3.2, 0xffc070, 7); light(1, 'af', -6, 2.4, -27, 2, 0xffc070, 18);
  const k = ease(clamp(lt / d)); camAt(wp('af', lerp(-.9, -.6, k), lerp(1.75, 1.6, k), lerp(3.4, 3.0, k)), wp('af', lerp(-4.4, -3.4, k), 1.1, .5), 44);
  overlay(c => { const n = Math.min(42, Math.floor(clamp((lt - .3) / (d - .6)) * 42) + 1); stat(c, String(n), 'BULLET HOLES', clamp(lt / .4), { x: L.W - 250, y: 230, size: 120, size2: 26 }); }); };
// =========== 1 helmet_map: the struck helmet and the holed map on a stand ===========
SHOTS[1] = (t, lt, d) => { afNight({ sky: 'nightClear' }); plane(U.pop, 'af', 0, 0, 0, 0, t, { ground: true, bombs: false });
  const st = U.stands[0]; at(st, -1.4, 0, 4.5, .2); U.lanterns[0].position.set(-1.0, .93, 4.35); U.helmetProp.position.set(-1.55, 1.04, 4.6); U.helmetProp.rotation.set(0, 2.4, 0); U.mapProp.position.set(-1.65, .93, 4.45); U.mapProp.rotation.set(-Math.PI / 2, 0, .15);
  standIn('af', U.popova, -1.45, 5.5, facing([0, -1])); pose(U.popova, t, { armL: .5, elL: 1.0, armR: .4, elR: .9, nod: -.4, look: .1 }); X.act(U.popova, t, 'lookDown');
  lampLight(0, 'af', [-1.0, 1.4, 4.35], 3, 6);
  const k = ease(clamp(lt / d)); camAt(wp('af', lerp(-.2, -.75, k), lerp(1.9, 1.6, k), lerp(3.2, 3.75, k)), wp('af', -1.55, .98, 4.55), lerp(40, 30, k)); };
// =========== 2 alive_pair: pilot and navigator, alive ===========
SHOTS[2] = (t, lt, d) => { afNight({ sky: 'nightClear' }); plane(U.pop, 'af', 0, 0, 0, 0, t, { ground: true, bombs: false });
  standIn('af', U.popova, -2.2, 2.0, facing([-.2, 1])); standIn('af', U.popNav, -2.0, 2.75, facing([.2, -1])); pose(U.popova, t, { look: 0, nod: .05 }); pose(U.popNav, t, { look: 0 }); X.act(U.popova, t, 'hug'); X.act(U.popNav, t, 'hug');
  U.popova.userData.rig.arms.forEach(a => a.sh.rotation.x *= .6); U.popNav.userData.rig.arms.forEach(a => a.sh.rotation.x *= .6);
  U.lanterns[0].position.set(-3.2, 0, 2.2); lampLight(0, 'af', [-3.2, .8, 2.2], 3, 6);
  const k = ease(clamp(lt / d)); camAt(wp('af', lerp(-5.4, -5.0, k), 1.55, lerp(3.6, 2.9, k)), wp('af', -2.1, 1.45, 2.4), lerp(34, 30, k)); };
// =========== 3 bomber_home: wide - the plane brought them home ===========
SHOTS[3] = (t, lt, d) => { afNight({ sky: 'nightLow' }); plane(U.pop, 'af', 0, 0, 0, 0, t, { ground: true, bombs: false });
  standIn('af', U.popova, -5 - lt * 1.1, 4 + lt * .7, facing([-1, .6])); standIn('af', U.popNav, -4.4 - lt * 1.1, 4.9 + lt * .7, facing([-1, .6])); pose(U.popova, t, { walk: true, speed: 5 }); pose(U.popNav, t + .3, { walk: true, speed: 5 }); U.handLantern.visible = true;
  const lp = V3(); U.handLantern.getWorldPosition(lp); light(0, 'af', lp.x, lp.y + .3, lp.z, 3, 0xffc070, 7);
  ct('af', lt, d, [6, 1.8, 9, -1, 1.4, 0], [9, 5.5, 13, -2, 1, 0], [40, 42]); };
// =========== 4 danger_life: searchlights and flak over a German position ===========
function tgNight(o = {}) { hideChars(); show('tg'); nightLook({ sky: o.sky || 'night', fogD: o.fogD ?? .0025, hemi: o.hemi ?? .7, moon: o.moon ?? .8 }); hide(U.ger); U.tgPlanes.forEach(p => p.visible = false); U.tgFires.forEach(f => f.visible = false); U.tgBlasts.forEach(b => b.userData.update(-1)); U.tracers.forEach(tr => tr.visible = false); U.bursts.forEach(b => b.userData.update(-1)); U.sl.forEach(s => s.userData.on(0)); }
function sweep(t, k = 1, tgt) { U.sl.forEach((s, i) => { s.userData.on(1); const a = t * .35 * k + i * 1.7; const p = tgt && tgt[i] ? tgt[i] : wp('tg', Math.sin(a) * 90 + (i - 1.5) * 30, 150 + Math.cos(a * 1.3) * 25, -40 + Math.cos(a) * 50); s.userData.aim(p.x, p.y, p.z); }); }
SHOTS[4] = (t, lt, d) => { tgNight(); sweep(t); U.bursts.forEach((b, i) => { at(b, -60 + i * 18, 120 + (i % 3) * 25, -60 + (i % 2) * 40); b.userData.update(((lt + i * .55) % 2.4) - .2); }); U.tracers.forEach((tr, i) => { tr.visible = true; const f = U.fk[i % 2]; const A = wp('tg', f.position.x + 1.5, 1.2, f.position.z), B = wp('tg', -30 + i * 40, 200, -50); tr.userData.update(t + i, A, B, 1, 1.1); });
  U.fk.forEach((f, i) => f.userData.aim(...wp('tg', -30 + i * 40, 200, -50).toArray())); U.fk.forEach(f => f.userData.mf.visible = (Math.floor(t * 10) % 3 === 0));
  ct('tg', lt, d, [10, 6, 120, 0, 60, 0], [4, 10, 100, 0, 75, 0], [50, 46]); };
// =========== 5 again_night: the turnaround - fuel and bombs, crew back in ===========
SHOTS[5] = (t, lt, d) => { afNight(); plane(U.hp, 'af', 0, 0, 0, Math.PI * .1, t, { ground: true, bombs: lt > d * .55, propA: .4 }); at(U.lorry, -4.5, 0, -6.5, .5);
  const M8 = U.mech; standIn('af', M8[0], -.6, -3.2, facing([0, 1])); pose(M8[0], t, {}); X.act(M8[0], t, 'work', { rate: 4 }); // at the fuel cap with hose
  const g2 = (x, z) => onPlane(U.hp, x, 0, z).sub(SETS.af.position); { const q = g2(-3.4, .9); standIn('af', M8[1], q.x, q.z, facing([0, -1])); pose(M8[1], t, {}); X.act(M8[1], t, 'crouch'); } { const q = g2(2.5, -2.3); standIn('af', M8[2], q.x, q.z, facing([-1, .3])); pose(M8[2], t, {}); X.act(M8[2], t, 'crouch'); }
  const ab = U.afBombs[0], bk = clamp(lt / (d * .55)); const e3 = g2(2.35, 2.2), e4 = g2(2.35, 2.95); standIn('af', M8[3], lerp(e3.x - 3.2, e3.x, bk), lerp(e3.z + 2.0, e3.z, bk), facing([.8, -.5])); standIn('af', M8[4], lerp(e4.x - 3.2, e4.x, bk), lerp(e4.z + 2.0, e4.z, bk), facing([.8, -.5])); [3, 4].forEach(i => { pose(M8[i], t + i, { walk: bk < 1, speed: 4 }); X.act(M8[i], t, bk < 1 ? 'carryLow' : 'crouch'); });
  ab.visible = lt < d * .55; ab.position.set(lerp(e3.x - 3.0, e3.x + .1, bk), bk < 1 ? .62 : .45, lerp((e3.z + e4.z) / 2 + 2.0, (e3.z + e4.z) / 2, bk)); ab.rotation.set(0, Math.PI / 2 + .3, 0);
  standIn('af', U.popova, -2.2, 3.2, facing([.4, -1])); pose(U.popova, t, { look: .3 }); standIn('af', U.popNav, -3.0, 3.6, facing([.4, -1])); pose(U.popNav, t, {}); X.act(U.popNav, t, 'goggles', { down: 0 });
  U.hose.position.copy(onPlane(U.hp, .2, .55, 0)).sub(SETS.af.position); { const a = wp('af', -3.7, 1.6, -6.0), b = onPlane(U.hp, .2, .55, 0); const mid = a.clone().add(b).multiplyScalar(.5).sub(SETS.af.position); U.hose.position.copy(mid); U.hose.scale.set(1, a.distanceTo(b), 1); U.hose.quaternion.setFromUnitVectors(V3(0, 1, 0), b.clone().sub(a).normalize()); }
  light(0, 'af', -2, 2.6, 2, 3.2, 0xffc070, 12); light(1, 'af', 2, 2.2, -3, 2.4, 0xffc070, 10);
  ct('af', lt, d, [-7, 3.2, 9, 0, 1, 0], [6, 3.8, 9.5, 0, 1, 0], [42, 42]); };
// =========== 6 slow_biplanes: three Po-2s drifting past the moonlit clouds ===========
function skyNight(o = {}) { hideChars(); show('sky'); nightLook({ sky: o.sky || 'night', fogD: o.fogD ?? .0011, fogC: 0x0e1830, hemi: o.hemi ?? .85, moon: o.moon ?? 1.0, moonPos: [-80, 60, -100] }); [U.hp].forEach(p => p.visible = false); }
SHOTS[6] = (t, lt, d) => { skyNight(); const S0 = U.sky3 || (U.sky3 = [0, 1, 2].map(i => { const p = X.po2({ seed: 70 + i }); SETS.sky.add(p); return p; }));
  U.sky3.forEach((p, i) => { plane(p, 'sky', -30 + lt * 12 - i * 16, 300 + i * 4 + Math.sin(t + i) * .3, -i * 12, 0, t, { run: 1, glow: 1, roll: Math.sin(t * .8 + i) * .04 }); });
  ct('sky', lt, d, [-8, 302, 34, -20, 300, -6], [12, 303, 32, -2, 301, -6], [38, 38]); };
// =========== 7 open_cockpit: two women in open cockpits, wind ===========
SHOTS[7] = (t, lt, d) => { skyNight(); const p = U.sky3[0]; plane(p, 'sky', lt * 18, 300, 0, 0, t, { run: 1, glow: 1, roll: Math.sin(t) * .02 }); U.sky3[1].visible = U.sky3[2].visible = false; crewIn(p, [U.popova, U.popNav], t, { gog: true, look: [.1, -.3] });
  chaseLerp(p, [-3.6, 1.6, 1.7], [-3.0, 1.35, 1.45], [-.6, .7, 0], [-.4, .7, 0], ease(clamp(lt / d)), 40); };
// =========== 8 searchlights_wait: crews at the searchlight and gun ===========
SHOTS[8] = (t, lt, d) => { tgNight(); sweep(t, 1.4); const s = U.sl[0], f = U.fk[0];
  [0, 1, 2].forEach(i => { const m = U.ger[i]; standIn('tg', m, s.position.x - 1.2 + i * 1.1, s.position.z + 1.6 + (i % 2) * .4, facing([0, -1])); pose(m, t, {}); X.act(m, t, 'lookUp', { k: .2 }); });
  [3, 4].forEach(i => { const m = U.ger[i]; standIn('tg', m, f.position.x - 1.3 + (i - 3) * 2.4, f.position.z + 1.4, facing([0, -1])); pose(m, t, {}); X.act(m, t, 'lookUp'); }); f.userData.aim(...wp('tg', -10, 160, -30).toArray()); f.userData.mf.visible = false;
  light(0, 'tg', s.position.x + 1, 3, s.position.z + 1, 3, 0xdfe8ff, 10);
  ct('tg', lt, d, [s.position.x + 5, 1.0, s.position.z + 8, s.position.x - 2, 5, s.position.z - 6], [s.position.x + 3, 1.3, s.position.z + 6.5, s.position.x - 3, 7, s.position.z - 8], [44, 44]); };
// =========== 9 keep_taking: take-off along the flare path ===========
SHOTS[9] = (t, lt, d) => { afNight({ fogD: .005 }); const x = -24 + Math.pow(lt, 1.6) * 12, lift = clamp((x - 4) / 30); plane(U.hp, 'af', x, lift * lift * 6, 0, 0, t, lift > 0 ? { pitch: .12 * lift, run: 1, glow: 1 } : { ground: true, run: 1, glow: 1, rollWheels: x });
  if (lift > 0) { U.hp.userData.body.rotation.z = lerp(U.hp.userData.groundA, .12, clamp(lift * 3)); U.hp.userData.body.position.y = lerp(U.hp.userData.groundY, 0, clamp(lift * 3)) + U.hp.userData.groundY * clamp(lift * 3); }
  crewIn(U.hp, [U.crew[0], U.crew[1]], t, { gog: true });
  { const pp = U.hp.position; camAt(wp('af', 3, .8, 8.5), wp('af', pp.x, pp.y + 1.2, 0), 40); } };
// =========== 10 title_witches: silhouette across the moon + title ===========
SHOTS[10] = (t, lt, d) => { skyNight({ sky: 'nightClear' }); U.sky3.forEach(p => p.visible = false); const p = U.sky3[0]; p.visible = true;
  const C = V3(0, 300, 0), mp = U.moon.position.clone(), dir = mp.clone().sub(C).normalize(), right = V3().crossVectors(dir, V3(0, 1, 0)).normalize(); const pos = C.clone().addScaledVector(dir, 70).addScaledVector(right, lerp(-26, 22, lt / d));
  plane(p, 'sky', pos.x, pos.y, pos.z, Math.atan2(-right.z, right.x), t, { run: 1, glow: .6 }); crewIn(p, [U.crew[2], U.crew[3]], t);
  camAt(wp('sky', C.x, C.y, C.z), wp('sky', C.x + dir.x * 10, C.y + dir.y * 10 - .25, C.z + dir.z * 10), 30);
  overlay(c => { const a = clamp((lt - .5) / .6); c.save(); c.font = '900 120px Cinzel, serif'; const w = c.measureText('THE NIGHT WITCHES').width; NM.plateBox(c, L.W / 2 - w / 2 - 50, L.H - 330, w + 100, 200, .55 * a, 16); c.globalAlpha = a; c.textAlign = 'center'; c.fillStyle = '#f2e8d2'; c.shadowColor = 'rgba(0,0,0,.7)'; c.shadowBlur = 20; c.fillText('THE NIGHT WITCHES', L.W / 2, L.H - 190); c.font = '30px Cinzel, serif'; c.fillStyle = '#e8c890'; c.fillText('588TH NIGHT BOMBER REGIMENT · 1941 – 1945', L.W / 2, L.H - 148); c.restore(); }); };
// =========== 11 question: a woman pilot lands at the flying club; officers doubt ===========
SHOTS[11] = (t, lt, d) => { clubDay(); const p = U.clubPlanes[0]; plane(p, 'club', 4, 0, -2, Math.PI * .85, t, { ground: true, bombs: false, propA: .3 }); plane(U.clubPlanes[1], 'club', -22, 0, -16, -Math.PI / 2, t, { ground: true, bombs: false });
  const A = U.aviatrix; standIn('club', A, lerp(3.2, 6.0, ease(clamp(lt / 3.5))), lerp(1.2, 4.6, ease(clamp(lt / 3.5))), facing([.6, 1])); pose(A, t, { walk: lt < 3.5, speed: 5, look: lt > 3.6 ? -.6 : 0 }); X.act(A, t, 'goggles', { down: 0 });
  const men = [U.hqMen[0], U.hqMen[1]].length ? [U.instr] : []; standIn('club', U.instr, 9.5, 6.5, facing([-1, -.4])); pose(U.instr, t, { armL: .2, elL: 1.6, armR: .2, elR: 1.6, look: Math.sin(t * 1.5) * .3, nod: -.1 });
  if (lt < 4.2) ct('club', lt, 4.2, [14, 2, 13, 4, 1.4, 0], [13, 1.8, 11, 6, 1.5, 3], [40, 40]); else { const h = headPos(A); camAt(V3(h.x + 1.2, h.y + .02, h.z + 1.6), V3(h.x, h.y - .03, h.z), 30); } };
// =========== 12 aviation_craze: crowds watch a trainer loop overhead ===========
SHOTS[12] = (t, lt, d) => { clubDay(); const Y = U.youth; Y.forEach((m, i) => { standIn('club', m, -6 + i * 1.3 + (i % 2) * .3, 6 + (i % 3) * .8, facing([0, -1])); pose(m, t + i, {}); X.act(m, t + i, i % 3 === 0 ? 'cheer' : 'lookUp', { k: .2 }); if (i % 3 === 1) X.act(m, t + i, 'wave'); });
  const p = U.clubPlanes[0]; const a = lt * 1.1 - 1.2; plane(p, 'club', Math.sin(a) * 22, 16 + (1 - Math.cos(a)) * 16, -40, 0, t, { run: 1, bombs: false, pitch: Math.atan2(25 * Math.sin(a), 40 * Math.cos(a)) + (Math.cos(a) < 0 ? 0 : 0) }); p.userData.body.rotation.set(0, 0, a);
  ct('club', lt, d, [2, 1.2, 15, 0, 14, -30], [-2, 1.0, 14, 0, 20, -35], [52, 52]); };
// =========== 13 flying_club: instructor, students, a young woman climbs aboard ===========
SHOTS[13] = (t, lt, d) => { clubDay(); const p = U.clubPlanes[0]; plane(p, 'club', 0, 0, 0, -Math.PI / 2 + .3, t, { ground: true, bombs: false, propA: 1.2 });
  standIn('club', U.instr, 2.2, 3.0, facing([-.5, -1])); pose(U.instr, t, {}); X.act(U.instr, t, 'point', { up: .1 });
  const Y = U.youth; [0, 1, 2, 5, 7].forEach((k, i) => { standIn('club', Y[k], 3.2 + i * .9, 4.6 + (i % 2) * .6, facing([-.7, -1])); pose(Y[k], t + i, { look: -.2 }); });
  const A = U.aviatrix; if (lt < 3.6) { standIn('club', A, lerp(-2.6, -1.4, clamp(lt / 2)), lerp(2.6, 1.5, clamp(lt / 2)), facing([.6, -1])); pose(A, t, { walk: lt < 2, speed: 5 }); } else { crewIn(p, [A], t); }
  if (lt < 3.6) ct('club', lt, 3.6, [8, 2.2, 10, 0, 1.4, 0], [7, 2, 8.5, 0, 1.3, 0], [40, 40]); else { const pp = onPlane(p, -.4, .8, 0); camAt(V3(pp.x + 2.2, pp.y + .9, pp.z + 2.6), pp, 34); } };
// =========== 14 women_aviators: a celebrated aviatrix on the podium, flowers ===========
SHOTS[14] = (t, lt, d) => { clubDay(); U.podium.position.set(0, .25, 0); const A = U.aviatrix; standIn('club', A, 0, 0, facing([0, 1]), .5); pose(A, t, { armL: .5, elL: 1.4 }); X.act(A, t, lt > 2.5 ? 'wave' : 'hold'); A.userData.rig.arms[0].el.add(U.flowers); U.flowers.position.set(.05, -.34, 0); U.flowers.rotation.set(0, 0, 0);
  U.youth.forEach((m, i) => { standIn('club', m, -6 + i * 1.3, 5 + (i % 2) * 1.1, facing([.0 - (i - 4.5) * .05, -1])); pose(m, t + i, {}); X.act(m, t + i, 'cheer'); });
  plane(U.clubPlanes[0], 'club', -6, 0, -8, -Math.PI / 2, t, { ground: true, bombs: false });
  ct('club', lt, d, [3, 1.6, 11, 0, 1.6, 0], [1.2, 1.9, 7.5, 0, 1.5, 0], [40, 36]);
  overlay(c => caption(c, 'CELEBRATED WOMEN AVIATORS', 'THE SOVIET UNION OF THE 1930s', NM.fade(lt, d, .5))); };
// =========== 15 raskova_intro ===========
SHOTS[15] = (t, lt, d) => { officeDay(); standIn('off', U.raskova, -.3, -1.75, facing([.3, 1])); pose(U.raskova, t, { look: -.2 + lt * .06 }); const h = headPos(U.raskova);
  const k = ease(clamp(lt / d)); camAt(V3(h.x + .55 - k * .2, h.y - .05, h.z + 1.9 - k * .5), V3(h.x - .02, h.y - .1, h.z), 32);
  overlay(c => caption(c, 'MARINA RASKOVA', 'NAVIGATOR · HERO OF THE SOVIET UNION', NM.fade(lt, d + .3, .5), { x: 110, y: L.H - 170 })); };
// =========== 16 raskova_record: the 1938 flight map ===========
SHOTS[16] = (t, lt, d) => { OV.noGL = true; overlay(c => NM.rodinaMap(c, lt, d, t)); };
// =========== 17 invasion: June 1941 map -> letters pile up on Raskova's desk ===========
SHOTS[17] = (t, lt, d) => { if (lt < 4.0) { OV.noGL = true; overlay(c => NM.invasionMap(c, lt, 4.0, t)); return; }
  const q = lt - 4.0, dd = d - 4.0; officeDay(); standIn('off', U.raskova, 0, -1.45, facing([0, 1])); pose(U.raskova, t, { nod: -.35, armL: .5, elL: 1.2, armR: .5, elR: 1.1 }); X.act(U.raskova, t, 'hold');
  U.letters.children.forEach((m, i) => m.visible = i < 10 + q / dd * 30);
  ct('off', q, dd, [.9, 1.5, .6, .1, .85, -.5], [.6, 1.3, .3, .1, .85, -.5], [36, 32]);
  overlay(c => caption(c, 'LETTERS TO RASKOVA', 'WOMEN ASK TO SERVE AS MILITARY AVIATORS', NM.fade(q, dd, .4))); };
// =========== 18 experience: a qualified woman pilot, pilot's certificate ===========
SHOTS[18] = (t, lt, d) => { clubDay(); const p = U.clubPlanes[1]; plane(p, 'club', 0, 0, 0, -Math.PI / 2 - .2, t, { ground: true, bombs: false }); const A = U.aviatrix; standIn('club', A, 2.6, 2.4, facing([1, .55])); pose(A, t, { armR: .5, elR: 1.1, look: -.2 }); X.act(A, t, 'goggles', { down: 0 });
  ct('club', lt, d, [7, 1.7, 4.5, 1, 1.4, 0], [6, 1.6, 3.6, 1.5, 1.5, .5], [36, 34]);
  overlay(c => { const a = clamp((lt - .4) / .4); c.save(); c.globalAlpha = a; NM.paperBg(c, 1460, 520, 560, 380, .05, '#e8dcc0'); c.translate(1460, 520); c.rotate(.05); c.fillStyle = '#2a2018'; c.textAlign = 'center'; c.font = '700 40px DejaVu Serif, serif'; c.fillText('PILOT\'S CERTIFICATE', 0, -110); c.fillRect(-220, -90, 440, 3); c.font = '26px DejaVu Serif, serif'; c.fillText('Aero Club · Osoaviakhim', 0, -40); c.fillText('Aircraft type: U-2', 0, 5); c.fillText('Qualified to fly solo', 0, 50); c.strokeStyle = '#a82418'; c.lineWidth = 5; c.beginPath(); c.arc(150, 120, 46, 0, 7); c.stroke(); c.restore(); }); };
// =========== 19 combat_ask: volunteers at Raskova's desk ===========
SHOTS[19] = (t, lt, d) => { officeDay(); standIn('off', U.raskova, 0, -1.45, facing([0, 1])); pose(U.raskova, t, { look: .1 }); U.visitor.forEach((m, i) => { standIn('off', m, -.5 + i * 1.0, .6, facing([0, -1])); pose(m, t + i, {}); }); X.act(U.visitor[0], t, 'point', { up: .2 + Math.sin(t * 3) * .1 });
  ct('off', lt, d, [2.4, 1.6, 2.4, 0, 1.3, -.4], [2.0, 1.6, 2.1, 0, 1.35, -.4], [38, 36]); };
// =========== 20 raskova_press: before senior officers ===========
SHOTS[20] = (t, lt, d) => { show('hq'); look('day', null, 1.45, 1.2, 0xfff0dc, [10, 40, 60]); U.hqMen.forEach((m, i) => { standIn('hq', m, -2.5 + (i >> 1) * 1.6, i % 2 ? 1.75 : -1.75, facing([.3, i % 2 ? -1 : 1])); pose(m, t + i, { look: .5 }); }); standIn('hq', U.hqRaskova, 3.7, 0, facing([-1, 0])); pose(U.hqRaskova, t, {}); X.act(U.hqRaskova, t, 'point', { up: -.1 + Math.sin(t * 2) * .08 });
  ct('hq', lt, d, [5.3, 1.8, 3.4, 1, 1.4, 0], [4.9, 1.7, 2.8, 0, 1.4, 0], [42, 42]); };
// =========== 21 three_regiments: the order ===========
SHOTS[21] = (t, lt, d) => { OV.noGL = true; overlay(c => NM.orderDoc(c, lt, d)); };
// =========== 22 the_588: formation in the snow ===========
SHOTS[22] = (t, lt, d) => { engDay(); U.engSnow.userData.update(t); U.cadets.forEach((m, i) => { standIn('eng', m, -6 + (i % 8) * 1.1, 2 + Math.floor(i / 8) * 1.3, facing([0, -1])); pose(m, t + i * .1, {}); }); standIn('eng', U.engInstr, -2.1, -1.5, facing([0, 1])); pose(U.engInstr, t, {});
  ct('eng', lt, d, [-14, 2.2, 10, -2, 1.5, 0], [-11, 3.5, 12, -2, 1.5, -2], [40, 42]);
  overlay(c => caption(c, '588TH NIGHT BOMBER REGIMENT', 'FORMED UNDER MARINA RASKOVA · ENGELS · WINTER 1941–42', NM.fade(lt, d, .5))); };
// =========== 23 permission: map of Engels ===========
SHOTS[23] = (t, lt, d) => { OV.noGL = true; overlay(c => NM.engelsMap(c, lt, d)); };
// =========== 24 organisation: drilling across the snowfield ===========
SHOTS[24] = (t, lt, d) => { engDay(); U.engSnow.userData.update(t); U.cadets.forEach((m, i) => { const r = i % 4, cI = Math.floor(i / 4); standIn('eng', m, -10 + lt * 1.3 + cI * 1.1, 8 + r * 1.0, facing([1, 0])); pose(m, t, { walk: true, speed: 6.5, look: 0 }); });
  standIn('eng', U.engInstr, 4, 4, facing([-.5, 1])); pose(U.engInstr, t, {}); X.act(U.engInstr, t, 'point', { up: .1 });
  ct('eng', lt, d, [12, 7, 22, -2, 1, 6], [6, 3, 18, 0, 1, 8], [42, 40]); };
// =========== 25 roles: pilot + navigator at the map table ===========
SHOTS[25] = (t, lt, d) => { engDay(); U.engSnow.userData.update(t); const a = U.cadets[0], b = U.cadets[1]; standIn('eng', a, -.6, 6.9, facing([0, -1])); standIn('eng', b, .6, 6.9, facing([0, -1])); pose(a, t, {}); pose(b, t, {}); X.act(a, t, 'lookDown'); X.act(b, t, 'point', { up: -.7 }); X.act(b, t, 'lookDown');
  const k = ease(clamp(lt / d)); camAt(wp('eng', lerp(1.6, 1.2, k), 1.9, lerp(4.4, 4.7, k)), wp('eng', 0, .9, 6.2), 40);
  overlay(c => { tag(c, 'PILOT', 760, 300, 30, '#fff4e0', clamp((lt - .3) / .3)); tag(c, 'NAVIGATOR', 1180, 300, 30, '#fff4e0', clamp((lt - .8) / .3)); }); };
// =========== 26 mechanics: engine work in the snow ===========
SHOTS[26] = (t, lt, d) => { engDay(); U.engSnow.userData.update(t); const p = U.engPlanes[2]; p.userData.set(t, { ground: true, propA: 0, bombs: false }); const m = U.cadets[3]; const n = p.userData.body.localToWorld(V3(3.2, 0, 0)).sub(SETS.eng.position); standIn('eng', m, n.x - .2, n.z + 1.0, facing([0, -1])); pose(m, t, {}); X.act(m, t, 'work', { rate: 5, headZ: .3 });
  const m2 = U.cadets[7]; standIn('eng', m2, n.x + 1.3, n.z + 1.2, facing([-1, -.5])); pose(m2, t, { armR: .3, elR: 1.0 });
  ct('eng', lt, d, [n.x + 2.6, 1.6, n.z + 3.4, n.x, 1.6, n.z], [n.x + 2.0, 1.5, n.z + 2.8, n.x, 1.7, n.z], [38, 36]); };
// =========== 27 support: armourers with practice bombs; a planner writes ===========
SHOTS[27] = (t, lt, d) => { engDay(); U.engSnow.userData.update(t); const p = U.engPlanes[1]; p.userData.bombs.forEach((b, i) => b.visible = i < 2);
  if (lt < 2.2) { const w = p.userData.body.localToWorld(V3(.6, -.9, 1.9)).sub(SETS.eng.position); const a = U.cadets[2], b = U.cadets[6]; [[a, 1.6], [b, 2.3]].forEach(([m, z], i) => { const s = frontOfWing(p, z); standIn('eng', m, s.x, s.z, s.ry); pose(m, t, {}); wingCrouch(m, t, i); });
    ct('eng', lt, 2.2, [w.x + 4.5, .9, w.z + 5.5, w.x, .8, w.z], [w.x + 3.8, .9, w.z + 5.0, w.x, .8, w.z], [38, 38]); }
  else { const a = U.cadets[10]; standIn('eng', a, 0, 7.0, facing([0, -1])); pose(a, t, {}); L.pose(a, t, { write: true }); const k = lt - 2.2; ct('eng', k, d - 2.2, [1.4, 1.7, 4.8, 0, 1.0, 6.3], [1.1, 1.6, 5.2, 0, 1.0, 6.3], [36, 34]); } };
// =========== 28 roles_women: every role filled by women ===========
SHOTS[28] = (t, lt, d) => { engDay(); U.engSnow.userData.update(t); U.engPlanes.forEach((p, k) => { p.userData.bombs.forEach(b => b.visible = false); const m = U.cadets[k], n = p.userData.body.localToWorld(V3(3.0, 0, 0)).sub(SETS.eng.position); standIn('eng', m, n.x, n.z + .9, facing([0, -1])); pose(m, t + k, {}); X.act(m, t + k, k % 2 ? 'work' : 'reachUp'); });
  [5, 6, 7, 8].forEach((i, k) => { const m = U.cadets[i]; standIn('eng', m, -20 + k * 12, -14, facing([1, .3])); pose(m, t + i, { walk: true, speed: 5 }); m.position.x += lt * 1.2; });
  ct('eng', lt, d, [-26, 3.5, -4, 0, 1, -20], [-20, 3, -6, 6, 1, -21], [42, 42]); };
// =========== 29 unnamed: mechanics at night under the wing, lantern light ===========
SHOTS[29] = (t, lt, d) => { afNight(); plane(U.hp, 'af', 0, 0, 0, Math.PI / 2, t, { ground: true, bombs: false, propA: .9 }); const w = onPlane(U.hp, .5, -1.3, 3.0).sub(SETS.af.position); const m = U.mech;
  { const s = frontOfWing(U.hp, 1.5); standIn('af', m[0], s.x, s.z, s.ry); pose(m[0], t, {}); wingCrouch(m[0], t); } { const q = onPlane(U.hp, 2.35, -1.3, 2.6).sub(SETS.af.position); standIn('af', m[1], q.x, q.z, facing([-(q.x - w.x), -(q.z - w.z)])); pose(m[1], t, {}); X.act(m[1], t, 'work', { rate: 4 }); }
  const e = onPlane(U.hp, 3.6, 0, 0).sub(SETS.af.position); standIn('af', m[2], e.x + 1.0, e.z + .3, facing([-.5, -1])); pose(m[2], t, {}); X.act(m[2], t, 'reachUp'); U.ladder.position.set(e.x + .8, 0, e.z + .2); U.ladder.rotation.set(0, 0, -.15);
  U.lanterns[0].position.set(w.x + .4, 0, w.z + .4); U.lanterns[1].position.set(e.x + 1.6, 0, e.z + 1.0); lampLight(0, 'af', [w.x + .4, .7, w.z + .4], 3.2, 6); lampLight(1, 'af', [e.x + 1.6, .7, e.z + 1.0], 3.2, 6);
  ct('af', lt, d, [w.x + 5, 1.2, w.z + 5, w.x, 1, w.z - 1], [w.x + 3, 1.0, w.z + 6, w.x + .5, 1, w.z - 1.5], [40, 40]); };
// =========== 30 prepared: engine check, thumbs up, the pilot rolls ===========
SHOTS[30] = (t, lt, d) => { afNight(); const roll = clamp((lt - 3.2) / 2) * 2.5; plane(U.hp, 'af', roll * roll * .5, 0, 0, 0, t, { ground: true, bombs: true, run: lt > 1.4 ? 1 : 0, glow: lt > 1.4 ? 1 : 0, propA: 1 }); crewIn(U.hp, [U.crew[0], U.crew[1]], t, { gog: true });
  const m = U.mech[0]; standIn('af', m, 2.2, 3.4, facing([-.4, -1])); pose(m, t, {}); if (lt > 1.6) X.act(m, t, 'wave'); else X.act(m, t, 'work');
  light(0, 'af', 2, 2.2, 3, 3, 0xffc070, 10); U.lanterns[0].position.set(2.6, 0, 3.9);
  ct('af', lt, d, [6.5, 1.6, 7, 1, 1.4, 0], [5.5, 1.8, 6, 2.5, 1.5, 0], [40, 38]); };
// =========== 31 system: queue at the quartermaster ===========
function depot() { show('dep'); look('day', null, 1.35, 1.0, 0xfff0dc, [10, 40, 60]); light(0, 'dep', 0, 3.2, 0, 3, 0xffe0b0, 14); hide(U.recruits, U.qm, U.bigBoots, U.coat, U.cloth); }
SHOTS[31] = (t, lt, d) => { depot(); standIn('dep', U.qm, 0, -2.2, facing([0, 1])); pose(U.qm, t, { armL: .5, elL: 1.4, armR: .5, elR: 1.4 }); U.recruits.forEach((m, i) => { standIn('dep', m, -.2 + (i % 2) * .15, -.6 + i * .8, facing([0, -1])); pose(m, t + i, { look: (i % 2 - .5) * .4 }); });
  U.coat.position.set(.4, 1.05, -1.5); U.coat.rotation.set(-Math.PI / 2, 0, .2); U.coat.scale.set(1, 1, 1);
  ct('dep', lt, d, [3.6, 1.9, 4.5, -.2, 1.2, -1], [3.0, 1.8, 3.6, -.2, 1.2, -1.2], [42, 40]); };
// =========== 32 boots: an enormous coat and men's boots ===========
SHOTS[32] = (t, lt, d) => { depot(); standIn('dep', U.qm, .3, -2.2, facing([0, 1])); pose(U.qm, t, {}); const r = U.recruits[3]; standIn('dep', r, 0, -.7, facing([0, -1])); pose(r, t, {}); X.act(r, t, 'hold');
  U.coat.position.copy(r.position).add(V3(0, 1.0, -.25)); U.coat.rotation.set(0, 0, 0); U.coat.scale.set(1.2, 1.15, 1); U.bigBoots.forEach((b, i) => { b.position.set(-.5 + i * .35, 1.0, -1.5); b.rotation.set(0, -Math.PI / 2, 0); b.scale.setScalar(1.2); });
  const k = ease(clamp(lt / d)); camAt(wp('dep', lerp(1.2, .9, k), 1.45, lerp(1.6, 1.2, k)), wp('dep', 0, 1.1, -.9), 40); };
// =========== 33 stuffing: stuffing cloth into oversized boots ===========
SHOTS[33] = (t, lt, d) => { depot(); const r = U.recruits[1]; standIn('dep', r, -3, 1.6, facing([0, 1])); pose(r, t, {}); X.act(r, t, 'sitBench'); r.userData.rig.spine.rotation.z = -.35; r.userData.rig.head.rotation.z = -.4; r.userData.rig.arms.forEach(a => { a.sh.rotation.z = 1.0; a.el.rotation.z = .6 + Math.sin(t * 6) * .15; });
  const b = U.bigBoots[0]; b.position.set(-2.62, 0, 1.75 + .05); b.rotation.set(0, 0, 0); b.scale.setScalar(1.15); U.bigBoots[1].position.set(-2.4, 0, 2.05); U.bigBoots[1].rotation.set(0, .5, 0);
  U.cloth.position.set(-2.62, .5 + Math.sin(t * 6) * .04, 1.78); const h = headPos(r);
  ct('dep', lt, d, [-1.2, 1.1, 3.4, -2.7, .55, 1.7], [-1.6, .9, 3.0, -2.7, .5, 1.75], [36, 34]); };
// =========== 34 adapting: altering uniforms, rolling sleeves ===========
SHOTS[34] = (t, lt, d) => { depot(); const a = U.recruits[3], b = U.recruits[5], c2 = U.recruits[0]; standIn('dep', a, 1.6, .4, facing([-1, .2])); standIn('dep', b, .8, .9, facing([1, -.2])); standIn('dep', c2, 2.6, 1.2, facing([-1, -.4]));
  pose(a, t, {}); L.pose(a, t, { write: true }); pose(b, t, { armL: .4, elL: 1.6, armR: .4, elR: 1.6 + Math.sin(t * 4) * .2 }); pose(c2, t, { look: -.3 }); X.act(c2, t, 'hold');
  { const f = V3(-1, 0, -.4).normalize(); U.coat.position.set(2.6 + f.x * .32, .98, 1.2 + f.z * .32); U.coat.rotation.set(0, facing([-1, -.4]) + Math.PI / 2, 0); U.coat.scale.set(.9, .9, .9); }
  ct('dep', lt, d, [4.4, 1.7, 3.6, 1.4, 1.2, .6], [3.6, 1.6, 3.4, 1.5, 1.25, .7], [40, 38]);
  overlay(c => caption(c, 'MAKE DO AND MEND', 'UNIFORMS CUT FOR MEN', NM.fade(lt, d, .5))); };
