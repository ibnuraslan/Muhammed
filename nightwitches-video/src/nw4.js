// ===================== NIGHT WITCHES 4: objectives, the Eastern Front, Guards status, danger (cues 96-112) =====================
import * as L from './lib3.js';
import * as M from './maps.js';
import * as X from './nw.js';
import * as NM from './nwmaps.js';
import * as Z from './nwsets.js';
const { THREE, cam, U, V3, at, lerp, clamp, ease, look, show, fx, overlay, OV, pose, facing, SETS, R, S } = L;
const { hideChars, ct, wp, light, hide, plane, crewIn, standIn, headPos, fade, onPlane, chase, chaseLerp, camAt, nightLook } = Z;
const { tag, caption, stat } = NM;
export const RANGE = { from: 96, to: 112 };
export const SHOTS = {};
// twin-engine bomber (larger aircraft, for scale)
function bigBomber() { const g = new THREE.Group(), m = L.mat(0x4a5a3a, .6, .2), dk = L.mat(0x1e2018, .6, .3), gl = L.mat(0x2a3a4a, .2, .4);
  const f = new THREE.Mesh(new THREE.CylinderGeometry(.9, .5, 14, 14), m); f.rotation.z = Math.PI / 2; g.add(f); L.mesh(new THREE.SphereGeometry(.9, 14, 10), gl, [7, 0, 0], [0, 0, 0], g).scale.set(1.6, 1, 1);
  L.mesh(new THREE.BoxGeometry(3.4, .3, 21), m, [1.2, -.2, 0], [0, 0, 0], g); for (const s of [-1, 1]) { L.mesh(new THREE.CylinderGeometry(.6, .5, 3.6, 12), m, [2.2, -.1, s * 3.4], [0, 0, Math.PI / 2], g); L.mesh(new THREE.BoxGeometry(.1, 3.4, .25), dk, [4.1, -.1, s * 3.4], [0, 0, 0], g); }
  L.mesh(new THREE.BoxGeometry(1.8, .2, 7), m, [-6.4, .3, 0], [0, 0, 0], g); for (const s of [-1, 1]) L.mesh(new THREE.BoxGeometry(1.4, 1.8, .15), m, [-6.6, 1.1, s * 3.3], [0, 0, 0], g);
  for (const s of [-1, 1]) { const st = X.decal(1.4, 1.4, (() => { const cv = document.createElement('canvas'); cv.width = cv.height = 128; const x = cv.getContext('2d'); x.translate(64, 64); x.fillStyle = '#c8241c'; x.beginPath(); for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + i * Math.PI / 5, r = i % 2 ? 22 : 58; i ? x.lineTo(Math.cos(a) * r, Math.sin(a) * r) : x.moveTo(Math.cos(a) * r, Math.sin(a) * r); } x.fill(); return new THREE.CanvasTexture(cv); })()); st.position.set(-3, 0, s * .82); st.rotation.y = s > 0 ? 0 : Math.PI; g.add(st); }
  return g; }
export async function build() {
  Z.skies(); Z.airfieldSet(); Z.skySet(); Z.targetSet(); Z.engelsSet();
  U.big = [0, 1, 2].map(() => { const b = bigBomber(); SETS.sky.add(b); return b; });
  // briefing table with a map
  U.brief = new THREE.Group(); L.mesh(new THREE.BoxGeometry(1.6, .06, 1.0), L.mat(0x6a4a2a, .8), [0, .8, 0], [0, 0, 0], U.brief); for (const [x, z] of [[-.75, -.45], [.75, -.45], [-.75, .45], [.75, .45]]) L.mesh(new THREE.BoxGeometry(.06, .8, .06), L.mat(0x6a4a2a, .8), [x, .4, z], [0, 0, 0], U.brief);
  L.plate(1.4, .85, X.TT([''], { w: 512, h: 310, bg: '#dccfa8', draw: x => { x.strokeStyle = '#4a6a8a'; x.lineWidth = 5; x.beginPath(); x.moveTo(0, 220); x.bezierCurveTo(140, 160, 300, 260, 512, 120); x.stroke(); x.fillStyle = '#6a8a5a'; for (let i = 0; i < 14; i++) x.fillRect(20 + i * 35, 20 + (i * 53) % 130, 24, 16); x.fillStyle = '#a82418'; for (const [a, b] of [[330, 90], [380, 150], [250, 70]]) { x.beginPath(); x.arc(a, b, 9, 0, 7); x.fill(); } x.strokeStyle = '#a82418'; x.lineWidth = 3; x.setLineDash([10, 6]); x.beginPath(); x.moveTo(40, 290); x.lineTo(330, 90); x.stroke(); } }), U.brief, [0, .835, 0], [-Math.PI / 2, 0, 0]);
  SETS.af.add(U.brief);
  // supply sacks and Soviet infantry in a forest clearing (sky set ground)
  U.sacks = [0, 1, 2].map(() => { const s = new THREE.Group(); L.mesh(new THREE.CylinderGeometry(.25, .3, .8, 10), L.mat(0xa8986a, .95), [0, 0, 0], [0, 0, 0], s); L.mesh(new THREE.SphereGeometry(.26, 10, 6, 0, Math.PI * 2, 0, Math.PI / 2), L.mat(0xa8986a, .95), [0, .4, 0], [0, 0, 0], s); SETS.sky.add(s); return s; });
  U.sov = [0, 1, 2, 3, 4].map(i => { const m = X.person({ kit: 'germanCap', seed: 500 + i, over: { top: 0x7a7652, low: 0x6a6648, hat: 'pilotka', male: true }, collar: 0x8a1a10, mustache: i % 2 === 0 }); SETS.sky.add(m); return m; });
  U.clearFire = L.fire(10, 1.2); SETS.sky.add(U.clearFire);
  // Guards banner on a staff carried by a standard-bearer (flag attached at the top of the staff)
  U.banner = new THREE.Group(); L.mesh(new THREE.CylinderGeometry(.025, .025, 2.6, 8), L.mat(0x6a4a2a, .7), [0, 1.3, 0], [0, 0, 0], U.banner); L.mesh(new THREE.ConeGeometry(.05, .14, 8), L.mat(0xc9a24d, .3, .9), [0, 2.67, 0], [0, 0, 0], U.banner);
  U.bannerFlag = L.flag(1.3, .9, ['#b8241c'], { draw: x => { x.strokeStyle = '#e8c040'; x.lineWidth = 3; x.strokeRect(4, 4, 120, 72); x.fillStyle = '#e8c040'; x.textAlign = 'center'; x.font = 'bold 22px serif'; x.fillText('46', 64, 32); x.font = 'bold 10px serif'; x.fillText('ГВАРДЕЙСКИЙ', 64, 47); x.font = '7px serif'; x.fillText('НОЧНОЙ БОМБАРДИРОВОЧНЫЙ', 64, 59); x.fillText('АВИАПОЛК', 64, 69); } }); U.bannerFlag.position.set(.03, 2.58, 0); U.banner.add(U.bannerFlag); SETS.eng.add(U.banner);
  U.burnFire = L.fire(14, 2.2); SETS.sky.add(U.burnFire); U.burnSmoke = L.smoke(V3(), { n: 30, color: 0x2a2624, wind: [2, .2], rise: 4, size: 1.5, grow: 3, life: 3, opacity: .7 }); SETS.sky.add(U.burnSmoke);
  U.chocks = [0, 1].map(() => { const c = L.mesh(new THREE.BoxGeometry(.3, .2, .25), L.mat(0x5a3a22, .8), [0, .1, 0], [0, 0, 0], SETS.af); return c; });
  L.mergeChars();
}
const P = (v) => { const p = v.clone().project(cam); return [(p.x + 1) / 2 * L.W, (1 - p.y) / 2 * L.H, p.z]; };
const pw = p => p.position.clone().add(p.parent.position);
const crew2 = () => [U.popova, U.popNav];
function afNight(o = {}) { hideChars(); U.afGround.material.color.set(0x6a7650); show('af'); nightLook({ sky: o.sky || 'nightLow', fogD: o.fogD ?? .006, hemi: o.hemi ?? .8, moon: o.moon ?? .9 }); hide(U.afBombs, U.hose, U.lanterns, U.stands, U.ladder, U.brief, U.chocks); [U.hp, U.hp2, U.pop].forEach(p => p.visible = false); }
function afDawn() { hideChars(); show('af'); look('dawn', [0x9a8a90, .004], 1.25, 1.5, 0xffc8a0, [-80, 25, 60], [0, 0, 0], [0xd0b8c0, 0x4a4030]); U.afGround.material.color.set(0x7a8058); hide(U.afBombs, U.hose, U.lanterns, U.stands, U.ladder, U.brief, U.chocks); [U.hp, U.hp2, U.pop].forEach(p => p.visible = false); U.flarePots.forEach(f => f.userData.glow.material.opacity = .4); }
function skyNight(o = {}) { hideChars(); show('sky'); nightLook({ sky: o.sky || 'night', fogD: o.fogD ?? .0011, fogC: 0x0e1830, hemi: o.hemi ?? .85, moon: o.moon ?? 1.0, moonPos: [-80, 60, -100] }); U.skyP.forEach(p => p.visible = false); U.skyQ.forEach(p => p.visible = false); hide(U.fallBombs, U.sacks, U.sov, U.big); U.skySnow.visible = false; U.clearFire.visible = false; U.burnFire.visible = false; U.burnSmoke.visible = false; }
function tgNight(o = {}) { hideChars(); show('tg'); nightLook({ sky: o.sky || 'night', fogD: o.fogD ?? .0025, hemi: o.hemi ?? .7, moon: o.moon ?? .8 }); U.tgPlanes.forEach(p => p.visible = false); U.tgFires.forEach(f => f.visible = false); U.tgBlasts.forEach(b => b.userData.update(-1)); U.tracers.forEach(tr => tr.visible = false); U.bursts.forEach(b => b.userData.update(-1)); U.sl.forEach(s => s.userData.on(0)); U.fk.forEach(f => f.userData.mf.visible = false); U.tgTrucks.forEach((tr, i) => at(tr, -20 + i * 9, 0, 6, .1 * i)); }
function engDay() { hideChars(); show('eng'); look('winter', [0xdfe4ea, .0035], 1.65, 1.8, 0xf0f4ff, [-40, 50, 40], [0, 0, 0], [0xe8eef8, 0x9aa0a8]); U.banner.position.y = -500; }
function beamsClear() { const c = cam.position; U.sl.forEach(s => { if (!s.userData.beam.visible) return; const p = V3(), q = V3(); s.userData.drum.getWorldPosition(p); s.userData.drum.localToWorld(q.set(10, 0, 0)); const dir = q.sub(p).normalize(); const v = c.clone().sub(p); const along = v.dot(dir); if (along < 0) return; const off = v.addScaledVector(dir, -along).length(); if (off < .55 + along * 8.5 / 600 + 3) s.userData.on(0); }); }
function sweep(t, k = 1) { U.sl.forEach((s, i) => { s.userData.on(1); const a = t * .35 * k + i * 1.7; const p = wp('tg', Math.sin(a) * 90 + (i - 1.5) * 30, 150 + Math.cos(a * 1.3) * 25, -40 + Math.cos(a) * 50); s.userData.aim(p.x, p.y, p.z); }); }
function flakAt(p, t, on = 1) { U.tracers.forEach((tr, i) => { tr.visible = on > 0; const f = U.fk[i % 2]; const w = pw(p); tr.userData.update(t + i * .4, wp('tg', f.position.x + 1.5, 1.4, f.position.z), w.clone().add(V3(-14 + i * 12, -4 + i * 5, 6 - i * 5)), on, 1.2); }); U.fk.forEach((f, i) => { f.userData.aim(...pw(p).toArray()); f.userData.mf.visible = on > 0 && (Math.floor(t * 12 + i * 3) % 3 === 0); }); }
// =========== 96 objectives: briefing over the target map ===========
SHOTS[96] = (t, lt, d) => { afNight(); U.brief.position.set(14, 0, -50); U.brief.rotation.y = 0; [0, 1, 2, 3].forEach(i => { const m = U.crew[i], a = -.4 + i * .5; standIn('af', m, 14 + Math.sin(a) * 1.3 - .2, -50 + Math.cos(a) * 1.25, facing([-Math.sin(a), -Math.cos(a)])); pose(m, t + i, {}); X.act(m, t + i, 'lookDown'); });
  const cmd = U.popova; standIn('af', cmd, 15.4, -50.6, facing([-1, .3])); pose(cmd, t, {}); X.act(cmd, t, 'point', { up: -.8 }); U.lanterns[0].position.set(14.3, .835, -50.3); light(0, 'af', 14.3, 1.4, -50.3, 3.2, 0xffc070, 6);
  ct('af', lt, d, [11.4, 2.6, -47.2, 14, .9, -50], [12.0, 2.4, -47.6, 14, .9, -50], [42, 40]); overlay(c => caption(c, 'THE TARGETS', 'SUPPLY DUMPS · RAILWAYS · TROOP POSITIONS', fade(lt, d, .5))); };
// =========== 97 targets: a supply dump, a railway, a camp ===========
SHOTS[97] = (t, lt, d) => { tgNight(); sweep(t, .5); const seg = Math.min(2, Math.floor(lt / (d / 3))), q = lt - seg * d / 3, D = d / 3;
  const T = [[40, -10, 'SUPPLY DUMP'], [0, -90, 'RAILWAY'], [-38, 10, 'TROOP POSITIONS']][seg]; U.tgBlasts.forEach((b, i) => { at(b, T[0] - 4 + i * 2.5, 0, T[1] + (i % 2) * 3); b.userData.update(q - .4 - i * .18); }); light(0, 'tg', T[0], 6, T[1], q > .4 ? 16 : 0, 0xff9040, 50);
  const p = U.tgPlanes[seg]; plane(p, 'tg', T[0] - 60 + q * 15, 70, T[1] - 6, 0, t, { run: 0, glow: 0, pitch: -.06, bombs: q < .2 }); crewIn(p, [U.crew[seg], U.crew[seg + 3]], t);
  ct('tg', q, D, [T[0] + 28, 18, T[1] + 40, T[0], 2, T[1]], [T[0] + 26, 16, T[1] + 36, T[0], 3, T[1]], [42, 42]); U.sl.forEach(s2 => s2.userData.on(0)); overlay(c => tag(c, T[2], L.W / 2, 130, 38, '#fff4e0', fade(q, D, .25))); };
// =========== 98 supply_drop: sacks drop to Soviet troops in a forest clearing ===========
SHOTS[98] = (t, lt, d) => { skyNight({ fogD: .002, hemi: 1.1, moon: 1.4 }); const p = U.skyP[0]; const C = V3(200, 0, -60); plane(p, 'sky', C.x - 50 + lt * 18, 34, C.z, 0, t, { run: .5, glow: .5, bombs: false }); crewIn(p, crew2(), t);
  U.sacks.forEach((s, i) => { const q = lt - 1.0 - i * .25; if (q < 0) { s.position.y = -500; return; } const x0 = C.x - 50 + (1.0 + i * .25) * 18 + .6; const y = Math.max(.4, 32.5 - 4.9 * q * q); s.position.set(x0 + Math.min(q, 2.4) * 6, y, C.z + (i - 1) * 1.2); s.rotation.set(q * 2, 0, q); if (y <= .4) s.rotation.set(0, 0, Math.PI / 2); });
  U.sov.forEach((m, i) => { standIn('sky', m, C.x + 8 + i * 1.4, C.z + 7 + (i % 2), facing([-.3, -1])); pose(m, t + i, {}); X.act(m, t + i, i % 2 ? 'wave' : 'lookUp'); }); U.clearFire.visible = true; U.clearFire.position.set(C.x + 10, 0, C.z + 9); U.clearFire.userData.update(t); light(0, 'sky', C.x + 10, 1, C.z + 9, 6, 0xffa050, 14);
  ct('sky', lt, d, [C.x + 15, 1.7, C.z + 17, C.x + 2, 9, C.z], [C.x + 14, 1.7, C.z + 16, C.x + 6, 7, C.z], [52, 52]); overlay(c => caption(c, 'SUPPLY RUNS', 'FOOD, AMMUNITION AND MEDICINE FOR SOVIET TROOPS', fade(lt, d, .5))); };
// =========== 99 campaign: one regiment within a vast front ===========
SHOTS[99] = (t, lt, d) => { OV.noGL = true; overlay(c => { const pr = NM.view(36, 52, 22); NM.base(c, pr, { axis: .5 }); const front = [[30.5, 60.2], [33, 58], [34.5, 56], [35, 54], [36.5, 52], [38, 50.5], [39.5, 49], [41, 48.5], [43.5, 48.6], [44.6, 47.5], [44, 45.5], [43.5, 44], [44.5, 43.4], [46, 43.6]]; const k = ease(clamp((lt - .3) / 2));
  c.save(); c.strokeStyle = '#2a2a2a'; c.lineWidth = 12; c.lineJoin = 'round'; c.shadowColor = 'rgba(0,0,0,.5)'; c.shadowBlur = 8; c.beginPath(); const n = Math.floor(k * (front.length - 1)); front.slice(0, n + 1).forEach(([lo, la], i) => { const [x, y] = pr(lo, la); i ? c.lineTo(x, y) : c.moveTo(x, y); }); c.stroke(); c.restore();
  const [rx, ry] = pr(44.4, 43.7); if (lt > 2.2) { const a = clamp((lt - 2.2) / .4); c.save(); c.globalAlpha = a; c.fillStyle = '#c8241c'; c.beginPath(); c.arc(rx, ry, 12 + Math.sin(t * 5) * 3, 0, 7); c.fill(); c.restore(); tag(c, '588TH REGIMENT', rx - 140, ry + 10, 26, '#fff4e0', a); }
  tag(c, 'THE EASTERN FRONT · 1942', L.W / 2, 130, 40, '#fff4e0', clamp(lt / .4)); NM.vignette(c, .6); }); };
// =========== 100 not_command: a Po-2 beneath larger bombers ===========
SHOTS[100] = (t, lt, d) => { skyNight({ sky: 'nightClear' }); const p = U.skyP[0]; plane(p, 'sky', lt * 12, 300, 0, 0, t, { run: 1, glow: 1 }); crewIn(p, crew2(), t);
  U.big.forEach((b, i) => { b.position.set(-60 + lt * 32 + i * 16, 326 + i * 3, -8 - i * 14); b.rotation.set(0, 0, 0); });
  camAt(wp('sky', -8 + lt * 9, 297, 22), wp('sky', 10 + lt * 12, 312, -8), 50); overlay(c => caption(c, 'A SMALL PART OF A LARGER WAR', 'LIGHT BOMBERS COULD NOT REPLACE HEAVY ONES', fade(lt, d, .5))); };
// =========== 101 persistent: wave after wave over the same position ===========
SHOTS[101] = (t, lt, d) => { tgNight(); sweep(t, .7); U.tgPlanes.forEach((p, i) => { const q = lt - i * 1.0; plane(p, 'tg', -80 + q * 26, 120 - i * 6, -20 + i * 14, 0, t, { run: .3, glow: 0, pitch: -.05, bombs: q < 2.2 }); });
  U.tgBlasts.forEach((b, i) => { at(b, -12 + i * 8, 0, -10 + (i % 3) * 8); b.userData.update(lt - 1.2 - i * .55); }); light(0, 'tg', 0, 6, -6, lt > 1.2 ? 12 * (.6 + .4 * Math.sin(t * 7)) : 0, 0xff9040, 50);
  ct('tg', lt, d, [60, 30, 120, 0, 30, -10], [70, 34, 120, 10, 40, -10], [46, 46]); overlay(c => tag(c, 'PERSISTENT, LOCAL PRESSURE', L.W / 2, L.H - 120, 40, '#fff4e0', fade(lt, d, .5))); };
// =========== 102 advance: the road west ===========
SHOTS[102] = (t, lt, d) => { OV.noGL = true; overlay(c => NM.routeMap(c, lt + 1.0, d + 1.0, t, { upto: 7, t1: 'AS SOVIET FORCES ADVANCED', t2: 'THE REGIMENT MOVED WEST WITH THE FRONT', pr: NM.viewLerp([38, 48.5, 16], [30, 50.5, 20], ease(clamp(lt / d))) })); };
// =========== 103 guards: Guards status, February 1943 ===========
SHOTS[103] = (t, lt, d) => { engDay(); U.engSnow.userData.update(t); U.cadets.forEach((m, i) => { standIn('eng', m, -6 + (i % 8) * 1.1, 2 + Math.floor(i / 8) * 1.3, facing([0, -1])); pose(m, t + i * .1, {}); });
  const sb = U.engInstr; standIn('eng', sb, -1.5 + clamp(lt / 3) * 2.0, -2.2, facing([1, 0])); pose(sb, t, { walk: lt < 3, speed: 5, armR: .6, elR: 1.2 }); U.banner.position.copy(sb.position).add(V3(.35, 0, -.05)); U.banner.rotation.set(0, 0, -.08); U.bannerFlag.userData.update(t, .25);
  ct('eng', lt, d, [6, 2.4, 10, -1, 1.8, -1], [3, 2, 8, 0, 1.8, -1.5], [42, 40]); overlay(c => { NM.guardsBadge(c, L.W - 230, 230, 1.0, clamp((lt - .6) / .5)); caption(c, '46TH GUARDS NIGHT BOMBER AVIATION REGIMENT', 'GUARDS STATUS · FEBRUARY 1943', fade(lt, d, .5), { size: 40 }); }); };
// =========== 104 elite: a kneeling kiss of the Guards banner ===========
SHOTS[104] = (t, lt, d) => { engDay(); U.engSnow.userData.update(t); const sb = U.engInstr; standIn('eng', sb, .5, -2.2, facing([0, 1])); pose(sb, t, { armR: .6, elR: 1.2 }); U.banner.position.copy(sb.position).add(V3(.05, 0, .35)); U.banner.rotation.set(0, 0, 0); U.bannerFlag.userData.update(t, .25);
  const k = U.cadets[0]; standIn('eng', k, .9, -.9, facing([-.3, -1])); pose(k, t, {}); L.pose(k, t, { kneel: true }); k.userData.rig.head.rotation.z = -.2; U.cadets.slice(1, 9).forEach((m, i) => { standIn('eng', m, -4 + i * 1.1, 2.2, facing([0, -1])); pose(m, t + i, {}); });
  const h = headPos(k); ct('eng', lt, d, [3.4, 1.3, -.6, .6, 1.2, -1.5], [3.0, 1.4, -.9, .6, 1.4, -1.6], [40, 38]); overlay(c => caption(c, 'AN ELITE DESIGNATION', 'EARNED IN LITTLE MORE THAN A YEAR', fade(lt, d, .5))); };
// =========== 105 tested: veteran crews, no longer an experiment ===========
SHOTS[105] = (t, lt, d) => { afDawn(); U.crew.forEach((m, i) => { standIn('af', m, -3.6 + i * 1.4, -12 + lt * 1.3, facing([0, 1])); pose(m, t + i * .2, { walk: true, speed: 5.5 }); }); standIn('af', U.popova, -.7, -11 + lt * 1.3, facing([0, 1])); pose(U.popova, t, { walk: true, speed: 5.5 }); standIn('af', U.popNav, .7, -11 + lt * 1.3, facing([0, 1])); pose(U.popNav, t + .3, { walk: true, speed: 5.5 });
  ct('af', lt, d, [0, 1.0, -3 + lt * 1.3, 0, 1.6, -12], [0, 1.1, -2.6 + lt * 1.3, 0, 1.7, -12], [44, 44]); };
// =========== 106 never_safe: struck in the beams ===========
SHOTS[106] = (t, lt, d) => { tgNight(); const p = U.tgPlanes[0]; plane(p, 'tg', -20 + lt * 12, 130, 0, .1, t, { run: 1, glow: 1, roll: Math.sin(t * 2.4) * .35 }); crewIn(p, crew2(), t); const w = pw(p); U.sl.forEach((s, i) => { s.userData.on(1); s.userData.aim(w.x + Math.sin(t * 3 + i) * 2, w.y, w.z); }); flakAt(p, t);
  U.bursts.forEach((b, i) => { const wl = w.clone().sub(SETS.tg.position); at(b, wl.x + (i - 3.5) * 5, wl.y + ((i * 5) % 3 - 1) * 5, wl.z + ((i * 3) % 4 - 2) * 4); b.userData.update(((lt + i * .4) % 2.2) - .05); });
  chaseLerp(p, [-12, -4, 9], [-9, -3, 11], [0, 1, 0], [0, 1, 0], ease(clamp(lt / d)), 46); };
// =========== 107 next_mission: a burning aircraft falls in the distance ===========
SHOTS[107] = (t, lt, d) => { skyNight({ sky: 'nightClear' }); const p = U.skyP[1]; const q = lt; plane(p, 'sky', 26 + q * 9, 322 - q * q * 3, -60, 0, t, { run: 0, glow: 0, pitch: -.35 - q * .1, roll: q * .6, propA: 1 });
  const wl = p.position.clone(); U.burnFire.visible = true; U.burnFire.position.copy(wl).add(V3(.5, 0, 0)); U.burnFire.userData.update(t); U.burnSmoke.visible = true; U.burnSmoke.userData.update(t, wl.clone().add(V3(0, 1, 0)));
  const ob = U.skyP[0]; plane(ob, 'sky', -6 + lt * 12, 300, 0, 0, t, { run: 1, glow: 1 }); crewIn(ob, crew2(), t, { look: [-.9, -1.2] }); chase(ob, [-5, 2.4, 3.2], [40, 0, -60], 44); };
// =========== 108 absence: dawn, an empty place on the line ===========
SHOTS[108] = (t, lt, d) => { afDawn(); U.parked.forEach(p => p.visible = true); U.parked[2].visible = false; const e = U.parked[2].position; U.chocks.forEach((c, i) => c.position.set(e.x + (i ? .9 : -.9), .1, e.z + 1.62));
  U.mech.slice(0, 4).forEach((m, i) => { standIn('af', m, e.x - 2 + i * 1.3, e.z + 6 + (i % 2) * .5, facing([0, 1])); pose(m, t + i, { look: (i - 1.5) * .1 }); X.act(m, t + i, 'lookUp', { k: -.25 }); });
  ct('af', lt, d, [e.x + 1, 1.3, e.z - 4, e.x, 1.4, e.z + 8], [e.x + .4, 1.5, e.z - 5, e.x, 1.6, e.z + 8], [44, 42]); overlay(c => { c.fillStyle = 'rgba(40,40,60,.15)'; c.fillRect(0, 0, L.W, L.H); }); };
// =========== 109 obscure: wood and fabric, not magic ===========
SHOTS[109] = (t, lt, d) => { afDawn(); const p = U.pop; plane(p, 'af', 0, 0, 0, 0, t, { ground: true, bombs: false }); p.userData.holes.visible = true; const w = onPlane(p, .9, 1.31, 3.2); camAt(V3(w.x + .8 - lt * .1, w.y + 1.4, w.z + 1.3), V3(w.x, w.y, w.z - .3), 42); overlay(c => caption(c, 'WOOD, FABRIC AND WIRE', 'LITTLE PROTECTION AGAINST GUNFIRE', fade(lt, d, .5))); };
// =========== 110 no_magic: two women in the dark, nothing more ===========
SHOTS[110] = (t, lt, d) => { skyNight({ sky: 'nightClear' }); const p = U.skyP[0]; plane(p, 'sky', lt * 15, 300, 0, 0, t, { run: 1, glow: 1 }); crewIn(p, crew2(), t, { look: [.2, -.4] }); const k = ease(clamp(lt / d)); chase(p, [lerp(1.4, 1.1, k), 1.05, lerp(-1.3, -1.1, k)], [-.9, .6, 0], 40); };
// =========== 111 decisions: corrections shouted, a hard turn, tracers flashing past ===========
SHOTS[111] = (t, lt, d) => { tgNight(); const p = U.tgPlanes[0]; const q = clamp(lt / d); plane(p, 'tg', -30 + lt * 12, 125, -10 + Math.sin(q * 3) * 8, Math.sin(q * 3) * .5, t, { run: 1, glow: 1, roll: Math.cos(q * 3) * .45 }); crewIn(p, crew2(), t, { look: [.4, .3] }); sweep(t, 1.4); flakAt(p, t); if (lt > 3) { const w = pw(p); U.sl[0].userData.aim(w.x, w.y, w.z); }
  const N = U.popNav.userData.rig; N.arms[1].sh.rotation.z = 1.6; N.arms[1].el.rotation.z = .1; N.arms[1].sh.rotation.x = -.4 + Math.sin(t * 4) * .2; if (lt < 3.2) chase(p, [-2.6, 1.25, 1.4], [-.9, .6, 0], 42); else chase(p, [-3.4, 2.6, -1.6], [-.9, .5, 0], 42); };
// =========== 112 courage: climbing in again ===========
SHOTS[112] = (t, lt, d) => { afNight(); const p = U.hp; plane(p, 'af', 0, 0, 0, Math.PI * .5, t, { ground: true, bombs: true, run: lt > 3.2 ? 1 : 0, glow: lt > 3.2 ? 1 : 0, propA: 1 }); const seat = onPlane(p, -.35, -.42, 0).sub(SETS.af.position); const side = onPlane(p, -.4, 0, -1.05).sub(SETS.af.position);
  light(0, 'af', seat.x - 2, 2.4, seat.z + 2, 3, 0xffc070, 9);
  if (lt < 2.6) { crewIn(p, [null, U.popNav], t); standIn('af', U.popova, side.x, side.z, facing([seat.x - side.x, seat.z - side.z])); pose(U.popova, t, {}); U.popova.userData.rig.arms.forEach(a => { a.sh.rotation.z = 1.25 + Math.sin(t * 2) * .05; a.el.rotation.z = .5; }); U.popova.userData.rig.head.rotation.z = .1;
    const hp = headPos(U.popova); camAt(V3(hp.x - 2.4, hp.y + .2, hp.z - 1.6), V3(hp.x, hp.y - .2, hp.z + .3), 40); return; }
  crewIn(p, [U.popova, U.popNav], t); const hp = headPos(U.popova); camAt(V3(hp.x + 1.4, hp.y + .25, hp.z - 1.2), V3(hp.x, hp.y - .05, hp.z), 36); };
