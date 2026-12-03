// ===================== SOVIET POWs 3: filtration, suspicion, the West, Yalta, repatriation (cues 50-76) =====================
import * as L from './lib3.js';
import * as M from './maps.js';
import * as X from './lao.js';
import * as P from './props.js';
import * as W from './pow.js';
import * as Z from './powsets.js';
import * as PM from './powmaps.js';
const { THREE, cam, U, V3, at, lerp, clamp, ease, overlay, OV, pose, facing, SETS, mesh } = L;
const { ct, wp, light } = Z;
const toon = W.toon;
export const RANGE = { from: 50, to: 76 };
export const SHOTS = {};
const fade = PM.fade;
const PI = Math.PI, FX_ = PI / 2;
// ---- per-set cast: section-local figures/props parked under the ground until a shot places them ----
const CAST = {};
function add(set, o) { SETS[set].add(o); (CAST[set] ||= []).push(o); o.position.y = -60; return o; }
// soldier whose headgear sits in its own group, lifted and tipped back so the eyes stay visible under caps and helmets
function sol(kind, o = {}) { const u = W.UNI[kind], hk = o.hat ?? u.hat; const m = W.soldier(kind, { ...o, hat: 'none' }); if (hk === 'none') return m;
  const h = m.userData.rig.head, n0 = h.children.length; W.hat(h, hk, { col: o.hatC ?? u.col }); const g = new THREE.Group(); h.add(g); h.children.slice(n0).filter(c => c !== g).forEach(c => g.add(c));
  const low = hk === 'pilotka' || hk === 'feld' || hk === 'flatcap'; g.position.y = low ? .015 : .045; g.rotation.z = low ? .1 : .2; m.userData.hatG = g; return m; }
const man = (set, kind, o = {}) => add(set, sol(kind, o));
const wom = (set, o = {}) => add(set, W.woman({ scarf: false, ...o }));
const pea = (set, o = {}) => add(set, W.peasant(o));
function stash(...sets) { sets.forEach(s => (CAST[s] || []).forEach(o => o.position.y = -60)); }
// world -> screen (valid in overlays: the camera matrices are current after the 3D render)
function scr(set, x, y, z) { const v = wp(set, x, y, z); cam.updateMatrixWorld(); v.project(cam); return [(v.x + 1) / 2 * L.W, (1 - v.y) / 2 * L.H, v.z]; }
// captions on a solid dark backing plate (readable at 720p): titles 46 px, subtitles 32 px, tags >= 30 px
function tagS(c, s, x, y, size = 32, col = '#f2e8d2', a = 1, align = 'center') { if (a <= 0) return; size = Math.max(30, size); c.save(); c.font = `700 ${size}px Cinzel, serif`; const w = c.measureText(s).width, x0 = align === 'left' ? x : align === 'right' ? x - w : x - w / 2;
  c.globalAlpha = Math.min(1, a) * .94; c.fillStyle = '#0e0905'; c.beginPath(); c.roundRect(x0 - size * .55, y - size * 1.08, w + size * 1.1, size * 1.52, size * .3); c.fill(); c.restore(); M.label(c, s, x, y, size, col, a, align); }
function lowerS(c, s1, s2, a) { if (a <= 0) return; c.save(); c.font = '700 46px Cinzel, serif'; const w1 = c.measureText(s1).width; c.font = '700 32px Cinzel, serif'; const w2 = s2 ? c.measureText(s2).width : 0; const w = Math.max(w1, w2);
  c.globalAlpha = Math.min(1, a) * .94; c.fillStyle = '#0e0905'; c.beginPath(); c.roundRect(62, L.H - 206, w + 64, s2 ? 150 : 92, 14); c.fill(); c.globalAlpha = Math.min(1, a) * .6; c.strokeStyle = '#8a7050'; c.lineWidth = 2; c.stroke(); c.restore();
  M.label(c, s1, 92, L.H - 146, 46, '#f2e8d2', a, 'left'); if (s2) M.label(c, s2, 94, L.H - 88, 32, '#e8d8b4', a, 'left'); }
// hide the crude instanced crowd figures that would come near the camera (call after the crowd's update)
function crowdCut(cr, hide) { const pts = cr.userData.pts, Z0 = new THREE.Matrix4().makeScale(0, 0, 0); cr.children.forEach(im => { if (!im.isInstancedMesh) return; pts.forEach((p, i) => { if (hide(p)) im.setMatrixAt(i, Z0); }); im.instanceMatrix.needsUpdate = true; }); }
function dim(c, a) { c.save(); c.fillStyle = `rgba(10,7,5,${a})`; c.fillRect(0, 0, L.W, L.H); c.restore(); }
const R = (m) => m.userData.rig;
// cheer with the arms in a wide V, clear of the face and cap
function cheerV(m, t) { X.act(m, t, 'cheer'); const r = R(m), s = Math.sin(t * 6) * .15; r.arms[0].sh.rotation.z = -2.35 + s; r.arms[1].sh.rotation.z = -2.35 - s; r.arms[0].sh.rotation.x = -.85; r.arms[1].sh.rotation.x = .85; r.arms[0].el.rotation.z = 0; r.arms[1].el.rotation.z = 0; }
// a flat paper sheet lying on a surface
function sheet(w, h, tex, col = 0xece2c8) { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshToonMaterial({ color: tex ? 0xffffff : col, map: tex || null, gradientMap: L.GRAD, side: THREE.DoubleSide })); m.rotation.x = -FX_; m.userData.noToon = true; return m; }
// Ostarbeiter badge (blue square, white "OST") pinned on the chest
function ostBadge(m) { const t = L.textTex([['OST', 74, 96]], { w: 128, h: 128, bg: '#2a3e8a', fg: '#f2f0ea' }); const p = new THREE.Mesh(new THREE.PlaneGeometry(.085, .085), new THREE.MeshBasicMaterial({ map: t })); p.userData.noToon = true; p.position.set(.19, .3, .08); p.rotation.y = FX_; R(m).spine.add(p); return p; }

export async function build() {
  Z.buildAll(['village', 'filtration', 'interrog', 'office', 'elbe', 'enclosure', 'dpcamp', 'station', 'pocket']);
  // German guards are gone once the camps are liberated; keep the seated mass of prisoners clear of the gate lane
  Z.hide(U.encGuards); U.encCrowd.scale.x = .88; U.filQueue.visible = false;
  // office: every chair turned to face the green table
  SETS.office.children.forEach(c => { if (c.isGroup && Math.abs(Math.abs(c.position.z) - 1.15) < .01 && Math.abs(c.position.x) < 4) c.rotation.y = c.position.z > 0 ? FX_ : -FX_; });

  // ---------- 50 village checkpoint ----------
  { const g = SETS.village, red = toon(0xb82a20), wht = toon(0xece6da), wd = toon(0x4a3a2a);
    for (const s of [-1, 1]) mesh(new THREE.BoxGeometry(.22, 1.3, .22), wd, [14, .65, s * 3.4], [0, 0, 0], g);
    for (let i = 0; i < 8; i++) mesh(new THREE.BoxGeometry(.12, .12, .86), i % 2 ? wht : red, [14, 1.1, -3.4 + .43 + i * .85], [0, 0, 0], g);
    const bo = new THREE.Group(); mesh(new THREE.BoxGeometry(1.3, 2.2, 1.3), toon(0x6a7a4a), [0, 1.1, 0], [0, 0, 0], bo); mesh(new THREE.BoxGeometry(1.5, .12, 1.5), toon(0x3a3a2a), [0, 2.26, 0], [0, 0, 0], bo); mesh(new THREE.BoxGeometry(.05, .5, .6), toon(0x1a1a18), [-.66, 1.5, 0], [0, 0, 0], bo); at(bo, 15.6, 0, -4.9); g.add(bo);
    mesh(new THREE.BoxGeometry(.1, 2.2, .1), wd, [13.3, 1.1, 4.3], [0, 0, 0], g);
    L.plate(1.5, .72, W.TT(['СТОЙ!', 'ПРОВЕРКА ДОКУМЕНТОВ'], { w: 768, h: 368, bg: '#efe6d0', fg: '#8a1a12', size: 90 }), g, [13.24, 1.85, 4.3], [0, -FX_, 0]);
    U.c50 = { pow: man('village', 'pow', { seed: 801, rifle: false, gaunt: true }), g1: man('village', 'nkvd', { seed: 802, rifle: true }), g2: man('village', 'sov', { seed: 803 }) }; }
  // ---------- 51/59/63/64 filtration ----------
  U.filOff = man('filtration', 'nkvd', { seed: 810, rifle: false });
  { const g = SETS.filtration; U.booklet = new THREE.Group(); mesh(new THREE.BoxGeometry(.1, .016, .14), toon(0x8a2a1e), [0, .008, 0], [0, 0, 0], U.booklet); mesh(new THREE.BoxGeometry(.03, .002, .03), toon(0xd8b040), [.0, .017, -.02], [0, 0, 0], U.booklet); at(U.booklet, .34, .84, .22, .3); g.add(U.booklet);
    U.listDoc = sheet(.3, .42, W.docTex(['СПИСОК', '', '1. ............', '2. ............', '3. ............', '4. ............', '5. ............', '6. ............'], { size: 40 })); U.listDoc.position.set(-.05, .842, -.12); U.listDoc.rotation.z = -.12; g.add(U.listDoc);
    // signpost at the road fork inside the camp
    const sp = new THREE.Group(), wd = toon(0x5a4632); mesh(new THREE.BoxGeometry(.16, 3.7, .16), wd, [0, 1.85, 0], [0, 0, 0], sp);
    U.signs = [['ДОМОЙ', -1, 3.25, 'HOME'], ['В АРМИЮ', 1, 2.85, 'BACK TO THE ARMY'], ['РАБОЧИЙ БАТАЛЬОН', -1, 2.45, 'LABOUR BATTALION'], ['ЛАГЕРЬ НКВД', 1, 2.05, 'NKVD CAMP']].map(([s, dir, y, en], i) => {
      const b = new THREE.Group(), len = 1.7; mesh(new THREE.BoxGeometry(len, .3, .05), toon([0xd8ccb0, 0xc8bc9c][i % 2]), [dir * (len / 2 + .08), 0, 0], [0, 0, 0], b);
      const tip = new THREE.Shape(); tip.moveTo(0, -.15); tip.lineTo(.22, 0); tip.lineTo(0, .15); const tg = new THREE.Mesh(new THREE.ExtrudeGeometry(tip, { depth: .05, bevelEnabled: false }), toon([0xd8ccb0, 0xc8bc9c][i % 2])); tg.geometry.translate(0, 0, -.025); tg.position.x = dir * (len + .08); if (dir < 0) tg.rotation.y = PI; b.add(tg);
      const pl = new THREE.Mesh(new THREE.PlaneGeometry(len - .1, .26), new THREE.MeshToonMaterial({ map: W.TT([s], { w: 1024, h: 160, bg: '#e8dcc0', fg: '#2a1a10', size: 96 }), gradientMap: L.GRAD })); pl.userData.noToon = true; pl.position.set(dir * (len / 2 + .08), 0, .027); b.add(pl);
      b.position.y = y; b.rotation.y = dir * .12; sp.add(b); return { s, en, dir, y, len }; });
    at(sp, -22, 0, 10); g.add(sp); U.signpost = sp;
    U.c64 = [man('filtration', 'pow', { seed: 811, rifle: false }), man('filtration', 'powBare', { seed: 812, rifle: false, gaunt: true })];
    // real figures continue the queue where the crude instanced queue used to stand near the camera
    U.filExtra = [...Array(7)].map((_, i) => man('filtration', i % 3 === 1 ? 'powBare' : 'pow', { seed: 813 + i, rifle: false, gaunt: i % 2 === 0 })); }
  // ---------- interrogation room: interrogator + prisoner ----------
  U.intA = man('interrog', 'nkvd', { seed: 820, rifle: false }); U.intB = man('interrog', 'powBare', { seed: 821, rifle: false, gaunt: true });
  { const g = SETS.interrog; U.intPad = sheet(.22, .3, W.docTex(['ПРОТОКОЛ', 'допроса', '', '..........', '..........', '..........', '..........'], { size: 44 })); U.intPad.position.set(-.38, .8, .12); U.intPad.rotation.z = .1; g.add(U.intPad); }
  // ---------- office: investigator, signing, files ----------
  U.offInv = man('office', 'nkvd', { seed: 830, rifle: false });
  U.offNote = sheet(.3, .4, W.docTex(['1941 Умань — плен', '1942 Шталаг ?', '1943 ? ? ?', '1944 работа ?', '1945 освобожд.'], { size: 34 })); add('office', U.offNote);
  U.dipUS = man('office', 'civ', { seed: 831, rifle: false, hat: 'none' }); U.dipSU = man('office', 'civ', { seed: 832, rifle: false, hat: 'none' });
  U.genSU = man('office', 'general', { seed: 833, rifle: false }); U.offUS = man('office', 'civ', { seed: 834, rifle: false, hat: 'none' });
  U.sigDocs = [0, 1].map(i => add('office', sheet(.3, .42, W.docTex(['AGREEMENT', '', 'liberated', 'citizens', '', '______', '______'], { size: 44 }))));
  U.miniFlags = [W.usDraw, W.sovDraw].map(d => { const g = new THREE.Group(); mesh(new THREE.CylinderGeometry(.06, .07, .02, 12), toon(0x2a1a10), [0, .01, 0], [0, 0, 0], g); mesh(new THREE.CylinderGeometry(.006, .006, .42, 6), toon(0xb89a40), [0, .21, 0], [0, 0, 0], g); const cv = document.createElement('canvas'); cv.width = 256; cv.height = 160; const x = cv.getContext('2d'); x.scale(2, 2); d(x); const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; const f = new THREE.Mesh(new THREE.PlaneGeometry(.2, .125), new THREE.MeshBasicMaterial({ map: t, side: THREE.DoubleSide })); f.userData.noToon = true; f.position.set(.1, .35, 0); g.add(f); return add('office', g); });
  { const fs = P.flagStand(['#ffffff'], { draw: W.usDraw }); at(fs, -7.2, 0, -2.6); SETS.office.add(fs); }
  { const sf = SETS.office.children.find(c => c.userData.flag && c.position.z > 2 && c.position.x < -7); if (sf) sf.rotation.y = 1.0; }
  U.stacks = add('office', (() => { const g = new THREE.Group(), r = L.rng(5); for (let i = 0; i < 9; i++) for (let j = 0; j < 2; j++) { const h = .12 + r() * .45; const st = new THREE.Group(); for (let k = 0; k < Math.round(h / .03); k++) mesh(new THREE.BoxGeometry(.26, .028, .34), toon([0xc8b088, 0xb8a078, 0xd0bc94, 0x9a8a6a][(k + i) % 4]), [(r() - .5) * .03, .014 + k * .03, (r() - .5) * .03], [0, (r() - .5) * .14, 0], st); at(st, -3.6 + i * .9, .84, j ? .4 : -.4); g.add(st); } return g; })());
  U.offBoss = man('office', 'sovOff', { seed: 835, rifle: false });
  // ---------- Elbe: meeting, canteen, pontoon handover ----------
  U.elGI = [0, 1, 2].map(i => man('elbe', 'gi', { seed: 840 + i, rifle: i > 0 })); U.elSU = [0, 1, 2].map(i => man('elbe', 'sov', { seed: 850 + i, rifle: i > 0 }));
  U.elPow = man('elbe', 'powBare', { seed: 845, rifle: false, gaunt: true });
  U.canteen = add('elbe', (() => { const g = new THREE.Group(); mesh(new THREE.CylinderGeometry(.07, .07, .2, 12), toon(0x5a5e3a), [0, 0, 0], [0, 0, 0], g); mesh(new THREE.CylinderGeometry(.02, .02, .04, 8), toon(0x2a2a26), [0, .12, 0], [0, 0, 0], g); return g; })());
  { const g = SETS.elbe, wood = toon(0x6a5238), pon = toon(0x3e4438), X0 = -30; mesh(new THREE.BoxGeometry(3.6, .2, 32), wood, [X0, .7, 0], [0, 0, 0], g);
    for (let z = -13.5; z <= 13.5; z += 3) mesh(new THREE.BoxGeometry(3.2, .55, 2.0), pon, [X0, .32, z], [0, 0, 0], g);
    for (const s of [-1, 1]) { const rp = mesh(new THREE.BoxGeometry(3.6, .2, 3.25), wood, [X0, .38, s * 17.55], [s * .245, 0, 0], g); }
    for (const x of [-1.75, 1.75]) { for (let z = -15; z <= 15; z += 3) mesh(new THREE.BoxGeometry(.08, .9, .08), wood, [X0 + x, 1.25, z], [0, 0, 0], g); mesh(new THREE.BoxGeometry(.05, .05, 30), toon(0x8a7a5a), [X0 + x, 1.62, 0], [0, 0, 0], g); } }
  U.walkers = [['pow', 860], ['w', 861], ['powBare', 862], ['p', 863], ['w', 864], ['pow', 865], ['p', 866]].map(([k, s]) => k === 'w' ? wom('elbe', { seed: s }) : k === 'p' ? pea('elbe', { seed: s }) : man('elbe', k, { seed: s, rifle: false, gaunt: true }));
  U.hoSU = [man('elbe', 'sovOff', { seed: 870, rifle: false }), man('elbe', 'nkvd', { seed: 871, rifle: true })];
  // ---------- enclosure: liberation, dusk, records burning, uniforms ----------
  U.libPow = [0, 1, 2, 3].map(i => man('enclosure', i % 2 ? 'powBare' : 'pow', { seed: 880 + i, rifle: false, gaunt: true }));
  U.libGI = [0, 1, 2].map(i => man('enclosure', 'gi', { seed: 885 + i, rifle: i !== 0 }));
  U.libJeep = add('enclosure', W.jeep()); U.libFlag = add('enclosure', W.flagPole(6, W.usDraw, { w: 1.4, fh: .9 }));
  U.duskPow = man('enclosure', 'powBare', { seed: 890, rifle: false, gaunt: true });
  U.burn = add('enclosure', (() => { const g = new THREE.Group(), r = L.rng(8); for (let i = 0; i < 14; i++) mesh(new THREE.BoxGeometry(.3, .03, .4), toon([0xd8ccb0, 0xc8b088, 0x5a4a3a][i % 3]), [(r() - .5) * 1.2, .02 + i * .025, (r() - .5) * 1.0], [r() * .3, r() * 3, r() * .3], g); const f = L.fire(12, 1.3); f.position.y = .2; g.add(f); g.userData.fire = f; return g; })());
  U.papers = [...Array(12)].map((_, i) => add('enclosure', sheet(.21, .3, i % 3 ? W.docTex(['Kriegsgef.', '..........', '..........', '..........'], { size: 48 }) : null)));
  U.burnSmoke = L.smoke(V3(0, 0, 0), { n: 26, color: 0x4a4440, wind: [1.4, .2], rise: 12, size: 1.2, grow: 3, life: 5, opacity: .7 }); add('enclosure', U.burnSmoke);
  U.collab = [...Array(8)].map((_, i) => man('enclosure', 'collab', { seed: 900 + i, rifle: false }));
  U.encGI = [0, 1].map(i => man('enclosure', 'gi', { seed: 910 + i, rifle: true }));
  U.workers = [0, 1, 2, 3].map(i => man('enclosure', 'pow', { seed: 920 + i, rifle: false, gaunt: true })); U.workGuard = man('enclosure', 'ger', { seed: 925 });
  U.logs = [0, 1].map(() => add('enclosure', (() => { const g = new THREE.Group(); mesh(new THREE.CylinderGeometry(.13, .15, 3.6, 10), toon(0x6a4a2a), [0, 0, 0], [0, 0, FX_], g); return g; })()));
  U.sick = man('enclosure', 'powBare', { seed: 930, rifle: false, gaunt: true }); U.sickHelp = man('enclosure', 'pow', { seed: 931, rifle: false, gaunt: true });
  U.blanket = add('enclosure', (() => { const g = new THREE.Group(); mesh(new THREE.BoxGeometry(1.4, .2, .72), toon(0x5a5444), [.25, .28, 0], [0, 0, 0], g); mesh(new THREE.BoxGeometry(2.3, .06, 1.1), toon(0x8a7a50), [0, .03, 0], [0, 0, 0], g); return g; })());
  U.lantern = add('enclosure', X.lantern());
  // ---------- DP camp ----------
  U.dpLine = [['pow', 940], ['w', 941], ['powBare', 942], ['p', 943], ['w', 944], ['pow', 945]].map(([k, s], i) => { const m = k === 'w' ? wom('dpcamp', { seed: s }) : k === 'p' ? pea('dpcamp', { seed: s }) : man('dpcamp', k, { seed: s, rifle: false }); if (k === 'w' || k === 'p') ostBadge(m); m.userData.isPow = k.startsWith('pow'); return m; });
  U.dpClerk = man('dpcamp', 'gi', { seed: 950, rifle: false });
  U.dpTruck = add('dpcamp', W.truck({ col: 0x5a5e3a }));
  U.banner = add('dpcamp', (() => { const g = new THREE.Group(); for (const x of [-3.1, 3.1]) mesh(new THREE.BoxGeometry(.12, 3.2, .12), toon(0x5a4632), [x, 1.6, 0], [0, 0, 0], g); L.plate(6, .9, W.TT(['НА РОДИНУ!'], { w: 1536, h: 230, bg: '#a01c16', fg: '#f2e8d2', size: 150 }), g, [0, 2.65, .07]); return g; })());
  U.cheer = [['w', 960], ['p', 961], ['w', 962], ['pow', 963], ['p', 964], ['w', 965]].map(([k, s]) => k === 'w' ? wom('dpcamp', { seed: s }) : k === 'p' ? pea('dpcamp', { seed: s }) : man('dpcamp', k, { seed: s, rifle: false }));
  U.night = man('dpcamp', 'pow', { seed: 970, rifle: false, gaunt: true }); U.crate = add('dpcamp', (() => { const g = new THREE.Group(); mesh(new THREE.BoxGeometry(.6, .45, .5), toon(0x7a6040), [0, .225, 0], [0, 0, 0], g); return g; })()); U.dpLantern = add('dpcamp', X.lantern());
  U.repSU = man('dpcamp', 'sovOff', { seed: 975, rifle: false }); U.repUS = man('dpcamp', 'gi', { seed: 976, rifle: false }); U.repMan = man('dpcamp', 'powBare', { seed: 977, rifle: false, gaunt: true });
  U.repChairs = [0, 1].map(() => add('dpcamp', P.chair()));
  U.refuser = man('dpcamp', 'powBare', { seed: 980, rifle: false, gaunt: true }); U.mp = man('dpcamp', 'gi', { seed: 981, rifle: true });
  U.waitDP = [['p', 982], ['w', 983], ['pow', 984]].map(([k, s]) => k === 'w' ? wom('dpcamp', { seed: s }) : k === 'p' ? pea('dpcamp', { seed: s }) : man('dpcamp', k, { seed: s, rifle: false }));
  // ---------- station: extra lines of moving trains ----------
  { const g = SETS.station; for (const z of [-14, -21]) { const tr = L.track2(900, -450); tr.position.z = z; g.add(tr); }
    U.mTrains = [L.train(12, {}), L.train(10, {})]; at(U.mTrains[0], 0, 0, -14); at(U.mTrains[1], 0, 0, -21, PI); U.mTrains.forEach(t => g.add(t));
    U.mSmoke = [0, 1].map(() => { const s = L.smoke(V3(0, 0, 0), { n: 30, color: 0x3a3634, wind: [-2, .3], rise: 18, size: 2.2, grow: 4, life: 5, opacity: .8 }); g.add(s); return s; }); }
}

// ===================== SHOTS =====================
// 50 — the road home stops at a barrier
SHOTS[50] = (t, lt, d) => { Z.mood('village'); Z.animate('village', t); stash('village'); const c = U.c50;
  const x = Math.min(12.35, 6.2 + lt * 1.3), walking = x < 12.35; at(c.pow, x, 0, -.35, 0); pose(c.pow, t, walking ? { walk: true } : {}); if (!walking) X.act(c.pow, t, 'lookDown');
  at(c.g1, 14.9, 0, -1.3, PI); pose(c.g1, t, lt > 3.4 ? { point: true } : {}); at(c.g2, 14.7, 0, 1.7, PI); pose(c.g2, t, { port: true });
  ct('village', lt, d, [3.4, 1.55, 2.4, 14, 1.3, -.4], [9.2, 1.6, 2.3, 14.6, 1.35, -.6], [40, 34]);
  overlay(cx => lowerS(cx, 'THE ROAD HOME', 'Soviet-controlled territory, 1945', fade(lt, d))); };
// 51 — the queue at the filtration table
SHOTS[51] = (t, lt, d) => { Z.mood('filtration'); Z.animate('filtration', t); stash('filtration');
  filQ(t);
  at(U.filOff, -1.25, 0, 0, 0); pose(U.filOff, t, { sit: true, write: true });
  ct('filtration', lt, d, [15, 1.7, 3.4, 4, 1.4, 0], [8.2, 1.6, 2.8, 0, 1.2, 0], [38, 36]);
  overlay(cx => lowerS(cx, 'FILTRATION', 'Registration, questioning, waiting', fade(lt, d))); };
function filQ(t, look = true) { U.filQueue.visible = false; U.filQueueMen.forEach((m, i) => { at(m, 2.2 + i * 1.1, 0, (i % 2) * .15, PI); pose(m, t + i, {}); if (look && i % 2) X.act(m, t, 'lookDown'); });
  U.filExtra.forEach((m, i) => { at(m, 7.7 + i * 1.1, 0, ((i + 1) % 2) * .15 - .05, PI); pose(m, t + i * .7 + 3, {}); if (i % 3 === 2) X.act(m, t, 'lookDown'); }); }
// interrogation room helpers
function intRoom(t, lt, o = {}) { Z.mood('interrog'); stash('interrog'); light(0, 'interrog', -.55, 1.3, -.25, 3, 0xffd890, 8); light(1, 'interrog', .3, 2.1, 0, 2, 0xfff0c8, 10);
  U.intBulb.rotation.z = Math.sin(t * 1.1) * .04; const hg = U.intA.userData.hatG; hg.position.y = o.capLow ? .0 : .045; hg.rotation.z = o.capLow ? .02 : .2; at(U.intA, -1.05, 0, 0, 0); pose(U.intA, t, { sit: true, write: o.write !== false });
  at(U.intB, 1.35, 0, 0, PI); pose(U.intB, t, { sit: true }); if (o.headDown !== false) X.act(U.intB, t, 'lookDown'); }
// 52 — the interrogation room
SHOTS[52] = (t, lt, d) => { intRoom(t, lt); ct('interrog', lt, d, [3.05, 2.6, 2.6, 0, .95, 0], [2.3, 2.1, 1.9, 0, 1.0, 0], [42, 38]); };
// 53 — suspect categories on index cards over the desk
function card(c, x, y, rot, a, title, lines) { if (a <= 0) return; c.save(); c.globalAlpha = a; c.translate(x, y); c.rotate(rot); const w = 470, h = 300; c.shadowColor = 'rgba(0,0,0,.6)'; c.shadowBlur = 24; c.fillStyle = '#ece2c8'; c.fillRect(-w / 2, -h / 2, w, h); c.shadowBlur = 0;
  c.fillStyle = '#8a1a12'; c.fillRect(-w / 2, -h / 2, w, 64); c.fillStyle = '#f2e8d2'; c.font = '700 34px Cinzel, serif'; c.textAlign = 'center'; c.fillText(title, 0, -h / 2 + 45);
  c.strokeStyle = 'rgba(90,70,50,.5)'; c.lineWidth = 2; for (let i = 0; i < 5; i++) { c.beginPath(); c.moveTo(-w / 2 + 24, -h / 2 + 112 + i * 38); c.lineTo(w / 2 - 24, -h / 2 + 112 + i * 38); c.stroke(); }
  c.fillStyle = '#2a2018'; c.font = '26px DejaVu Sans Mono, monospace'; c.textAlign = 'left'; lines.forEach((s, i) => c.fillText(s, -w / 2 + 30, -h / 2 + 106 + i * 38)); c.restore(); }
SHOTS[53] = (t, lt, d) => { intRoom(t, lt, { write: false }); ct('interrog', lt, d, [.75, 2.55, .9, .1, .8, 0], [.9, 2.35, .7, .1, .8, 0], [40, 36]);
  overlay(c => { dim(c, .45 * clamp(lt / .4)); const C = [[420, 'COLLABORATOR?', ['Served the occupiers?', 'Police auxiliary?', 'Village elder?'], .5, -.05], [960, 'ENEMY AGENT?', ['Recruited in a camp?', 'Trained by German', 'intelligence?'], 1.9, .03], [1500, 'IN GERMAN SERVICE?', ['Volunteer helper?', 'Labour or guard unit?', 'Eastern legion?'], 3.4, -.03]];
    C.forEach(([x, ti, ln, t0, r]) => { const k = ease(clamp((lt - t0) / .5)); card(c, x, lerp(L.H + 200, 520, k), r * k + (1 - k) * .2, k, ti, ln); }); tagS(c, 'WHAT INVESTIGATORS WERE LOOKING FOR', L.W / 2, 140, 40, '#f2e8d2', fade(lt, d)); }); };
// 54 — Americans and Soviets meet on the Elbe
SHOTS[54] = (t, lt, d) => { Z.mood('elbe'); Z.animate('elbe', t); stash('elbe');
  const [a, b, c2] = U.elGI, [s, s2, s3] = U.elSU; const X0 = 25; at(a, X0 - .42, 0, 25.0, 0); at(s, X0 + .42, 0, 25.36, PI);
  for (const m of [a, s]) { pose(m, t, {}); const r = R(m); r.arms[1].sh.rotation.z = .8 + Math.sin(t * 7) * .07; r.arms[1].el.rotation.z = .45; r.head.rotation.y = 0; }
  at(b, X0 - 1.9, 0, 26.6, facing([1, -.4])); pose(b, t, {}); at(c2, X0 - 2.4, 0, 24.0, facing([1, .3])); pose(c2, t, { port: true });
  at(s2, X0 + 1.45, 0, 25.9, facing([-1, -.3])); pose(s2, t, {}); cheerV(s2, t); at(s3, X0 + 2.5, 0, 23.9, facing([-1, .4])); pose(s3, t, { port: true });
  ct('elbe', lt, d, [X0 - 3.6, 1.3, 30.4, X0, 1.45, 24.8], [X0 + 2.0, 1.45, 30.8, X0, 1.45, 24.8], [36, 33]);
  overlay(cx => lowerS(cx, 'THE ELBE, APRIL 1945', 'Soviet and American troops meet at Torgau', fade(lt, d))); };
// 55 — Americans open a German POW camp
function encBase(t, o = {}) { Z.mood('enclosure', o); Z.animate('enclosure', t); stash('enclosure'); U.encCrowd.userData.update && U.encCrowd.userData.update(t); if (o.cut) crowdCut(U.encCrowd, p => p.x * .88 > o.cut); U.encTowers.forEach(x => x.userData.beam.visible = !!o.beams); }
SHOTS[55] = (t, lt, d) => { encBase(t, { cut: 30 });
  U.libPow.forEach((m, i) => { const x = 57.2 + lt * 1.15 - i * 1.5; at(m, x, 0, [-.9, .7, -.2, 1.1][i], 0); pose(m, t + i * .4, { walk: true }); });
  at(U.libGI[0], 62.4, 0, -5.4, facing([-.3, 1])); pose(U.libGI[0], t, { point: true }); at(U.libGI[1], 62.4, 0, 5.2, facing([-.2, -1])); pose(U.libGI[1], t, { port: true }); at(U.libGI[2], 66.5, 0, -3.2, facing([-1, .4])); pose(U.libGI[2], t, { port: true });
  at(U.libJeep, 68.5, 0, -6.4, .3); at(U.libFlag, 66.2, 0, -9.6);
  ct('enclosure', lt, d, [68.5, 1.8, 6.4, 59, 1.4, -1], [66.2, 1.65, 4.6, 59, 1.4, -1.5], [44, 42]);
  overlay(cx => lowerS(cx, 'LIBERATED IN THE WEST', 'Camps freed by American and British troops, 1945', fade(lt, d))); };
// 56 — unsettling: a freed man looks back through the wire at dusk
SHOTS[56] = (t, lt, d) => { encBase(t, { sky: 'dusk', hemi: 1.0, sun: 1.2, beams: true }); at(U.duskPow, 62.3, 0, 11.5, PI); pose(U.duskPow, t, {}); R(U.duskPow).head.rotation.y = Math.sin(lt * .5) * .12;
  ct('enclosure', lt, d, [52.5, 1.62, 11.9, 62.3, 1.5, 11.5], [53.8, 1.62, 11.3, 62.3, 1.52, 11.5], [17, 13]); };
// 57 — German camp records (Personalkarte)
SHOTS[57] = (t, lt, d) => { OV.noGL = true; overlay(c => { const g = c.createLinearGradient(0, 0, 0, L.H); g.addColorStop(0, '#3a2618'); g.addColorStop(1, '#22160e'); c.fillStyle = g; c.fillRect(0, 0, L.W, L.H);
    c.strokeStyle = 'rgba(0,0,0,.25)'; c.lineWidth = 3; for (let i = 0; i < 26; i++) { c.beginPath(); c.moveTo(0, i * 44 + Math.sin(i) * 8); c.bezierCurveTo(600, i * 44 + 14, 1300, i * 44 - 10, L.W, i * 44 + 6); c.stroke(); }
    const s = 1 + lt * .012, a = clamp(lt / .4); c.save(); c.globalAlpha = a; c.translate(L.W / 2 - 160, L.H / 2 + 10); c.scale(s, s); c.rotate(-.025); const w = 1060, h = 700; c.shadowColor = 'rgba(0,0,0,.6)'; c.shadowBlur = 30; c.fillStyle = '#e6dcbe'; c.fillRect(-w / 2, -h / 2, w, h); c.shadowBlur = 0;
    c.strokeStyle = '#4a3a2a'; c.lineWidth = 2.5; c.strokeRect(-w / 2 + 20, -h / 2 + 20, w - 40, h - 40); c.fillStyle = '#2a2018'; c.font = '700 34px DejaVu Serif, serif'; c.textAlign = 'left'; c.fillText('Personalkarte I: Personelle Angaben', -w / 2 + 44, -h / 2 + 70);
    c.font = '700 26px DejaVu Serif, serif'; c.fillText('Kriegsgefangenen-Stammlager:  Stalag 326 (VI K)', -w / 2 + 44, -h / 2 + 118);
    const F = [['Name', 'IWANOW'], ['Vorname', 'Pjotr'], ['Geburtsdatum', '1915'], ['Dienstgrad', 'Rotarmist'], ['Gefangennahme', 'Uman, 8.8.1941'], ['Erkennungsmarke', 'Nr. 21877']];
    c.font = '24px DejaVu Serif, serif'; F.forEach(([k, v], i) => { const y = -h / 2 + 180 + i * 56; c.fillStyle = '#2a2018'; c.fillText(k + ':', -w / 2 + 44, y); c.beginPath(); c.moveTo(-w / 2 + 290, y + 6); c.lineTo(80, y + 6); c.stroke(); const n = Math.floor(clamp((lt - .4 - i * .25) * 3) * v.length); c.fillStyle = '#1e2a5a'; c.font = 'italic 28px DejaVu Serif, serif'; c.fillText(v.slice(0, n), -w / 2 + 300, y); c.font = '24px DejaVu Serif, serif'; });
    c.strokeRect(160, -h / 2 + 150, 300, 240); c.fillStyle = '#3a3026'; c.font = '20px DejaVu Serif, serif'; c.fillText('Lichtbild', 270, -h / 2 + 410); c.fillStyle = 'rgba(60,50,40,.35)'; c.beginPath(); c.arc(310, -h / 2 + 240, 52, 0, 7); c.fill(); c.fillRect(240, -h / 2 + 295, 140, 95);
    const ST = [['VERLEGT', 'TRANSFERRED', 1.6, -330, 175], ['ARBEITSKOMMANDO 1204', 'WORK DETAIL', 3.0, -40, 275], ['LAZARETT', 'HOSPITAL', 4.4, 320, 175]];
    ST.forEach(([s1, en, t0, x, y]) => { if (lt < t0) return; const k = clamp((lt - t0) / .15), sc = lerp(1.8, 1, k); c.save(); c.translate(x, y); c.rotate(-.06); c.scale(sc, sc); c.globalAlpha = a * k * .9; c.strokeStyle = '#9a1a12'; c.lineWidth = 5; c.font = '900 34px DejaVu Sans, sans-serif'; const tw = c.measureText(s1).width; c.strokeRect(-tw / 2 - 16, -36, tw + 32, 52); c.fillStyle = '#9a1a12'; c.textAlign = 'center'; c.fillText(s1, 0, 2); c.restore(); });
    c.restore(); const tl = [['TRANSFERS', 1.6], ['FORCED WORK', 3.0], ['HOSPITAL', 4.4]]; tl.forEach(([s1, t0], i) => tagS(c, s1, 1640, 330 + i * 120, 40, '#ffd65a', clamp((lt - t0) / .3)));
    tagS(c, 'GERMAN PRISONER RECORD', 1640, 200, 34, '#f2e8d2', a); M.vignette(c, .5); }); };
// 58 — over the interrogator's shoulder onto the survivor
SHOTS[58] = (t, lt, d) => { intRoom(t, lt, { headDown: false, capLow: true }); R(U.intB).head.rotation.z = -.15 + Math.sin(lt * .8) * .06;
  ct('interrog', lt, d, [-2.9, 1.62, 1.55, 1.35, 1.18, -.05], [-2.6, 1.56, 1.42, 1.35, 1.2, -.05], [30, 27]); };
// 59 — papers checked against records at the filtration table
SHOTS[59] = (t, lt, d) => { Z.mood('filtration'); Z.animate('filtration', t); stash('filtration');
  filQ(t, false); at(U.filOff, -1.25, 0, 0, 0); pose(U.filOff, t, { sit: true }); X.act(U.filOff, t, 'lookDown');
  ct('filtration', lt, d, [1.0, 1.3, 1.75, .1, .85, -.05], [-.2, 1.22, 1.5, .1, .85, -.05], [40, 36]);
  overlay(c => { const [bx, by] = scr('filtration', .34, .86, .22), [lx, ly] = scr('filtration', -.05, .86, -.12); tagS(c, 'IDENTITY PAPERS', bx + 40, by - 80, 32, '#ffd65a', clamp((lt - .6) / .3) * fade(lt, d)); tagS(c, 'OFFICIAL RECORDS', lx - 40, ly - 110, 32, '#ffd65a', clamp((lt - 3.2) / .3) * fade(lt, d)); }); };
// 60 — records lost: paper blowing from a burning pile
SHOTS[60] = (t, lt, d) => { encBase(t, { sky: 'grey', fog: [0xb0aca4, .0012] }); const B = [76, 0, 4]; at(U.burn, ...B); U.burn.userData.fire.userData.update(t); U.burnSmoke.userData.update(t, V3(B[0], 1.0, B[2]));
  U.papers.forEach((p, i) => { const r = L.rng(i + 40), ph = ((lt * (.35 + r() * .2) + r()) % 1), dist = ph * 12; p.position.set(B[0] - 1 - dist * (.7 + r() * .3), .04 + Math.abs(Math.sin(ph * 9 + i)) * .45 * (1 - ph * .5), B[2] + 1 + dist * (.4 + r() * .3) - r() * 3); p.rotation.set(-FX_ + Math.sin(t * 3 + i) * 1.2, t * (1 + r()) + i, Math.cos(t * 2 + i) * .8); });
  at(U.duskPow, 72.3, 0, 6.6, facing([1, -.7])); pose(U.duskPow, t, {}); X.act(U.duskPow, t, 'lookDown');
  ct('enclosure', lt, d, [67.4, 1.3, 13.2, 75, .8, 5], [71.6, 1.0, 13.0, 75.2, .9, 5.5], [40, 36]); };
// 61 — the investigator needs a coherent history
SHOTS[61] = (t, lt, d) => { Z.mood('office'); stash('office'); light(0, 'office', -.6, 1.6, .2, 3, 0xffd890, 8); light(1, 'office', 0, 3.6, 0, 5, 0xfff0d8, 20);
  at(U.offInv, -.6, 0, 1.15, FX_); pose(U.offInv, t, { sit: true, write: true }); U.offInv.userData.hatG.position.y = .055; U.offInv.userData.hatG.rotation.z = .28; U.offNote.position.set(-.6, .845, .5); U.offNote.rotation.z = .1;
  ct('office', lt, d, [.95, 2.1, -.65, -.95, .9, 1.0], [.7, 1.95, -.45, -.95, .9, 1.0], [38, 33]);
  overlay(c => { const a = clamp(lt / .4) * fade(lt, d, .3); c.save(); c.globalAlpha = a * .8; c.fillStyle = '#100a06'; c.fillRect(1180, 200, 640, 560); c.restore();
    tagS(c, 'A COHERENT HISTORY?', 1500, 270, 38, '#ffd65a', a); const N = [['1941', 'captured near Uman'], ['1942', 'Stalag ?'], ['1943', 'work detail ?'], ['1944', '? ? ?'], ['1945', 'liberated by Americans']];
    N.forEach(([y, s], i) => { const k = clamp((lt - .5 - i * .4) / .3); c.save(); c.globalAlpha = a * k; c.font = '700 34px Cinzel, serif'; c.fillStyle = '#f2e8d2'; c.fillText(y, 1230, 370 + i * 80); c.font = 'italic 32px DejaVu Serif, serif'; c.fillStyle = s.includes('?') ? '#ff8a6a' : '#e8dcc0'; c.fillText(s, 1360, 370 + i * 80); c.restore(); }); }); };
// 62 — memory fragments: unit destroyed, transfers, forced work, illness, liberation
const FR = [[0, 2.85, 'HIS UNIT DESTROYED'], [2.85, 4.25, 'TRANSFERS BETWEEN CAMPS'], [4.25, 5.2, 'FORCED WORK'], [5.2, 6.05, 'ILLNESS'], [6.05, 99, 'LIBERATION']];
SHOTS[62] = (t, lt, d) => { const k = FR.findIndex(f => lt >= f[0] && lt < f[1]), [f0, f1, word] = FR[k], ll = lt - f0, dd = Math.min(f1, d) - f0;
  stash('enclosure', 'elbe');
  if (k === 0) { Z.mood('pocket'); Z.animate('pocket', t); ct('pocket', ll, dd, [-2, 2.4, -19, -20, 1.4, -4], [-6, 2.1, -18, -22, 1.4, -4], [40, 36]); }
  if (k === 1) { Z.mood('station'); Z.animate('station', t); U.stCrowd.visible = false; ct('station', ll, dd, [-12, 2.5, 3.4, 6, 1.8, -.4], [-6, 2.4, 3.4, 10, 1.8, -.4], [44, 42]); }
  if (k === 2) { encBase(t, { sky: 'grey' }); U.workers.slice(0, 2).forEach((m, i) => { const x = 74 + ll * 1.0 + (i % 2) * 2.4 - Math.floor(i / 2) * 6, z = -24 + Math.floor(i / 2) * 1.6; at(m, x, 0, z, 0); pose(m, t + i * .3, { walk: true }); X.act(m, t, 'carry'); const r = R(m); r.arms[1].sh.rotation.z = -.4; r.arms[1].el.rotation.z = 2.3; });
      U.logs.slice(0, 1).forEach((g, j) => { at(g, 75.2 + ll * 1.0 - j * 6, 1.44, -24 + j * 1.6 + .3); });
      at(U.workGuard, 80.5, 0, -21, facing([-.5, -1])); pose(U.workGuard, t, { port: true }); ct('enclosure', ll, dd, [70, 1.7, -17.5, 75, 1.3, -24], [71, 1.7, -17.5, 76.5, 1.3, -24], [42, 40]); }
  if (k === 3) { encBase(t, { sky: 'night', hemi: .45, sun: .25 }); const S0 = [79.2, 0, -19]; at(U.blanket, ...S0); U.blanket.children[0].visible = false; at(U.sick, S0[0] + .95, .2, S0[2], 0); U.sick.rotation.z = FX_; pose(U.sick, t, {}); X.act(U.sick, t, 'lie');
      at(U.sickHelp, S0[0] - .3, 0, S0[2] - .95, facing([0, 1])); pose(U.sickHelp, t, {}); X.act(U.sickHelp, t, 'crouch'); at(U.lantern, S0[0] - 1.35, .11, S0[2] - .5); light(0, 'enclosure', S0[0] - 1.3, .6, S0[2] - .3, 2.2, 0xffb050, 6);
      ct('enclosure', ll, dd, [78.6, 1.7, -16.4, 78.9, .45, -19.2], [78.9, 1.55, -16.7, 78.9, .45, -19.2], [42, 38]); }
  if (k === 4) { Z.mood('elbe'); Z.animate('elbe', t); const g = U.elGI[0]; at(g, 14.45, 0, 25.0, PI); pose(g, t, {}); const rg = R(g); rg.arms[1].sh.rotation.z = .85; rg.arms[1].el.rotation.z = .5;
      at(U.elPow, 13.55, 0, 24.7, 0); pose(U.elPow, t, {}); const rp = R(U.elPow); rp.arms[1].sh.rotation.z = .85; rp.arms[1].el.rotation.z = .5; at(U.canteen, 14.0, 1.12, 24.84);
      ct('elbe', ll, dd, [12.0, 1.5, 27.6, 14, 1.35, 24.8], [12.6, 1.5, 27.2, 14, 1.35, 24.8], [36, 32]); }
  overlay(c => { const fl = clamp(1 - ll / .15); if (fl > 0 && k) { c.save(); c.fillStyle = `rgba(255,248,230,${fl * .45})`; c.fillRect(0, 0, L.W, L.H); c.restore(); }
    M.vignette(c, .85); tagS(c, word, 90, L.H - 90, 40, '#f2e8d2', clamp(ll / .2), 'left'); }); };
// 63 — the outcome stamped on the file
SHOTS[63] = (t, lt, d) => { Z.mood('filtration'); Z.animate('filtration', t); stash('filtration'); filQ(t, false); at(U.filOff, -1.25, 0, 0, 0); pose(U.filOff, t, { sit: true, write: true });
  ct('filtration', lt, d, [6, 2.4, -5, 0, 1, 0], [5, 2.2, -4.2, 0, 1, 0], [40, 38]);
  overlay(c => { dim(c, .55 * clamp(lt / .3)); PM.doc(c, lt, [['FILTRATION RECORD  No. 4471', 34, true], ['', 20], ['Captured:   Uman, August 1941', 28], ['Camps:      Stalag 326, work detail 1204', 28], ['Liberated:  April 1945, American zone', 28], ['', 20], ['DECISION:', 32, true]], { cps: 105, stamp: [1.9, 'VERIFIED', 140, 150], h: 560 }); }); };
// 64 — the signpost: where next
SHOTS[64] = (t, lt, d) => { Z.mood('filtration', { sky: 'grey' }); Z.animate('filtration', t); stash('filtration');
  U.c64.forEach((m, i) => { at(m, [-23.3, -20.8][i], 0, [11.6, 12.0][i], facing([i ? -.3 : .3, -1])); pose(m, t + i, {}); X.act(m, t, 'lookUp'); });
  ct('filtration', lt, d, [-25.4, 1.15, 16.2, -22, 2.35, 10], [-18.8, 1.2, 16.2, -22, 2.35, 10], [44, 42]);
  overlay(c => U.signs.forEach((s, i) => { const [x, y] = scr('filtration', -22 + s.dir * (s.len * .55 + .1), s.y, 10.05); tagS(c, s.en, x, y + 70 * 0 + (s.dir < 0 ? -36 : -36), 26, '#ffd65a', clamp((lt - .5 - i * .45) / .3) * fade(lt, d)); })); };
// 65 — DP camps in the Western zones
function dpBase(t, o = {}) { Z.mood('dpcamp', o); Z.animate('dpcamp', t); stash('dpcamp'); U.dpCrowd.visible = o.crowd !== false; U.dpQueue.visible = true; U.dpCrowd.userData.update && U.dpCrowd.userData.update(t); U.dpQueue.userData.update && U.dpQueue.userData.update(t); }
SHOTS[65] = (t, lt, d) => { dpBase(t); at(U.dpTruck, 24, 0, -.5, 0); at(U.banner, 19, 0, -2.6);
  ct('dpcamp', lt, d, [-56, 17, -42, -6, 1, 12], [-39, 9, -27, -12, 2, 10], [44, 41]);
  overlay(c => lowerS(c, 'DISPLACED PERSONS', 'Camps in the Western zones of Germany, 1945', fade(lt, d))); };
// 66 — former POWs and forced labourers in the same line
SHOTS[66] = (t, lt, d) => { dpBase(t); U.dpQueue.visible = false; at(U.dpTruck, 24, 0, -.5, 0); at(U.banner, 19, 0, -2.6);
  U.dpLine.forEach((m, i) => { at(m, 4.3 + i * 1.05, 0, -1.6 + (i % 2) * .12, PI); pose(m, t + i, {}); });
  at(U.dpClerk, 3.0, 0, -1.6, 0); pose(U.dpClerk, t, { write: true });
  ct('dpcamp', lt, d, [10.8, 1.6, 1.9, 8, 1.35, -1.6], [4.2, 1.6, 1.7, 6, 1.35, -1.6], [36, 36]);
  overlay(c => { let last = -1e9; U.dpLine.map((m, i) => [scr('dpcamp', 4.3 + i * 1.05, 2.0, -1.6 + (i % 2) * .12), m]).sort((a, b) => a[0][0] - b[0][0]).forEach(([[x, y, z], m]) => { if (z > 1 || x < 180 || x > L.W - 180 || x - last < 290) return; last = x;
    tagS(c, m.userData.isPow ? 'FORMER POW' : 'FORCED LABOURER', x, y, 30, m.userData.isPow ? '#f2e8d2' : '#ffd65a', clamp((lt - .4) / .4) * fade(lt, d)); }); }); };
// 67 — hope: cheering under the "To the homeland!" banner
SHOTS[67] = (t, lt, d) => { dpBase(t); U.dpQueue.visible = false; at(U.dpTruck, 24, 0, -.5, 0); at(U.banner, 19, 0, -2.6);
  U.cheer.forEach((m, i) => { at(m, 15.9 + i * .95, 0, .1 + (i % 2) * .9, facing([(i - 2.5) * -.08, 1])); pose(m, t + i, {}); if (i % 3 === 0) cheerV(m, t + i * .7); else X.act(m, t + i * .7, 'lookUp'); });
  ct('dpcamp', lt, d, [19.2, 1.2, 7.2, 19, 1.8, -1], [19.0, 1.45, 5.4, 19, 1.95, -1.5], [40, 38]); };
// 68 — fear: alone by a tent at night
SHOTS[68] = (t, lt, d) => { dpBase(t, { sky: 'night', hemi: .4, sun: .2, crowd: false }); at(U.crate, -16, 0, 16.3); at(U.night, -16, 0, 16.3, -FX_); pose(U.night, t, { sit: true, lean: -.25 }); X.act(U.night, t, 'lookDown');
  at(U.dpLantern, -15.3, .11, 16.85); light(0, 'dpcamp', -15.3, .6, 16.85, 1.6, 0xffb050, 6);
  ct('dpcamp', lt, d, [-12.6, 1.15, 18.4, -16, .95, 16.3], [-13.1, 1.05, 18.1, -16, 1.0, 16.3], [36, 30]); };
// 69 — February 1945: the agreement is signed
SHOTS[69] = (t, lt, d) => { Z.mood('office'); stash('office'); light(0, 'office', -.6, 2.6, 0, 4, 0xfff0c8, 10); light(1, 'office', 0, 3.6, 0, 6, 0xfff0d8, 20);
  at(U.dipUS, -.6, 0, 1.15, FX_); pose(U.dipUS, t, { sit: true, write: lt > 1.2 && lt < 5 }); at(U.dipSU, -.6, 0, -1.15, -FX_); pose(U.dipSU, t, { sit: true, write: lt > 4.2 });
  U.sigDocs[0].position.set(-.6, .845, .52); U.sigDocs[1].position.set(-.6, .845, -.52); U.sigDocs[1].rotation.z = PI;
  at(U.miniFlags[0], -.75, .835, 0, -FX_); at(U.miniFlags[1], -.42, .835, 0, -FX_);
  at(U.offUS, -1.9, 0, 1.95, FX_); pose(U.offUS, t, {}); at(U.genSU, -1.9, 0, -1.95, -FX_); pose(U.genSU, t, {});
  ct('office', lt, d, [5.6, 2.3, 2.6, -1, 1.0, 0], [3.4, 1.85, 1.6, -1, 1.0, 0], [38, 34]);
  overlay(c => lowerS(c, 'YALTA, FEBRUARY 1945', 'U.S.–Soviet agreement on liberated prisoners and civilians', fade(lt, d))); };
// 70 — handover across a pontoon bridge on the Elbe
const deckY = z => Math.abs(z) <= 15.9 ? .8 : Math.max(0, .8 - (Math.abs(z) - 15.9) * .8 / 3.2);
SHOTS[70] = (t, lt, d) => { Z.mood('elbe'); Z.animate('elbe', t); stash('elbe');
  U.walkers.forEach((m, i) => { const z = 13 - lt * 1.25 - i * 1.7; at(m, -30 + (i % 2 ? .45 : -.45), deckY(z), z, FX_); pose(m, t + i * .5, { walk: true }); });
  at(U.elGI[1], -27.4, 0, 20.4, facing([-.4, -1])); pose(U.elGI[1], t, { port: true }); at(U.elGI[2], -32.8, 0, 20.8, facing([.4, -1])); pose(U.elGI[2], t, {});
  at(U.hoSU[0], -32.4, 0, -20.6, -FX_); pose(U.hoSU[0], t, { write: true }); at(U.hoSU[1], -27.4, 0, -20.4, facing([-.3, 1])); pose(U.hoSU[1], t, { port: true });
  ct('elbe', lt, d, [-19, 3.4, 22.5, -30, 1.1, 4], [-22.5, 2.8, 21, -30, 1.1, 0], [42, 40]);
  overlay(c => lowerS(c, 'THE HANDOVER', 'Liberated Soviet citizens passed to Soviet authorities', fade(lt, d))); };
// 71 — trains on a vast scale
SHOTS[71] = (t, lt, d) => { Z.mood('station', { fog: [0xb8b8b4, .0011] }); U.stCrowd.visible = true; Z.animate('station', t); U.stCrowd.userData.update && U.stCrowd.userData.update(t);
  const x0 = -60 + lt * 7, x1 = 90 - lt * 6; U.mTrains[0].position.x = x0; U.mTrains[1].position.x = x1; U.mTrains[0].userData.update(x0); U.mTrains[1].userData.update(-x1);
  const lx = U.mTrains[0].userData.loco; U.mSmoke[0].userData.update(t, V3(x0 + 3.2, 4.4, -14)); U.mSmoke[1].userData.update(t, V3(x1 - 3.2, 4.4, -21));
  ct('station', lt, d, [-74, 36, 74, 0, 0, -8], [-44, 22, 58, 10, 0, -8], [40, 38]);
  overlay(c => lowerS(c, 'TRAINS EAST', 'Repatriation through Brest, 1945', fade(lt, d))); };
// 72 — no final choice: a decision made across a table
SHOTS[72] = (t, lt, d) => { dpBase(t, { sky: 'grey' }); U.dpQueue.visible = false; at(U.dpTruck, 24, 0, -.5, 0); at(U.banner, 19, 0, -2.6);
  at(U.repChairs[0], 1.0, 0, -6.95, -FX_); at(U.repChairs[1], 3.0, 0, -6.95, -FX_); at(U.repUS, 1.0, 0, -6.95, -FX_); pose(U.repUS, t, { sit: true, write: true }); at(U.repSU, 3.0, 0, -6.95, -FX_); pose(U.repSU, t, { sit: true, point: lt > 2.2 });
  at(U.repMan, 2.0, 0, -4.75, FX_); pose(U.repMan, t, {}); X.act(U.repMan, t, 'lookDown');
  ct('dpcamp', lt, d, [5.6, 2.3, -2.5, 2.0, 1.0, -6.6], [-1.6, 2.25, -2.8, 2.0, 1.0, -6.6], [42, 40]); };
// 73 — the policy becomes complicated: files pile up
SHOTS[73] = (t, lt, d) => { Z.mood('office'); stash('office'); light(0, 'office', 0, 2.6, 0, 4, 0xfff0c8, 12); light(1, 'office', 0, 3.6, 0, 6, 0xfff0d8, 20); at(U.stacks, 0, 0, 0);
  at(U.offBoss, 4.8, 0, 1.3, facing([-1, -.3])); pose(U.offBoss, t, {}); X.act(U.offBoss, t, 'handsHips'); X.act(U.offBoss, t, 'lookDown');
  ct('office', lt, d, [-3.4, 1.85, 3.1, 0, .95, 0], [2.6, 3.3, 3.9, -1, .9, 0], [44, 44]); };
// 74 — borders that moved
SHOTS[74] = (t, lt, d) => { OV.noGL = true; overlay(c => { PM.borders45(c, lt, d, { title: 'WHAT COUNTED AS SOVIET?' }); const pr = PM.view(24, 53.5, 13), p = ease(clamp((lt - .5) / (d * .5))), [ax, ay] = pr(25.0, 57.4);
    tagS(c, 'ANNEXED BY THE USSR', ax, ay, 30, '#ffe8c8', p); tagS(c, 'WHAT COUNTED AS SOVIET?', L.W / 2, 90, 44, '#f2e8d2', clamp(lt / .5)); }); };
// 75 — Soviet men captured in German uniform
SHOTS[75] = (t, lt, d) => { encBase(t, { sky: 'grey', cut: 26 });
  U.collab.forEach((m, i) => { const st = i % 3 === 1; at(m, 53.4 + (i % 4) * 1.35, 0, -7 + i * 1.9, facing([1, (i % 2) - .5])); pose(m, t + i, {}); if (st || i % 2) { X.act(m, t, 'lookDown'); R(m).head.rotation.z = -.22; } });
  at(U.encGI[0], 61.3, 0, -4.6, facing([-1, .2])); pose(U.encGI[0], t, { port: true }); at(U.encGI[1], 61.2, 0, 6.8, facing([-1, -.3])); pose(U.encGI[1], t, {});
  ct('enclosure', lt, d, [64.6, 1.7, -9.0, 55, 1.1, -4], [64.6, 1.7, 1.0, 55, 1.1, 5], [40, 40]);
  overlay(c => lowerS(c, 'IN GERMAN UNIFORM', 'Soviet citizens captured serving in German formations', fade(lt, d))); };
// 76 — a man who will not go
SHOTS[76] = (t, lt, d) => { dpBase(t, { sky: 'dusk', hemi: 1.1, sun: 1.3 }); U.dpQueue.visible = false; at(U.dpTruck, 24, 0, -.5, 0); at(U.banner, 19, 0, -2.6);
  at(U.refuser, 20.2, 0, 3.4, -FX_); pose(U.refuser, t, {}); X.act(U.refuser, t, 'lookDown'); R(U.refuser).head.rotation.z = -.3;
  at(U.mp, 21.4, 0, 2.6, facing([-.6, 1])); pose(U.mp, t, { point: lt > 1.0 });
  U.waitDP.forEach((m, i) => { at(m, 17.2 + i * 1.0, 0, .9 - (i % 2) * .5, facing([1, 0])); pose(m, t + i, {}); });
  ct('dpcamp', lt, d, [19.2, 1.5, 7.6, 20.6, 1.25, 3.0], [19.7, 1.45, 6.6, 20.6, 1.3, 3.0], [38, 34]); };
