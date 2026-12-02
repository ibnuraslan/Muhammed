// ===================== NIGHT WITCHES 2: the Po-2, first raids, navigation, the gliding attack (cues 35-65) =====================
import * as L from './lib3.js';
import * as M from './maps.js';
import * as X from './nw.js';
import * as NM from './nwmaps.js';
import * as Z from './nwsets.js';
const { THREE, cam, U, V3, at, lerp, clamp, ease, look, show, fx, overlay, OV, pose, facing, SETS } = L;
const { hideChars, ct, wp, light, hide, plane, crewIn, standIn, headPos, fade, onPlane, chase, chaseLerp, camAt, nightLook } = Z;
const { tag, caption, stat } = NM;
export const RANGE = { from: 35, to: 65 };
export const SHOTS = {};
export async function build() {
  Z.skies(); Z.airfieldSet(); Z.skySet(); Z.targetSet(); Z.farmSet(); Z.engelsSet(); Z.dayskySet();
  // witch-on-broom folk silhouette (2D) and the patch for the fabric repair
  U.patch = X.decal(.5, .4, (() => { const cv = document.createElement('canvas'); cv.width = 128; cv.height = 100; const x = cv.getContext('2d'); x.fillStyle = '#7a8a5a'; x.fillRect(4, 4, 120, 92); x.strokeStyle = '#2a2a1a'; x.lineWidth = 3; x.setLineDash([6, 4]); x.strokeRect(8, 8, 112, 84); const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; return t; })()); SETS.farm.add(U.patch);
  U.needle = L.mesh(new THREE.CylinderGeometry(.004, .004, .12, 4), L.mat(0xd8d8d8, .3, .8), [0, 0, 0], [0, 0, 0], SETS.farm);
  L.mergeChars();
}
const P = (v) => { const p = v.clone().project(cam); return [(p.x + 1) / 2 * L.W, (1 - p.y) / 2 * L.H, p.z]; };
function engDay() { hideChars(); show('eng'); look('winter', [0xdfe4ea, .0035], 1.65, 1.8, 0xf0f4ff, [-40, 50, 40], [0, 0, 0], [0xe8eef8, 0x9aa0a8]); hide(U.cadets, U.engInstr); }
function farmDay() { hideChars(); show('farm'); look('summer', [0xd8e0e8, .0016], 1.55, 2.5, 0xfff0dc, [-60, 70, 40], [0, 0, 0], [0xdfe6f0, 0x6a7a4a]); hide(U.farmers, U.meadowMech, U.patch, U.needle); U.farmPlane.visible = U.farmPlane2.visible = false; U.dust.visible = false; }
function afNight(o = {}) { hideChars(); U.afGround.material.color.set(0x6a7650); show('af'); nightLook({ sky: o.sky || 'nightLow', fogD: o.fogD ?? .006, hemi: o.hemi ?? .8, moon: o.moon ?? .9 });
  hide(U.crew, U.mech, U.popova, U.popNav, U.afBombs, U.hose, U.lanterns, U.stands, U.ladder); [U.hp, U.hp2, U.pop].forEach(p => p.visible = false); }
function afDusk() { hideChars(); show('af'); look('dusk', [0x6a5a6a, .004], 1.2, 1.6, 0xffb080, [-80, 30, -60], [0, 0, 0], [0xc0a0b0, 0x4a4030]); hide(U.crew, U.mech, U.popova, U.popNav, U.afBombs, U.hose, U.lanterns, U.stands, U.ladder); [U.hp, U.hp2, U.pop].forEach(p => p.visible = false); U.flarePots.forEach(f => f.userData.glow.material.opacity = .5); }
function skyNight(o = {}) { hideChars(); show('sky'); nightLook({ sky: o.sky || 'night', fogD: o.fogD ?? .0011, fogC: o.fogC ?? 0x0e1830, hemi: o.hemi ?? .85, moon: o.moon ?? 1.0, moonPos: [-80, 60, -100] }); U.skyP.forEach(p => p.visible = false); hide(U.fallBombs); U.skySnow.visible = false; }
function tgNight(o = {}) { hideChars(); show('tg'); nightLook({ sky: o.sky || 'night', fogD: o.fogD ?? .0025, hemi: o.hemi ?? .7, moon: o.moon ?? .8 }); hide(U.ger); U.tgPlanes.forEach(p => p.visible = false); U.tgFires.forEach(f => f.visible = false); U.tgBlasts.forEach(b => b.userData.update(-1)); U.tracers.forEach(tr => tr.visible = false); U.bursts.forEach(b => b.userData.update(-1)); U.sl.forEach(s => s.userData.on(0)); U.fk.forEach(f => f.userData.mf.visible = false); }
function sweep(t, k = 1, off = 0) { U.sl.forEach((s, i) => { s.userData.on(1); const a = t * .35 * k + i * 1.7 + off; const p = wp('tg', Math.sin(a) * 90 + (i - 1.5) * 30, 150 + Math.cos(a * 1.3) * 25, -40 + Math.cos(a) * 50); s.userData.aim(p.x, p.y, p.z); }); }
const crew2 = () => [U.popova, U.popNav];
// =========== 35 aircraft_challenge: the women meet their aircraft ===========
SHOTS[35] = (t, lt, d) => { engDay(); U.engSnow.userData.update(t); const p = U.engPlanes[2]; [0, 1, 2, 3, 4].forEach((k, i) => { const a = i / 5 * Math.PI * 1.2 + .3 + lt * .05, r = 6.5; const c = p.position; standIn('eng', U.cadets[k], c.x + Math.cos(a) * r, c.z + Math.sin(a) * r + 1, facing([-Math.cos(a), -Math.sin(a)])); pose(U.cadets[k], t + k, { look: (i - 2) * .1 }); });
  X.act(U.cadets[1], t, 'point', { up: .2 }); const c = p.position; const a = .6 + lt * .12; ct('eng', lt, d, [c.x + Math.cos(a) * 13, 3, c.z + Math.sin(a) * 13, c.x, 1.3, c.z], [c.x + Math.cos(a + .3) * 12, 2.6, c.z + Math.sin(a + .3) * 12, c.x, 1.3, c.z], [38, 38]); };
// =========== 36 u2_reveal: technical sheet ===========
SHOTS[36] = (t, lt, d) => { OV.noGL = true; overlay(c => NM.blueprint(c, lt, d, t, { calls: [], specs: [['FIRST FLIGHT', '1928'], ['ENGINE', 'M-11 · 100 HP'], ['TOP SPEED', '≈ 150 KM/H']] })); };
// =========== 37 trainer: instructor and student over farmland ===========
function dsky() { hideChars(); show('dsky'); look('summer', [0xd8e4ee, .0009], 1.55, 2.5, 0xfff0dc, [-60, 70, 40]); U.dskyPlanes.forEach(p => p.visible = false); }
SHOTS[37] = (t, lt, d) => { dsky(); const p = U.dskyPlanes[0]; plane(p, 'dsky', lt * 20, 160, 0, 0, t, { run: 1, bombs: false, roll: Math.sin(t * .9) * .05 }); crewIn(p, [U.skyCrew[0], U.skyCrew[1]], t); X.act(U.skyCrew[1], t, 'point', { up: .3 });
  chaseLerp(p, [1, 2.2, 13], [-3, 2.4, 12], [0, .5, 0], [0, .6, 0], ease(clamp(lt / d)), 38); overlay(c => tag(c, 'TRAINER', L.W - 220, 120, 34, '#fff4e0', fade(lt, d))); };
// =========== 38 crop: crop-dusting low over the fields ===========
SHOTS[38] = (t, lt, d) => { farmDay(); const p = U.farmPlane; p.visible = true; const x = -60 + lt * 22; plane(p, 'farm', x, 5, -10, 0, t, { run: 1, bombs: false, roll: Math.sin(t * .7) * .03 });
  U.dust.visible = true; U.dust.userData.update(t, V3(x - 1.5, 4.2, -10)); U.farmers.forEach((m, i) => { standIn('farm', m, -10 + i * 2.2, 8 + i * .6, facing([0, -1])); pose(m, t + i, {}); X.act(m, t + i, i === 1 ? 'wave' : 'lookUp', { k: -.2 }); });
  if (lt < 3.4) ct('farm', lt, 3.4, [-38, 3, 14, -30, 4, -10], [-14, 3, 16, -6, 4, -10], [42, 42]); else ct('farm', lt - 3.4, d - 3.4, [-4, 1.6, 13, 10, 4, -10], [-2, 1.6, 12, 20, 5, -10], [40, 44]);
  overlay(c => caption(c, 'CIVILIAN WORK', 'CROP-DUSTING · LIAISON · AIR AMBULANCE', fade(lt, d, .5))); };
// =========== 39 short_field: landing on a small meadow ===========
SHOTS[39] = (t, lt, d) => { farmDay(); const p = U.farmPlane2; p.visible = true; const k = clamp(lt / 2.4), x = lt < 2.4 ? lerp(-70, -12, k) : -12 + (1 - Math.pow(1 - clamp((lt - 2.4) / (d - 2.4)), 2)) * 16;
  if (lt < 2.4) { const gy = p.userData.groundY, y = lerp(16, gy, Math.pow(k, 1.3)); plane(p, 'farm', x, y, 40, 0, t, { run: .5, bombs: false, pitch: lerp(-.06, p.userData.groundA, k) }); }
  else plane(p, 'farm', x, 0, 40, 0, t, { ground: true, run: .3, bombs: false, rollWheels: x });
  standIn('farm', U.meadowMech[0], 10, 44, facing([-1, -.2])); pose(U.meadowMech[0], t, {}); X.act(U.meadowMech[0], t, 'wave');
  ct('farm', lt, d, [12, 2.2, 52, -20, 3, 40], [10, 2, 50, 2, 1.5, 40], [42, 40]); overlay(c => tag(c, 'NEEDS ONLY A SHORT FIELD', L.W / 2, 120, 34, '#fff4e0', fade(lt, d))); };
// =========== 40 practical: a fabric patch and a needle - easy to maintain ===========
SHOTS[40] = (t, lt, d) => { farmDay(); const p = U.farmPlane2; p.visible = true; plane(p, 'farm', 4, 0, 40, 0, t, { ground: true, bombs: false, propA: .8 }); const w = onPlane(p, LOXX, -.38, 3.6).sub(SETS.farm.position);
  U.patch.position.copy(w); U.patch.rotation.set(-Math.PI / 2 + p.userData.groundA * 0, 0, 0); U.patch.position.y += .0; const m = U.meadowMech[1]; const fw = onPlane(p, 2.05, -1.0, 3.6).sub(SETS.farm.position); standIn('farm', m, fw.x, fw.z, facing([w.x - fw.x, w.z - fw.z])); pose(m, t, {}); X.act(m, t, 'work', { rate: 6, headZ: -.3 });
  const hp = V3(); m.userData.rig.arms[1].hand.getWorldPosition(hp); U.needle.position.copy(hp).sub(SETS.farm.position); U.needle.rotation.set(.5, 0, .4);
  ct('farm', lt, d, [fw.x + 1.2, 1.9, fw.z + 3.4, (w.x + fw.x) / 2, 1.1, (w.z + fw.z) / 2], [fw.x + .9, 1.8, fw.z + 2.8, (w.x + fw.x) / 2, 1.1, (w.z + fw.z) / 2], [38, 36]); overlay(c => tag(c, 'WOOD · FABRIC · WIRE', L.W / 2, 120, 34, '#fff4e0', fade(lt, d))); };
const LOXX = .62;
// =========== 41 not_modern: speed comparison card over a parked Po-2 ===========
SHOTS[41] = (t, lt, d) => { afDusk(); plane(U.hp, 'af', 0, 0, 0, Math.PI * .8, t, { ground: true, bombs: false, propA: .5 }); ct('af', lt, d, [6, 1.2, 7, 0, 1.6, 0], [5, 1.0, 6.4, 0, 1.6, 0], [40, 40]);
  overlay(c => { const a = fade(lt, d, .4); NM.plateBox(c, 980, 240, 820, 330, .72 * a, 14); c.save(); c.globalAlpha = a; M.label(c, 'TOP SPEED', 1020, 300, 30, '#f2e8d2', a, 'left'); const k = ease(clamp((lt - .4) / 1.4));
    c.fillStyle = '#c8241c'; c.fillRect(1020, 340, 160 * k, 50); M.label(c, 'PO-2  ≈ 150 KM/H', 1200, 378, 26, '#f2e8d2', a * clamp(k * 3 - 2), 'left'); c.fillStyle = '#8a8a8a'; c.fillRect(1020, 430, 620 * k, 50); M.label(c, 'GERMAN FIGHTER  ≈ 600 KM/H', 1040, 520, 26, '#f2e8d2', a * clamp(k * 3 - 2), 'left'); c.restore(); }); };
// =========== 42 generation: two wings, fixed landing gear, exposed cockpits (call-outs on the 3D aircraft) ===========
SHOTS[42] = (t, lt, d) => { afDusk(); const p = U.hp; plane(p, 'af', 0, 0, 0, 0, t, { ground: true, bombs: false, propA: .5 }); const a = -1.95 + lt * .045; ct('af', lt, d, [Math.cos(a) * 12, 4.6, -Math.sin(a) * 12, -.3, 1.2, 0], [Math.cos(a + .1) * 11.5, 4.3, -Math.sin(a + .1) * 11.5, -.3, 1.2, 0], [40, 40]);
  overlay(c => { const call = (s, v, k, dx, dy) => { const al = clamp((lt - k) / .35); if (al <= 0) return; const [x, y] = P(v); c.save(); c.globalAlpha = al; c.strokeStyle = '#f2c050'; c.lineWidth = 4; c.beginPath(); c.moveTo(x, y); c.lineTo(x + dx, y + dy); c.stroke(); c.fillStyle = '#f2c050'; c.beginPath(); c.arc(x, y, 9, 0, 7); c.fill(); c.restore(); tag(c, s, x + dx, y + dy + (dy < 0 ? -10 : 40), 32, '#fff4e0', al); };
    call('TWO WINGS', onPlane(p, .9, 1.25, 4.4), 4.6, 80, -110); call('FIXED LANDING GEAR', onPlane(p, 1.62, -1.2, .86), 5.9, 170, 130); call('OPEN COCKPITS', onPlane(p, -.9, .5, 0), 7.0, -230, -170); }); };
// =========== 43 into_battle: crews walk out to the line at dusk ===========
SHOTS[43] = (t, lt, d) => { afDusk(); U.crew.forEach((m, i) => { standIn('af', m, -7 + i * 2.6 + (i % 2) * .5, 3 - lt * 1.3 - (i % 2) * 1.2, facing([0, -1])); pose(m, t + i, { walk: true, speed: 5.5 }); });
  ct('af', lt, d, [0, 1.5, 9, 0, 1.6, -30], [0, 4.5, 11, 0, 1, -30], [44, 44]); };
// =========== 44 strengths: hedge-hopping low over the forest ===========
SHOTS[44] = (t, lt, d) => { skyNight({ fogD: .002, hemi: 1.2, moon: 1.6 }); const p = U.skyP[0]; const x = -300 + lt * 40; plane(p, 'sky', x, 42 + Math.sin(t * .8) * 1.5, 380, 0, t, { run: 1, glow: 1, roll: Math.sin(t * .9) * .08 }); crewIn(p, crew2(), t, { gog: true });
  chaseLerp(p, [-14, 4, 7], [-9, 2.5, 9], [4, 0, 0], [6, -1, 0], ease(clamp(lt / d)), 44); overlay(c => tag(c, 'LOW · SLOW · HARD TO CATCH', L.W / 2, 120, 32, '#fff4e0', fade(lt, d))); };
// =========== 45 darkness: the bomber fades into the dark ===========
SHOTS[45] = (t, lt, d) => { skyNight({ sky: 'nightClear', fogD: lerp(.002, .012, clamp(lt / d)) }); const p = U.skyP[1]; plane(p, 'sky', 20 + lt * 22, 300, -10 - lt * 10, .4, t, { run: 1, glow: 0 }); crewIn(p, [U.skyCrew[0], U.skyCrew[1]], t);
  camAt(wp('sky', 0, 301, 12), wp('sky', 30 + lt * 15, 300, -15), 40); };
// =========== 46 combat_1942: first raids on the map ===========
SHOTS[46] = (t, lt, d) => { OV.noGL = true; overlay(c => NM.routeMap(c, lt, d, t, { upto: 1, t1: 'FIRST COMBAT OPERATIONS', t2: 'JUNE 1942 · ATTACKING GERMAN POSITIONS AT NIGHT', pr: NM.viewLerp([42, 50, 14], [42, 49, 12], ease(clamp(lt / d))) })); };
// =========== 47 two_women: pilot and navigator walk to their plane ===========
SHOTS[47] = (t, lt, d) => { afNight(); plane(U.hp, 'af', 6, 0, -4, -Math.PI / 2, t, { ground: true, bombs: true, propA: .3 }); standIn('af', U.popova, -.4 + lt * 1.1, 4.2 - lt * .2, facing([1, -.2])); standIn('af', U.popNav, -.6 + lt * 1.1, 5.0 - lt * .2, facing([1, -.2])); pose(U.popova, t, { walk: true, speed: 5.5, look: -.2 }); pose(U.popNav, t + .5, { walk: true, speed: 5.5, look: .3 });
  light(0, 'af', 2, 2.5, 6, 3, 0xffc070, 12); U.lanterns[0].position.set(4, 0, 6.5); const h = headPos(U.popova); const k = ease(clamp(lt / d)); camAt(V3(h.x + 2.8 + k * .5, h.y - .05, h.z + 1.0), V3(h.x, h.y - .25, h.z + .4), 40); };
// =========== 48 pilot_role: the pilot flies ===========
SHOTS[48] = (t, lt, d) => { skyNight(); const p = U.skyP[0]; plane(p, 'sky', lt * 18, 300, 0, 0, t, { run: 1, glow: 1, roll: Math.sin(t * 1.3) * .04 }); crewIn(p, crew2(), t, { gog: true }); U.popova.userData.rig.arms[1].el.rotation.z = .9 + Math.sin(t * 2) * .08;
  chase(p, [.9, .95, 1.25], [-.35, .55, 0], 40); overlay(c => tag(c, 'PILOT', 260, 140, 34, '#fff4e0', fade(lt, d))); };
// =========== 49 nav_role: the navigator, map on her knees, bomb release ===========
SHOTS[49] = (t, lt, d) => { skyNight(); const p = U.skyP[0]; plane(p, 'sky', lt * 18, 300, 0, 0, t, { run: 1, glow: 1 }); crewIn(p, crew2(), t, { look: [0, .5] }); U.popNav.userData.rig.head.rotation.z = -.12;
  chaseLerp(p, [-.35, .82, -1.55], [-.45, .8, -1.35], [-1.45, .55, 0], [-1.45, .5, 0], ease(clamp(lt / d)), 40); overlay(c => tag(c, 'NAVIGATOR', L.W - 300, 140, 34, '#fff4e0', fade(lt, d))); };
// =========== 50 nav_tools: chart, compass, stopwatch ===========
SHOTS[50] = (t, lt, d) => { OV.noGL = true; overlay(c => { c.fillStyle = '#1a140e'; c.fillRect(0, 0, L.W, L.H); NM.paperBg(c, L.W / 2, L.H / 2, 1500, 900, -.01, '#dccfa8'); c.save(); c.translate(L.W / 2, L.H / 2); c.rotate(-.01);
    c.strokeStyle = '#4a6a8a'; c.lineWidth = 10; c.beginPath(); c.moveTo(-750, 180); c.bezierCurveTo(-300, 60, 0, 300, 750, 40); c.stroke(); c.fillStyle = '#7a9a5a'; for (let i = 0; i < 24; i++) c.fillRect(-700 + (i * 61) % 1400, -400 + (i * 97) % 700, 60, 36); c.strokeStyle = '#3a2a1a'; c.lineWidth = 3; c.beginPath(); c.moveTo(-760, -120); c.lineTo(760, -60); c.stroke(); c.fillStyle = '#3a2a1a'; for (let i = 0; i < 6; i++) c.fillRect(-640 + i * 220, -110 + i * 10, 26, 18);
    const k = ease(clamp((lt - .5) / (d - 1.5))); c.strokeStyle = '#a82418'; c.lineWidth = 6; c.setLineDash([16, 10]); c.beginPath(); c.moveTo(-620, 330); c.lineTo(lerp(-620, 480, k), lerp(330, -250, k)); c.stroke(); c.setLineDash([]); c.fillStyle = '#a82418'; c.beginPath(); c.arc(480, -250, 16, 0, 7); c.fill(); M.label(c, 'TARGET', 480, -280, 26, '#a82418', clamp((lt - 1) / .4)); c.restore();
    NM.clockFace(c, 340, 280, 120, (t * .05) % 1, 1); M.label(c, 'TIME', 340, 450, 26, '#f2e8d2', 1); // compass
    c.save(); c.translate(1600, 800); c.fillStyle = '#2a2a26'; c.beginPath(); c.arc(0, 0, 150, 0, 7); c.fill(); c.fillStyle = '#e8e4d0'; c.beginPath(); c.arc(0, 0, 130, 0, 7); c.fill(); c.rotate(Math.sin(t * 1.3) * .2 + .4); c.fillStyle = '#c8241c'; c.beginPath(); c.moveTo(0, -115); c.lineTo(14, 0); c.lineTo(-14, 0); c.fill(); c.fillStyle = '#2a2a2a'; c.beginPath(); c.moveTo(0, 115); c.lineTo(14, 0); c.lineTo(-14, 0); c.fill(); c.restore(); M.label(c, 'N', 1600, 640, 28, '#f2e8d2', 1);
    [['MAP', 0.6], ['COMPASS', 1.6], ['TIMING', 2.6], ['LANDMARKS', 3.6]].forEach(([s, k2], i) => tag(c, s, 360 + i * 380, 140, 32, '#fff4e0', clamp((lt - k2) / .3))); NM.vignette(c, .5); }); };
// =========== 51 cloud: flying into cloud ===========
SHOTS[51] = (t, lt, d) => { const k = clamp(lt / d); skyNight({ fogD: lerp(.0015, .03, k * k), fogC: 0x3a4664 }); const p = U.skyP[0]; plane(p, 'sky', lt * 18, 310 + lt * 2, 0, 0, t, { run: 1, glow: 1, roll: Math.sin(t * 2) * .05 }); crewIn(p, crew2(), t, { gog: true });
  chaseLerp(p, [-11, 2.5, 5], [-9, 2, 4], [2, 0, 0], [2, 0, 0], ease(k), 42); overlay(c => { c.fillStyle = `rgba(70,84,110,${k * .55})`; c.fillRect(0, 0, L.W, L.H); }); };
// =========== 52 weather: rain and wind ===========
SHOTS[52] = (t, lt, d) => { skyNight({ sky: 'storm', fogD: .006, fogC: 0x1a2030, hemi: .65, moon: .4 }); const p = U.skyP[0]; plane(p, 'sky', lt * 18, 300 + Math.sin(t * 5) * .4, 0, 0, t, { run: 1, glow: 1, roll: Math.sin(t * 3.1) * .1, pitch: Math.sin(t * 2.3) * .04 }); crewIn(p, crew2(), t, { gog: true });
  chase(p, [-7, 1.5, 6], [0, .5, 0], 44); overlay(c => { c.strokeStyle = 'rgba(190,205,230,.35)'; c.lineWidth = 2; for (let i = 0; i < 260; i++) { const x = ((i * 137 + t * 900) % (L.W + 200)) - 100, y = ((i * 271 + t * 1900) % (L.H + 200)) - 100; c.beginPath(); c.moveTo(x, y); c.lineTo(x - 18, y + 44); c.stroke(); } if (Math.floor(t * 3) % 7 === 0) { c.fillStyle = 'rgba(200,210,240,.12)'; c.fillRect(0, 0, L.W, L.H); } }); };
// =========== 53 cold: wind, snow and bitter cold in the open cockpit ===========
SHOTS[53] = (t, lt, d) => { skyNight({ fogD: .003 }); const p = U.skyP[0]; plane(p, 'sky', lt * 18, 300, 0, 0, t, { run: 1, glow: 1 }); crewIn(p, crew2(), t, { gog: true }); U.popova.userData.rig.spine.rotation.z = .08; U.popova.userData.rig.head.rotation.y = -.15;
  U.skySnow.visible = true; U.skySnow.position.copy(p.position).add(V3(-12, -8, -15)); U.skySnow.userData.update(t * 6);
  const h = headPos(U.popova); const k = ease(clamp(lt / d)); camAt(V3(h.x + 1.05 - k * .15, h.y + .08, h.z + .55), V3(h.x, h.y - .03, h.z), 38);
  overlay(c => { c.fillStyle = 'rgba(160,190,230,.08)'; c.fillRect(0, 0, L.W, L.H); }); };
// =========== 54 strain: the navigator breathes on frozen hands ===========
SHOTS[54] = (t, lt, d) => { skyNight({ fogD: .003 }); const p = U.skyP[0]; plane(p, 'sky', lt * 18, 300, 0, 0, t, { run: 1, glow: 1 }); crewIn(p, crew2(), t, { gog: true }); const N = U.popNav.userData.rig; N.arms.forEach((a, i) => { a.sh.rotation.z = .9; a.sh.rotation.x = (i ? -1 : 1) * .35; a.el.rotation.z = 1.9 + Math.sin(t * 5 + i) * .1; }); N.head.rotation.z = -.15;
  if (!U.breath) { U.breath = L.smoke(V3(), { n: 10, color: 0xd8e4f0, wind: [-.4, 0], rise: .05, size: .04, grow: 3, life: 1.1, opacity: .45 }); SETS.sky.add(U.breath); } U.breath.visible = true; const h = headPos(U.popNav); const hl = h.clone().sub(SETS.sky.position); U.breath.userData.update(t, hl.add(V3(.15, -.06, 0)));
  const k = ease(clamp(lt / d)); camAt(V3(h.x + .95, h.y + .1, h.z - .55 + k * .1), V3(h.x, h.y - .1, h.z), 38); };
// =========== 55 approach: the defended target ahead ===========
SHOTS[55] = (t, lt, d) => { tgNight(); sweep(t, .8); const p = U.tgPlanes[0]; plane(p, 'tg', -240 + lt * 18, 170, -10, 0, t, { run: 1, glow: 1 }); crewIn(p, crew2(), t, { gog: true });
  chaseLerp(p, [-6, 2.2, 2.5], [-5, 2.0, 2.2], [40, -40, -2], [40, -45, -2], ease(clamp(lt / d)), 44); };
// =========== 56 glide: engine throttled back, gliding toward the release point ===========
SHOTS[56] = (t, lt, d) => { tgNight(); sweep(t, .8); const p = U.tgPlanes[0]; const k = clamp(lt / d); plane(p, 'tg', -180 + lt * 15, 165 - lt * 3.2, -10, 0, t, { run: clamp(1 - lt * .6), glow: clamp(1 - lt), pitch: -.07, propA: 1.1 }); crewIn(p, crew2(), t, { gog: true });
  chaseLerp(p, [2, -1, 14], [-2, -1.5, 13], [-1, 0, 0], [-1, 0, 0], ease(k), 38); overlay(c => tag(c, 'ENGINE THROTTLED BACK', L.W / 2, 120, 32, '#fff4e0', fade(lt, d))); };
// =========== 57 quiet: a sentry listens ===========
SHOTS[57] = (t, lt, d) => { tgNight({ fogD: .004 }); sweep(t, .5); const m = U.ger[5]; standIn('tg', m, -6, 30.2, facing([.2, -1])); pose(m, t, { look: Math.sin(t * 1.2) * .5 }); X.act(m, t, 'lookUp', { k: -.2 });
  const h = headPos(m); camAt(V3(h.x + .7, h.y - .05, h.z - 1.5), V3(h.x - .1, h.y + .1, h.z), 36); };
// =========== 58 judging: the navigator watches the ground slide by ===========
SHOTS[58] = (t, lt, d) => { tgNight(); sweep(t, .6); const p = U.tgPlanes[0]; plane(p, 'tg', -130 + lt * 14, 152 - lt * 3, 20, 0, t, { run: 0, glow: 0, pitch: -.07, propA: 1.1 }); crewIn(p, crew2(), t, { gog: true, look: [0, -.9] }); U.popNav.userData.rig.head.rotation.z = -.35;
  chaseLerp(p, [-2.4, 1.3, 1.9], [-2.2, 1.25, 1.7], [10, -60, 6], [14, -60, 4], ease(clamp(lt / d)), 50); };
// =========== 59 height_speed: release-point diagram ===========
SHOTS[59] = (t, lt, d) => { OV.noGL = true; overlay(c => { c.fillStyle = '#121a2a'; c.fillRect(0, 0, L.W, L.H); c.strokeStyle = 'rgba(150,170,210,.12)'; for (let x = 0; x < L.W; x += 60) { c.beginPath(); c.moveTo(x, 0); c.lineTo(x, L.H); c.stroke(); }
    const gy = 860; c.fillStyle = '#2a2a22'; c.fillRect(0, gy, L.W, L.H - gy); const tx = 1420; c.fillStyle = '#8a3a2a'; c.fillRect(tx - 60, gy - 40, 120, 40); M.label(c, 'TARGET', tx, gy + 60, 30, '#f2e8d2', 1);
    const k = ease(clamp((lt - .3) / (d - 1))); const A = [200, 220], R = [1020, 560]; const px = lerp(A[0], R[0] + 200, k), py = lerp(A[1], R[1] + 70, k); c.strokeStyle = '#f2c050'; c.lineWidth = 5; c.setLineDash([16, 10]); c.beginPath(); c.moveTo(...A); c.lineTo(px, py); c.stroke(); c.setLineDash([]);
    NM.planeIcon(c, px, py, Math.atan2(R[1] - A[1], R[0] - A[0]), 1.6); if (k > .78) { c.strokeStyle = '#c8241c'; c.lineWidth = 5; c.beginPath(); c.moveTo(R[0], R[1]); c.quadraticCurveTo(R[0] + 260, R[1] + 40, tx, gy - 40); c.stroke(); tag(c, 'RELEASE POINT', R[0] - 120, R[1] - 110, 30, '#fff4e0', clamp((k - .78) * 6)); c.strokeStyle = '#fff4e0'; c.lineWidth = 2; c.beginPath(); c.moveTo(R[0] - 60, R[1] - 95); c.lineTo(R[0], R[1] - 8); c.stroke(); }
    c.strokeStyle = '#cfe0f8'; c.lineWidth = 3; c.beginPath(); c.moveTo(120, A[1]); c.lineTo(120, gy); c.stroke(); M.label(c, 'HEIGHT', 150, (A[1] + gy) / 2, 30, '#cfe0f8', clamp(lt / .4), 'left'); c.beginPath(); c.moveTo(R[0], gy + 110); c.lineTo(tx, gy + 110); c.stroke(); M.label(c, 'DISTANCE', (R[0] + tx) / 2, gy + 160, 30, '#cfe0f8', clamp((lt - 1.5) / .4)); M.label(c, 'SPEED →', 520, 300, 30, '#cfe0f8', clamp((lt - .8) / .4));
    NM.title(c, 'THE GLIDING ATTACK', 'ENGINE QUIET · JUDGING THE DROP BY EYE', clamp(lt / .4)); NM.vignette(c, .5); }); };
// =========== 60 brooms: soldiers in a trench hear a whoosh; the folk image of a broom ===========
SHOTS[60] = (t, lt, d) => { tgNight({ fogD: .004 }); sweep(t, .5);
  if (lt < 4) { [6, 7, 8].forEach((i, k) => { const m = U.ger[i]; standIn('tg', m, -4 + k * 1.3, 30.2, facing([0, -1])); pose(m, t + k, { look: (k - 1) * .3 }); X.act(m, t + k, 'lookUp', { k: .1 }); }); const k = ease(clamp(lt / 4)); camAt(wp('tg', lerp(-1, 0, k), 1.4, 26.2), wp('tg', -2.5, 1.5, 30.4), 42); return; }
  if (lt < 7.4) { const q = lt - 4; const p = U.tgPlanes[1]; plane(p, 'tg', -40 + q * 14, 38, 26, 0, t, { run: 0, glow: 0, pitch: -.08, propA: .6 }); crewIn(p, [U.crew[0], U.crew[1]], t); [6, 7].forEach((i, k) => { const m = U.ger[i]; standIn('tg', m, -2 + k * 1.3, 30.2, facing([0, -1])); pose(m, t, {}); X.act(m, t, 'lookUp', { k: .4 }); });
    camAt(wp('tg', 2, 1.0, 27), wp('tg', p.position.x, 38, 26), 50); overlay(c => { c.strokeStyle = 'rgba(220,230,255,.18)'; c.lineWidth = 2; const [x, y] = P(p.position.clone().add(SETS.tg.position)); for (let i = 0; i < 8; i++) { c.beginPath(); c.moveTo(x - 60 - i * 30, y + (i - 4) * 9); c.lineTo(x - 260 - i * 30, y + (i - 4) * 11); c.stroke(); } }); return; }
  const q = lt - 7.4; show('sky'); nightLook({ sky: 'nightClear', fog: false }); U.skyP.forEach(p => p.visible = false); hide(U.fallBombs); U.skySnow.visible = false; camAt(wp('sky', 0, 300, 0), wp('sky', -90, 390, -180), 30);
  overlay(c => { const [mx, my] = P(U.moon.position.clone().add(SETS.sky.position)); const x = lerp(mx - 520, mx + 420, q / (d - 7.4)), y = my + 40 - Math.sin(q) * 20; c.save(); c.translate(x, y); c.fillStyle = '#05070e'; c.rotate(-.08); c.fillRect(-150, -4, 300, 8); for (let i = 0; i < 9; i++) { c.beginPath(); c.moveTo(-150, 0); c.lineTo(-230, -26 + i * 6.5); c.lineTo(-226, -22 + i * 6.5); c.fill(); }
    c.beginPath(); c.ellipse(-20, -40, 26, 38, -.2, 0, 7); c.fill(); c.beginPath(); c.arc(-4, -92, 18, 0, 7); c.fill(); c.beginPath(); c.moveTo(-30, -104); c.lineTo(10, -170); c.lineTo(18, -102); c.fill(); c.beginPath(); c.moveTo(-44, -104); c.lineTo(46, -100); c.lineTo(40, -94); c.lineTo(-40, -98); c.fill(); c.beginPath(); c.moveTo(-40, -20); c.lineTo(-90, 10); c.lineTo(-30, 0); c.fill(); c.restore();
    tag(c, '"NACHTHEXEN" · NIGHT WITCHES', L.W / 2, L.H - 120, 40, '#fff4e0', clamp(q / .5)); }); };
// =========== 61 legend: the nickname spreads ===========
SHOTS[61] = (t, lt, d) => { afNight({ sky: 'nightClear' }); plane(U.hp, 'af', 0, 0, 0, Math.PI * .75, t, { ground: true, bombs: true }); U.crew.slice(0, 4).forEach((m, i) => { const a = i / 4 * Math.PI * 2; standIn('af', m, 4 + Math.cos(a) * 1.1, 4 + Math.sin(a) * 1.1, facing([-Math.cos(a), -Math.sin(a)])); pose(m, t + i, { nod: Math.sin(t * 3 + i) * .05 }); }); X.act(U.crew[1], t, 'cheer');
  U.lanterns[0].position.set(4, 0, 4); light(0, 'af', 4, .9, 4, 3.2, 0xffc070, 7); ct('af', lt, d, [8.5, 1.6, 7.5, 4, 1.2, 4], [7.5, 1.5, 6.8, 4, 1.25, 4], [36, 34]);
  overlay(c => caption(c, 'THE NIGHT WITCHES', 'PART OF THE REGIMENT\'S LEGEND', fade(lt, d, .5))); };
// =========== 62 practical_purpose: the bomb-release handle ===========
SHOTS[62] = (t, lt, d) => { tgNight(); sweep(t, .6); const p = U.tgPlanes[0]; plane(p, 'tg', -60 + lt * 14, 140, -10, 0, t, { run: 0, glow: 0, pitch: -.07, propA: 1.1 }); crewIn(p, crew2(), t, { gog: true }); const N = U.popNav.userData.rig; const pull = clamp((lt - 1.4) / .35); N.arms[1].sh.rotation.z = .75 - pull * .3; N.arms[1].sh.rotation.x = -.05; N.arms[1].el.rotation.z = .35; p.userData.lever.rotation.z = .5 - pull * 1.0;
  const h = headPos(U.popNav); camAt(V3(h.x + .95, h.y + .2, h.z + 1.0), V3(h.x - .1, h.y - .3, h.z + .25), 40); };
// =========== 63 less_warning: a searchlight swings too late ===========
SHOTS[63] = (t, lt, d) => { tgNight(); sweep(t, .5); const s = U.sl[1]; const p = U.tgPlanes[0]; plane(p, 'tg', 0 + lt * 15, 120 - lt * 2, 20, 0, t, { run: 0, glow: 0, pitch: -.07, propA: 1.1 }); crewIn(p, crew2(), t);
  const late = wp('tg', -30 + lt * 9, 140, 0); s.userData.aim(late.x, late.y, late.z); [0, 1].forEach(i => { const m = U.ger[i]; standIn('tg', m, s.position.x - 1 + i * 2, s.position.z + 1.4, facing([-.3, -1])); pose(m, t, {}); X.act(m, t, 'lookUp'); X.act(m, t, 'point', { up: .9 }); });
  camAt(wp('tg', s.position.x + 5, 1.5, s.position.z + 7), wp('tg', s.position.x - 3, 7, s.position.z - 10), 50); };
// =========== 64 complete: bombs away ===========
SHOTS[64] = (t, lt, d) => { skyNight({ fogD: .0015 }); const p = U.skyP[0]; plane(p, 'sky', lt * 15, 300, 0, 0, t, { run: 0, glow: 0, pitch: -.06, bombs: lt < .9, propA: 1.1 }); crewIn(p, crew2(), t);
  U.fallBombs.forEach((b, i) => { const q = lt - .9 - (i % 2) * .08; if (q < 0) { b.position.y = -500; return; } const w = onPlane(p, .57, -.82, [-1.25, 1.25, -1.95, 1.95][i]).sub(SETS.sky.position); b.position.set(w.x - q * 3, w.y - 4.9 * q * q, w.z); b.rotation.set(0, 0, -clamp(q * .6, 0, .9)); });
  chaseLerp(p, [-6, -3.2, 6.5], [-7, -4.5, 7], [0, -2, 0], [-1, -5, 0], ease(clamp(lt / d)), 44); };
// =========== 65 escape: explosions, the engine roars back, turn for home ===========
SHOTS[65] = (t, lt, d) => { tgNight(); sweep(t, 1.3); U.tgBlasts.forEach((b, i) => { at(b, 30 + i * 6 - 12, 0, -8 + (i % 2) * 6); b.userData.update(lt - i * .35); }); U.tgFires.forEach((f, i) => { f.visible = lt > 1; at(f, 30 + i * 6 - 6, 0, -6); f.userData.update(t); });
  light(0, 'tg', 30, 6, -5, lt > .1 ? 18 * clamp(1 - (lt % 1.5) * .3) : 0, 0xff9040, 70);
  const p = U.tgPlanes[0]; const q = clamp(lt / d); plane(p, 'tg', 34 + lt * 13, 62 + lt * 3, 22 - lt * lt * 1.0, -q * .9, t, { run: lt > 1 ? 1 : .2, glow: lt > 1 ? 1 : 0, roll: -.35 * Math.sin(q * Math.PI), propA: 1.1 }); crewIn(p, crew2(), t);
  U.tracers.forEach((tr, i) => { tr.visible = true; const f = U.fk[i % 2]; tr.userData.update(t + i, wp('tg', f.position.x + 1.5, 1.2, f.position.z), p.position.clone().add(SETS.tg.position).add(V3(-20 + i * 14, -8 + i * 6, 10)), 1, 1.1); });
  { const w = p.position, k = ease(clamp(lt / d)); camAt(wp('tg', lerp(52, 60, k), lerp(8, 12, k), lerp(62, 70, k)), wp('tg', lerp(30, w.x, .45), lerp(6, w.y, .45), lerp(-5, w.z, .45)), 58); } };
