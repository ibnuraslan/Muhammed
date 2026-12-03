// ===================== px5.js: cues 101–124 — rehabilitation, stigma, silence, four fates, ending =====================
import * as L from './lib3.js';
import * as W from './pow.js';
import * as Z from './powsets.js';
import * as PM from './powmaps.js';
import * as P from './props.js';
import * as X from './lao.js';
const { THREE, U, SETS, SKY, at, mesh, overlay, OV, pose, facing, lerp, clamp, ease, rng, V3 } = L;
const toon = W.toon;
const CW = 1920, CH = 1080;
export const RANGE = { from: 101, to: 124, fadeOut: 2 };
export const SHOTS = {};
const fade = PM.fade;

// ---------- helpers ----------
const add = (set, m, x, y, z, ry = 0) => { at(m, x, y, z, ry); SETS[set].add(m); return m; };
const sold = (set, kind, o, x, z, ry, y = 0) => add(set, W.soldier(kind, o), x, y, z, ry);
// headgear in its own group so it can be seated / tipped independently of the head
function sol(kind, o = {}) { const m = W.soldier(kind, { ...o, hat: 'none' }), u = W.UNI[kind], hk = o.hat ?? u.hat, h = m.userData.rig.head, n0 = h.children.length;
  if (hk !== 'none') W.hat(h, hk, { col: o.hatC ?? u.col }); const g = new THREE.Group(); h.add(g); h.children.slice(n0).filter(c => c !== g).forEach(c => g.add(c));
  g.position.y = o.lift ?? 0; g.rotation.z = o.tilt ?? 0; m.userData.hatG = g; return m; }
const look = (set, sky, fog, hemi, sun, sunCol = 0xfff0dc, sunPos = [-40, 60, 30]) => { const p = SETS[set].position; L.show(set); L.look(sky, fog, hemi, sun, sunCol, sunPos, [p.x, 0, p.z]); if (!sky) { L.S.background = new THREE.Color(0x0a0806); L.S.fog = null; } };
const sepia = (c, a = 1) => { c.save(); c.globalCompositeOperation = 'color'; c.fillStyle = `rgba(150,110,60,${.85 * a})`; c.fillRect(0, 0, CW, CH); c.globalCompositeOperation = 'multiply'; c.fillStyle = `rgba(230,205,160,${.5 * a})`; c.fillRect(0, 0, CW, CH); c.restore(); };
const walkTo = (m, x0, z0, x1, z1, lt, t0, dur, t, o = {}) => { const k = clamp((lt - t0) / dur); m.position.x = lerp(x0, x1, k) + m.userData.ox; m.position.z = lerp(z0, z1, k) + m.userData.oz; m.rotation.y = facing([x1 - x0, z1 - z0]); pose(m, t, { walk: k > 0 && k < 1, speed: o.speed || 6, ...o }); return k; };
const reg = (m) => { m.userData.ox = m.parent.position.x * 0; m.userData.oz = 0; return m; };

// caption with an extra solid dark plate under PM.tag's own plate (readable on any background)
const cap = (c, s, x, y, size, col, a, align = 'center') => { if (a <= 0) return; c.save(); c.font = `700 ${size}px Cinzel, serif`; const w = c.measureText(s).width, x0 = align === 'left' ? x : x - w / 2;
  c.globalAlpha = a * .62; c.fillStyle = '#0a0604'; c.beginPath(); c.roundRect(x0 - size * .7, y - size * 1.15, w + size * 1.4, size * 1.7, size * .3); c.fill(); c.restore(); PM.tag(c, s, x, y, size, col, a, align); };
// top-left place/date stamp with a readable subtitle
const stamp2 = (c, s1, s2, a) => { cap(c, s1, 70, 104, 44, '#f2e8d2', a, 'left'); if (s2) cap(c, s2, 72, 168, 32, '#e8d8b4', a, 'left'); };
// lower third: name + readable subtitle on a dark band
const lower2 = (c, s1, s2, a) => { if (a <= 0) return; c.save(); const g = c.createLinearGradient(0, CH - 320, 0, CH); g.addColorStop(0, 'rgba(8,5,3,0)'); g.addColorStop(.45, `rgba(8,5,3,${.6 * a})`); g.addColorStop(1, `rgba(8,5,3,${.85 * a})`); c.fillStyle = g; c.fillRect(0, CH - 320, CW, 320); c.restore();
  cap(c, s1, 96, CH - 150, 56, '#f2e8d2', a, 'left'); if (s2) cap(c, s2, 98, CH - 74, 38, '#e8d8b4', a, 'left'); };
// paper card drawn in 2D (Cinzel heading + serif body), returns transform helpers
// o.instant: paper (and its text) fully opaque from the first frame; o.dy: vertical offset
function paper(c, lt, w, h, o = {}) { const a = o.instant ? 1 : clamp(lt / .4), s = ease(clamp(lt / (o.instant ? .5 : .9))); c.save(); c.fillStyle = `rgba(12,8,6,${.82 * a})`; c.fillRect(0, 0, CW, CH); c.globalAlpha = a;
  c.translate(CW / 2 + (o.dx || 0), CH / 2 + (o.dy || 0) + (1 - s) * (o.instant ? 20 : 50)); c.rotate(o.tilt ?? -.02); c.scale(o.scale || 1, o.scale || 1); c.shadowColor = 'rgba(0,0,0,.7)'; c.shadowBlur = 40; c.fillStyle = o.bg || '#ece2c8'; c.fillRect(-w / 2, -h / 2, w, h); c.shadowBlur = 0; return a; }
function rstamp(c, lt, t0, s, x, y, rot = -.16, size = 64) { if (lt < t0) return; const k = clamp((lt - t0) / .15), sc = lerp(2.2, 1, k); c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc); c.globalAlpha *= k * .88; c.font = `900 ${size}px Cinzel, serif`; const w = c.measureText(s).width + 60; c.strokeStyle = '#b01a10'; c.lineWidth = 8; c.strokeRect(-w / 2, -size * .85, w, size * 1.4); c.fillStyle = '#b01a10'; c.textAlign = 'center'; c.fillText(s, 0, size * .3); c.restore(); }

// ---------- local sets ----------
// HOME: izba interior (family table), at (15000, 0)
function homeSet() { const g = L.addSet('home', 15000, 0); const rm = P.room(7, 6, 2.7, { wall: 0x9a7a52, floor: 0x5a4030, panel: 0x5a3a20, closed: true }); g.add(rm);
  // log-wall texture strips
  for (let i = 0; i < 9; i++) for (const [x, z, w, d] of [[0, -2.9, 7, .06], [-3.42, 0, .06, 6], [3.42, 0, .06, 6]]) mesh(new THREE.BoxGeometry(w, .05, d), toon(0x6a4a2a), [x, 1.15 + i * .17, z], [0, 0, 0], g);
  U.hmTable = P.longTable(2.2, 1.1); at(U.hmTable, 0, 0, 0); g.add(U.hmTable); g.children[g.children.length - 1].traverse(o => { if (o.isMesh && o.material && o.material.color && o.material.color.getHex() === 0x2a4a2a) o.material = toon(0xd8ccb0); });
  // tablecloth top override, bowls, bread, oil lamp
  mesh(new THREE.BoxGeometry(2.25, .015, 1.15), toon(0xe0d4b8), [0, .835, 0], [0, 0, 0], g);
  for (const [x, z] of [[-.7, -.25], [.7, -.25], [0, .3], [.7, .3]]) { mesh(new THREE.CylinderGeometry(.11, .07, .07, 12), toon(0x8a5a3a), [x, .875, z], [0, 0, 0], g); }
  mesh(new THREE.SphereGeometry(.14, 10, 8), toon(0xa86a30), [-.1, .9, -.05], [0, 0, 0], g).scale.set(1.4, .6, 1);
  const lamp = new THREE.Group(); mesh(new THREE.CylinderGeometry(.07, .09, .12, 12), toon(0x8a6a2a), [0, .06, 0], [0, 0, 0], lamp); const gl = mesh(new THREE.CylinderGeometry(.05, .07, .18, 12), new THREE.MeshBasicMaterial({ color: 0xffd890 }), [0, .21, 0], [0, 0, 0], lamp); gl.userData.noToon = true; at(lamp, .25, .84, -.1); g.add(lamp);
  // stove (pech) in corner, icon shelf, window with night outside
  mesh(new THREE.BoxGeometry(1.6, 2.0, 1.6), toon(0xd8d0c0), [2.5, 1.0, -2.1], [0, 0, 0], g); mesh(new THREE.BoxGeometry(.5, .4, .1), toon(0x2a2018), [2.5, .6, -1.28], [0, 0, 0], g);
  const win = mesh(new THREE.PlaneGeometry(.9, .8), new THREE.MeshBasicMaterial({ color: 0x1e2a44 }), [-1.2, 1.6, -2.91], [0, 0, 0], g); win.userData.noToon = true; for (const [w, h, x, y] of [[1.0, .06, -1.2, 2.0], [1.0, .06, -1.2, 1.2], [.06, .86, -1.7, 1.6], [.06, .86, -.7, 1.6], [.04, .8, -1.2, 1.6]]) mesh(new THREE.BoxGeometry(w, h, .06), toon(0x3a2414), [x, y, -2.88], [0, 0, 0], g);
  // benches along the long sides
  for (const z of [-.85, .85]) { const b = new THREE.Group(); mesh(new THREE.BoxGeometry(2.0, .06, .34), toon(0x5a3a22), [0, .45, 0], [0, 0, 0], b); for (const x of [-.85, .85]) mesh(new THREE.BoxGeometry(.06, .45, .3), toon(0x5a3a22), [x, .22, 0], [0, 0, 0], b); at(b, 0, 0, z); g.add(b); }
  const ch = P.chair(0x4a2a16); at(ch, -1.5, 0, 0, 0); g.add(ch);
  // family: father (old tunic) at the head, mother and two children on the benches
  U.hmFather = W.soldier('pow', { seed: 911, hat: 'none', beard: 0 }); at(U.hmFather, -1.47, 0, 0, 0); g.add(U.hmFather);
  U.hmMother = W.woman({ seed: 31, scarfC: 0x6a3a2a }); at(U.hmMother, .3, 0, -.85, facing([0, 1])); g.add(U.hmMother);
  U.hmKid1 = W.peasant({ seed: 32, child: true, hat: 'none', mustache: false }); at(U.hmKid1, .4, 0, .85, facing([0, -1])); g.add(U.hmKid1);
  U.hmKid2 = W.woman({ seed: 33, child: true }); at(U.hmKid2, -.5, 0, .85, facing([0, -1])); g.add(U.hmKid2);
  U.hmGran = W.woman({ seed: 34, scarfC: 0x3a3a4a }); at(U.hmGran, -.6, 0, -.85, facing([0, 1])); g.add(U.hmGran);
  return g; }

// GULAG: winter camp with wire, towers, barracks, column at the gate, at (15000, 3000)
function gulagSet() { const g = L.addSet('gulag', 15000, 3000); L.ground(g, 'snow');
  const post = toon(0x4a3a2a), wire = toon(0x2a2a2a);
  for (let i = 0; i < 40; i++) { const x = -60 + i * 3; if (Math.abs(x) < 3) continue; mesh(new THREE.BoxGeometry(.14, 3, .14), post, [x, 1.5, 0], [0, 0, 0], g); for (const y of [.5, 1.1, 1.7, 2.3, 2.9]) mesh(new THREE.BoxGeometry(3, .02, .02), wire, [x + 1.5, y, 0], [0, 0, 0], g); }
  // gate
  for (const x of [-3, 3]) mesh(new THREE.BoxGeometry(.4, 5, .4), post, [x, 2.5, 0], [0, 0, 0], g); mesh(new THREE.BoxGeometry(6.8, .5, .4), post, [0, 4.9, 0], [0, 0, 0], g);
  L.plate(3.6, .5, W.TT(['ОЛП № 7'], { w: 1024, h: 140, bg: '#d8ccb0', fg: '#2a1a10', size: 88 }), g, [0, 4.4, .22]);
  const star = W.star3d(.45); at(star, 0, 5.6, 0); g.add(star);
  // watchtowers
  U.glTowers = [-20, 20].map(x => { const tw = new THREE.Group(); for (const [a, b] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) mesh(new THREE.BoxGeometry(.2, 7, .2), post, [a * 1.1, 3.5, b * 1.1], [0, 0, 0], tw); mesh(new THREE.BoxGeometry(3, .2, 3), post, [0, 7, 0], [0, 0, 0], tw); for (const s of [-1, 1]) { mesh(new THREE.BoxGeometry(3, 1, .1), post, [0, 7.6, s * 1.45], [0, 0, 0], tw); mesh(new THREE.BoxGeometry(.1, 1, 3), post, [s * 1.45, 7.6, 0], [0, 0, 0], tw); } const rf = mesh(new THREE.ConeGeometry(2.4, 1.4, 4), toon(0x3a3028), [0, 9.6, 0], [0, Math.PI / 4, 0], tw); mesh(new THREE.BoxGeometry(2.6, .9, .1), toon(0xe8ecf0), [0, 8.95, 0], [0, 0, 0], tw).visible = false; for (const [a, b] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) mesh(new THREE.BoxGeometry(.12, 1.9, .12), post, [a * 1.35, 8.1, b * 1.35], [0, 0, 0], tw); at(tw, x, 0, -1.5); g.add(tw); return tw; });
  // barracks inside (z < 0)
  for (let i = 0; i < 5; i++) { const b = L.house(14, 3, 6, { color: 0x6a5a48, roof: 0xe8ecf0 }); at(b, -32 + i * 16, 0, -16 - (i % 2) * 4); g.add(b); }
  // snow on the ground banks + firs
  g.add(L.forest(80, -400, 400, -260, -60, 131, true)); g.add(L.forest(60, -400, 400, 60, 260, 132, true));
  // column of prisoners entering (z>0 outside, walking -z)
  U.glMen = []; for (let i = 0; i < 6; i++) { const m = W.soldier(i % 2 ? 'pow' : 'powBare', { seed: 700 + i, gaunt: true, hat: i % 3 === 0 ? 'ushanka' : undefined }); g.add(m); U.glMen.push(m); }
  U.glGuards = [0, 1].map(i => { const s = W.soldier('nkvd', { seed: 720 + i, rifle: true }); g.add(s); return s; });
  U.glCrowd = W.crowd(60, -14, 14, -9, -3, { sit: 0, seed: 77, face: Math.PI / 2, spread: .4, cols: [0x4a4a44, 0x3a3a38, 0x5a5448] }); g.add(U.glCrowd);
  U.glSnow = L.snowfall ? null : null;
  return g; }

// WORK: forced-labour site — a brick wall under construction (textured courses, stepped unfinished end), low scaffold, wheelbarrows, at (15000, 6000)
function brickTex(rx, ry) { const cv = document.createElement('canvas'); cv.width = 256; cv.height = 256; const x = cv.getContext('2d'); x.fillStyle = '#b8a88a'; x.fillRect(0, 0, 256, 256); const r = rng(5);
  for (let row = 0; row < 8; row++) for (let k = -1; k < 4; k++) { const bx = k * 64 + (row % 2) * 32 + 3, by = row * 32 + 3; x.fillStyle = ['#9a4630', '#a8523a', '#8c3e2a', '#b0583e', '#94442e'][Math.floor(r() * 5)]; x.fillRect(bx, by, 58, 26); }
  const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rx, ry); t.anisotropy = 8; return t; }
function wheelbarrow() { const b = new THREE.Group(), wd = toon(0x6a4a2a), mt = toon(0x4a4a46);
  mesh(new THREE.BoxGeometry(.75, .28, .55), mt, [.05, .5, 0], [0, 0, 0], b); mesh(new THREE.BoxGeometry(.65, .04, .45), toon(0x2a2622), [.05, .63, 0], [0, 0, 0], b);
  const wh = mesh(new THREE.CylinderGeometry(.2, .2, .07, 14), toon(0x2a2a28), [.52, .2, 0], [Math.PI / 2, 0, 0], b);
  for (const s of [-1, 1]) { mesh(new THREE.BoxGeometry(1.35, .045, .045), wd, [-.1, .45, s * .2], [0, 0, -.12], b); mesh(new THREE.BoxGeometry(.04, .38, .04), wd, [-.25, .2, s * .2], [0, 0, 0], b); }
  for (let k = 0; k < 6; k++) mesh(new THREE.BoxGeometry(.22, .07, .11), toon(k % 2 ? 0x9a4630 : 0xa8523a), [-.1 + (k % 3) * .17, .68 + Math.floor(k / 3) * .07, (k % 2 ? .08 : -.08)], [0, k * .3, 0], b); b.userData.wheel = wh; return b; }
function workSet() { const g = L.addSet('work', 15000, 6000); L.ground(g, 'mud');
  const brick = toon(0x9a4a32), brick2 = toon(0x8a3e2a);
  // wall under construction: full height on the left, stepped (toothed) courses on the right where work is going on
  const CH_ = .25; for (let i = 0; i < 18; i++) { const h = i < 10 ? 3.0 : Math.max(.5, 3.0 - (i - 9) * .5); const m = new THREE.MeshToonMaterial({ map: brickTex(1, h / 1.0 * 1), gradientMap: L.GRAD }); const w = mesh(new THREE.BoxGeometry(1, h, .5), m, [-12 + i, h / 2, -4], [0, 0, 0], g); w.userData.noToon = false; }
  mesh(new THREE.BoxGeometry(10.1, .08, .58), toon(0x8a8070), [-7.5, 3.04, -4], [0, 0, 0], g); // finished coping on the full-height part
  // low scaffold in front of the unfinished part: poles + one plank level at 1.6 m
  for (let i = 0; i < 4; i++) for (const z of [-3.4, -2.4]) mesh(new THREE.BoxGeometry(.1, 3.2, .1), toon(0x7a6040), [-2.5 + i * 2.6, 1.6, z], [0, 0, 0], g);
  mesh(new THREE.BoxGeometry(8.2, .08, 1.1), toon(0x8a6a44), [1.4, 1.6, -2.9], [0, 0, 0], g); for (let i = 0; i < 4; i++) mesh(new THREE.BoxGeometry(.08, .08, 1.2), toon(0x7a6040), [-2.5 + i * 2.6, 1.55, -2.9], [0, 0, 0], g);
  // brick stacks (pallets of small bricks) + mortar trough
  for (const [x, z] of [[-6.5, 2.6], [5.5, 1.8]]) { mesh(new THREE.BoxGeometry(1.3, .1, .9), toon(0x6a5032), [x, .05, z], [0, 0, 0], g); for (let k = 0; k < 5; k++) for (let a = 0; a < 5; a++) for (let b2 = 0; b2 < 3; b2++) mesh(new THREE.BoxGeometry(.24, .08, .12), (a + k) % 2 ? brick : brick2, [x - .5 + a * .25, .14 + k * .085, z - .28 + b2 * .28 + (k % 2) * .03], [0, 0, 0], g); }
  mesh(new THREE.BoxGeometry(1.2, .3, .7), toon(0x5a4632), [3.2, .15, -1.2], [0, 0, 0], g); mesh(new THREE.BoxGeometry(1.1, .02, .6), toon(0xb0a894), [3.2, .3, -1.2], [0, 0, 0], g);
  const r = rng(9); for (let i = 0; i < 24; i++) { const s = .2 + r() * .4; mesh(new THREE.BoxGeometry(s, s * .5, s * .7), toon([0x8a7a68, 0x9a4a32, 0x6a5a4a][i % 3]), [lerp(-20, 20, r()), s * .2, lerp(7, 16, r())], [r() * .5, r() * 3, r() * .5], g); }
  // ruined houses in the background
  for (let i = 0; i < 5; i++) { const h = L.house(10, 6 + i % 3 * 2, 8, { color: 0x9a9080, roof: 0x5a4a3a }); at(h, -40 + i * 20, 0, -26); g.add(h); }
  // wheelbarrows: one parked, one pushed
  U.wkBarrow0 = wheelbarrow(); at(U.wkBarrow0, -4.2, 0, 2.2, .5); g.add(U.wkBarrow0); U.wkBarrow = wheelbarrow(); g.add(U.wkBarrow);
  // workers: two carrying bricks, one pushing the barrow, mason on the plank, guard
  U.wkMen = []; for (let i = 0; i < 3; i++) { const m = W.soldier('pow', { seed: 740 + i, hat: i === 1 ? 'pilotka' : 'none' }); g.add(m); U.wkMen.push(m); }
  U.wkLoads = U.wkMen.map(() => { const b = new THREE.Group(); for (let k = 0; k < 3; k++) mesh(new THREE.BoxGeometry(.24, .07, .12), brick, [0, k * .075, 0], [0, 0, 0], b); g.add(b); return b; });
  U.wkGuard = W.soldier('nkvd', { seed: 760, rifle: true }); g.add(U.wkGuard);
  U.wkUp = W.soldier('pow', { seed: 761, hat: 'none' }); at(U.wkUp, 1.2, 1.64, -2.75, facing([.5, 1])); g.add(U.wkUp);
  U.wkUp2 = W.soldier('powBare', { seed: 762 }); at(U.wkUp2, 3.7, 0, -1.9, facing([.3, 1])); g.add(U.wkUp2);
  return g; }

// ---------- build ----------
export async function build() { Z.buildAll(['office', 'cell', 'interrog', 'court', 'village', 'parade', 'reichstag', 'station', 'front41']);
  homeSet(); gulagSet(); workSet();
  // table chairs in the office (and the tribunal chairs) were placed facing away from their tables: turn them round (this page only)
  SETS.office.children.forEach(o => { if (o.isGroup && Math.abs(Math.abs(o.position.z) - 1.15) < .01 && Math.abs(o.position.y) < .01) o.rotation.y += Math.PI; });
  U.crtTrib.children.forEach(o => { if (o.isGroup && Math.abs(o.rotation.y - Math.PI / 2) < .01) o.rotation.y = -Math.PI / 2; });
  { const bb = new THREE.Box3().setFromObject(U.stTrain); U.trainTail = bb.min.x - SETS.station.position.x; U.trainHead = bb.max.x - SETS.station.position.x; }
  // lit windows for the dusk shot (izba at x=-10, z=11, windows face the street)
  U.litWin = [-1.3, 1.3].map(dz => { const m = mesh(new THREE.PlaneGeometry(.72, .86), new THREE.MeshBasicMaterial({ color: 0xffc060 }), [-10 + dz, 1.5, 7.08], [0, Math.PI, 0], SETS.village); m.userData.noToon = true; m.visible = false; return m; });
  // OFFICE 1956: three reviewers at the baize table (z = -1.15 side faces +z)
  // office portrait: give the blank frame a simple painted head-and-shoulders (generic official, not a real person)
  L.plate(.84 * 1.6, 1.12 * 1.6, L.textTex([['', 10, 10]], { w: 256, h: 340, bg: '#2e2a24', border: false, draw: x => { const gr = x.createRadialGradient(128, 140, 20, 128, 160, 200); gr.addColorStop(0, '#5a5040'); gr.addColorStop(1, '#2a241c'); x.fillStyle = gr; x.fillRect(0, 0, 256, 340);
    x.fillStyle = '#6e6646'; x.beginPath(); x.moveTo(20, 340); x.quadraticCurveTo(30, 236, 128, 226); x.quadraticCurveTo(226, 236, 236, 340); x.fill(); x.fillStyle = '#5a5236'; x.fillRect(108, 226, 40, 40);
    x.fillStyle = '#dcae8c'; x.beginPath(); x.ellipse(128, 150, 50, 64, 0, 0, 7); x.fill(); x.fillRect(110, 200, 36, 30);
    x.fillStyle = '#3a2a1c'; x.beginPath(); x.ellipse(128, 104, 52, 28, 0, Math.PI, 0); x.fill(); x.fillRect(76, 100, 10, 30); x.fillRect(170, 100, 10, 30);
    x.fillStyle = '#f4ece0'; for (const ex of [106, 150]) { x.beginPath(); x.ellipse(ex, 146, 10, 6, 0, 0, 7); x.fill(); } x.fillStyle = '#2a1a10'; for (const ex of [106, 150]) { x.beginPath(); x.arc(ex, 146, 4.5, 0, 7); x.fill(); }
    x.strokeStyle = '#3a2a1c'; x.lineWidth = 4; for (const ex of [106, 150]) { x.beginPath(); x.moveTo(ex - 13, 132); x.lineTo(ex + 12, 130); x.stroke(); }
    x.strokeStyle = '#a07858'; x.lineWidth = 3; x.beginPath(); x.moveTo(128, 150); x.lineTo(122, 176); x.lineTo(132, 178); x.stroke(); x.strokeStyle = '#8a4a3a'; x.beginPath(); x.moveTo(114, 194); x.quadraticCurveTo(128, 198, 142, 194); x.stroke(); } }), SETS.office, [-7.9 + .1, 2.6, 0], [0, Math.PI / 2, 0]);
  // interrogation-room safe (grey box that read as a floating slab in the dark) — kept, but hidden in 104
  U.intSafe = SETS.interrog.children.find(o => o.isMesh && o.geometry.parameters && o.geometry.parameters.width === .8 && o.geometry.parameters.height === 1.3);
  // tribunal: lower the judges' bench so their faces clear it (this page only)
  U.crtTrib.children.forEach(o => { if (o.isGroup && Math.abs(o.position.y - .4) < .01 && Math.abs(o.position.z - .4) < .01) o.scale.y = .72; });
  // STATION family for the arrival (123): wife and daughter waiting on the platform
  U.stWife = add('station', W.woman({ seed: 57, scarfC: 0x8a2a2a, shirt: 0x5a6a7a }), -4, .9, 6.6, 0); U.stKid = add('station', W.woman({ seed: 58, child: true, shirt: 0xc8a070 }), -3.4, .9, 7, 0); U.stWife.visible = U.stKid.visible = false;
  U.rvMen = [['sovOff', 801, -1.9], ['civ', 802, -.6], ['sovOff', 803, .7]].map(([k, s, x]) => sold('office', k, { seed: s, hat: 'none' }, x, -1.15, facing([0, 1])));
  U.rvFolders = [-1.9, -.6, .7].map((x, i) => { const f = W.folder({ label: 'ДЕЛО' }); at(f, x, .83, -.55, i * .1 - .1); SETS.office.add(f); return f; });
  U.rvPapers = P.papers(8, 3); at(U.rvPapers, -.6, .03, -.2); SETS.office.add(U.rvPapers);
  // OFFICE desk scene: official at the head desk, petitioner standing in front
  U.ofOfficial = sold('office', 'nkvd', { seed: 810, hat: 'none' }, -6.95, 0, 0);
  U.ofPetit = sold('office', 'civ', { seed: 811, hat: 'none' }, -4.6, .15, Math.PI);
  U.ofStampFolder = W.folder({ label: 'ДЕЛО' }); at(U.ofStampFolder, -5.95, .8, .25, 0); SETS.office.add(U.ofStampFolder);
  U.ofStamp = W.stamp(); SETS.office.add(U.ofStamp);
  // INTERROG: older survivor in the prisoner's chair (B, faces -x), interrogator in chair A
  U.qInt = sold('interrog', 'nkvd', { seed: 820, hat: 'none' }, -1.05, 0, 0);
  U.qVet = sold('interrog', 'civ', { seed: 821, hat: 'none', beard: .6 }, 1.35, 0, Math.PI);
  // COURT: three judges at the tribunal, prisoner in the dock, guard
  U.ctJudges = [1.8, 0, -1.8].map((z, i) => sold('court', i === 1 ? 'judge' : 'sovOff', { seed: 830 + i, hat: 'none' }, -7.6, z, 0, .5));
  U.ctPris = sold('court', 'powBare', { seed: 834, gaunt: true, hat: 'none' }, 3.1, -4, Math.PI, .2);
  U.ctGuard = sold('court', 'nkvd', { seed: 835, rifle: true }, 3.2, -2.3, Math.PI);
  // VILLAGE: returning man + watchers, family reunion, veteran on bench
  // returning man: clearly Soviet — khaki-brown gymnastyorka (short tunic), pilotka with red star, no greatcoat, no armband
  U.vRet = sold('village', 'sov', { seed: 840, hat: 'pilotka', rifle: false, long: false }, -20, 0, 0); U.vRet.userData.ox = 0; U.vRet.userData.oz = 0;
  U.vRet.traverse(o => { if (o.isMesh && o.material && o.material.color) { const h = o.material.color.getHex(); if (h === 0x8c8458) o.material = o.material.clone(), o.material.color.set(0x9a8250); } });
  U.vWatch = [[-15, 4.2, 'w', 41], [-12.5, 4.5, 'p', 42], [-8, -4.2, 'w', 43], [-5.5, -4.4, 'p', 44], [-2, 4.3, 'w', 45]].map(([x, z, k, s]) => { const m = k === 'w' ? W.woman({ seed: s }) : W.peasant({ seed: s }); at(m, x, 0, z, facing([0, -Math.sign(z)])); SETS.village.add(m); m.userData.home = [x, z]; return m; });
  U.vWife = add('village', W.woman({ seed: 51, scarfC: 0xc8b890 }), 22.6, 0, 2.6, Math.PI);
  U.vSon = add('village', W.peasant({ seed: 52, child: true, hat: 'none', mustache: false }), 24, 0, 3.4, Math.PI);
  U.vHus = add('village', sol('pow', { seed: 53, hat: 'pilotka', lift: -.035, tilt: .06 }), 21.8, 0, 2.6, 0);
  U.vVet = sold('village', 'civ', { seed: 860, hat: 'flatcap', beard: .8 }, 36, 5.55, facing([0, -1]));
  U.vVetBench = new THREE.Group(); mesh(new THREE.BoxGeometry(1.8, .06, .42), toon(0x6a4a2a), [0, .45, 0], [0, 0, 0], U.vVetBench); for (const x of [-.75, .75]) mesh(new THREE.BoxGeometry(.08, .45, .36), toon(0x5a3a22), [x, .22, 0], [0, 0, 0], U.vVetBench); at(U.vVetBench, 36, 0, 5.7); SETS.village.add(U.vVetBench);
  U.vMedal = new THREE.Group(); const md = W.star3d(.045, 0xc8302a); U.vMedal.add(md); U.vVet.userData.rig.spine.add(U.vMedal); U.vMedal.position.set(.2, .36, .1);
  U.vLone = sold('village', 'pow', { seed: 870, hat: 'pilotka' }, -9.6, 4.4, facing([0, 1]));
  U.vFinal = sold('village', 'pow', { seed: 880, hat: 'pilotka' }, 0, 50, facing([0, 1]));
  // STATION: arriving men + soldiers back on duty + lone man
  U.stMen = [0, 1, 2].map(i => sold('station', 'pow', { seed: 890 + i, hat: i === 1 ? 'none' : 'pilotka' }, -6 - i * 1.3, 5.4 + (i % 2) * .8, 0, .9));
  U.stDuty = [0, 1, 2, 3].map(i => sold('station', 'sov', { seed: 900 + i, rifle: true }, -20 - i * 1.4, 6.2, 0, .9));
  U.stOff = sold('station', 'sovOff', { seed: 905, hat: 'peaked' }, -12, 7.6, facing([0, -1]), .9);
  // FRONT41 memory: column of captured men with hands up, German guard
  U.dmMen = []; for (let i = 0; i < 8; i++) { const m = sold('front41', i % 3 ? 'sov' : 'sovH', { seed: 940 + i, rifle: false }, 0, 0, Math.PI); U.dmMen.push(m); }
  U.dmGuard = sold('front41', 'ger', { seed: 950, rifle: true }, 0, 0, Math.PI);
  // headscarves: the shared scarf is a closed dome that hides the eyes; open it at the front so every woman's face shows (this page only)
  Object.values(SETS).forEach(st => st.traverse(o => { const pr = o.isMesh && o.geometry.type === 'SphereGeometry' && o.geometry.parameters; if (pr && Math.abs(pr.radius - .128) < 1e-4 && Math.abs(pr.thetaLength - Math.PI * .62) < 1e-3) { o.geometry.dispose(); o.geometry = new THREE.SphereGeometry(.128, 18, 12, Math.PI + 1.0, Math.PI * 2 - 2.0, 0, Math.PI * .62); o.material = o.material.clone(); o.material.side = THREE.DoubleSide; } }));
  // station canopy (roof + its posts along z = 9.2): hidden in 116, where it formed a dark wedge at the left edge
  U.stCanopy = SETS.station.children.filter(o => o.isMesh && o.geometry.parameters && ((o.geometry.parameters.width === 140 && o.geometry.parameters.depth === 3.2) || (o.geometry.parameters.height === 4 && Math.abs(o.position.z - 9.2) < .01)));
}

// ---------- shots ----------
// 101 rehab_recommend — 1956 prosecutors review the file at the baize table
SHOTS[101] = (t, lt, d) => { Z.mood('office'); Z.light(0, 'office', -.6, 2.2, -.4, 4, 0xffe0a8, 10); Z.light(1, 'office', 0, 3.6, 2, 5, 0xfff0d8, 20);
  Z.ct('office', lt, d, [3.6, 1.9, 2.6, -.8, 1.0, -1.1], [.4, 1.8, 2.9, -.6, 1.0, -1.1], [38, 36]);
  U.rvMen.forEach((m, i) => { pose(m, t, { sit: true }); if (i === 1) pose(m, t, { sit: true, write: true }); if (i === 0) { const r = m.userData.rig; r.arms[1].sh.rotation.z = .9; r.arms[1].el.rotation.z = 1.0 + Math.sin(t * 1.3) * .1; r.head.rotation.z = -.3; } if (i === 2) { const r = m.userData.rig; r.head.rotation.y = .4 + Math.sin(t * .6) * .1; r.arms[0].sh.rotation.z = .8; r.arms[0].el.rotation.z = 1.2; } });
  U.ofOfficial.visible = false; U.ofPetit.visible = false;
  overlay(c => { const a = fade(lt, d); stamp2(c, 'MOSCOW, 1956', 'CASE REVIEW', a); if (lt > 3) cap(c, 'REHABILITATION RECOMMENDED', CW / 2, CH - 70, 46, '#f2c050', clamp((lt - 3) / .5) * fade(lt, d)); }); };

// 102 case_collapses — the old charges struck out line by line
SHOTS[102] = (t, lt, d) => { OV.noGL = true; overlay(c => { const a = paper(c, lt, 820, 900, { tilt: .015, instant: true, scale: .86, dy: -40 });
  c.fillStyle = '#2a1a10'; c.textAlign = 'center'; c.font = '700 30px Cinzel, serif'; c.fillText('ОБВИНИТЕЛЬНОЕ ЗАКЛЮЧЕНИЕ', 0, -360); c.font = '700 26px Cinzel, serif'; c.fillText('INDICTMENT — P. G. PONEDELIN', 0, -318);
  const L1 = ['“Surrendered voluntarily”', '“Went over to the enemy”', '“Betrayed the Motherland”', '“Aided the enemy in captivity”']; c.textAlign = 'left'; c.font = 'italic 34px serif';
  L1.forEach((s, i) => { const y = -200 + i * 110; c.fillStyle = '#2a1a10'; c.fillText(s, -330, y); const k = clamp((lt - .5 - i * .55) / .35); if (k > 0) { c.strokeStyle = '#b01a10'; c.lineWidth = 6; c.beginPath(); c.moveTo(-345, y - 12); c.lineTo(-345 + (c.measureText(s).width + 30) * k, y - 12); c.stroke(); } });
  c.strokeStyle = '#6a5a48'; c.lineWidth = 2; for (let i = 0; i < 4; i++) { c.beginPath(); c.moveTo(-330, 260 + i * 34); c.lineTo(250 - (i % 2) * 120, 260 + i * 34); c.stroke(); }
  rstamp(c, lt, 2.8, 'NOT CONFIRMED', 60, 200, -.14, 60); c.restore();
  cap(c, 'THE 1956 REVIEW', CW / 2, CH - 46, 40, '#f2e8d2', fade(lt, d)); }); };

// 103 empty_cell — the cell where he waited, now empty (camera stays in the corridor, well back from the bars)
SHOTS[103] = (t, lt, d) => { Z.mood('cell'); L.hemi.intensity = .9; Z.light(0, 'cell', .2, 2.4, -.6, 4.2, 0xc8d8f0, 7); Z.light(1, 'cell', Math.sin(t * 1.4) * .25, 2.7, 3.6, 4.2 + Math.sin(t * 23) * .2, 0xffe0a0, 9);
  U.cellBulb.rotation.z = Math.sin(t * 1.4) * .08;
  Z.ct('cell', lt, d, [.75, 1.6, 5.6, -.45, .9, -.8], [.45, 1.55, 5.0, -.5, .85, -.6], [42, 38]);
  overlay(c => { const a = fade(lt, d) * clamp((lt - .6) / .4); lower2(c, 'P. G. PONEDELIN', 'EXECUTED — AUGUST 1950', a); }); };

// 104 empty_chair — the prisoner's chair under the bulb, nobody left to return it to
SHOTS[104] = (t, lt, d) => { Z.mood('interrog'); L.hemi.intensity = 1.0; Z.light(0, 'interrog', .9, 2.4, .3, 9 + Math.sin(t * 2) * .4, 0xfff0c8, 10); Z.light(1, 'interrog', 1.0, 2.0, 2.2, 4.5, 0xa8b8d8, 9); Z.light(2, 'interrog', -2.4, 2.6, -1.5, 3, 0xffe0b0, 8);
  U.qInt.visible = false; U.qVet.visible = false; U.intBulb.rotation.z = Math.sin(t * 1.1) * .06; U.intDesk.userData.lamp.visible = false; if (U.intSafe) U.intSafe.visible = false;
  Z.ct('interrog', lt, d, [3.0, 1.4, 2.2, 1.2, .75, 0], [-.2, 1.7, 2.45, 1.3, .8, 0], [38, 34]);
  overlay(c => { const k = clamp((lt - 3.2) / .5) * fade(lt, d); cap(c, 'REHABILITATED — 1956', CW / 2, CH - 70, 42, '#f2e8d2', k); }); };

// 105 stigma_village — a returned man walks the street; neighbours stop and stare
SHOTS[105] = (t, lt, d) => { Z.mood('village'); U.litWin.forEach(w => w.visible = false); U.vRet.visible = true; U.vWatch.forEach(m => m.visible = true); Z.animate('village', t);
  const k = clamp(lt / d), x = lerp(-22, -6, k); U.vRet.position.set(x, 0, .3); U.vRet.rotation.y = 0; pose(U.vRet, t, { walk: true, speed: 5.5, look: -.2 });
  const r = U.vRet.userData.rig; r.head.rotation.z = -.1;
  U.vWatch.forEach((m, i) => { const [hx, hz] = m.userData.home, dx = x - hx; m.position.set(hx, 0, hz); m.rotation.y = facing([dx, -hz]); pose(m, t, { look: 0 }); if (i === 1) X.act(m, t, 'handsHips'); if (i === 3) { const rr = m.userData.rig; rr.head.rotation.y = .5; } });
  Z.ct('village', lt, d, [x + 5.5, 1.6, -2.4, x - 1, 1.35, 1.2], [x + 5, 1.6, -2.2, x - 1, 1.35, 1.2], [40, 40]); };

// 106 stigma_office — an official keeps the file open, cold reception (3/4 two-shot: official at the desk, petitioner standing at right)
SHOTS[106] = (t, lt, d) => { Z.mood('office'); Z.light(0, 'office', -6.6, 1.4, -.4, 1.3, 0xffd890, 6);
  U.ofOfficial.position.x = -7.4; U.offChair.position.x = -7.45; // seated well back: knees stay behind the desk's front panel Z.light(1, 'office', -4, 3.4, 2, 6, 0xfff0d8, 20);
  U.ofOfficial.visible = true; U.ofPetit.visible = true; U.ofPetit.position.set(-4.85, 0, .7); U.ofPetit.rotation.y = facing([-.55, 1]);
  pose(U.ofOfficial, t, { sit: true }); const r = U.ofOfficial.userData.rig; r.arms[1].sh.rotation.z = .9; r.arms[1].el.rotation.z = .9; r.arms[0].sh.rotation.z = .7; r.arms[0].el.rotation.z = 1.2; r.head.rotation.z = -.15 + clamp((lt - 2) / .6) * .15;
  pose(U.ofPetit, t, {}); const p = U.ofPetit.userData.rig; p.arms[0].sh.rotation.z = .12; p.arms[1].sh.rotation.z = .35; p.arms[1].el.rotation.z = .9; p.head.rotation.z = -.08; p.head.rotation.y = -.35;
  U.ofStamp.position.set(-5.75, .8, -.35);
  Z.ct('office', lt, d, [-4.0, 1.6, 3.4, -6.0, 1.3, .1], [-4.3, 1.58, 3.0, -6.05, 1.3, .1], [40, 36]);
  overlay(c => stamp2(c, 'FORMER PRISONER', 'UNDER OBSERVATION', fade(lt, d) * clamp((lt - .8) / .4))); };

// 107 form_restricted — the questionnaire: "were you a prisoner of war?" (paper and its printed text fully present from the first frame)
SHOTS[107] = (t, lt, d) => { OV.noGL = true; overlay(c => { const a = paper(c, lt, 900, 900, { tilt: -.018, instant: true, scale: .9, dy: -30 });
  c.fillStyle = '#2a1a10'; c.textAlign = 'center'; c.font = '700 40px Cinzel, serif'; c.fillText('ЛИЧНЫЙ ЛИСТОК ПО УЧЁТУ КАДРОВ', 0, -370); c.font = '600 24px Cinzel, serif'; c.fillText('PERSONNEL RECORD FORM', 0, -330);
  const Q = [['12. Education', 'Secondary'], ['15. Party membership', 'None'], ['19. Were you a prisoner of war?', ''], ['20. Place of residence', 'Not permitted: Moscow, Leningrad']]; c.textAlign = 'left';
  Q.forEach(([q, ans], i) => { const y = -230 + i * 125; c.font = '30px serif'; c.fillStyle = '#2a1a10'; c.fillText(q, -390, y); c.strokeStyle = '#8a7a64'; c.lineWidth = 2; c.beginPath(); c.moveTo(-390, y + 48); c.lineTo(390, y + 48); c.stroke(); c.font = 'italic 30px serif'; c.fillStyle = '#1a2a5a'; if (ans) c.fillText(ans, -360, y + 40); });
  // the PoW answer, then highlighted
  const k = clamp((lt - .6) / .5); c.font = 'italic 700 40px serif'; c.fillStyle = '#1a2a5a'; c.globalAlpha = a * k; c.fillText('ДА — YES, 1941–1945', -360, -230 + 2 * 125 + 40); c.globalAlpha = a;
  const h = clamp((lt - 1.6) / .5); if (h > 0) { c.strokeStyle = '#b01a10'; c.lineWidth = 6; c.beginPath(); c.ellipse(-120, -230 + 2 * 125 + 26, 290, 46, -.02, 0, Math.PI * 2 * h); c.stroke(); }
  rstamp(c, lt, 2.8, 'RESTRICTED', 150, 330, -.12, 70); c.restore();
  cap(c, 'RESTRICTIONS ON STUDY AND RESIDENCE', CW / 2, CH - 46, 38, '#f2e8d2', fade(lt, d)); }); };

// 108 home_outsider — dusk: a man stands at the fence of his own street, outside the lit windows (3/4 front so his eyes read under the pilotka)
SHOTS[108] = (t, lt, d) => { Z.mood('village', { sky: 'dusk', fog: [0x8a6a6a, .006], hemi: 1.1, sun: 1.2, sunPos: [60, 12, 40] }); Z.animate('village', t);
  U.vLone.position.set(-9.6, 0, 4.6); U.vLone.rotation.y = facing([.35, 1]); pose(U.vLone, t, { look: Math.sin(t * .4) * .1 }); const r = U.vLone.userData.rig; r.arms[0].sh.rotation.z = .15; r.arms[1].sh.rotation.z = .15; r.head.rotation.z = .05;
  U.litWin.forEach(w => w.visible = true); U.vRet.visible = false; U.vWatch.forEach(m => m.visible = false); Z.light(0, 'village', -10, 1.6, 6.4, 2.5, 0xffb060, 6); Z.light(1, 'village', -6.5, 2.2, 3.2, 1.6, 0xffd8b0, 6);
  Z.ct('village', lt, d, [-5.6, 1.55, 5.9, -10.3, 1.5, 4.9], [-6.2, 1.55, 5.7, -10.3, 1.5, 4.9], [40, 36]); };

// 109 silence_table — the family eats; nobody speaks (looking down the table at the father, everyone in profile, nobody in the foreground)
SHOTS[109] = (t, lt, d) => { look('home', null, null, 1.0, 0); Z.light(0, 'home', .25, 1.7, -.1, 3.2 + Math.sin(t * 9) * .15, 0xffc070, 8); Z.light(1, 'home', -1.2, 1.8, -2.6, 1.2, 0x5a6a9a, 6); Z.light(2, 'home', 1.8, 2.4, 0, 2.5, 0xffd8a8, 7);
  pose(U.hmFather, t, { sit: true }); const f = U.hmFather.userData.rig; f.head.rotation.z = -.2; f.arms[0].sh.rotation.z = .9; f.arms[0].el.rotation.z = 1.0; f.arms[1].sh.rotation.z = .9; f.arms[1].el.rotation.z = 1.0;
  [U.hmMother, U.hmGran, U.hmKid1, U.hmKid2].forEach((m, i) => { pose(m, t, { sit: true }); X.act(m, t, 'lap'); const r = m.userData.rig; r.head.rotation.z = -.15; r.head.rotation.y = i === 0 ? -.3 + clamp((lt - 1.2) / .5) * .1 : (i === 2 ? .35 : 0); r.arms[1].sh.rotation.z = .8; r.arms[1].el.rotation.z = .9 + (i === 2 ? Math.sin(t * 3) * .1 : 0); });
  Z.ct('home', lt, d, [3.15, 2.05, .05, -1.3, .95, 0], [2.95, 2.0, 0, -1.35, 1.0, 0], [31, 28]); };

// 110 victory_parade — Red Square, June 1945
SHOTS[110] = (t, lt, d) => { Z.mood('parade'); Z.animate('parade', t);
  U.parBlocks.forEach((b, i) => b.userData.update && b.userData.update(t, true, 0)); U.parBlocks.forEach((b, i) => { b.position.x = -60 + i * 26 + lt * 1.6; });
  U.parFlags.forEach((f, i) => { f.position.x = -50 + i * 26 + lt * 1.6; });
  Z.ct('parade', lt, d, [-70, 9, 34, -22, 7, -16], [-62, 11, 38, -18, 7.5, -16], [38, 36]);
  overlay(c => stamp2(c, 'VICTORY PARADE', 'RED SQUARE, MOSCOW — 24 JUNE 1945', fade(lt, d) * clamp((lt - .5) / .4))); };

// 111 defeat_memory — 1941, a sepia memory: men with hands raised march into captivity
SHOTS[111] = (t, lt, d) => { Z.mood('front41', { sky: 'smoke', fog: [0x8a6a58, .006] }); Z.animate('front41', t);
  U.dmMen.forEach((m, i) => { const row = Math.floor(i / 2), col = i % 2; m.position.set(-30 + row * 2.2 - lt * 1.2, 0, -.9 + col * 1.6 + (row % 2) * .2); m.rotation.y = Math.PI; pose(m, t, { walk: true, speed: 4.5, handsUp: i % 3 !== 2 }); if (i % 3 === 2) { const r = m.userData.rig; r.head.rotation.z = -.4; } else { const r = m.userData.rig; /* hands up beside the head, not through it */ r.arms[0].sh.rotation.z = -2.75 + Math.sin(t * 2) * .04; r.arms[1].sh.rotation.z = -2.75; r.arms[0].sh.rotation.x = -.42; r.arms[1].sh.rotation.x = .42; r.arms[0].el.rotation.z = r.arms[1].el.rotation.z = -.15; r.head.rotation.z = -.08; } });
  U.dmGuard.position.set(-27 - lt * 1.2, 0, 2.6); U.dmGuard.rotation.y = Math.PI; pose(U.dmGuard, t, { walk: true, speed: 4.5, port: true });
  Z.ct('front41', lt, d, [-40, 1.4, 6, -26, 1.4, 0], [-38, 1.6, 7, -30, 1.5, 0], [34, 30]);
  overlay(c => { sepia(c, 1); PM.stamp(c, '1941', 'MEMORY OF DEFEAT', fade(lt, d) * clamp((lt - .4) / .4)); }); };

// 112 veteran_silent — an old soldier on a bench, medal on his chest, saying nothing
SHOTS[112] = (t, lt, d) => { Z.mood('village', { sky: 'grey', fog: [0xb0b0ac, .004], hemi: 1.5, sun: 1.2 }); Z.animate('village', t);
  pose(U.vVet, t, { sit: true }); const r = U.vVet.userData.rig; r.head.rotation.z = -.12; r.arms[0].sh.rotation.z = .55; r.arms[0].el.rotation.z = .9; r.arms[1].sh.rotation.z = .55; r.arms[1].el.rotation.z = .9; r.spine.rotation.z = -.1;
  Z.ct('village', lt, d, [38.5, 1.35, 1.2, 36, 1.1, 5.6], [37.0, 1.3, 3.2, 36, 1.2, 5.6], [38, 30]); };

// 113 questions_reopen — telling the story brings back the interrogation
SHOTS[113] = (t, lt, d) => { Z.mood('interrog'); if (U.intSafe) U.intSafe.visible = true; U.qInt.visible = true; U.qVet.visible = true; U.intDesk.userData.lamp.visible = true;
  const on = lt > .6 ? 1 : 0; Z.light(0, 'interrog', -.55, 1.3, -.25, 4 * on, 0xffd890, 8); Z.light(1, 'interrog', .3, 2.3, .6, 2.6, 0xfff0c8, 10);
  pose(U.qInt, t, { sit: true, write: lt > 1.5 && lt < 4 }); const ir = U.qInt.userData.rig; if (lt >= 4) { ir.arms[1].sh.rotation.z = 1.4; ir.arms[1].el.rotation.z = .3; ir.head.rotation.z = .05; }
  pose(U.qVet, t, { sit: true }); const vr = U.qVet.userData.rig; vr.head.rotation.z = -.25; vr.arms[0].sh.rotation.z = .6; vr.arms[0].el.rotation.z = .9; vr.arms[1].sh.rotation.z = .6; vr.arms[1].el.rotation.z = .9;
  Z.ct('interrog', lt, d, [-1.9, 1.7, 2.15, 1.35, 1.15, -.1], [-1.5, 1.66, 1.8, 1.35, 1.2, -.1], [32, 27]);
  overlay(c => { const a = fade(lt, d) * clamp((lt - .8) / .4); PM.tag(c, '“WHY DID YOU SURRENDER?”', CW / 2, CH - 70, 42, '#f2e8d2', a); }); };

// 114 homecoming_hard — a lone man left on the platform as the train pulls out (camera on the platform edge, train sliding out at frame left)
SHOTS[114] = (t, lt, d) => { Z.mood('station', { sky: 'dusk', fog: [0x8a6a6a, .004], hemi: 1.2, sun: 1.3, sunPos: [80, 14, 40] }); Z.animate('station', t);
  U.stTrain.position.x = 20 + (-6 - U.trainTail) - 9 + lt * 7; U.stCrowd.visible = false; U.stGuards.forEach(g => g.visible = false); [...U.stDuty, U.stOff, U.stWife, U.stKid].forEach(m => m.visible = false); U.stCanopy.forEach(o => o.visible = true);
  U.stMen.forEach((m, i) => { m.visible = i === 0; }); const m = U.stMen[0]; m.position.set(-8, .9, 6.2); m.rotation.y = facing([.55, -1]); pose(m, t, {}); const r = m.userData.rig; r.arms[0].sh.rotation.z = .1; r.arms[1].sh.rotation.z = .1; r.head.rotation.y = .25 * clamp(lt / 2); r.head.rotation.z = 0;
  Z.ct('station', lt, d, [-2.4, 2.45, 3.3, -9.5, 2.25, 4.6], [-3.0, 2.5, 3.5, -9.6, 2.25, 4.7], [34, 32]); };

// 115 fates_family — wife and son run to him
// embrace: bodies ~.5 m apart and offset sideways so the heads pass each other; his arms round her back at shoulder-blade height, hers round his waist
function hugPose(t, e) { const h = U.vHus.userData.rig, w = U.vWife.userData.rig;
  for (const [k, s] of [[0, -1], [1, 1]]) { h.arms[k].sh.rotation.z = .25 + e * .8; h.arms[k].sh.rotation.x = s * (.1 + e * .25); h.arms[k].el.rotation.z = e * .35; }
  if (e >= 1) for (const [k, s] of [[0, -1], [1, 1]]) { w.arms[k].sh.rotation.z = .75; w.arms[k].sh.rotation.x = s * .32; w.arms[k].el.rotation.z = .45; }
  h.head.rotation.z = -.1; h.head.rotation.y = .25 * e; w.head.rotation.z = -.05; w.head.rotation.y = .35; }
const HUG = { hx: 21.9, hz: 2.55, wx: 22.42, wz: 2.85, kx: 22.95, kz: 3.75 };
SHOTS[115] = (t, lt, d) => { Z.mood('village'); Z.animate('village', t); U.vRet.visible = false;
  const k = clamp(lt / 1.2); U.vWife.position.set(lerp(25.6, HUG.wx, ease(k)), 0, lerp(3.2, HUG.wz, k)); U.vSon.position.set(lerp(26.6, HUG.kx, ease(clamp(lt / 1.4))), 0, HUG.kz); U.vHus.position.set(HUG.hx, 0, HUG.hz); U.vHus.rotation.y = 0; U.vWife.rotation.y = Math.PI;
  pose(U.vWife, t, { walk: k < 1, run: true, speed: 9 }); const ks = clamp(lt / 1.4); pose(U.vSon, t, { walk: ks < 1, run: true, speed: 10 }); U.vSon.rotation.y = facing([-1, .35]); if (ks >= 1) { const sr = U.vSon.userData.rig; sr.head.rotation.z = .25; sr.arms[1].sh.rotation.z = .6; sr.arms[1].sh.rotation.x = .3; }
  pose(U.vHus, t, {}); hugPose(t, clamp((lt - .8) / .4)); if (k < 1) { const w = U.vWife.userData.rig; w.head.rotation.y = .2; }
  Z.ct('village', lt, d, [19.6, 1.72, 4.6, 22.7, 1.3, 3.0], [20.1, 1.7, 4.35, 22.6, 1.32, 3.0], [44, 40]);
  overlay(c => PM.tag(c, 'SOME RETURNED TO FAMILIES', CW / 2, CH - 70, 38, '#f2e8d2', fade(lt, d))); };

// 116 fates_duty — re-armed, marching back to their units
SHOTS[116] = (t, lt, d) => { Z.mood('station'); Z.animate('station', t); U.stTrain.position.x = 20; U.stCrowd.visible = true; U.stCrowd.position.x = -75; U.stGuards.forEach(g => g.visible = false); U.stMen.forEach(m => m.visible = false); [...U.stDuty, U.stOff].forEach(m => m.visible = true); U.stWife.visible = U.stKid.visible = false; U.stCanopy.forEach(o => o.visible = false);
  U.stDuty.forEach((m, i) => { m.position.set(-24 + lt * 1.4 - i * 1.4, .9, 6.0); m.rotation.y = 0; pose(m, t, { walk: true, speed: 6, port: false }); });
  pose(U.stOff, t, { salute: lt > .6 });
  Z.ct('station', lt, d, [-14, 1.9, 9.8, -20, 1.6, 6], [-15.5, 1.9, 9.6, -19, 1.6, 6], [36, 34]);
  overlay(c => PM.tag(c, 'SOME RETURNED TO MILITARY DUTY', CW / 2, CH - 70, 38, '#f2e8d2', fade(lt, d))); };

// 117 fates_work — forced labour: rebuilding a brick wall (carriers, a barrow, a mason on the scaffold plank, a guard)
SHOTS[117] = (t, lt, d) => { look('work', 'grey', [0xa8a8a4, .006], 1.6, 1.6, 0xfff0dc, [40, 50, 40]);
  U.wkMen.slice(0, 2).forEach((m, i) => { const t0 = i * .9, kk = (lt + t0) / 7, x = lerp(-6.6, 1.0, kk) - (i === 1 ? 0 : 0), z = lerp(2.3, -.6, kk) + (i % 2) * .9; m.position.set(x, 0, z); m.rotation.y = facing([7.6, -2.9]); pose(m, t + i, { walk: true, speed: 5 }); const r = m.userData.rig; r.arms[0].sh.rotation.z = .55; r.arms[0].el.rotation.z = 1.25; r.arms[1].sh.rotation.z = .55; r.arms[1].el.rotation.z = 1.25; r.head.rotation.z = -.05;
    const ld = U.wkLoads[i]; ld.position.set(x + Math.cos(m.rotation.y) * .4, 1.02, z - Math.sin(m.rotation.y) * .4); ld.rotation.y = m.rotation.y; });
  { const kk = clamp(lt / d), x = lerp(-4.6, -1.8, kk), z = lerp(4.4, 3.1, kk); U.wkBarrow.position.set(x, 0, z); const ry = facing([2.8, -1.3]); U.wkBarrow.rotation.y = ry; U.wkBarrow.userData.wheel.rotation.y = -lt * 3;
    const m = U.wkMen[2]; m.position.set(x - Math.cos(ry) * 1.2, 0, z + Math.sin(ry) * 1.2); m.rotation.y = ry; pose(m, t, { walk: true, speed: 4 }); const r = m.userData.rig; r.arms[0].sh.rotation.z = .45; r.arms[0].el.rotation.z = .25; r.arms[1].sh.rotation.z = .45; r.arms[1].el.rotation.z = .25; r.spine.rotation.z = -.12; U.wkLoads[2].visible = false; }
  pose(U.wkUp, t, {}); { const r = U.wkUp.userData.rig; r.arms[0].sh.rotation.z = .9 + Math.sin(t * 2.4) * .2; r.arms[0].el.rotation.z = .8; r.arms[1].sh.rotation.z = .7; r.arms[1].el.rotation.z = 1.0; r.spine.rotation.z = -.15 - Math.sin(t * 2.4) * .08; r.head.rotation.z = -.2; }
  pose(U.wkUp2, t, {}); X.act(U.wkUp2, t, 'dig', { rate: 2.5 });
  U.wkGuard.position.set(-7.5, 0, -.8); U.wkGuard.rotation.y = facing([1, .6]); pose(U.wkGuard, t, { port: true });
  Z.ct('work', lt, d, [5.4, 1.75, 5.2, -2.4, 1.25, -.9], [4.6, 1.8, 4.6, -2.6, 1.3, -1.0], [42, 38]);
  overlay(c => PM.tag(c, 'SOME WERE COMPELLED TO WORK', CW / 2, CH - 70, 38, '#f2e8d2', fade(lt, d))); };

// 118 fates_camp — winter, a column through the camp gate under guard
function camp(t, lt, d, cam0, cam1, fov) { look('gulag', 'winter', [0xc0c4ca, .006], 1.5, 1.0, 0xe8ecf0);
  U.glMen.forEach((m, i) => { const row = Math.floor(i / 2), col = i % 2; m.position.set(-.8 + col * 1.6, 0, 6 + row * 1.8 - lt * 1.0); m.rotation.y = facing([0, -1]); pose(m, t + i * .3, { walk: true, speed: 4.5 }); const r = m.userData.rig; r.head.rotation.z = -.3; r.arms[0].sh.rotation.z = .1; r.arms[1].sh.rotation.z = .1; });
  U.glGuards.forEach((g, i) => { g.position.set(i ? 2.4 : -2.4, 0, 9 + i * 2 - lt * 1.0); g.rotation.y = facing([0, -1]); pose(g, t, { walk: true, speed: 4.5, port: true }); });
  Z.ct('gulag', lt, d, cam0, cam1, fov); }
SHOTS[118] = (t, lt, d) => { camp(t, lt, d, [7, 2.2, 15, -.5, 2.6, 0], [5, 3.2, 13, 0, 2.8, 0], [40, 40]);
  overlay(c => PM.tag(c, 'SOME ENTERED PRISONS AND CAMPS', CW / 2, CH - 70, 38, '#f2e8d2', fade(lt, d))); };

// 119 fates_split — warm reunion | cold camp
SHOTS[119] = (t, lt, d) => { const lt2 = lt + 2.4;
  OV.split = [() => { Z.mood('village'); U.vRet.visible = false; U.vWife.position.set(HUG.wx, 0, HUG.wz); U.vWife.rotation.y = Math.PI; U.vSon.position.set(HUG.kx, 0, HUG.kz); U.vSon.rotation.y = facing([-1, .35]); U.vHus.position.set(HUG.hx, 0, HUG.hz); U.vHus.rotation.y = 0;
      pose(U.vWife, t, {}); pose(U.vSon, t, {}); pose(U.vHus, t, {}); hugPose(t, 1); { const sr = U.vSon.userData.rig; sr.head.rotation.z = .25; sr.arms[1].sh.rotation.z = .6; sr.arms[1].sh.rotation.x = .3; }
      Z.ct('village', lt, d, [19.4, 1.62, 4.2, 22.55, 1.15, 3.1], [19.8, 1.6, 4.05, 22.5, 1.18, 3.1], [46, 42]); },
    () => camp(t, lt2, d + 2.4, [0, 2.4, 16, 0, 2.6, 0], [0, 2.6, 13, 0, 2.8, 0], [40, 40])];
  overlay(c => { const a = fade(lt, d) * clamp((lt - .5) / .4); PM.tag(c, 'ALL SURVIVED CAPTIVITY', CW / 2, 90, 40, '#f2e8d2', a); PM.tag(c, 'HOME', CW / 4, CH - 60, 34, '#f2e8d2', a); PM.tag(c, 'CAMP', CW * 3 / 4, CH - 60, 34, '#f2e8d2', a); }); };

// 120 injustice — the tribunal: capture itself treated as the crime (high camera behind the dock; bench lowered in build() so the judges' faces clear it)
SHOTS[120] = (t, lt, d) => { Z.mood('court'); Z.light(0, 'court', -6, 4, 0, 9, 0xfff0d8, 22); Z.light(1, 'court', 4, 4, -2, 5, 0xfff0d8, 18);
  U.ctJudges.forEach((m, i) => { pose(m, t, { sit: true }); const r = m.userData.rig; if (i === 1) { r.arms[1].sh.rotation.z = 1.2 + Math.sin(t * 1.5) * .1; r.arms[1].el.rotation.z = .4; } r.head.rotation.y = (i - 1) * -.2; r.head.rotation.z = .05; });
  pose(U.ctPris, t, {}); const p = U.ctPris.userData.rig; p.head.rotation.z = -.2; p.arms[0].sh.rotation.z = .1; p.arms[1].sh.rotation.z = .1;
  pose(U.ctGuard, t, { port: true });
  Z.ct('court', lt, d, [4.6, 3.6, -5.4, -7.4, 1.75, .1], [3.9, 3.5, -5.0, -7.4, 1.78, .1], [23, 20]);
  overlay(c => { const k = clamp((lt - 2.5) / .5) * fade(lt, d); PM.tag(c, 'CAPTURE TREATED AS GUILT', CW / 2, CH - 70, 40, '#f2e8d2', k); }); };

// 121 reichstag_end — Berlin, May 1945: the red flag over the ruins
SHOTS[121] = (t, lt, d) => { Z.mood('reichstag'); Z.animate('reichstag', t);
  Z.ct('reichstag', lt, d, [-14, 2.5, 30, 8, 9, -18], [-6, 6, 36, 12, 16, -20], [40, 36]);
  overlay(c => PM.stamp(c, 'BERLIN', 'MAY 1945', fade(lt, d) * clamp((lt - .4) / .4))); };

// 122 freedom_decide — a former prisoner waits while the official reads his file
SHOTS[122] = (t, lt, d) => { Z.mood('office'); Z.light(0, 'office', -6.6, 1.4, -.4, 3.4, 0xffd890, 10); Z.light(1, 'office', -3.5, 3.2, .8, 4, 0xfff0d8, 20);
  U.ofOfficial.position.x = -6.95; U.offChair.position.x = -7; U.ofOfficial.visible = true; U.ofPetit.visible = true; U.ofPetit.position.set(-4.6, 0, .15); U.ofPetit.rotation.y = Math.PI; U.ofStamp.position.set(-5.4, .8, -.3);
  pose(U.ofOfficial, t, { sit: true }); const r = U.ofOfficial.userData.rig; r.head.rotation.z = -.4; r.arms[1].sh.rotation.z = .8; r.arms[1].el.rotation.z = 1.1; r.arms[0].sh.rotation.z = .8; r.arms[0].el.rotation.z = 1.1;
  pose(U.ofPetit, t, { look: Math.sin(t * .7) * .1 }); const p = U.ofPetit.userData.rig; p.arms[0].sh.rotation.z = .08; p.arms[1].sh.rotation.z = .08; p.head.rotation.z = -.05;
  Z.ct('office', lt, d, [-6.5, 1.3, -1.25, -4.6, 1.5, .15], [-6.1, 1.35, -.95, -4.6, 1.55, .15], [34, 26]);
  overlay(c => stamp2(c, 'FREEDOM', 'DEPENDED ON WHAT THE STATE BELIEVED', fade(lt, d) * clamp((lt - .5) / .4))); };

// 123 station_arrival — morning light: a wagon door stands open (one man still in it, waving); another walks across the platform to his wife and daughter
SHOTS[123] = (t, lt, d) => { Z.mood('station', { sky: 'spring', fog: [0xd8d0c0, .003], hemi: 1.4, sun: 2.4, sunPos: [-60, 22, 60] }); Z.animate('station', t); U.stTrain.position.x = 20; U.stCrowd.visible = false; U.stGuards.forEach(g => g.visible = false); [...U.stDuty, U.stOff].forEach(m => m.visible = false); U.stCanopy.forEach(o => o.visible = true);
  U.stMen.forEach(m => m.visible = true); const [a, b, c2] = U.stMen; c2.visible = false;
  a.position.set(lerp(-12.6, -10.4, clamp(lt / d)), .9, 4.6); a.rotation.y = facing([1, .15]); pose(a, t, { walk: true, speed: 4.5 });
  const k = clamp(lt / 2.4); b.position.set(lerp(-9.5, -8.7, k), .9, lerp(4.4, 6.0, k)); b.rotation.y = facing([lerp(.45, -.6, clamp((lt - 2.0) / .6)), 1]); pose(b, t, { walk: k > 0 && k < 1, speed: 4.5 }); { const r = b.userData.rig; r.head.rotation.z = 0; r.head.rotation.y = 0; if (k >= 1) { const e = clamp((lt - 2.4) / .4); r.arms[0].sh.rotation.z = .7 * e; r.arms[1].sh.rotation.z = .7 * e; r.arms[0].sh.rotation.x = -.2 * e; r.arms[1].sh.rotation.x = .2 * e; } }
  U.stWife.visible = U.stKid.visible = true; U.stWife.position.set(-10.7, .9, 7.3); U.stWife.rotation.y = facing([1.4, -1]); pose(U.stWife, t, {}); { const r = U.stWife.userData.rig, e = clamp((lt - 1.4) / .6); r.arms[0].sh.rotation.z = .6 * e; r.arms[1].sh.rotation.z = .6 * e; r.arms[0].sh.rotation.x = -.15 * e; r.arms[1].sh.rotation.x = .15 * e; r.head.rotation.z = .05; }
  U.stKid.position.set(-10.5, .9, 8.1); U.stKid.rotation.y = facing([1, -.5]); pose(U.stKid, t, {}); { const r = U.stKid.userData.rig; r.head.rotation.z = .15; }
  Z.ct('station', lt, d, [-4.9, 2.45, 9.0, -9.8, 2.25, 5.8], [-5.4, 2.45, 8.8, -9.8, 2.25, 5.8], [38, 35]);
  overlay(c => cap(c, 'HOME', 120, 104, 48, '#f2e8d2', fade(lt, d) * clamp((lt - .4) / .4), 'left')); };

// 124 final_shot — a lone survivor at the edge of the village, looking out over the open field; slow push (camera always faces the field); end card in a lower-third band below him
SHOTS[124] = (t, lt, d) => { Z.mood('village', { sky: 'dusk', fog: [0x8a6a6a, .004], hemi: 1.1, sun: 1.4, sunPos: [-10, 14, 80] }); Z.animate('village', t);
  U.vFinal.position.set(0, 0, 50); U.vFinal.rotation.y = facing([-.55, -1]); pose(U.vFinal, t, { look: Math.sin(t * .3) * .08 }); const r = U.vFinal.userData.rig; r.arms[0].sh.rotation.z = .08; r.arms[1].sh.rotation.z = .08; r.head.rotation.z = .02;
  Z.ct('village', lt, d, [-4.2, 1.5, 41.0, .6, 1.25, 56], [-2.2, 1.55, 44.6, .4, 1.3, 56], [36, 30]);
  overlay(c => { const a = clamp((lt - 4.0) / .8); if (a > 0) { c.save(); const g = c.createLinearGradient(0, CH - 300, 0, CH); g.addColorStop(0, 'rgba(8,5,3,0)'); g.addColorStop(.3, `rgba(8,5,3,${.75 * a})`); g.addColorStop(1, `rgba(8,5,3,${.9 * a})`); c.fillStyle = g; c.fillRect(0, CH - 300, CW, 300); c.restore();
    cap(c, 'ABOUT 5.7 MILLION SOVIET SOLDIERS WERE TAKEN PRISONER', CW / 2, CH - 140, 46, '#f2e8d2', a); cap(c, 'THOSE WHO CAME HOME CARRIED IT FOR THE REST OF THEIR LIVES', CW / 2, CH - 66, 32, '#e8d8b4', a); } }); };

