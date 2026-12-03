// ===================== POW 1: Ponedelin cold open, 1941 catastrophe, German captivity (cues 0-26) =====================
import * as L from './lib3.js';
import * as W from './pow.js';
import * as Z from './powsets.js';
import * as PM from './powmaps.js';
import * as X from './lao.js';
const { THREE, U, SETS, V3, at, mesh, lerp, clamp, ease, rng, overlay, OV, pose, facing } = L;
const toon = W.toon;
export const RANGE = { from: 0, to: 26, fadeIn: .35 };
export const SHOTS = {};
const CW = L.W, CH = L.H, fade = PM.fade;
const add = (set, o, x, y, z, ry = 0) => { at(o, x, y, z, ry); (typeof set === 'string' ? SETS[set] : set).add(o); return o; };
let SEED = 900; const man = (set, kind, x, z, ry = 0, o = {}) => add(set, W.soldier(kind, { seed: o.seed ?? SEED++, ...o }), x, o.y || 0, z, ry);
const PON = o => ({ seed: 77, noMustache: true, ...o }); // Ponedelin: same face everywhere
const hand = (m, k = 1) => m.userData.rig.arms[k].el; // attach props at (0,-.31,0)
// ---- small local poses ----
function armsFwd(m, k = .9, e = 1.1) { const r = m.userData.rig; r.arms.forEach(a => { a.sh.rotation.z = k; a.el.rotation.z = e; }); }
function headDown(m, v = .45) { m.userData.rig.head.rotation.z = -v; }
function groundSit(m, legs = 'out') { const r = m.userData.rig; // sit on the ground: pelvis just above the earth
  if (legs === 'out') { r.legs.forEach((l, i) => { l.hip.rotation.z = 1.45 + i * .05; l.knee.rotation.z = -.15 - i * .2; }); r.pelvis.position.y = r.spine.position.y = .16; }
  else { r.legs.forEach(l => { l.hip.rotation.z = 2.25; l.knee.rotation.z = -2.45; }); r.pelvis.position.y = r.spine.position.y = .2; r.spine.rotation.z = -.25; } }
function lie(m, back = true, y = .13) { m.rotation.z = back ? Math.PI / 2 : -Math.PI / 2; m.position.y = y; }
function shovel() { const g = new THREE.Group(); mesh(new THREE.CylinderGeometry(.018, .018, 1.1, 6), toon(0x6a4a2a), [0, -.25, 0], [0, 0, 0], g); mesh(new THREE.BoxGeometry(.2, .26, .025), toon(0x4a4a46), [0, -.88, 0], [0, 0, 0], g); return g; }
function emka() { const g = new THREE.Group(), b = toon(0x16181a), dk = toon(0x0a0a0a), ch = toon(0xb8b8b0);
  mesh(new THREE.BoxGeometry(4.3, .62, 1.62), b, [0, .72, 0], [0, 0, 0], g); mesh(new THREE.BoxGeometry(2.1, .62, 1.5), b, [-.35, 1.33, 0], [0, 0, 0], g);
  mesh(new THREE.BoxGeometry(1.9, .44, 1.52), toon(0x2a3440), [-.35, 1.36, 0], [0, 0, 0], g); // glass band
  mesh(new THREE.BoxGeometry(.08, .5, 1.1), ch, [2.17, .74, 0], [0, 0, 0], g);
  for (const x of [1.35, -1.35]) for (const s of [-1, 1]) mesh(new THREE.CylinderGeometry(.36, .36, .24, 16), dk, [x, .36, s * .8], [Math.PI / 2, 0, 0], g);
  U.emkaLamps = [-1, 1].map(s => mesh(new THREE.SphereGeometry(.13, 12, 8), new THREE.MeshBasicMaterial({ color: 0xfff2c0 }), [2.1, .98, s * .58], [0, 0, 0], g));
  for (const s of [-1, 1]) { const cone = mesh(new THREE.ConeGeometry(1.6, 9, 20, 1, true), new THREE.MeshBasicMaterial({ color: 0xfff0c0, transparent: true, opacity: .09, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide }), [6.6, .8, s * .58], [0, 0, Math.PI / 2], g); cone.userData.noToon = true; cone.castShadow = false; }
  return g; }
function bunk(len = 1.9) { const g = new THREE.Group(), w = toon(0x5a4630), dk = toon(0x3e2e1e);
  for (const x of [-len / 2, len / 2]) for (const z of [-.4, .4]) mesh(new THREE.BoxGeometry(.08, 2.2, .08), dk, [x, 1.1, z], [0, 0, 0], g);
  for (const y of [.42, 1.66]) { mesh(new THREE.BoxGeometry(len + .1, .06, .84), w, [0, y, 0], [0, 0, 0], g); mesh(new THREE.BoxGeometry(len - .1, .06, .76), toon(0x6a6450), [0, y + .06, 0], [0, 0, 0], g); }
  return g; }
function crate(open = true) { const g = new THREE.Group(), m = toon(0x4a5a34); mesh(new THREE.BoxGeometry(.62, .26, .36), m, [0, .13, 0], [0, 0, 0], g); mesh(new THREE.BoxGeometry(.56, .02, .3), toon(0x2a2418), [0, .245, 0], [0, 0, 0], g);
  const lid = mesh(new THREE.BoxGeometry(.62, .03, .36), m, [0, .42, -.36], [open ? -1.3 : 0, 0, 0], g); if (!open) lid.position.set(0, .27, 0); return g; }
function bandage(m) { mesh(new THREE.TorusGeometry(.125, .03, 6, 18), toon(0xe8e4d8), [0, .07, 0], [Math.PI / 2, 0, 0], m.userData.rig.head); }
function paper(m, w = .22, h = .3, k = 1) { const p = mesh(new THREE.BoxGeometry(w, .006, h), toon(0xeae0c8), [.05, -.33, 0], [0, 0, Math.PI / 2], m.userData.rig.arms[k].el); return p; }
// stronger caption plates (readable on any background, subtitles >= 28px)
function plateBox(c, x, y, w, h, a) { if (a <= 0) return; c.save(); c.globalAlpha = a * .86; c.fillStyle = '#0c0806'; c.beginPath(); c.roundRect(x, y, w, h, 12); c.fill(); c.globalAlpha = a * .55; c.strokeStyle = '#8a7050'; c.lineWidth = 2; c.stroke(); c.restore(); }
const tw = (s, size) => { MC.font = `700 ${size}px Cinzel, serif`; return MC.measureText(s).width; };
const MC = document.createElement('canvas').getContext('2d');
function ptag(c, s, x, y, size, col, a, align = 'center') { if (a <= 0) return; const w = tw(s, size), x0 = align === 'left' ? x : align === 'right' ? x - w : x - w / 2; plateBox(c, x0 - size * .6, y - size * 1.08, w + size * 1.2, size * 1.52, a); PM.tag(c, s, x, y, size, col, a, align); }
function capBlock(c, a, s1, s2, x = 70, y = 96) { if (a <= 0) return; const w = Math.max(tw(s1, 40), s2 ? tw(s2, 30) : 0); plateBox(c, x - 26, y - 54, w + 52, s2 ? 128 : 74, a); PM.tag(c, s1, x, y, 40, '#f2e8d2', a, 'left'); if (s2) PM.tag(c, s2, x, y + 52, 30, '#e8d8b4', a, 'left'); }
// headgear in its own group so it can be raised / tipped back off the eyes
function sol(kind, o = {}) { const m = W.soldier(kind, { ...o, hat: 'none' }), u = W.UNI[kind], hk = o.hat ?? u.hat, h = m.userData.rig.head, n0 = h.children.length;
  if (hk !== 'none') W.hat(h, hk, { col: o.hatC ?? u.col }); const g = new THREE.Group(); h.add(g); h.children.slice(n0).filter(c => c !== g).forEach(c => g.add(c));
  g.position.y = o.lift ?? .018; g.rotation.z = o.tilt ?? .1; m.userData.hatG = g; return m; }
function sub(set) { const g = new THREE.Group(); SETS[set].add(g); return g; }

export async function build() {
  Z.buildAll(['front41', 'pocket', 'enclosure', 'filtration', 'interrog', 'office', 'court', 'cell', 'station', 'village']);
  const E = 'enclosure';
  // --- cue 0: liberation at the camp gate (spring 1945) ---
  U.lib = sub(E);
  U.libJeep = add(U.lib, W.jeep(), 76, 0, -.6, Math.PI);
  U.libGI = [0, 1].map(i => man(U.lib, 'gi', 74 - i * 1.8, -2.4 + i * 4.4, Math.PI, { seed: 950 + i }));
  U.libPow = [['pow', 55.5, -2.6], ['powBare', 54.6, -1.2], ['pow', 55.8, 1.4], ['powBare', 54.2, 2.6], ['pow', 53.0, -3.4], ['pow', 53.2, .4]].map(([k, x, z], i) => man(U.lib, k, x, z, facing([1, -z * .05]), { rifle: false }));
  U.libPon = man(U.lib, 'general', 56.6, .2, 0, PON({ rifle: false }));
  U.libCrowd = W.crowd(220, 10, 52, -34, 34, { sit: .15, seed: 61, face: 0, spread: 1.2 }); U.lib.add(U.libCrowd); U.libCrowd.userData.pts.forEach(p => { if (p.x > 44) p.x -= 14; }); U.libCrowd.userData.update(0);
  // --- cue 20: sick men inside the wire ---
  const clear = (cr, x, z, r) => cr.userData.pts.forEach((p, i) => { if (Math.hypot(p.x - x, p.z - z) < r) { p.x = -50 + (i % 30) * 3.3; p.z = -30 + (i % 7); } });
  clear(U.encCrowd, 40, 22, 15); clear(U.encCrowd, -53, 0, 10); U.encCrowd.userData.update(0);
  U.sick = sub(E);
  U.sk = { lying: man(U.sick, 'powBare', 39.5, 24.4, facing([1, 0]), { rifle: false, seed: 1201 }), carer: man(U.sick, 'pow', 40.4, 23.3, facing([0, 1]), { rifle: false, seed: 1202 }),
    hug: man(U.sick, 'powBare', 36.6, 21.6, facing([.5, 1]), { rifle: false, seed: 1203 }), cough: man(U.sick, 'pow', 37.6, 24.2, facing([1, .7]), { rifle: false, seed: 1204 }), legs: man(U.sick, 'pow', 43.2, 24.3, facing([-.6, 1]), { rifle: false, seed: 1205 }) };
  U.sk2 = [[34.2, 18.6, 'pow', [.6, 1]], [44.8, 19.4, 'powBare', [-.5, 1]], [39.0, 17.6, 'powBare', [0, 1]], [42.0, 16.8, 'pow', [-.3, 1]]].map(([x, z, k, f], i) => man(U.sick, k, x, z, facing(f), { rifle: false, seed: 1210 + i }));
  { const cup = mesh(new THREE.CylinderGeometry(.04, .035, .1, 10), toon(0x6a6a62), [0, -.33, .02], [0, 0, 0], hand(U.sk.carer)); }
  // --- cue 21: winter labour outside the wire ---
  // raised snow field (top y = LY) with a real trench cut into it, so shovels dig below the snow line
  U.lab = sub(E); const LY = .6, snowM = toon(0xe6eaee), earth = toon(0x4a3a2c), dkE = toon(0x2e241c); U.LY = LY;
  const slab = (x0, x1, z0, z1) => mesh(new THREE.BoxGeometry(x1 - x0, LY, z1 - z0), snowM, [(x0 + x1) / 2, LY / 2, (z0 + z1) / 2], [0, 0, 0], U.lab);
  slab(62, 200, -80, -1.9); slab(62, 200, -.5, 80); slab(62, 92, -1.9, -.5); slab(120, 200, -1.9, -.5);
  mesh(new THREE.PlaneGeometry(28, 1.4), dkE, [106, .03, -1.2], [-Math.PI / 2, 0, 0], U.lab);
  for (const z of [-1.88, -.52]) mesh(new THREE.BoxGeometry(28, LY - .02, .03), earth, [106, LY / 2, z], [0, 0, 0], U.lab);
  for (const x of [92.02, 119.98]) mesh(new THREE.BoxGeometry(.03, LY - .02, 1.4), earth, [x, LY / 2, -1.2], [0, 0, 0], U.lab);
  { const r = rng(5); for (let i = 0; i < 16; i++) mesh(new THREE.SphereGeometry(1, 10, 6, 0, Math.PI * 2, 0, Math.PI / 2), toon(i % 3 ? 0x5a4838 : 0x6a5848), [92.5 + i * 1.75, LY, -3.3 + r() * .3], [0, r() * 3, 0], U.lab).scale.set(.75, .2 + r() * .08, .45); }
  { const wl = W.wireLine([76, 14], [136, 14], { h: 2.6 }); wl.position.y = LY; U.lab.add(wl); const tw2 = W.watchtower({ beam: false }); at(tw2, 120, LY, 19, Math.PI / 2); U.lab.add(tw2);
    const hb = W.hut(14, 6); at(hb, 96, LY, 22); U.lab.add(hb); const r = rng(12); for (let i = 0; i < 10; i++) mesh(new THREE.CylinderGeometry(.18, .22, .25, 8), toon(0x3a2e22), [80 + r() * 50, LY + .1, 4 + r() * 8], [0, 0, 0], U.lab); }
  U.labMen = [0, 1, 2, 3, 4, 5].map(i => { const m = man(U.lab, i % 2 ? 'powBare' : 'pow', 95.5 + i * 2.5, -.28, facing([0, -1]), { rifle: false, seed: 1300 + i, y: LY }); const s = shovel(); s.position.set(0, -.31, 0); s.rotation.z = -.9; hand(m).add(s); return m; });
  U.labFallen = man(U.lab, 'powBare', 110.6, 1.7, facing([1, .3]), { rifle: false, seed: 1310, y: LY });
  U.labGuards = [man(U.lab, 'ger', 113.2, 3.0, facing([-1, -.6]), { seed: 1320, y: LY }), man(U.lab, 'ger', 93.2, 3.4, facing([1, -.8]), { seed: 1321, y: LY })];
  U.snow = L.fx(L.snowfall(3500, [70, 26, 50], [0, 0, 0]));
  // --- cue 23/24: unmarked graves in the snow (outside, behind the huts) ---
  U.grv = sub(E); mesh(new THREE.PlaneGeometry(120, 120), toon(0xe4e8ec), [130, .035, 80], [-Math.PI / 2, 0, 0], U.grv);
  { const r = rng(9); for (let j = 0; j < 6; j++) for (let i = 0; i < 9; i++) { const x = 104 + i * 5.2 + r() * .6, z = 64 + j * 4.6; const mo = mesh(new THREE.SphereGeometry(1, 12, 6, 0, Math.PI * 2, 0, Math.PI / 2), toon(0xd8dce2), [x, 0, z], [0, 0, 0], U.grv); mo.scale.set(1.9, .32, .9);
    if ((i + j) % 3 === 0) { const st = mesh(new THREE.BoxGeometry(.08, 1.0, .08), toon(0x4a3a2a), [x - 1.6, .5, z], [0, 0, (r() - .5) * .2], U.grv); } }
    for (let i = 0; i < 12; i++) { const b = new THREE.Group(); mesh(new THREE.CylinderGeometry(.12, .18, 9, 6), toon(0xe8e4da), [0, 4.5, 0], [0, 0, 0], b); for (let k = 0; k < 5; k++) mesh(new THREE.BoxGeometry(.2, .05, .05), toon(0x2a2a2a), [0, 1 + k * 1.6, 0], [0, k, 0], b); add(U.grv, b, 96 + i * 6 + r() * 3, 0, 98 + r() * 6); } }
  // --- cue 25: survivor at the wire; cue 26: walking out toward an NKVD officer at dusk ---
  U.surv = sub(E); U.svMan = man(U.surv, 'powBare', -58.7, .3, Math.PI, { rifle: false, seed: 1401 });
  { const r = U.svMan.userData.rig; r.spine.scale.set(.7, 1, .68); r.head.scale.set(1.3, 1.02, 1.13); r.legs.forEach(l => l.hip.scale.set(.68, 1, .68)); } // starved: narrow chest, thin limbs, narrow face
  U.svWalk = man(U.surv, 'pow', 56, 0, 0, { rifle: false, seed: 1402 }); U.svNkvd = man(U.surv, 'nkvd', 71, 1.6, Math.PI, { rifle: false, seed: 1403 });
  U.svFlag = add(U.surv, W.flagPole(6, W.sovDraw), 74, 0, -3.2);
  // --- cue 1: officers' barracks interior (built inside the interrog set, 40 m away) ---
  const I = 'interrog'; { const rm = P_room(); add(I, rm, 40, 0, 0); }
  for (let i = 0; i < 4; i++) add(I, bunk(), 36.4 + i * 2.4, 0, -2.35);
  U.brPon = man(I, 'general', 38.8, -1.78, facing([0, 1]), PON({ rifle: false, hat: 'none' }));
  U.brLie = man(I, 'sovOff', 42.2, -2.35, 0, { rifle: false, hat: 'none', seed: 1501 }); U.brLie.rotation.y = 0;
  U.brWin = man(I, 'sovOff', 43.8, .6, facing([0, -1]), { rifle: false, seed: 1502 });
  U.brStool = mesh(new THREE.BoxGeometry(.4, .45, .4), toon(0x5a4630), [36.6, .225, -.6], [0, 0, 0], SETS[I]);
  U.brCard = man(I, 'sovOff', 36.6, -.6, facing([1, -1]), { rifle: false, hat: 'none', seed: 1503 });
  { const w = mesh(new THREE.PlaneGeometry(1.0, .8), new THREE.MeshBasicMaterial({ color: 0xc8d4dc }), [42.6, 1.9, -2.92], [0, 0, 0], SETS[I]); w.userData.noToon = true;
    for (let i = 0; i < 3; i++) mesh(new THREE.BoxGeometry(.04, .84, .04), toon(0x2a2a2a), [42.25 + i * .35, 1.9, -2.9], [0, 0, 0], SETS[I]); mesh(new THREE.BoxGeometry(1.04, .04, .04), toon(0x2a2a2a), [42.6, 1.9, -2.9], [0, 0, 0], SETS[I]); }
  { const st = new THREE.Group(); mesh(new THREE.CylinderGeometry(.3, .3, 1.1, 14), toon(0x2a2a28), [0, .55, 0], [0, 0, 0], st); mesh(new THREE.CylinderGeometry(.06, .06, 1.9, 8), toon(0x2a2a28), [0, 2.0, 0], [0, 0, 0], st); add(I, st, 44.2, 0, -1.8); }
  // --- cue 4: night arrest — black car in the village street ---
  U.car = add('village', emka(), -4, 0, .6, 0);
  U.arPon = man('village', 'general', 6, .6, Math.PI, PON({ rifle: false }));
  U.arN = [man('village', 'nkvd', 6.2, -.35, Math.PI, { rifle: false, seed: 1601 }), man('village', 'nkvd', 6.2, 1.55, Math.PI, { rifle: false, seed: 1602 })];
  U.arDriver = man('village', 'nkvd', -.6, -1.0, facing([1, .25]), { rifle: false, seed: 1603 });
  // --- cue 5: tribunal — judges stand behind the bench; Ponedelin in the dock with two guards ---
  U.crtTrib.children.forEach(c => { if (c.isGroup && Math.abs(c.position.z + .5) < .01) c.visible = false; });
  U.judges = [-1.8, 0, 1.8].map((z, i) => man('court', 'judge', -7.75, z, 0, { rifle: false, y: .4, seed: 1701 + i }));
  U.judgePaper = paper(U.judges[1], .21, .3, 1);
  U.ctPon = man('court', 'general', 3.35, -4, Math.PI, PON({ rifle: false, hat: 'none', y: .2 }));
  U.ctG = [man('court', 'nkvd', 3.2, -5.65, facing([0, 1]), { rifle: true, seed: 1711 }), man('court', 'nkvd', 3.2, -2.35, facing([0, -1]), { rifle: true, seed: 1712 })];
  U.ctPublic = W.crowd(40, 7, 12, -2, 4, { sit: 1, seed: 73, face: Math.PI, spread: .3, cols: [0x6a6648, 0x7e7652, 0x3a3a3e] }); U.ctPublic.position.y = .0; SETS.court.add(U.ctPublic); U.ctPublic.visible = false;
  // --- cue 6: cell ---
  U.clPon = man('cell', 'general', -.72, -.2, 0, PON({ rifle: false, hat: 'none' }));
  U.clGuard = man('cell', 'nkvd', 0, 3.1, 0, { rifle: true, seed: 1801 });
  // --- cue 7: filtration officer at the table ---
  U.fiOff = man('filtration', 'nkvd', -1.3, 0, 0, { rifle: false, seed: 1901 });
  // --- cue 8: interrogation ---
  U.inOff = add(I, sol('nkvd', { rifle: false, seed: 2001, lift: .03, tilt: .24 }), -1.05, 0, 0, 0); U.inPow = man(I, 'powBare', 1.35, 0, Math.PI, { rifle: false, seed: 2002 });
  // --- cue 2: station: the crowd turns to face the arriving train; loco smoke ---
  U.stCrowd.userData.pts.forEach(p => p.ry = Math.PI / 2 + (p.ry + Math.PI / 2) * .5); U.stCrowd.userData.update(0);
  U.stSmoke = L.fx(L.smoke(V3(0, 0, 0), { n: 34, color: 0xd8d8d4, wind: [-3, .4], rise: 9, size: 1.6, grow: 4, life: 4, opacity: .8 }));
  U.stWait = [0, 1, 2].map(i => man('station', i ? 'civ' : 'nkvd', 28 + i * 1.6, 5.3 + i * .9, Math.PI / 2, { rifle: !i, seed: 2101 + i, y: .9 }));
  // --- cue 11: retreating riflemen ---
  U.rt = [['sov', 0, .2], ['sovH', -1.6, -1.1], ['sov', -2.4, 1.2], ['sovH', -4.2, -.3], ['sov', -5.6, 1.6], ['sov', -6.4, -1.4], ['sovH', -8.2, .6], ['sov', -9.0, -.8]].map(([k, x, z], i) => man('front41', k, x, z, 0, { seed: 2201 + i, rifle: i % 3 !== 2 }));
  bandage(U.rt[4]);
  // --- cue 14: last stand at the sandbags (x=20, facing -x) ---
  U.ls = [6.0, 8.2, 10.6, 13.0, 15.4].map((z, i) => man('front41', i % 2 ? 'sovH' : 'sov', 21.65, z, Math.PI, { seed: 2301 + i, rifle: true })); U.ls.forEach(m => m.userData.rifle && m.userData.rifle.scale.setScalar(1.3));
  { const sb = L.sandbags(13, 3); add('front41', sb, 20.2, 0, 10.7, Math.PI / 2); U.lsBags = sb; }
  U.lsFlash = U.ls.map(() => { const f = L.fx(L.fire(4, .6)); return f; });
  // --- cue 16: hands up in the wheat; German rifleman ---
  U.huSov = man('front41', 'sov', -19.8, 17.0, facing([-1, -.75]), { rifle: false, seed: 2401, y: .8 }); U.huGer = man('front41', 'ger', -25.0, 15.6, facing([1, -.05]), { seed: 2402, y: .8 });
  // --- cue 13: pocket — men behind an earth berm, short of everything ---
  const PK = 'pocket';
  { const sh = new THREE.Shape(); sh.moveTo(-1.5, 0); sh.lineTo(-.5, 1.1); sh.lineTo(.4, 1.1); sh.lineTo(1.2, 0); const geo = new THREE.ExtrudeGeometry(sh, { depth: 14, bevelEnabled: false }); geo.translate(0, 0, -7); mesh(geo, toon(0x5a4a34), [57.6, 0, -8], [0, 0, 0], SETS[PK]); }
  U.pt = { crate: add(PK, crate(true), 59.4, 0, -9.4, .3), sitA: man(PK, 'sovH', 59.15, -7.9, facing([1, -.2]), { seed: 2501, rifle: false }), wounded: man(PK, 'sov', 59.15, -5.6, facing([1, .2]), { seed: 2502, rifle: false }),
    medic: man(PK, 'sov', 59.9, -4.3, facing([-.2, -1]), { seed: 2503, rifle: false }), kneel: man(PK, 'sovH', 60.0, -10.4, facing([1, .6]), { seed: 2504, rifle: false }), look: man(PK, 'sovH', 58.6, -12.4, Math.PI, { seed: 2505 }) };
  bandage(U.pt.wounded); { const br = mesh(new THREE.BoxGeometry(.1, .05, .07), toon(0x6a4a2a), [.02, -.34, 0], [0, 0, 0], hand(U.pt.sitA)); }
  { const r = rng(3); for (let i = 0; i < 6; i++) mesh(new THREE.CylinderGeometry(.012, .012, .05, 6), toon(0xb08a3a), [59.6 + r() * .6, .02, -8.6 + r() * .6], [Math.PI / 2, r() * 6, 0], SETS[PK]); }
  // ragged wheat fringe along both field edges so the field doesn't read as a raised slab with a hard edge (cues 15/17)
  { const r = rng(44), n = 1400, M4 = new THREE.Matrix4(), Q = new THREE.Quaternion(); [[14, 0xa89a58], [-14, 0xb8a860]].forEach(([ze, col]) => { const im = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(.5, 0), toon(new THREE.Color(col).multiplyScalar(.9).getHex()), n);
    for (let i = 0; i < n; i++) { Q.setFromEuler(new THREE.Euler(0, r() * 6, 0)); const sc = .55 + r() * .5, h = .45 + r() * .55; M4.compose(V3(-120 + i * 240 / n + r() * .2, h * .5, ze - Math.sign(ze) * (.15 + r() * .1) + Math.sign(ze) * (r() - .6) * .5), Q, V3(sc, h, sc * .8)); im.setMatrixAt(i, M4); } SETS[PK].add(im); }); }
  // --- cue 15: wounded and unconscious being taken ---
  U.cw = { lying: man(PK, 'sov', -43.4, 9.4, facing([1, 0]), { seed: 2601, rifle: false }), prone: man(PK, 'sovH', -48.4, 10.6, facing([1, .3]), { seed: 2602, rifle: false }),
    sitter: man(PK, 'sov', -41.2, 10.3, facing([-.5, -1]), { seed: 2603, rifle: false }), g1: man(PK, 'ger', -42.4, 12.3, facing([-.3, -1]), { seed: 2604 }), g2: man(PK, 'ger', -46.6, 12.4, facing([.3, -1]), { seed: 2605 }) };
  bandage(U.cw.sitter); bandage(U.cw.lying);
  // --- cue 17: German officer; cue 18: close prisoners in the column ---
  U.goOff = man(PK, 'gerOff', 8, 11.2, facing([.55, -1]), { rifle: false, seed: 2701 }); U.goClip = paper(U.goOff, .24, .32, 0);
  U.goSold = man(PK, 'ger', 5.2, 11.0, facing([1, -.6]), { seed: 2702 });
  U.pc = [['pow', 0, 3.3], ['powBare', -1.4, 4.2], ['pow', -2.6, 3.1], ['powBare', -3.9, 4.0], ['pow', -5.4, 3.4]].map(([k, x, z], i) => man(PK, k, x, z, Math.PI, { seed: 2801 + i, rifle: false }));
  U.pcG = man(PK, 'ger', -1, 1.6, Math.PI, { seed: 2810 });
  U.pcX = []; [2.8, 3.8, 4.8].forEach((z, f) => { for (let r = 0; r < 6; r++) U.pcX.push(man(PK, (r + f) % 2 ? 'powBare' : 'pow', 1.6 + r * 1.5 + f * .35, z, Math.PI, { seed: 2820 + f * 10 + r, rifle: false })); });
  U.goCol = [0, 1, 2, 3, 4, 5, 6, 7, 8].map(i => man(PK, i % 2 ? 'powBare' : 'pow', 0, 12.9 + (i % 2) * .7, Math.PI, { seed: 2850 + i, rifle: false }));
  // dropped rifles in the pocket: lay them flat (yaw after the tilt)
  U.pkRifles = []; SETS[PK].children.forEach(c => { if (c.isGroup && Math.abs(c.rotation.x - Math.PI / 2) < 1e-6 && Math.abs(c.position.y - .04) < 1e-6) { c.rotation.order = 'YXZ'; c.position.y = .022; U.pkRifles.push(c); } });
  { const n = 260, im = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(.5, 0), toon(new THREE.Color(0xa89a58).multiplyScalar(.9).getHex()), n), r = rng(44), M4 = new THREE.Matrix4(), Q = new THREE.Quaternion();
    for (let i = 0; i < n; i++) { const x = i < 150 ? lerp(-62, -28, r()) : lerp(-4, 28, r()); Q.setFromEuler(new THREE.Euler(r(), r() * 6, r())); const sc = .55 + r() * .4; M4.compose(V3(x, .35 + r() * .3, 14.1 + r() * .35), Q, V3(sc, sc * .95, sc * .7)); im.setMatrixAt(i, M4); } SETS[PK].add(im); }
  // cue 13: ammunition box seat for the kneeling man
  U.ptSeat = mesh(new THREE.BoxGeometry(.5, .42, .4), toon(0x4a5a34), [60.0, .21, -10.4], [0, -Math.atan2(.6, 1), 0], SETS[PK]);
  // cue 0: heavier wire fence running from the gate posts
  const fenceLine = (a, b) => { const g = new THREE.Group(), len = Math.hypot(b[0] - a[0], b[1] - a[1]), n = Math.ceil(len / 2.6), post = toon(0x3e3024), wire = toon(0x1e1e1e);
    for (let i = 0; i <= n; i++) { mesh(new THREE.BoxGeometry(.16, 3.0, .16), post, [i * len / n, 1.5, 0], [0, 0, 0], g); mesh(new THREE.BoxGeometry(.1, .7, .1), post, [i * len / n, 3.2, -.2], [-.6, 0, 0], g); }
    for (let k = 0; k < 8; k++) mesh(new THREE.BoxGeometry(len, .03, .03), wire, [len / 2, .25 + k * .37, 0], [0, 0, 0], g);
    for (let k = 0; k < 2; k++) mesh(new THREE.BoxGeometry(len, .03, .03), wire, [len / 2, 3.25 + k * .2, -.32 - k * .12], [0, 0, 0], g);
    g.position.set(a[0], 0, a[1]); g.rotation.y = -Math.atan2(b[1] - a[1], b[0] - a[0]); return g; };
  U.lib.add(fenceLine([60.3, 4.4], [60.3, 34])); U.lib.add(fenceLine([60.3, -34], [60.3, -4.4]));
  { const sign = L.plate(3.2, .7, W.TT(['STALAG'], { w: 1024, h: 220, bg: '#2a241c', fg: '#e8e0cc', size: 110 }), U.lib, [60.5, 3.15, 0], [0, Math.PI / 2, 0]); }
  // cue 4: December snow in the village (ground, street, roofs)
  U.vSnow = sub('village'); mesh(new THREE.PlaneGeometry(160, 60), toon(0xdfe4ec), [0, .04, 0], [-Math.PI / 2, 0, 0], U.vSnow);
  U.vilIzbas.forEach(iz => { iz.children.filter(c => c.isMesh && c.geometry.type === 'ExtrudeGeometry').forEach(rf => { const sn = new THREE.Mesh(rf.geometry, toon(0xeef2f6)); sn.position.copy(rf.position); sn.rotation.copy(rf.rotation); sn.position.y += .07; sn.scale.set(1.01, 1.0, 1.0); sn.castShadow = true; iz.add(sn); }); });
  U.snowV = L.fx(L.snowfall(3000, [40, 16, 30], [0, 0, 0]));
  // cue 7: more real returnees in the near queue; capsule crowds pushed away from the camera
  U.fiExtra = [0, 1, 2, 3, 4, 5].map(i => man('filtration', i % 2 ? 'pow' : 'powBare', 7.7 + i * 1.1, (i % 2) * .15 - .05, Math.PI, { rifle: false, seed: 1910 + i }));
  U.filQueue.userData.pts.forEach(p => { if (p.x < 15) p.x += 26; }); U.filQueue.userData.update(0);
  U.filCrowd.userData.pts.forEach(p => { if (p.x < 28 && p.z < 18) p.x += 28; }); U.filCrowd.userData.update(0);
  // cue 8: a painted portrait (generic officer) in the frame on the wall
  { const tex = L.textTex([['', 10, 10]], { w: 256, h: 340, bg: '#4a4236', border: false, draw: x => { x.fillStyle = '#5a4a3a'; x.fillRect(40, 220, 176, 120); x.fillStyle = '#6a6448'; x.fillRect(56, 236, 144, 104); x.fillStyle = '#c89a78'; x.beginPath(); x.ellipse(128, 140, 54, 68, 0, 0, 7); x.fill();
      x.fillStyle = '#2a2018'; x.beginPath(); x.ellipse(128, 92, 58, 30, 0, Math.PI, 0); x.fill(); x.fillStyle = '#f2ece0'; for (const ex of [106, 150]) { x.beginPath(); x.ellipse(ex, 136, 10, 6, 0, 0, 7); x.fill(); } x.fillStyle = '#2a1a10'; for (const ex of [106, 150]) { x.beginPath(); x.arc(ex, 136, 4.5, 0, 7); x.fill(); }
      x.fillRect(96, 122, 22, 4); x.fillRect(139, 122, 22, 4); x.fillStyle = '#3a2a1e'; x.fillRect(110, 172, 36, 9); x.strokeStyle = '#8a5a48'; x.lineWidth = 3; x.beginPath(); x.moveTo(114, 192); x.lineTo(142, 192); x.stroke(); x.fillStyle = '#c8a040'; x.fillRect(84, 250, 16, 10); x.fillRect(156, 250, 16, 10); } });
    L.plate(.82, 1.1, tex, SETS[I], [-3.355, 2.2, 0], [0, Math.PI / 2, 0]); }
}
function P_room() { const g = new THREE.Group(); const w = 10, d = 6, h = 3.0, wall = toon(0x6a5a46), fl = toon(0x4a3a2a);
  mesh(new THREE.BoxGeometry(w, .1, d), fl, [0, -.05, 0], [0, 0, 0], g); mesh(new THREE.BoxGeometry(w, .1, d), toon(0x5a4a38), [0, h + .05, 0], [0, 0, 0], g);
  mesh(new THREE.BoxGeometry(w, h, .15), wall, [0, h / 2, -d / 2], [0, 0, 0], g); for (const s of [-1, 1]) mesh(new THREE.BoxGeometry(.15, h, d), wall, [s * w / 2, h / 2, 0], [0, 0, 0], g);
  for (let i = 0; i < 12; i++) mesh(new THREE.BoxGeometry(.04, h, .02), toon(0x4a3c2c), [-w / 2 + .4 + i * .84, h / 2, -d / 2 + .09], [0, 0, 0], g); // plank seams
  for (let i = 0; i < 5; i++) mesh(new THREE.BoxGeometry(.18, .18, d), toon(0x3e2e1e), [-w / 2 + 1 + i * 2, h - .1, 0], [0, 0, 0], g); // rafters
  return g; }

// ---------- visibility helpers ----------
function enc(o = {}) { U.encCrowd.visible = o.crowd ?? true; U.encCrowd2.visible = !!o.crowd2; U.encGuards.forEach(g => g.visible = o.guards ?? true); U.encTowers.forEach(x => x.userData.beam && (x.userData.beam.visible = false));
  U.lib.visible = !!o.lib; U.sick.visible = !!o.sick; U.lab.visible = !!o.lab; U.grv.visible = !!o.grv; U.surv.visible = !!o.surv; }
const caption = (c, a, s1, s2) => capBlock(c, a, s1, s2);
const crowdT = (cr, t) => cr.userData.update(t);

// ===== 0. camp gate, spring 1945: jeep rolls in, prisoners at the gate, Ponedelin among them =====
SHOTS[0] = (t, lt, d) => { Z.mood('enclosure', { sky: 'spring', fog: [0xd0dce4, .0022], hemi: 1.6, sun: 2.3 }); enc({ lib: true, crowd: false, guards: false }); Z.animate('enclosure', t);
  const p = ease(clamp(lt / (d * .85))); U.libJeep.position.x = lerp(80, 65.2, p); U.libGI.forEach((g, i) => { g.position.x = lerp(78.5, 64.2, p) - i * 1.6; pose(g, t, { walk: p < .98, speed: 6 }); pose(g, t, p < .98 ? { walk: true, port: true } : { port: true }); });
  U.libPow.forEach((m, i) => { pose(m, t, { lean: .05 }); if (i === 1 || i === 3) X.act(m, t + i, 'cheer'); }); pose(U.libPon, t, {}); U.libPon.userData.rig.head.rotation.y = -.15;
  crowdT(U.libCrowd, t);
  Z.ct('enclosure', lt, d, [80.4, 2.2, -11.9, 57.7, 1.57, 2.25], [73.5, 1.95, -9.6, 57, 1.5, 1.8], [37, 34]);
  overlay(c => caption(c, fade(lt, d) * clamp((lt - .15) / .4), 'SPRING 1945', 'A PRISONER-OF-WAR CAMP IN GERMANY')); };

// ===== 1. barracks: Ponedelin on a bunk, four years a prisoner =====
SHOTS[1] = (t, lt, d) => { Z.mood('interrog', { hemi: 1.35 }); U.brCard.visible = U.brStool.visible = false; Z.light(0, 'interrog', 42.6, 2.0, -2.2, 2.4, 0xd8e4f0, 9); Z.light(1, 'interrog', 39, 2.8, 1.5, 1.6, 0xffe6c0, 10); Z.light(2, 'interrog', 39.6, 1.55, -.6, 1.6 + Math.sin(t * 9) * .1, 0xffc890, 4);
  pose(U.brPon, t, { sit: true }); armsFwd(U.brPon, .55, 1.3); headDown(U.brPon, .06 + Math.sin(t * .5) * .03);
  pose(U.brLie, t, {}); lie(U.brLie, true, 1.79); U.brLie.position.x = 43.2; pose(U.brWin, t, {}); U.brWin.userData.rig.head.rotation.z = .1;
  pose(U.brCard, t, { sit: true }); U.brCard.userData.rig.pelvis.position.y = U.brCard.userData.rig.spine.position.y = .47; armsFwd(U.brCard, .8, 1.2); headDown(U.brCard, .3);
  Z.ct('interrog', lt, d, [40.6, 1.75, 1.6, 38.8, .95, -1.8], [40.0, 1.65, .9, 38.8, 1.0, -1.8], [44, 38]);
  overlay(c => { const a = fade(lt, d) * clamp((lt - .4) / .5); capBlock(c, a, 'MAJ. GEN. PAVEL PONEDELIN', 'GERMAN CAPTIVITY, AUGUST 1941 – APRIL 1945', 110, 930); }); };

// ===== 2. a returning train rolls into Brest =====
SHOTS[2] = (t, lt, d) => { Z.mood('station', { sky: 'spring', fog: [0xd0d8e0, .003], hemi: 1.6, sun: 2.0 }); Z.animate('station', t);
  const p = clamp(lt / (d * .9)), x = 20 - 70 * (1 - p) * (1 - p); U.stTrain.position.x = x; U.stTrain.userData.update(x);
  U.stTrain.updateMatrixWorld(true); U.stSmoke.visible = true; const lo = U.stTrain.userData.loco; L.smk(U.stSmoke, lo, lo.userData.chimney, t);
  crowdT(U.stCrowd, t); U.stGuards.forEach(g => pose(g, t, {})); U.stWait.forEach((m, i) => pose(m, t, {}));
  Z.ct('station', lt, d, [40, 2.3, 4.4, 0, 2.0, -.5], [37, 2.2, 4.6, -6, 2.0, -.5], [34, 32]);
  overlay(c => caption(c, fade(lt, d) * clamp((lt - .8) / .5), 'RETURNING EAST', '1945')); };

// ===== 3. condemned in absentia: the case file and the stamp =====
function dossier(c, lt) { const a = clamp(lt / .4), s = ease(clamp(lt / .9)); c.save(); c.fillStyle = `rgba(10,7,5,${.62 * a})`; c.fillRect(0, 0, CW, CH); c.globalAlpha = a;
  c.translate(CW / 2 + 30, CH / 2 - 20 + (1 - s) * 70); c.rotate(.02); const w = 740, h = 900;
  c.shadowColor = 'rgba(0,0,0,.7)'; c.shadowBlur = 40; c.fillStyle = '#c8aa78'; c.fillRect(-w / 2 - 26, -h / 2 + 14, w, h); c.fillStyle = '#ece2c8'; c.fillRect(-w / 2, -h / 2, w, h); c.shadowBlur = 0;
  c.fillStyle = '#2a1a10'; c.textAlign = 'center'; c.font = '700 28px Cinzel, serif'; c.fillText('ВОЕННАЯ КОЛЛЕГИЯ ВЕРХОВНОГО СУДА СССР', 0, -h / 2 + 70);
  c.font = '700 58px Cinzel, serif'; c.fillText('ПРИГОВОР', 0, -h / 2 + 160);
  c.fillStyle = '#5a4a3a'; c.fillRect(-w / 2 + 60, -h / 2 + 210, 200, 250); c.fillStyle = '#3a3028'; c.beginPath(); c.ellipse(-w / 2 + 160, -h / 2 + 300, 52, 64, 0, 0, 7); c.fill(); c.fillRect(-w / 2 + 85, -h / 2 + 380, 150, 80);
  c.textAlign = 'left'; c.fillStyle = '#2a1a10'; c.font = '700 34px serif'; c.fillText('ПОНЕДЕЛИН', -w / 2 + 300, -h / 2 + 250); c.font = '28px serif'; c.fillText('Павел Григорьевич', -w / 2 + 300, -h / 2 + 295); c.fillText('генерал-майор', -w / 2 + 300, -h / 2 + 340); c.fillText('командующий 12-й армией', -w / 2 + 300, -h / 2 + 385);
  c.strokeStyle = '#6a5a48'; c.lineWidth = 3; for (let i = 0; i < 7; i++) { const y = -h / 2 + 520 + i * 44, l = i === 6 ? 240 : 600 - (i % 3) * 50; c.beginPath(); c.moveTo(-300, y); c.lineTo(-300 + l, y); c.stroke(); }
  c.font = '26px serif'; c.fillText('13 октября 1941 г.', -300, h / 2 - 50);
  const k = clamp((lt - 1.5) / .25); if (k > 0) { c.save(); c.translate(60, 220); c.rotate(-.12); const sc = (1 + (1 - k) * 1.3) * .82; c.scale(sc, sc); c.globalAlpha = a * k * .88; c.strokeStyle = '#b41e18'; c.lineWidth = 9; c.strokeRect(-250, -80, 500, 160); c.lineWidth = 3; c.strokeRect(-236, -66, 472, 132);
    c.fillStyle = '#b41e18'; c.textAlign = 'center'; c.font = '700 54px Cinzel, serif'; c.fillText('ЗАОЧНО', 0, -6); c.font = '700 30px Cinzel, serif'; c.fillText('К РАССТРЕЛУ', 0, 44); c.restore(); }
  c.restore(); }
SHOTS[3] = (t, lt, d) => { Z.mood('office'); Z.light(0, 'office', -6.6, 1.4, -.4, 3, 0xffd890, 10); Z.light(1, 'office', 0, 3.6, 0, 4, 0xfff0d8, 20);
  Z.ct('office', lt, d, [-4.2, 1.6, 1.6, -6, .9, 0], [-4.6, 1.5, 1.0, -6.1, .9, -.1], [40, 36]);
  const sh = lt > 1.5 && lt < 1.75 ? (1.75 - lt) * 30 : 0;
  overlay(c => { c.save(); c.translate(Math.sin(lt * 90) * sh, Math.cos(lt * 70) * sh); dossier(c, lt); c.restore(); ptag(c, 'SENTENCED TO DEATH IN ABSENTIA — OCTOBER 1941', CW / 2, CH - 46, 34, '#f2e8d2', clamp((lt - 1.9) / .4) * fade(lt, d)); }); };

// ===== 4. night arrest: the black car waits =====
SHOTS[4] = (t, lt, d) => { Z.mood('village', { sky: 'night', fog: [0x141a2a, .012], hemi: .45, sun: .35, sunPos: [30, 40, -40], hemiCols: [0x5a6a98, 0x141418] });
  Z.light(0, 'village', -1.2, 1.0, .6, 7, 0xfff0c0, 22); Z.light(1, 'village', 1.2, 1.9, .6, 2.2, 0xffe8b8, 7); Z.light(2, 'village', 4, 3, 6, .6, 0x8aa0d0, 14);
  const p = clamp(lt / (d * .95)), x = lerp(7.2, 3.6, p); U.arPon.position.x = x; U.arN.forEach(m => m.position.x = x + .25);
  pose(U.arPon, t, { walk: p < 1, speed: 4.6 }); headDown(U.arPon, .2); U.arN.forEach((m, i) => pose(m, t + i * .4, { walk: p < 1, speed: 4.6 })); pose(U.arDriver, t, {});
  U.snowV.visible = true; U.snowV.position.copy(Z.wp('village', 1 - t * .6, 0, 2)); U.snowV.userData.update(t);
  Z.ct('village', lt, d, [-1.2, 2.6, 9.4, -1.8, 1.1, .3], [-1.9, 2.45, 8.8, -1.4, 1.1, .3], [48, 45]);
  overlay(c => caption(c, fade(lt, d) * clamp((lt - .4) / .5), 'DECEMBER 1945', 'ARRESTED')); };

// ===== 5. tribunal, August 1950 =====
SHOTS[5] = (t, lt, d) => { Z.mood('court'); Z.light(0, 'court', -6, 4, 0, 8, 0xfff0d8, 22); Z.light(1, 'court', 4, 4, -2, 5, 0xfff0d8, 18);
  U.judges.forEach((m, i) => { pose(m, t, {}); if (i === 1) { const r = m.userData.rig; r.arms[1].sh.rotation.z = 1.0; r.arms[1].el.rotation.z = .9; r.head.rotation.z = -.25 + Math.sin(t * .6) * .05; } });
  pose(U.ctPon, t, {}); headDown(U.ctPon, .12); U.ctG.forEach(g => pose(g, t, { port: false }));
  Z.ct('court', lt, d, [9.0, 2.15, -4.9, -7.6, 1.85, -.7], [8.0, 2.05, -4.6, -7.6, 1.9, -.8], [38, 32]);
  overlay(c => caption(c, fade(lt, d) * clamp((lt - .6) / .5), 'MOSCOW — AUGUST 1950', 'SENTENCED TO DEATH FOR TREASON')); };

// ===== 6. the cell =====
SHOTS[6] = (t, lt, d) => { Z.mood('cell'); Z.light(0, 'cell', .3, 2.4, -1.4, 3, 0xc8d8f0, 6); Z.light(1, 'cell', 0, 2.9, 4, 3, 0xffe0a0, 8);
  pose(U.clPon, t, { sit: true }); const r = U.clPon.userData.rig; r.pelvis.position.y = r.spine.position.y = .58; r.spine.rotation.z = -.35; armsFwd(U.clPon, .75, 1.0); headDown(U.clPon, .5);
  const gx = lerp(-4.5, 4.5, clamp(lt / 2.6)); U.clGuard.position.set(gx, 0, 3.0); U.clGuard.visible = lt < 2.6; pose(U.clGuard, t, { walk: true, speed: 5.5 });
  { const k = clamp(lt / d); Z.ct('cell', 0, 1, [lerp(1.9, .1, k), lerp(1.7, 1.45, k), lerp(5.6, 4.2, k), -.7, .95, -.3], [lerp(1.9, .1, k), lerp(1.7, 1.45, k), lerp(5.6, 4.2, k), -.7, .95, -.3], [lerp(38, 30, k), lerp(38, 30, k)]); } };

// ===== 7. returnees at the filtration camp =====
SHOTS[7] = (t, lt, d) => { Z.mood('filtration'); Z.animate('filtration', t); crowdT(U.filQueue, t); crowdT(U.filCrowd, t); U.filQueueMen.forEach((m, i) => pose(m, t + i, {})); U.fiExtra.forEach((m, i) => { pose(m, t + i * 1.3, {}); headDown(m, .08); }); pose(U.fiOff, t, { sit: true, write: true }); U.fiOff.userData.rig.head.rotation.z = -.15;
  Z.ct('filtration', lt, d, [-3.6, 1.9, 7.6, 7, 1.5, 0], [-1.7, 1.8, 6.4, 7, 1.4, 0], [38, 33]);
  overlay(c => caption(c, fade(lt, d) * clamp((lt - .8) / .5), '1945', 'MILLIONS OF RETURNING PRISONERS')); };

// ===== 8. interrogation: explain yourself =====
SHOTS[8] = (t, lt, d) => { Z.mood('interrog'); const sw = Math.sin(t * 1.3) * .07; U.intBulb.rotation.z = sw; Z.light(0, 'interrog', -.45, .95, -.25, .55, 0xffd890, 3); Z.light(1, 'interrog', .3 + sw * 1.2, 2.1, .5, .9, 0xfff0c8, 8);
  pose(U.inOff, t, { sit: true, write: true }); U.inOff.userData.rig.head.rotation.z = -.1 + Math.sin(t * .8) * .04; pose(U.inPow, t, { sit: true }); armsFwd(U.inPow, .5, .9); headDown(U.inPow, .15 + Math.sin(t * .7) * .05);
  Z.light(2, 'interrog', .9, 1.7, .6, .5, 0xffe0b8, 3); const a = lerp(.4, -.3, clamp(lt / d)); Z.ct('interrog', 0, 1, [Math.cos(a) * .2 + 2.6 * Math.sin(a + 1.3), 1.55, 2.6 * Math.cos(a + 1.3) + .3, .2, 1.05, 0], [Math.cos(a) * .2 + 2.6 * Math.sin(a + 1.3), 1.55, 2.6 * Math.cos(a + 1.3) + .3, .2, 1.05, 0], [38, 38]); };

// ===== 9. back to 1941: dawn on the border =====
SHOTS[9] = (t, lt, d) => { Z.mood('front41', { sky: 'dusk', fog: [0xd8a888, .0035], hemi: 1.3, sun: 1.6, sunPos: [60, 14, -30] }); Z.animate('front41', t); hideFront();
  U.f41Pz.forEach((p, i) => p.position.x = -70 - i * 18 + lt * 2.2);
  Z.ct('front41', lt, d, [32, 2.4, -12, -15, 2.5, -2], [28, 4.6, -15.5, -15, 2.2, -2], [40, 42]);
  OV.fade = 1 - clamp(lt / 1.4);
  overlay(c => { const a = clamp((lt - 1.0) / .8) * fade(lt, d); if (a <= 0) return;     plateBox(c, CW / 2 - 330, CH / 2 - 150, 660, 320, a); PM.tag(c, '1941', CW / 2, CH / 2 + 20, 150, '#f2c050', a); PM.tag(c, 'THE CATASTROPHE', CW / 2, CH / 2 + 120, 40, '#f2e8d2', a); }); };
function hideFront() { U.rt.forEach(m => m.visible = false); U.ls.forEach(m => m.visible = false); U.huSov.visible = U.huGer.visible = false; U.f41Inf.visible = true; }

// ===== 10. map: the invasion =====
SHOTS[10] = (t, lt, d) => { OV.noGL = true; overlay(c => PM.barbarossa(c, lt, d, { date: '22 JUNE 1941' })); };

// ===== 11. the Red Army falls back =====
SHOTS[11] = (t, lt, d) => { Z.mood('front41', { sky: 'smoke', fog: [0xa08068, .004], hemi: 1.3, sun: 1.8 }); Z.animate('front41', t); hideFront(); U.rt.forEach(m => m.visible = true); U.f41Inf.visible = false;
  const off = lt * 1.25; U.rt.forEach((m, i) => { m.position.x = [0, -1.6, -2.4, -4.2, -5.6, -6.4, -8.2, -9.0][i] + off; pose(m, t + i * .37, { walk: true, speed: 5.6, lean: .08, port: i % 3 === 0 }); if (i === 4) { headDown(m, .2); } });
  U.f41Pz.forEach((p, i) => p.position.x = -48 - i * 18 + lt * 2.5);
  [[.5, -12, 5], [1.8, -18, -6], [2.9, -8, 9]].forEach(([tb, x, z], i) => { const b = U.f41Blasts[i]; b.position.set(x, 0, z); b.userData.update(lt - tb); });
  Z.ct('front41', lt, d, [14, 1.7, 6.5, -4, 1.4, -.5], [16.5, 1.8, 5.5, -1, 1.4, -.5], [36, 34]); };

// ===== 12. map: armoured pincers close =====
SHOTS[12] = (t, lt, d) => { OV.noGL = true; overlay(c => PM.cauldrons(c, lt, d)); };

// ===== 13. inside the pocket: an empty ammunition box, a bandage, a crust =====
SHOTS[13] = (t, lt, d) => { Z.mood('pocket'); Z.animate('pocket', t); pk({ pt: true });
  const P = U.pt; pose(P.sitA, t, {}); groundSit(P.sitA, 'out'); P.sitA.userData.rig.arms[1].sh.rotation.z = 1.2; P.sitA.userData.rig.arms[1].el.rotation.z = 1.3 + Math.sin(t * 1.2) * .1; headDown(P.sitA, .15);
  pose(P.wounded, t, {}); groundSit(P.wounded, 'out'); headDown(P.wounded, .3); P.wounded.userData.rig.spine.rotation.z = -.2;
  pose(P.medic, t, { kneel: true }); armsFwd(P.medic, 1.15, .9 + Math.sin(t * 3) * .12);
  pose(P.kneel, t, { sit: true }); const kr = P.kneel.userData.rig; kr.pelvis.position.y = kr.spine.position.y = .5; kr.arms[1].sh.rotation.z = 1.0; kr.arms[1].el.rotation.z = .6; headDown(P.kneel, .22);
  pose(P.look, t, { kneel: true, aim: true });
  Z.ct('pocket', lt, d, [63.6, 1.25, -14.6, 59.4, .7, -8.2], [64.4, 1.2, -12.2, 59.4, .7, -7.4], [38, 34]);
  overlay(c => caption(c, fade(lt, d) * clamp((lt - .6) / .5), 'UMAN POCKET', 'AUGUST 1941')); };
function pk(o) { U.pkColumn.visible = !!o.col; U.pkGuards.visible = !!o.col; Object.values(U.pt).forEach(m => m.visible = !!o.pt); Object.values(U.cw).forEach(m => m.visible = !!o.cw);
  U.goOff.visible = U.goSold.visible = !!o.go; U.pc.forEach(m => m.visible = !!o.pc); U.pcG.visible = !!o.pc;
  U.pcX.forEach(m => m.visible = !!o.pc); U.goCol.forEach(m => m.visible = !!o.go); U.pkRifles.forEach(r => r.visible = !!o.rifles); U.ptSeat.visible = !!o.pt; }

// ===== 14. last stand behind the sandbags =====
SHOTS[14] = (t, lt, d) => { Z.mood('front41', { sky: 'dusk', fog: [0x9a7060, .004], hemi: 1.1, sun: 1.4, sunPos: [-60, 12, 20] }); Z.animate('front41', t); hideFront(); U.ls.forEach(m => m.visible = true); U.f41Inf.visible = true;
  U.ls.forEach((m, i) => { pose(m, t, { aim: true, kneel: i % 2 === 0 }); const kick = ((t * 1.3 + i * .37) % 1) < .08; if (kick) { m.userData.rig.spine.rotation.z = .06; }
    const f = U.lsFlash[i]; f.visible = kick; if (kick) { f.position.copy(Z.wp('front41', 19.2, i % 2 === 0 ? 1.05 : 1.45, [6.0, 8.2, 10.6, 13.0, 15.4][i] - .1)); f.userData.update && f.userData.update(t); } });
  U.f41Pz.forEach((p, i) => p.position.x = -36 - i * 16 + lt * 2.8); U.f41Inf.position.x = -48 + lt * 2; U.f41Inf.userData.update(t, 1, 0);
  [[.3, 4, 22], [1.4, 0, 16], [2.3, 7, 26]].forEach(([tb, x, z], i) => { const b = U.f41Blasts[i]; b.position.set(x, 0, z); b.userData.update(lt - tb); });
  Z.light(0, 'front41', 19, 1.3, 10, (Math.sin(t * 40) > .6 ? 3 : 0), 0xffc080, 8);
  Z.ct('front41', lt, d, [16.2, 1.55, .6, 21, 1.25, 12], [16.8, 1.5, 1.6, 21, 1.25, 12], [38, 34], .01); };

// ===== 15. captured wounded, unconscious =====
SHOTS[15] = (t, lt, d) => { Z.mood('pocket', { sky: 'grey', fog: [0x9a8a7a, .004] }); Z.animate('pocket', t); pk({ cw: true, pt: false }); U.pkHelmets.forEach(h => h.visible = true);
  const C = U.cw; pose(C.lying, t, {}); X.act(C.lying, t, 'lie'); lie(C.lying, true, .12); C.lying.userData.rig.head.rotation.y = .5; pose(C.prone, t, {}); lie(C.prone, false, .12); C.prone.userData.rig.arms[0].sh.rotation.z = -2.6;
  pose(C.sitter, t, {}); groundSit(C.sitter, 'knees'); armsFwd(C.sitter, 1.0, 1.5); headDown(C.sitter, .05);
  pose(C.g1, t, { port: true }); C.g1.userData.rig.head.rotation.z = -.3; pose(C.g2, t, {}); const g2 = C.g2.userData.rig; g2.arms[1].sh.rotation.z = 1.3; g2.arms[1].el.rotation.z = .1; g2.head.rotation.z = -.25;
  Z.ct('pocket', lt, d, [-44.6, 1.75, 3.0, -44.4, .75, 10.8], [-43.8, 1.7, 3.6, -44.2, .75, 10.8], [44, 41]); };

// ===== 16. hands up in the wheat: surrender, or capture? =====
SHOTS[16] = (t, lt, d) => { Z.mood('front41', { sky: 'smoke', fog: [0xa08068, .0045], hemi: 1.3, sun: 1.6 }); Z.animate('front41', t); hideFront(); U.huSov.visible = U.huGer.visible = true;
  pose(U.huSov, t, {}); const k = ease(clamp((lt - .3) / 1.4)), r = U.huSov.userData.rig; r.arms.forEach((a, i) => { a.sh.rotation.z = lerp(.1, -2.75, k); a.sh.rotation.x = (i ? -1 : 1) * .3 * k; a.el.rotation.z = lerp(.2, -.25, k); }); r.head.rotation.z = -.1;
  pose(U.huGer, t, { aim: true }); U.huGer.userData.rig.head.rotation.y = .05;
  Z.ct('front41', lt, d, [-22.5, 2.5, 9.6, -22.4, 1.8, 16.4], [-22.1, 2.45, 10.2, -22.4, 1.8, 16.4], [46, 42]);
  overlay(c => ptag(c, 'SURRENDER — OR CAPTURE?', CW / 2, CH - 70, 40, '#f2e8d2', clamp((lt - 2.4) / .5) * fade(lt, d))); };

// ===== 17. the German officer =====
SHOTS[17] = (t, lt, d) => { Z.mood('pocket', { sky: 'grey', fog: [0x9a8a7a, .0035], hemi: 1.5, sun: 1.6, sunPos: [20, 50, -30] }); Z.animate('pocket', t); pk({ go: true, col: false, pt: false });
  U.goCol.forEach((m, i) => { m.position.x = 17.5 - i * 1.45 - lt * 1.0; pose(m, t + i * .4, { walk: true, speed: 4.4, lean: .1 }); headDown(m, .1); });
  pose(U.goOff, t, {}); const r = U.goOff.userData.rig; r.arms[0].sh.rotation.z = .9; r.arms[0].el.rotation.z = 1.1; r.head.rotation.y = lerp(.5, -.2, ease(clamp(lt / d))); r.head.rotation.z = -.08;
  pose(U.goSold, t, { port: true });
  Z.ct('pocket', lt, d, [12.6, 1.5, 4.4, 8, 1.6, 11.6], [11.6, 1.55, 5.3, 8, 1.65, 11.4], [36, 31]); };

// ===== 18. the column marches west =====
SHOTS[18] = (t, lt, d) => { Z.mood('pocket', { sky: 'smoke', fog: [0x8a6a58, .0035] }); Z.animate('pocket', t); pk({ pc: true, col: true, pt: false });
  const v = 1.1, dx = -lt * v; U.pkColumn.position.x = 37 + dx; U.pkColumn.userData.update(t, 1, Math.PI / 2); U.pkGuards.position.x = 37 + dx; U.pkGuards.userData.update(t, 1, Math.PI);
  U.pc.forEach((m, i) => { m.position.x = [0, -1.4, -2.6, -3.9, -5.4][i] + dx; pose(m, t + i * .5, { walk: true, speed: 4.4, lean: .08 }); headDown(m, .1); });
  U.pcX.forEach((m, i) => { m.position.x = 1.6 + (i % 6) * 1.5 + Math.floor(i / 6) * .35 + dx; pose(m, t + i * .37, { walk: true, speed: 4.4, lean: .08 }); headDown(m, .12); });
  U.pcG.position.x = -1 + dx; pose(U.pcG, t, { walk: true, speed: 4.4, port: true });
  Z.ct('pocket', 0, 1, [-11 + dx, 1.7, -.9, 0 + dx, 1.35, 3.6], [-11 + dx, 1.7, -.9, 0 + dx, 1.35, 3.6], [38, 38]);
  overlay(c => caption(c, fade(lt, d) * clamp((lt - .8) / .5), 'A WAR OF ANNIHILATION', 'SOVIET PRISONERS MARCHED WEST, 1941')); };

// ===== 19. the open-air enclosure =====
SHOTS[19] = (t, lt, d) => { Z.mood('enclosure', { fog: [0xa8a8a4, .004] }); enc({}); Z.animate('enclosure', t); crowdT(U.encCrowd, t); U.encGuards.forEach(g => pose(g, t, {}));
  Z.ct('enclosure', lt, d, [108, 26, 62, 0, 0, 0], [86, 15, 46, 4, 0, 4], [42, 44]);
  overlay(c => caption(c, fade(lt, d) * clamp((lt - .6) / .5), 'AUTUMN 1941', 'NO SHELTER, LITTLE FOOD')); };

// ===== 20. disease in the wire =====
SHOTS[20] = (t, lt, d) => { Z.mood('enclosure', { fog: [0xa8a8a4, .045], hemi: 1.5, sun: 1.0 }); enc({ sick: true, guards: false }); crowdT(U.encCrowd, t);
  const S = U.sk; S.lying.rotation.y = Math.PI; pose(S.lying, t, {}); X.act(S.lying, t, 'lie'); lie(S.lying, true, .12); S.lying.userData.rig.head.rotation.y = .6;
  pose(S.carer, t, { kneel: true }); const cr = S.carer.userData.rig; cr.arms[1].sh.rotation.z = 1.25; cr.arms[1].el.rotation.z = .5; headDown(S.carer, .18);
  pose(S.hug, t, {}); groundSit(S.hug, 'knees'); armsFwd(S.hug, 1.2, 1.5); S.hug.position.x = 36.6 + Math.sin(t * 22) * .004; headDown(S.hug, .12);
  pose(S.cough, t, {}); groundSit(S.cough, 'out'); const cc = (t * .9) % 1 < .3; S.cough.userData.rig.spine.rotation.z = cc ? -.35 - Math.sin(t * 30) * .05 : -.1; S.cough.userData.rig.arms[1].sh.rotation.z = cc ? 1.6 : .4; S.cough.userData.rig.arms[1].el.rotation.z = cc ? 1.9 : .3;
  pose(S.legs, t, {}); groundSit(S.legs, 'out'); S.legs.userData.rig.spine.rotation.z = -.2; headDown(S.legs, .12);
  U.sk2.forEach((m, i) => { pose(m, t + i, {}); groundSit(m, i % 2 ? 'knees' : 'out'); if (i % 2) armsFwd(m, 1.1, 1.5); headDown(m, .15); });
  Z.ct('enclosure', lt, d, [40.0, 1.3, 29.6, 40.2, .7, 23.4], [40.5, 1.2, 28.6, 40.3, .65, 23.6], [42, 38]); };

// ===== 21. labour in the snow; a man who will not get up =====
SHOTS[21] = (t, lt, d) => { Z.mood('enclosure', { sky: 'winter', fog: [0xc4c8d0, .006], hemi: 1.4, sun: 1.3, sunPos: [-30, 40, -40] }); enc({ lab: true, crowd: false, guards: false });
  U.snow.visible = true; U.snow.position.copy(Z.wp('enclosure', 104 - t * .6, 0, 2)); U.snow.userData.update(t);
  U.labMen.forEach((m, i) => { pose(m, t, {}); X.act(m, t * .7 + i, 'dig', { rate: 2.2 }); m.userData.rig.head.rotation.z = -.15; });
  pose(U.labFallen, t, {}); X.act(U.labFallen, t, 'lie'); lie(U.labFallen, false, U.LY + .12); pose(U.labGuards[0], t, {}); const g = U.labGuards[0].userData.rig; g.head.rotation.z = -.3; pose(U.labGuards[1], t, { port: true });
  const aimK = clamp((lt - 2.6) / .6); if (aimK > 0) pose(U.labGuards[0], t, { aim: true });
  Z.ct('enclosure', lt, d, [100.5, 2.6, -9.5, 104.5, 1.4, 1.0], [103.5, 2.5, -8.6, 106.5, 1.3, 1.2], [42, 38]); };

// ===== 22. 5.7 million =====
SHOTS[22] = (t, lt, d) => { Z.mood('enclosure', { fog: [0xa8a8a4, .003] }); enc({ crowd2: true }); crowdT(U.encCrowd, t); crowdT(U.encCrowd2, t);
  { const k = clamp(lt / d), a = lerp(.9, 2.1, k), R = lerp(110, 90, k); Z.ct('enclosure', 0, 1, [-30 + Math.cos(a) * R, lerp(48, 36, k), Math.sin(a) * R, -30, 0, 0], [-30 + Math.cos(a) * R, lerp(48, 36, k), Math.sin(a) * R, -30, 0, 0], [44, 44]); }
  overlay(c => { c.save(); const z = 1 + clamp(lt / d) * .06; c.translate(CW / 2, CH / 2); c.scale(z, z); c.translate(-CW / 2, -CH / 2); PM.statCard(c, lt - .4, ...PM.STATS.captured, { count: 5.7, fmt: v => v.toFixed(1) + ' MILLION', dur: 2.2, dim: .5 }); c.restore();
    ptag(c, 'ESTIMATE: U.S. HOLOCAUST MEMORIAL MUSEUM', CW / 2, CH - 60, 30, '#e8d8b4', clamp((lt - 2) / .5) * fade(lt, d)); }); };

// ===== 23. 3.3 million died =====
SHOTS[23] = (t, lt, d) => { Z.mood('enclosure', { sky: 'winter', fog: [0xd8dce2, .006], hemi: 1.6, sun: .9 }); enc({ grv: true, crowd: false, guards: false }); U.snow.visible = true; U.snow.position.copy(Z.wp('enclosure', 125 - t * .6, 0, 78)); U.snow.userData.update(t);
  Z.ct('enclosure', lt, d, [116, 1.4, 52, 126, .8, 80], [118, 2.2, 56, 126, .6, 80], [40, 38]);
  overlay(c => { const a = clamp((lt - .2) / .35); c.save(); c.fillStyle = `rgba(14,10,8,${.35 * a})`; c.fillRect(0, 0, CW, CH); c.restore(); plateBox(c, CW / 2 - 600, CH / 2 - 185, 1200, 360, a); plateBox(c, CW / 2 - 600, CH / 2 - 185, 1200, 360, a); PM.statCard(c, lt - .2, ...PM.STATS.died, { bg: false }); }); };

// ===== 24. more than half =====
SHOTS[24] = (t, lt, d) => { OV.noGL = true;
  overlay(c => { c.fillStyle = '#0e0a08'; c.fillRect(0, 0, CW, CH); PM.figureBar(c, lt + .4, 1.0, 3.3 / 5.7, { y: 400 }); PM.tag(c, 'MORE THAN HALF', CW / 2, 200, 64, '#f2c050', clamp(lt / .2)); PM.tag(c, 'OF ALL SOVIET PRISONERS DIED IN CAPTIVITY', CW / 2, CH - 120, 34, '#f2e8d2', clamp((lt - .2) / .3)); }); };

// ===== 25. a survivor at the wire =====
SHOTS[25] = (t, lt, d) => { Z.mood('enclosure', { sky: 'winter', fog: [0xc8ccd2, .042], hemi: 1.5, sun: 1.0, sunPos: [-40, 30, 20] }); enc({ surv: true }); crowdT(U.encCrowd, t);
  U.svWalk.visible = U.svNkvd.visible = U.svFlag.visible = false; U.svMan.visible = true;
  pose(U.svMan, t, {}); const r = U.svMan.userData.rig; r.arms.forEach(a => { a.sh.rotation.z = 1.25; a.el.rotation.z = .35; }); r.arms[0].sh.rotation.x = .35; r.arms[1].sh.rotation.x = -.35; r.head.rotation.z = .02 + Math.sin(t * .4) * .02; r.spine.rotation.z = -.07;
  Z.ct('enclosure', lt, d, [-61.45, 1.48, -.05, -58.7, 1.52, .3], [-61.05, 1.48, .1, -58.7, 1.52, .3], [36, 30]); };

// ===== 26. the survivor walks out — toward his own side's officer =====
SHOTS[26] = (t, lt, d) => { Z.mood('enclosure', { sky: 'dusk', fog: [0xc89a7a, .003], hemi: 1.2, sun: 2.6, sunPos: [-70, 9, -6] }); enc({ surv: true, guards: false, crowd: false });
  U.svMan.visible = false; U.svWalk.visible = U.svNkvd.visible = U.svFlag.visible = true; Z.animate('enclosure', t);
  Z.light(0, 'enclosure', 69.2, 1.9, 1.2, 2.2, 0xffc890, 5);
  const p = clamp(lt / d); U.svWalk.position.x = lerp(58.2, 64.6, p); pose(U.svWalk, t, { walk: true, speed: 4.2 }); headDown(U.svWalk, .15);
  pose(U.svNkvd, t, {}); const r = U.svNkvd.userData.rig; r.arms.forEach(a => { a.sh.rotation.x = 0; }); r.arms[0].sh.rotation.z = -.25; r.arms[1].sh.rotation.z = -.25; r.arms[0].el.rotation.z = r.arms[1].el.rotation.z = .9; r.head.rotation.z = .05;
  { const k = p; Z.ct('enclosure', 0, 1, [lerp(54.5, 60.2, k), .78, 2.35, lerp(64, 70, k), 1.45, .4], [lerp(54.5, 60.2, k), .78, 2.35, lerp(64, 70, k), 1.45, .4], [lerp(31, 27, k), lerp(31, 27, k)]); } };
