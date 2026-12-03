// ===================== POW 2: Order 270, collaboration, the need to investigate, filtration begins (cues 27-49) =====================
import * as L from './lib3.js';
import * as W from './pow.js';
import * as Z from './powsets.js';
import * as PM from './powmaps.js';
import * as X from './lao.js';
import * as M from './maps.js';
const { THREE, U, SETS, at, mesh, lerp, clamp, ease, overlay, OV, pose, V3, rng, facing } = L;
const { ct, light } = Z;
export const RANGE = { from: 27, to: 49 };
export const SHOTS = {};
const toon = W.toon;
const fade = (lt, d, a = .4) => clamp(lt / a) * (1 - clamp((lt - d + a) / a));
const add = (set, o, x, y, z, ry = 0) => { at(o, x, y, z, ry); SETS[set].add(o); return o; };
const P2 = {}; // this section's actors/props
// caption with a solid dark backing plate (readable at 720p)
function tagP(c, s, x, y, size = 34, col = '#f2e8d2', a = 1, align = 'center') { if (a <= 0) return; c.save(); c.font = `700 ${size}px Cinzel, serif`; const w = c.measureText(s).width, x0 = align === 'left' ? x : align === 'right' ? x - w : x - w / 2;
  c.globalAlpha = Math.min(1, a) * .88; c.fillStyle = '#0e0905'; c.beginPath(); c.roundRect(x0 - size * .55, y - size * 1.08, w + size * 1.1, size * 1.52, size * .3); c.fill(); c.restore(); M.label(c, s, x, y, size, col, a, align); }
const stampP = (c, s1, s2, a) => { tagP(c, s1, 70, 98, 40, '#f2e8d2', a, 'left'); if (s2) tagP(c, s2, 72, 160, 30, '#e8d8b4', a, 'left'); };
// soldier whose headgear sits in its own group, lifted and tipped back so the eyes stay visible
function sol(kind, o = {}) { const m = W.soldier(kind, { ...o, hat: 'none' }), u = W.UNI[kind], hk = o.hat ?? u.hat, h = m.userData.rig.head, n0 = h.children.length;
  if (hk !== 'none') W.hat(h, hk, { col: o.hatC ?? u.col }); const g = new THREE.Group(); h.add(g); h.children.slice(n0).filter(c => c !== g).forEach(c => g.add(c));
  const low = hk === 'pilotka'; g.position.y = o.lift ?? (low ? -.018 : .018); g.rotation.z = o.tilt ?? (low ? .12 : .1); m.userData.hatG = g; return m; }
const hatUp = (m, lift, tilt) => { const g = m.userData.hatG; if (g) { g.position.y = lift; g.rotation.z = tilt; } };
function groundSit(m) { const r = m.userData.rig; r.legs.forEach((l, i) => { l.hip.rotation.z = 1.45 + i * .05; l.knee.rotation.z = -.15 - i * .2; }); r.pelvis.position.y = r.spine.position.y = .16; }
// painted state portrait for the office / interrogation frames (generic, stylised)
function portraitTex() { return canvasTex(256, 340, (x, w, h) => { const g = x.createLinearGradient(0, 0, 0, h); g.addColorStop(0, '#4a4636'); g.addColorStop(1, '#262418'); x.fillStyle = g; x.fillRect(0, 0, w, h);
  x.fillStyle = '#8a8670'; x.beginPath(); x.moveTo(30, h); x.quadraticCurveTo(40, 210, 128, 200); x.quadraticCurveTo(216, 210, 226, h); x.fill(); // tunic
  x.fillStyle = '#6e6a56'; x.fillRect(112, 200, 32, 140); x.fillStyle = '#c8a040'; for (let i = 0; i < 4; i++) { x.beginPath(); x.arc(128, 228 + i * 28, 5, 0, 7); x.fill(); }
  x.fillStyle = '#d8b090'; x.fillRect(110, 176, 36, 30); x.beginPath(); x.ellipse(128, 132, 50, 62, 0, 0, 7); x.fill(); // neck + face
  x.fillStyle = '#2a2018'; x.beginPath(); x.ellipse(128, 86, 54, 30, 0, Math.PI, 0); x.fill(); x.fillRect(74, 84, 10, 34); x.fillRect(172, 84, 10, 34); // hair
  x.fillStyle = '#f0e8dc'; for (const s of [-1, 1]) { x.beginPath(); x.ellipse(128 + s * 20, 124, 9, 6, 0, 0, 7); x.fill(); } x.fillStyle = '#2a1e14'; for (const s of [-1, 1]) { x.beginPath(); x.arc(128 + s * 20, 124, 4, 0, 7); x.fill(); x.fillRect(128 + s * 20 - 12, 110, 24, 4); }
  x.fillStyle = '#2a1e14'; x.beginPath(); x.ellipse(128, 160, 30, 9, 0, Math.PI, 0); x.fill(); x.strokeStyle = '#a07a5a'; x.lineWidth = 3; x.beginPath(); x.moveTo(128, 128); x.lineTo(124, 148); x.lineTo(132, 150); x.stroke(); }); }
function canvasTex(w, h, draw) { const cv = document.createElement('canvas'); cv.width = w; cv.height = h; draw(cv.getContext('2d'), w, h); const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; }
function smokeAt(set, x, y, z, o = {}) { const s = L.smoke(V3(x, y, z), { n: o.n || 30, color: o.col || 0x2e2a28, wind: o.wind || [2, .3], rise: o.rise || 22, size: o.size || 3, grow: o.grow || 4, life: 6, opacity: o.op ?? .85 }); s.userData.local = V3(x, y, z); SETS[set].add(s); return s; }
const fireAt = (set, x, y, z, n = 10, s = 2.4) => { const f = L.fire(n, s); f.userData.isFire = true; at(f, x, y, z); SETS[set].add(f); return f; };
// propaganda poster: "Surrender is treason to the Motherland"
function posterTex() { return canvasTex(640, 900, (x, w, h) => {
  x.fillStyle = '#e8dcc0'; x.fillRect(0, 0, w, h); x.fillStyle = '#b8241c'; x.fillRect(24, 24, w - 48, h - 48);
  // radiating light
  x.save(); x.translate(w / 2, 470); x.fillStyle = 'rgba(255,200,120,.16)'; for (let i = 0; i < 16; i++) { x.rotate(Math.PI / 8); x.beginPath(); x.moveTo(0, 0); x.lineTo(-40, -600); x.lineTo(40, -600); x.fill(); } x.restore();
  // soldier silhouette with bayonet, striding
  x.fillStyle = '#1a1410'; x.beginPath(); x.ellipse(320, 300, 46, 52, 0, 0, 7); x.fill(); x.beginPath(); x.ellipse(320, 262, 62, 26, 0, Math.PI, 0); x.fill();
  x.beginPath(); x.moveTo(250, 350); x.lineTo(392, 350); x.lineTo(412, 540); x.lineTo(240, 540); x.fill();
  x.beginPath(); x.moveTo(250, 535); x.lineTo(310, 535); x.lineTo(275, 700); x.lineTo(215, 700); x.fill(); x.beginPath(); x.moveTo(330, 535); x.lineTo(400, 535); x.lineTo(425, 700); x.lineTo(365, 700); x.fill();
  x.strokeStyle = '#1a1410'; x.lineWidth = 16; x.beginPath(); x.moveTo(230, 520); x.lineTo(470, 150); x.stroke(); x.lineWidth = 5; x.beginPath(); x.moveTo(470, 150); x.lineTo(500, 98); x.stroke();
  x.fillStyle = '#e8c030'; x.beginPath(); for (let i = 0; i < 10; i++) { const a = i / 10 * Math.PI * 2 - Math.PI / 2, r = i % 2 ? 9 : 22; i ? x.lineTo(320 + Math.cos(a) * r, 258 + Math.sin(a) * r) : x.moveTo(320 + Math.cos(a) * r, 258 + Math.sin(a) * r); } x.fill();
  x.fillStyle = '#f2e8d2'; x.textAlign = 'center'; x.font = '900 54px DejaVu Sans, sans-serif'; x.fillText('СДАЧА В ПЛЕН —', w / 2, 112); x.font = '900 60px DejaVu Sans, sans-serif'; x.fillText('ИЗМЕНА', w / 2, 784); x.fillText('РОДИНЕ!', w / 2, 852); }); }
// a broken truss bridge over a dry gully (pocket set, x≈60)
function brokenBridge() { const g = new THREE.Group(), st = toon(0x3c4038), wd = toon(0x5a4a36), earth = toon(0x5a4a38);
  mesh(new THREE.PlaneGeometry(10, 400), toon(0x2a2620), [0, .03, 0], [-Math.PI / 2, 0, 0], g); // gully floor (dark)
  for (const s of [-1, 1]) { for (const z of [-2, 2]) mesh(new THREE.BoxGeometry(.8, 1.5, .8), toon(0x7a7268), [s * 6.6, .75, z], [0, 0, 0], g); mesh(new THREE.BoxGeometry(1.6, .5, 6), earth, [s * 7.4, .25, 0], [0, 0, 0], g); // piers + low bank
    const half = new THREE.Group(); mesh(new THREE.BoxGeometry(4.2, .3, 5), st, [-2.1 * s, 0, 0], [0, 0, 0], half); for (const z of [-2.4, 2.4]) { mesh(new THREE.BoxGeometry(4.2, .1, .1), st, [-2.1 * s, 1.2, z], [0, 0, 0], half); for (let k = 0; k < 4; k++) mesh(new THREE.BoxGeometry(.1, 1.3, .1), st, [-(k + .3) * s, .6, z], [0, 0, (k % 2 ? .5 : -.5)], half); }
    at(half, s * 5, 1.55, 0); half.rotation.z = s * -.32; g.add(half); }
  { const wm = new THREE.MeshToonMaterial({ color: 0x3e5866, gradientMap: L.GRAD, emissive: 0x16242c }); const wa = mesh(new THREE.PlaneGeometry(9.4, 400), wm, [0, .07, 0], [-Math.PI / 2, 0, 0], g); wa.userData.noToon = true; wa.receiveShadow = true;
    for (const s of [-1, 1]) mesh(new THREE.PlaneGeometry(.5, 400), toon(0x8a8a78), [s * 4.6, .08, 0], [-Math.PI / 2, 0, 0], g); } // river water + pale bank line
  for (let i = 0; i < 7; i++) mesh(new THREE.BoxGeometry(1.6, .12, .3), wd, [-1.8 + i * .6, .1, -3 + i * 1.1], [0, i * .7, .1], g); // fallen planks
  return g; }
function ammoBox() { const g = new THREE.Group(), w = toon(0x5a5236); mesh(new THREE.BoxGeometry(.5, .04, .3), w, [0, .02, 0], [0, 0, 0], g); for (const [x, z, sx, sz] of [[0, .14, .5, .03], [0, -.14, .5, .03], [.24, 0, .03, .3], [-.24, 0, .03, .3]]) mesh(new THREE.BoxGeometry(sx, .22, sz), w, [x, .11, z], [0, 0, 0], g);
  mesh(new THREE.BoxGeometry(.5, .03, .3), w, [0, .3, -.26], [1.1, 0, 0], g); return g; }
function holdOnChest(m, obj, x, y, z, rot = [0, 0, 0]) { m.userData.rig.spine.add(obj); obj.position.set(x, y, z); obj.rotation.set(...rot); return obj; }
const armsForward = (m, a = .8, e = 1.1) => { const r = m.userData.rig; r.arms[0].sh.rotation.z = a; r.arms[1].sh.rotation.z = a; r.arms[0].el.rotation.z = e; r.arms[1].el.rotation.z = e; r.arms[0].sh.rotation.x = .25; r.arms[1].sh.rotation.x = -.25; };
const sit = (m, t, o = {}) => pose(m, t, { sit: true, ...o });
function villageMood(kind) { if (P2.vFires) P2.vFires.forEach(f => f.visible = kind === 'burn');
  if (kind === 'night') Z.mood('village', { sky: 'night', fog: [0x1e263c, .006], hemi: .55, sun: .35, sunPos: [30, 50, 40], hemiCols: [0x8a9ac8, 0x2a2a3a] });
  else if (kind === 'dusk') Z.mood('village', { sky: 'dusk', fog: [0xd89a8a, .003], hemi: 1.1, sun: 1.8, sunPos: [-60, 14, 10] });
  else if (kind === 'burn') Z.mood('village', { sky: 'smoke', fog: [0x7a5a48, .004], hemi: 1.0, sun: 1.2 });
  else Z.mood('village', { sky: 'grey', fog: [0xb8b8b4, .003], hemi: 1.5, sun: 1.4 }); }
const officeLights = () => { light(0, 'office', -6.6, 1.4, -.4, 3, 0xffd890, 10); light(1, 'office', 0, 3.6, 0, 6, 0xfff0d8, 20); light(2, 'office', -1, 3.0, 3.4, 2.2, 0xffe8c8, 14); }; // third lamp keeps the +z wall out of black
const interrogLights = () => { U.intDesk.userData.lamp.position.set(-.42, .79, -.58); /* lamp clear of the writing hand */ light(0, 'interrog', -.42, 1.3, -.58, 3, 0xffd890, 8); light(1, 'interrog', .3, 2.1, 0, 2, 0xfff0c8, 10); };
const pocketClean = () => { U.pkColumn.visible = false; U.pkGuards.visible = false; };

export async function build() { Z.buildAll(['office', 'interrog', 'village', 'pocket', 'enclosure', 'filtration']);
  // ---- office: the leader at the head desk, generals standing at the long table
  P2.leader = add('office', sol('general', { seed: 901, noMustache: false }), -7.05, .1, 0, 0);
  P2.gens = [[-3.6, -1.75], [-2.2, 1.75], [-4.9, 2.45]].map(([x, z], i) => add('office', sol(i ? 'general' : 'sovOff', { seed: 910 + i, lift: .03, tilt: .16 }), x, 0, z, facing([-7 - x, -z * .9])));
  hatUp(P2.leader, .04, .28);
  // the office room is open on +z; close it so wide shots never look out into the void
  { const rm = SETS.office.children.find(o => o.isGroup && o.children.some(c => c.geometry && c.geometry.parameters && c.geometry.parameters.width === 16 && Math.abs(c.position.z + 5) < .01));
    if (rm) rm.children.filter(c => c.isMesh && Math.abs(c.position.z + 5) < .01).forEach(c => { const k = c.clone(); k.position.z = 5; rm.add(k); }); }
  // the portrait frames get a painted face instead of a blank silhouette
  { const pt = portraitTex(); L.plate(.84 * 1.6, 1.12 * 1.6, pt, SETS.office, [-7.9 + .09, 2.6, 0], [0, Math.PI / 2, 0]); L.plate(.84, 1.12, pt, SETS.interrog, [-3.42 + .056, 2.2, 0], [0, Math.PI / 2, 0]); }
  // ---- village: izba for the night knock (door faces the street, +z)
  P2.knockIzba = add('village', W.izba({ col: 0x6a4e34, lit: true }), 70, 0, -14, Math.PI / 2);
  P2.knockers = [['nkvd', 71.1, -9.0, Math.PI / 2], ['sov', 69.4, -8.1, Math.PI / 2 - .3], ['sov', 73.3, -8.3, Math.PI / 2 + .45]].map(([k, x, z, r], i) => add('village', sol(k, { seed: 930 + i, rifle: k === 'sov' }), x, 0, z, r));
  // ---- village: propaganda board at the roadside
  { const b = new THREE.Group(); for (const s of [-1, 1]) mesh(new THREE.BoxGeometry(.12, 3.0, .12), toon(0x4a3a2a), [s * 1.0, 1.5, -.08], [0, 0, 0], b); mesh(new THREE.BoxGeometry(2.3, 2.8, .06), toon(0x5a4a36), [0, 1.75, -.06], [0, 0, 0], b); mesh(new THREE.BoxGeometry(2.5, .1, .3), toon(0x4a3a2a), [0, 3.2, -.02], [0, 0, 0], b);
    L.plate(1.8, 2.53, posterTex(), b, [0, 1.75, -.02]); P2.board = add('village', b, 52, 0, -4.4, 0); }
  P2.marchers = [0, 1, 2].map(i => add('village', sol('sovH', { seed: 940 + i, rifle: true, lift: .045, tilt: .32 }), 0, 0, -1.6 + (i % 2) * .9, 0));
  // ---- village: mother on a bench before her izba at dusk
  P2.homeIzba = add('village', W.izba({ col: 0x7a5a3a, roof: 0x6a6a5a, lit: true }), 90, 0, 14, Math.PI / 2);
  { const bn = W.bench(1.6); bn.scale.set(1, .42, .45); at(bn, 90, 0, 9.4, 0); SETS.village.add(bn); P2.bench = bn; }
  P2.mother = add('village', W.woman({ seed: 31, scarfC: 0xa88a62, shirt: 0x6a6070, lower: 0x3a3440, hairC: 0x6a4a2a }), 90, 0, 9.4, Math.PI / 2 - .5);
  { const lt = L.plate(.24, .3, canvasTex(240, 300, (x, w, h) => { x.fillStyle = '#e8e0c8'; x.fillRect(0, 0, w, h); x.strokeStyle = '#4a4a6a'; x.lineWidth = 3; for (let i = 0; i < 9; i++) { x.beginPath(); x.moveTo(24, 40 + i * 28); x.lineTo(w - 24 - (i % 3) * 30, 40 + i * 28); x.stroke(); } x.fillStyle = '#c8b898'; x.beginPath(); x.moveTo(0, 0); x.lineTo(w / 2, 50); x.lineTo(w, 0); x.fill(); }), new THREE.Group(), [0, 0, 0]); P2.letter = holdOnChest(P2.mother, lt.parent, .36, .22, 0, [0, -Math.PI / 2, 0]); lt.rotation.set(-.9, 0, 0); }
  { const h = P2.mother.userData.rig.head, sc = new THREE.Group(); h.children.slice(-3).forEach(c => sc.add(c)); h.add(sc); sc.visible = false; } // no headscarf: it sat over her eyes
  { const st = toon(0x3a3440); P2.mother.userData.rig.legs.forEach(l => l.hip.traverse(o => { if (o.isMesh && o.material?.color && o.material.color.r > .6 && o.material.color.g > .45) o.material = st; })); } // dark woollen stockings, no bare skin when seated
  P2.watcher = add('village', sol('nkvd', { seed: 950 }), 80, 0, 5.2, 0);
  // ---- village: the returning man and his follower
  P2.returnee = add('village', sol('sovGC', { seed: 960, rifle: false }), 0, 0, .6, 0);
  P2.follower = add('village', sol('nkvd', { seed: 961 }), 0, 0, -.8, 0);
  // ---- village: fires for the burning-village long shot (hidden in other shots)
  P2.vFires = []; P2.vSmoke = [];
  [[-40, 11], [-25, -11], [-10, 11], [5, -11], [-25, 11]].forEach(([x, z], i) => { P2.vFires.push(fireAt('village', x, 3.6, z, 14, 4)); const s = smokeAt('village', x, 5, z, { size: 6, rise: 26, col: 0x8a827c, op: .42, n: 40, grow: 5, wind: [2.4, .4] }); P2.vSmoke.push(s); P2.vFires.push(s); });
  P2.raiders = [0, 1, 2].map(i => add('village', sol('collab', { seed: 970 + i, rifle: true }), -66 + i * 1.6, 0, 1.4 - i * 1.2, -.05));
  // ---- village: volunteer auxiliary escorting civilians (split right)
  P2.escort = add('village', sol('collab', { seed: 980, rifle: true }), 22, 0, 0, 0);
  P2.civs = [W.woman({ seed: 41 }), W.peasant({ seed: 42, hat: true }), W.woman({ seed: 43, scarfC: 0xc8b890 })].map((m, i) => add('village', m, 24.5 + i * .9, 0, (i - 1) * .7, 0));
  // ---- pocket: surrounded men by the broken bridge
  SETS.pocket.children.forEach(o => { const pr = o.isMesh && o.geometry.type === 'BoxGeometry' && o.geometry.parameters; if (!pr || Math.abs(pr.height / pr.width - .5) > .001 || Math.abs(pr.depth / pr.width - .8) > .001 || Math.abs(o.position.y - pr.width * .2) > .001) return;
    o.rotation.x = o.rotation.z = 0; o.position.y = pr.height / 2 - .03; }); // rubble blocks: flat on the ground, no tilted floating slabs
  pocketClean(); P2.bridge = add('pocket', brokenBridge(), 60, 0, 0, 0);
  P2.pkMen = [['sovH', 48.4, -1.2, -.25], ['sov', 49.3, .6, .1], ['sovH', 47.2, 1.5, .4]].map(([k, x, z, r], i) => add('pocket', sol(k, { seed: 990 + i, rifle: true, lift: .045, tilt: .32 }), x, 0, z, r));
  P2.ammo = add('pocket', ammoBox(), 48.9, 0, -.2, .3);
  P2.pkPz = add('pocket', W.panzer(), 86, 0, 8, Math.PI + .3);
  P2.lone = add('pocket', sol('sovH', { seed: 999, rifle: true, lift: .045, tilt: .32 }), 2, 0, .6, 0);
  // ---- enclosure (outside the wire): recruitment table, auxiliaries drilling, forced labour
  P2.recTable = add('enclosure', W.interrogationDesk({ lit: false }), 72, 0, -14, 0); P2.recTable.userData.lamp.visible = false; // no desk lamp out of doors
  P2.recOff = add('enclosure', sol('gerOff', { seed: 1001, lift: .04, tilt: .3 }), 71.0, 0, -14, 0);
  P2.recAux = add('enclosure', sol('collab', { seed: 1002, rifle: true }), 71.3, 0, -12.2, facing([.6, -1]));
  P2.recPow = [[73.5, -14.0], [74.5, -15.0], [75.3, -16.0]].map(([x, z], i) => add('enclosure', sol(i % 2 ? 'powBare' : 'pow', { seed: 1010 + i }), x, 0, z, facing([-1, .35 * i])));
  P2.drill = []; for (let r = 0; r < 2; r++) for (let c = 0; c < 5; c++) P2.drill.push(add('enclosure', sol('collab', { seed: 1100 + r * 5 + c, rifle: true }), 0, 0, 0, 0));
  P2.drillNco = add('enclosure', sol('gerOff', { seed: 1120 }), 108, 0, 4, Math.PI / 2);
  P2.hungry = add('enclosure', sol('powBare', { seed: 1130 }), 58.7, 0, 20.5, 0);
  P2.breadGer = add('enclosure', sol('ger', { seed: 1131, rifle: false, lift: .04, tilt: .3 }), 61.0, 0, 20.5, Math.PI);
  { const br = new THREE.Group(); mesh(new THREE.CapsuleGeometry(.08, .16, 4, 10), toon(0x9a6a34), [0, 0, 0], [0, 0, Math.PI / 2], br).scale.set(1, 1, 1.2); P2.bread = holdOnChest(P2.breadGer, br, .4, .18, 0); }
  P2.diggers = [0, 1, 2, 3].map(i => add('enclosure', sol(i % 2 ? 'powBare' : 'pow', { seed: 1140 + i }), 100 + i * 1.6, 0, 30 + (i % 2) * .8, Math.PI / 2 + (i - 1.5) * .2));
  P2.digGuard = add('enclosure', sol('ger', { seed: 1150, rifle: true, lift: .045, tilt: .32 }), 104.6, 0, 33.6, Math.PI / 2 + .3);
  { const tr = mesh(new THREE.BoxGeometry(8, .04, 1.4), toon(0x3a2e22), [102.5, .025, 29.2], [0, 0, 0], SETS.enclosure); for (let i = 0; i < 6; i++) mesh(new THREE.BoxGeometry(1.0, .25, .6), toon(0x5a4a36), [99 + i * 1.3, .12, 28.1], [0, i, 0], SETS.enclosure); }
  // ---- enclosure: liberation — Soviet soldiers enter, POWs rise
  P2.libSov = [0, 1, 2, 3].map(i => add('enclosure', sol(i ? 'sovH' : 'sovOff', { seed: 1200 + i, rifle: !!i }), 0, 0, 0, Math.PI));
  P2.libPow = [[57.8, -2.6], [57.6, 1.8], [56.9, -.4], [57.9, 3.6]].map(([x, z], i) => add('enclosure', sol(i % 2 ? 'powBare' : 'pow', { seed: 1210 + i }), x, 0, z, -.1 * i));
  P2.libFlag = add('enclosure', W.flagPole(4.5, W.sovDraw, { w: 1.2, fh: .8 }), 62.6, 0, -6.2, 0);
  // the capsule crowd keeps clear of the gate and the east wire; real men stand there instead
  { const r = rng(5); U.encCrowd.userData.pts.forEach(p => { if (p.x > 42) { p.x = lerp(-55, 38, r()); p.z = lerp(-36, 36, r()); } }); U.encCrowd.userData.update(0); }
  P2.gatePow = [[53.6, -3.6, 0], [54.2, -.9, 1], [53.4, 2.6, 0], [52.0, 4.8, 1], [51.2, -2.2, 1], [50.6, 1.0, 0], [49.6, 3.4, 0], [49.4, -4.6, 1]].map(([x, z, b], i) => add('enclosure', sol(b ? 'powBare' : 'pow', { seed: 1230 + i }), x, 0, z, facing([1, -z * .08])));
  P2.wirePow = [[55.4, 22.6, 's'], [54.0, 19.2, 'k'], [53.0, 24.6, 's'], [51.6, 21.0, ''], [56.2, 17.6, '']].map(([x, z, k], i) => { const m = add('enclosure', sol(i % 2 ? 'pow' : 'powBare', { seed: 1250 + i }), x, 0, z, facing([1, .3 - i * .15])); m.userData.k = k; return m; });
  // ---- interrogation: investigator with an open file
  P2.inv = add('interrog', sol('nkvd', { seed: 1300, lift: .028, tilt: .22 }), -1.05, .1, 0, 0);
  { const f = W.folder({ label: 'ДЕЛО' }); at(f, -.35, .8, .05, -.15); SETS.interrog.add(f); }
  // ---- filtration: officer at the table, the man in front of him
  P2.fOff = add('filtration', sol('nkvd', { seed: 1400, lift: .045, tilt: .3 }), -1.3, .1, 0, 0);
  // filtration: real men in the queue instead of capsule figures; flag clear of the camp banner
  U.filQueue.visible = false; U.filCrowd.visible = false; U.filFlag.position.set(-1.5, 0, -12.5);
  P2.queue = Array.from({ length: 12 }, (_, i) => add('filtration', sol(i % 3 === 1 ? 'powBare' : 'pow', { seed: 1420 + i }), 8.4 + i * 1.25, 0, (i % 2 ? .16 : -.1), Math.PI));
  P2.fPow = add('filtration', sol('pow', { seed: 1401 }), 1.55, 0, .05, Math.PI);
  { const pb = L.plate(.11, .15, canvasTex(110, 150, (x, w, h) => { x.fillStyle = '#6a2a22'; x.fillRect(0, 0, w, h); x.fillStyle = '#d8b860'; x.font = '700 22px serif'; x.textAlign = 'center'; x.fillText('★', w / 2, 60); }), new THREE.Group(), [0, 0, 0]); P2.idBook = holdOnChest(P2.fPow, pb.parent, .42, .18, -.05, [0, -Math.PI / 2, 0]); }
}

// 27 — Moscow: the leadership demands resistance whatever the circumstances
SHOTS[27] = (t, lt, d) => { Z.mood('office'); officeLights(); Z.animate('office', t);
  ct('office', lt, d, [5.6, 2.2, -2.0, -6.5, 1.35, .2], [1.8, 1.85, -1.3, -6.6, 1.3, .2], [38, 34]);
  sit(P2.leader, t, { write: lt > 2.5 }); P2.leader.userData.rig.head.rotation.z = -.08; P2.gens.forEach((m, i) => pose(m, t + i, { look: i === 2 ? -.3 : 0 }));
  overlay(c => stampP(c, 'MOSCOW', 'SUMMER 1941', fade(lt, d))); };
// 28 — Order No. 270 over the head desk
SHOTS[28] = (t, lt, d) => { Z.mood('office'); officeLights(); ct('office', lt, d, [-4.2, 1.7, 1.6, -6.2, .9, 0], [-4.6, 1.5, 1.2, -6.2, .9, 0], [40, 36]); sit(P2.leader, t, { write: true }); P2.leader.userData.rig.head.rotation.z = -.08;
  overlay(c => PM.orderDoc(c, lt + .2, { scale: lerp(.8, .88, clamp(lt / d)) })); };
// 29 — night knock on a family's door
SHOTS[29] = (t, lt, d) => { villageMood('night'); Z.animate('village', t); light(0, 'village', 71.2, 1.8, -8.3, 4, 0xffd890, 9); light(1, 'village', 70, 1.6, -10.6, 2.5, 0xffb060, 6);
  ct('village', lt, d, [75.6, 1.7, -2.6, 70.9, 1.5, -10], [74.0, 1.6, -4.6, 71.0, 1.6, -10.2], [42, 38]);
  const [o, a, b] = P2.knockers; pose(o, t, {}); pose(a, t, { port: true }); pose(b, t, { port: true, look: .3 });
  const r = o.userData.rig, k = (lt % 1.4) < .7 ? Math.max(0, Math.sin((lt % 1.4) * Math.PI * 4.3)) : 0; r.arms[1].sh.rotation.z = 1.25; r.arms[1].sh.rotation.x = -.15; r.arms[1].el.rotation.z = .55 + k * .5;
  overlay(c => stampP(c, 'FAMILIES TOO', 'ORDER No. 270', fade(lt, d))); };
// 30 — poster: surrender is treason
SHOTS[30] = (t, lt, d) => { villageMood('grey'); Z.animate('village', t);
  ct('village', lt, d, [53.4, 1.7, 4.6, 52, 1.8, -4.4], [52.4, 1.85, 1.2, 52, 1.85, -4.4], [44, 40]);
  P2.marchers.forEach((m, i) => { at(m, 44 + lt * 3.2 - i * 1.6, 0, -1.6 + (i % 2) * .7, 0); pose(m, t + i * .3, { walk: true, port: true, speed: 7 }); });
  overlay(c => { const a = clamp((lt - 1.4) / .5) * fade(lt, d); tagP(c, '“SURRENDER IS TREASON TO THE MOTHERLAND”', 960, 1010, 40, '#f2e8d2', a); }); };
// 31 — surrounded: no ammunition, the bridge down (river below), the road cut
SHOTS[31] = (t, lt, d) => { Z.mood('pocket'); Z.animate('pocket', t); pocketClean();
  ct('pocket', lt, d, [40.4, 1.6, 6.8, 55, 1.0, -.9], [42.2, 2.2, 6.2, 59.5, 1.2, -2.4], [44, 40], .02);
  const [a, b, c] = P2.pkMen; pose(a, t, { kneel: true, look: -.4 }); const ra = a.userData.rig; ra.arms[1].sh.rotation.z = .9; ra.arms[1].el.rotation.z = 1.3; ra.head.rotation.z = -.4;
  pose(b, t, { port: true, look: .5 }); pose(c, t, { kneel: true, aim: lt > 3.5 });
  overlay(c2 => { ['NO AMMUNITION', 'NO BRIDGE', 'NO ROAD'].forEach((s, i) => tagP(c2, s, 1480, 140 + i * 72, 36, '#f2e8d2', clamp((lt - 1.2 - i * 1.6) / .4) * fade(lt, d, .3), 'left')); }); };
// 32 — split: the order vs the battlefield
SHOTS[32] = (t, lt, d) => { OV.split = [
  () => { Z.mood('office'); officeLights(); L.pl1.intensity = 1.6; sit(P2.leader, t, {}); const rl = P2.leader.userData.rig; rl.arms.forEach(a => { a.sh.rotation.z = .18; a.el.rotation.z = .35; }); rl.head.rotation.z = -.12; /* hands rest in the lap, below the desk top */ ct('office', lt, d, [-4.4, 1.5, 1.3, -6.9, 1.35, -.1], [-4.6, 1.45, 1.1, -6.9, 1.35, -.1], [44, 40]); },
  () => { L.pl1.intensity = 0; L.pl2.intensity = 0; Z.mood('pocket'); Z.animate('pocket', t); pocketClean(); const [a, b, c] = P2.pkMen; pose(a, t, { kneel: true }); pose(b, t, { port: true, look: .5 }); pose(c, t, { kneel: true, aim: true });
    ct('pocket', lt, d, [51.6, 1.3, 4.4, 47.8, 1.0, .4], [51.2, 1.28, 4.0, 47.8, 1.0, .4], [40, 37], .02); } ];
  overlay(c => { const a = fade(lt, d); tagP(c, 'THE ORDER', 480, 110, 40, '#f2e8d2', a); tagP(c, 'THE BATTLEFIELD', 1440, 110, 40, '#f2e8d2', a); }); };
// 33 — a formation destroyed: helmets, rifles, one man walking away into the smoke
SHOTS[33] = (t, lt, d) => { Z.mood('pocket'); Z.animate('pocket', t); pocketClean();
  ct('pocket', lt, d, [-2.5, .6, 3.0, 8, .5, -.4], [-2, 1.6, 3.0, 12, 1.3, -.2], [40, 40]);
  at(P2.lone, 4 + lt * 1.1, 0, .9, 0); pose(P2.lone, t, { walk: true, speed: 4.5 }); };
// 34 — home: a mother with a letter; a watcher at the fence
SHOTS[34] = (t, lt, d) => { villageMood('dusk'); Z.animate('village', t); light(0, 'village', 90.8, 1.6, 10.6, 1.6, 0xffc070, 4); light(1, 'village', 91.3, 1.6, 8.0, 2.4, 0xffdcb4, 4);
  ct('village', lt, d, [92.7, 1.3, 6.3, 89.1, 1.05, 9.9], [92.3, 1.25, 6.7, 89.1, 1.05, 9.9], [42, 38]);
  sit(P2.mother, t, {}); armsForward(P2.mother, .7, 1.25); P2.mother.userData.rig.head.rotation.z = -.08;
  at(P2.watcher, 80.2 + Math.min(lt, 2.4) * .75, 0, 10.8, 0); pose(P2.watcher, t, { walk: lt < 2.4, look: lt > 2.4 ? .2 : 0, speed: 3.5 }); };
// 35 — the questions follow him home
SHOTS[35] = (t, lt, d) => { villageMood('dusk'); Z.animate('village', t); const x = -20 + lt * 1.3;
  at(P2.returnee, x, 0, .6, 0); pose(P2.returnee, t, { walk: true, speed: 5 }); at(P2.follower, x - 7 + lt * .1, 0, -.8, 0); pose(P2.follower, t + .5, { walk: true, speed: 5 });
  ct('village', lt, d, [x + 3.8, 1.55, 4.2, x - 2.5, 1.35, 0], [x + 5.5, 1.6, 4.6, x - 3, 1.4, 0], [40, 38]); };
// 36 — recruitment at the camp gate
SHOTS[36] = (t, lt, d) => { Z.mood('enclosure'); P2.libFlag.visible = true; Z.animate('enclosure', t); U.encTowers.forEach(x => x.userData.beam && (x.userData.beam.visible = false));
  ct('enclosure', lt, d, [77.0, 1.7, -9.8, 71.9, 1.35, -14.6], [76.2, 1.65, -10.6, 71.9, 1.35, -14.6], [42, 38]);
  pose(P2.recOff, t, { point: lt > 1, look: .2 }); pose(P2.recAux, t, { port: true });
  P2.recPow.forEach((m, i) => { pose(m, t + i, { look: i ? .3 : 0 }); if (i === 0) at(m, lerp(74.1, 73.5, ease(clamp(lt / 2))), 0, -14, facing([-1, .75])); });
  overlay(c => stampP(c, 'RECRUITMENT', 'GERMAN-HELD CAMP', fade(lt, d, .15))); };
// 37 — auxiliaries in German service, drilling
SHOTS[37] = (t, lt, d) => { Z.mood('enclosure'); P2.libFlag.visible = true; Z.animate('enclosure', t);
  const x0 = 100 + lt * 1.2; P2.drill.forEach((m, i) => { const r = Math.floor(i / 5), c = i % 5; at(m, x0 - c * 1.9 - r * .95, 0, 1.9 - r * 2.0, 0); pose(m, t, { walk: true, port: true, speed: 6.5 }); });
  at(P2.drillNco, 104.5, 0, -3.8, -Math.PI / 2 + .3); pose(P2.drillNco, t, { look: -.2, point: lt > 3 && lt < 6 });
  ct('enclosure', lt, d, [x0 + 1, 3.4, 11.5, x0 - 4, .9, .4], [x0 - 1, 3.0, 12.2, x0 - 4.6, .9, .4], [40, 40]);
  overlay(c => { const a = clamp((lt - 1) / .4) * fade(lt, d); tagP(c, 'AUXILIARIES · GUARDS · MILITARY UNITS', 960, 1010, 38, '#f2e8d2', a); }); };
// 38 — motives varied (real prisoners inside the gate behind the cards)
SHOTS[38] = (t, lt, d) => { Z.mood('enclosure'); P2.libFlag.visible = true; Z.animate('enclosure', t); U.encGuards.forEach(g => g.visible = false);
  P2.gatePow.forEach((m, i) => pose(m, t + i, { look: (i % 3 - 1) * .3 }));
  ct('enclosure', lt, d, [59.7, 1.74, -.5, 52, 1.3, .6], [59.1, 1.7, -.15, 52, 1.3, .6], [42, 40]);
  overlay(c => { const a = clamp(lt / .4) * (1 - clamp((lt - d + .3) / .3)); c.fillStyle = `rgba(12,8,6,${.72 * a})`; c.fillRect(0, 0, 1920, 1080); tagP(c, 'MOTIVES VARIED', 960, 170, 46, '#f2e8d2', a);
    const panels = [['OPPOSED', 'STALIN', 1.2], ['ADVANTAGE OVER', 'FELLOW PRISONERS', 2.8], ['HUNGER', '', d - .9]];
    panels.forEach(([s1, s2, t0], i) => { const p = clamp((lt - t0) / .45), x = 360 + i * 600, y = 560 - (1 - ease(p)) * 40; if (p <= 0) return; c.save(); c.globalAlpha = a * p;
      c.fillStyle = '#e8dcc0'; c.fillRect(x - 240, y - 230, 480, 420); c.strokeStyle = '#6a5a48'; c.lineWidth = 3; c.strokeRect(x - 225, y - 215, 450, 390);
      c.fillStyle = '#2a1a10'; c.strokeStyle = '#2a1a10'; c.lineWidth = 8;
      if (i === 0) { c.fillStyle = '#5a4a3a'; c.fillRect(x - 60, y - 160, 120, 150); c.strokeStyle = '#b01a10'; c.lineWidth = 12; c.beginPath(); c.moveTo(x - 80, y - 170); c.lineTo(x + 80, y); c.moveTo(x + 80, y - 170); c.lineTo(x - 80, y); c.stroke(); }
      if (i === 1) { c.fillStyle = '#9a6a34'; c.beginPath(); c.ellipse(x - 40, y - 80, 70, 42, 0, 0, 7); c.fill(); c.beginPath(); c.ellipse(x + 60, y - 70, 46, 30, 0, 0, 7); c.fill(); c.fillStyle = '#2a1a10'; c.fillRect(x - 90, y - 10, 180, 8); }
      if (i === 2) { c.beginPath(); c.ellipse(x, y - 90, 100, 30, 0, 0, Math.PI); c.stroke(); c.beginPath(); c.ellipse(x, y - 90, 100, 18, 0, 0, 7); c.stroke(); }
      c.textAlign = 'center'; c.fillStyle = '#2a1a10'; c.font = '700 38px Cinzel, serif'; c.fillText(s1, x, y + 80); c.fillText(s2, x, y + 130); c.restore(); }); }); };
// 39 — hunger: bread held out to the wire (guard stops short of the strands)
SHOTS[39] = (t, lt, d) => { Z.mood('enclosure'); P2.libFlag.visible = false; /* German-held camp: no flag on the tower */ Z.animate('enclosure', t);
  ct('enclosure', lt, d, [61.7, 1.35, 26.4, 59.8, .95, 20.5], [61.5, 1.32, 25.9, 59.8, .95, 20.5], [36, 34]);
  P2.wirePow.forEach((m, i) => { const k = m.userData.k; pose(m, t + i, { kneel: k === 'k', look: .2 * (i % 2 ? 1 : -1) }); if (k === 's') groundSit(m); });
  pose(P2.hungry, t, { kneel: true, look: lt > 1.5 ? .25 : -.2 }); P2.hungry.userData.rig.head.rotation.z = lt > 1.5 ? .22 : -.2; if (lt > 2.2) { const ra = P2.hungry.userData.rig; ra.arms[1].sh.rotation.z = lerp(0, .9, clamp((lt - 2.2) / 1.2)); ra.arms[1].el.rotation.z = .4; }
  pose(P2.breadGer, t, {}); armsForward(P2.breadGer, lerp(.5, .85, ease(clamp(lt / 2))), .9); };
// 40 — a burning village, seen from afar
SHOTS[40] = (t, lt, d) => { villageMood('burn'); Z.animate('village', t); P2.vSmoke.forEach(s => s.userData.update(t, s.userData.local));
  ct('village', lt, d, [-72, 2.1, 5.4, -20, 3.2, 0], [-71, 1.9, 4.2, -20, 3.6, 0], [40, 36]);
  P2.raiders.forEach((m, i) => pose(m, t + i, { port: true, look: (i - 1) * .2 })); };
// 41 — the investigator reads a file
SHOTS[41] = (t, lt, d) => { Z.mood('interrog'); interrogLights(); light(2, 'interrog', .2, 1.45, .55, 1.4, 0xffe0b8, 4); L.pl1.intensity = 1.8;
  ct('interrog', lt, d, [1.5, 1.4, 1.25, -1.0, 1.22, 0], [.95, 1.36, .85, -1.0, 1.2, 0], [40, 36]);
  sit(P2.inv, t, { write: lt > 1.8 }); P2.inv.userData.rig.head.rotation.z = lt > 1.8 ? -.22 : -.05; };
// 42 — captivity alone proves nothing
SHOTS[42] = (t, lt, d) => { Z.mood('interrog'); interrogLights(); sit(P2.inv, t, {}); ct('interrog', lt, d, [1.6, 1.6, 1.3, -.9, 1.0, 0], [1.5, 1.55, 1.2, -.9, 1.0, 0], [40, 38]);
  overlay(c => { const a = fade(lt, d, .3); c.fillStyle = `rgba(12,8,6,${.7 * a})`; c.fillRect(0, 0, 1920, 1080); c.globalAlpha = a;
    PM.doc(c, lt + .2, [['PERSONAL FILE · ЛИЧНОЕ ДЕЛО', 40, true], ['UNIT:      RIFLE DIVISION', 36], ['CAPTURED:  1941', 36], ['1941–1945:', 36], ['CONDUCT:', 36]], { cps: 60, w: 1000, h: 640, tilt: -.015 });
    const q = clamp((lt - 1.9) / .5); c.globalAlpha = a * q; c.fillStyle = '#b01a10'; c.font = '900 150px DejaVu Sans, sans-serif'; c.textAlign = 'center'; c.fillText('?', 1080, 600); c.font = '900 110px DejaVu Sans, sans-serif'; c.fillText('?', 900, 790); }); };
// 43 — forced labour is not volunteering to persecute
SHOTS[43] = (t, lt, d) => { OV.split = [
  () => { Z.mood('enclosure'); P2.libFlag.visible = true; Z.animate('enclosure', t); P2.diggers.forEach((m, i) => { pose(m, t, {}); X.act(m, t + i * .7, 'dig'); }); pose(P2.digGuard, t, { port: true, look: -.2 });
    ct('enclosure', lt, d, [100.9, 2.1, 22.6, 102.7, .9, 30.4], [103.8, 1.85, 23.4, 102.3, .9, 30.4], [46, 42]); },
  () => { villageMood('grey'); Z.animate('village', t); const dx = lt * .9; P2.civs.forEach((m, i) => { at(m, 24.5 + i * .9 + dx, 0, (i - 1) * .7, 0); pose(m, t + i, { walk: true, speed: 4 }); });
    at(P2.escort, 22.4 + dx, 0, 0, 0); pose(P2.escort, t, { walk: true, port: true, speed: 4 });
    ct('village', lt, d, [24.2 + dx, 1.6, 7.4, 24.2 + dx, 1.1, 0], [25.2 + dx, 1.7, 6.8, 24.6 + dx, 1.1, 0], [50, 46]); } ];
  overlay(c => { const a = fade(lt, d); tagP(c, 'FORCED LABOUR', 480, 110, 40, '#f2e8d2', a); tagP(c, 'VOLUNTEERED', 1440, 110, 40, '#f2e8d2', clamp((lt - 2.2) / .4) * a);
    c.save(); c.globalAlpha = a; c.fillStyle = '#0a0806'; c.beginPath(); c.arc(960, 96, 50, 0, 7); c.fill(); c.fillStyle = '#e8c868'; c.font = '700 68px DejaVu Sans, sans-serif'; c.textAlign = 'center'; c.fillText('≠', 960, 120); c.restore(); }); };
// 44 — millions of men, years unseen (light haze only)
SHOTS[44] = (t, lt, d) => { Z.mood('enclosure', { fog: [0xb4b6b4, .0009] }); P2.libFlag.visible = true; Z.animate('enclosure', t); U.encCrowd2.visible = true;
  ct('enclosure', lt, d, [92, 28, 62, 8, 0, 0], [150, 68, 138, -35, 0, -10], [42, 46]);
  overlay(c => { const a = clamp((lt - 2.5) / .5) * fade(lt, d); tagP(c, 'MILLIONS OF CASES', 960, 150, 50, '#f2e8d2', a); tagP(c, 'YEARS NO SOVIET OFFICIAL HAD SEEN', 960, 232, 36, '#e8d8b4', a); }); };
// 45 — FILTRATION
SHOTS[45] = (t, lt, d) => { Z.mood('filtration'); Z.animate('filtration', t); U.encCrowd2.visible = false; U.filFlag.visible = true;
  ct('filtration', lt, d, [6, 16, 24, -6, 2, -10], [4, 8, 16, -6, 2.4, -10], [40, 40]);
  P2.fOff.visible = false; P2.fPow.rotation.y = Math.PI; hatUp(P2.fPow, -.018, .12); pose(P2.fPow, t, {}); P2.queue.forEach((m, i) => pose(m, t + i, {}));
  overlay(c => { const a = clamp((lt - .5) / .6) * fade(lt, d); c.fillStyle = `rgba(10,6,4,${.55 * a})`; c.fillRect(0, 380, 1920, 300); PM.tag(c, 'FILTRATION', 960, 560, 110, '#f2e8d2', a); tagP(c, 'ФИЛЬТРАЦИЯ', 960, 650, 42, '#e8d8b4', a); }); };
// 46 — liberation: Soviet troops reach a camp
SHOTS[46] = (t, lt, d) => { Z.mood('enclosure', { sky: 'spring', fog: [0xd0dce4, .0025], hemi: 1.6, sun: 2.0 }); P2.libFlag.visible = true; Z.animate('enclosure', t); U.encGuards.forEach(g => g.visible = false);
  P2.libSov.forEach((m, i) => { const sx = 62.6 - i * .45, x = Math.max(sx, 69.5 - i * 1.2 - lt * 1.6), wk = x > sx + .01; at(m, x, 0, (i - 1.5) * 1.45, Math.PI); pose(m, t + i * .4, { walk: wk, port: i > 0, speed: 5.5 }); });
  P2.libPow.forEach((m, i) => { pose(m, t, {}); if (lt > 2 + i * .4) X.act(m, t + i, 'cheer'); });
  P2.gatePow.forEach((m, i) => { pose(m, t + i, { look: (i % 3 - 1) * .2 }); if (lt > 2.6 + (i % 4) * .35) X.act(m, t + i, 'cheer'); });
  ct('enclosure', lt, d, [74, 2.0, 7.6, 60, 1.5, -.8], [70.5, 1.8, 6.4, 59, 1.5, -.8], [42, 40]); };
// 47 — the front in 1945: screening before the surrender (local copy of the map with larger city labels)
function front45Big(c, lt, d) { const pr = PM.viewLerp([22, 51.5, 17], [18, 51.5, 14], ease(clamp(lt / d))); PM.base(c, pr, { hl: [['Germany', '#8a8a80'], ['Poland', '#c0b090']] });
  const p = clamp(lt / (d * .8)); PM.area(c, pr, [...PM.FRONT_JAN45, [22.5, 36], [60, 36], [60, 64], [21.1, 64]], 'rgba(170,40,30,.28)', 1);
  PM.line(c, pr, PM.FRONT_JAN45, 1, '#c8302a', 5); PM.line(c, pr, PM.FRONT_MAY45, p, '#c8302a', 5, { dash: [12, 8] });
  PM.pathArrow(c, pr, [[21.0, 52.3], [17.5, 52.5], [14.5, 52.5]], p, '#c8302a', 24); PM.pathArrow(c, pr, [[21.4, 50.3], [17.5, 51.0], [14.0, 51.4]], p * .95, '#c8302a', 20); PM.pathArrow(c, pr, [[19.0, 47.6], [16.5, 48.2], [14.8, 48.5]], p * .9, '#c8302a', 18);
  PM.pathArrow(c, pr, [[6.0, 50.8], [10.0, 51.3], [12.5, 51.5]], p * .9, '#3a5a9a', 20);
  const lab = { Berlin: { dy: -26 }, Torgau: { dy: 56, dx: -40 }, Warsaw: { dy: -26 }, Prague: { dy: 56 }, Vienna: { dy: 56 } };
  for (const n of ['Berlin', 'Warsaw', 'Vienna', 'Prague', 'Torgau']) PM.city(c, pr, n, { size: 34, r: 10, ...lab[n] }); tagP(c, '1945', 960, 96, 48, '#f2e8d2', clamp(lt / .5)); M.vignette(c, .5); }
SHOTS[47] = (t, lt, d) => { OV.noGL = true; overlay(c => { front45Big(c, lt + 1, d + 1); tagP(c, 'SCREENING BEGINS BEFORE GERMANY SURRENDERS', 960, 1010, 38, '#f2e8d2', clamp((lt - .8) / .4)); }); };
// 48 — a filtration camp: the queue
SHOTS[48] = (t, lt, d) => { Z.mood('filtration'); Z.animate('filtration', t); P2.fOff.visible = true; U.filFlag.visible = true;
  ct('filtration', lt, d, [24, 5.5, 9, 6, 1.2, 0], [14, 3.2, 6.4, 2, 1.2, -.5], [40, 40]);
  sit(P2.fOff, t, { write: true }); P2.fPow.rotation.y = Math.PI; hatUp(P2.fPow, -.018, .12); pose(P2.fPow, t, {}); const sh = Math.min(lt, 2) * .2;
  U.filQueueMen.forEach((m, i) => { at(m, 2.8 + i * 1.15 - sh, 0, (i % 2) * .15, Math.PI); pose(m, t + i, { walk: lt < 2, speed: 3 }); });
  P2.queue.forEach((m, i) => { at(m, 8.6 + i * 1.25 - sh, 0, (i % 2 ? .16 : -.1), Math.PI); pose(m, t + i * .7, { walk: lt < 2, speed: 3, look: (i % 3 - 1) * .2 }); }); };
// 49 — identity check at the table
SHOTS[49] = (t, lt, d) => { Z.mood('filtration'); Z.animate('filtration', t); P2.fOff.visible = true; U.filFlag.visible = false; // no bare pole cutting the frame
  ct('filtration', lt, d, [1.75, 1.6, 4.3, .2, 1.36, -.35], [1.45, 1.56, 3.9, .2, 1.36, -.35], [42, 39]); hatUp(P2.fPow, .035, .16); P2.fPow.rotation.y = Math.PI + .55;
  sit(P2.fOff, t, { write: lt > 2.5 }); P2.fOff.userData.rig.head.rotation.z = lt > 2.5 ? -.12 : .05;
  pose(P2.fPow, t, {}); armsForward(P2.fPow, lerp(.3, .85, ease(clamp(lt / 1.2))), .8);
  U.filQueueMen.forEach((m, i) => { at(m, 3.1 + i * 1.15, 0, (i % 2) * .15, Math.PI); pose(m, t + i, {}); }); P2.queue.forEach((m, i) => { at(m, 8.9 + i * 1.25, 0, (i % 2 ? .16 : -.1), Math.PI); pose(m, t + i, {}); });
  overlay(c => stampP(c, 'IDENTITY CHECK', 'WHERE WERE YOU, 1941 – 1945?', fade(lt, d))); };
