// ===================== napbuild.js: set builders =====================
import * as L from './lib3.js';
import * as P from './props.js';
import * as N from './nap.js';
import * as Z from './napsets.js';
const { THREE, U, V3, at, mesh, mat, rng, lerp, clamp, SETS, fx, GRAD } = L;
const toon = N.toon, { put, hAt } = Z;
const add = (g, o, x, y, z, ry = 0) => { at(o, x, y, z, ry); g.add(o); return o; };
const S = (o) => N.soldier(o);
export const face = L.facing;
// instanced formation block (distant troops). update(t, {march, face, set, x, z})
export function block(rows, cols, o = {}) { const g = new THREE.Group(), n = rows * cols, sp = o.sp || 1.0, kind = o.kind || 'french';
  const C = { french: [0x22386e, 0xe6e2d6, 0x121212, .2], guard: [0x1c2e60, 0xe6e2d6, 0x0e0c0c, .36], british: [0xb4231c, 0x5e6066, 0x121212, .24], prussian: [0x1a2238, 0x5a5c60, 0x121212, .14], capote: [0x7c7462, 0x2a3a6a, 0x121212, .2], royal: [0x22386e, 0xe6e2d6, 0x121212, .2], spanish: [0x2a3a6a, 0x6a5a40, 0x1a1a1a, .08], civil: [0x3a2e26, 0x3a3430, 0x121212, .18], natl: [0x22386e, 0x2a3a6a, 0x121212, .2] }[kind];
  const parts = [[new THREE.CylinderGeometry(.19, .23, .66, 7), C[0], [0, 1.18, 0]], [new THREE.CylinderGeometry(.16, .14, .9, 7), C[1], [0, .45, 0]], [new THREE.SphereGeometry(.12, 7, 5), 0xd8a882, [0, 1.62, 0]], [new THREE.CylinderGeometry(.13, .12, C[3], 7), C[2], [0, 1.68 + C[3] / 2, 0]]];
  if (kind === 'spanish') parts.push([new THREE.CylinderGeometry(.24, .24, .02, 10), 0x1a1a1a, [0, 1.72, 0]]);
  if (o.musket !== false && kind !== 'civil') parts.push([new THREE.BoxGeometry(.035, 1.45, .035), 0x4a3020, [.05, 1.3, -.26]]);
  if (['french', 'guard', 'british', 'royal'].includes(kind)) parts.push([new THREE.BoxGeometry(.03, .5, .3), 0xf0ece4, [.2, 1.18, 0]]);
  const ims = parts.map(([geo, col]) => { const im = new THREE.InstancedMesh(geo, new THREE.MeshToonMaterial({ color: col, gradientMap: GRAD }), n); im.castShadow = true; im.userData.noToon = true; g.add(im); return im; });
  const r = rng(o.seed || 5), jit = [...Array(n)].map(() => [(r() - .5) * (o.jitter ?? .12), (r() - .5) * (o.jitter ?? .12), r() * 6]);
  const M4 = new THREE.Matrix4(), Q = new THREE.Quaternion(), Sv = new THREE.Vector3(1, 1, 1), Pv = new THREE.Vector3(), Wv = new THREE.Vector3();
  g.userData.update = (t, p = {}) => { Q.setFromAxisAngle(V3(0, 1, 0), p.face || 0);
    for (let rr = 0; rr < rows; rr++) for (let c = 0; c < cols; c++) { const i = rr * cols + c, j = jit[i], b = p.march ? Math.abs(Math.sin(t * 6.5 + rr * .3 + j[2])) * .05 : 0;
      const lx = c * sp - (cols - 1) * sp / 2 + j[0] + (p.dx || 0), lz = rr * sp - (rows - 1) * sp / 2 + j[1]; Pv.set(lx, 0, lz); let y = 0; if (p.set) { const gp = g.position, ry = g.rotation.y, cs = Math.cos(ry), sn = Math.sin(ry); y = hAt(p.set, gp.x + Pv.x * cs + Pv.z * sn, gp.z - Pv.x * sn + Pv.z * cs) - gp.y; }
      parts.forEach(([, , off], k) => { Wv.set(...off).applyQuaternion(Q); M4.compose(V3(Pv.x + Wv.x, y + Wv.y + b, Pv.z + Wv.z), Q, Sv); ims[k].setMatrixAt(i, M4); }); }
    ims.forEach(im => im.instanceMatrix.needsUpdate = true); };
  g.userData.update(0); return g; }
// burst of musket smoke: update(dt, worldPos, dir)
let PT2 = null; export function puff(n = 7) { if (!PT2) { const cv = document.createElement('canvas'); cv.width = cv.height = 64; const x = cv.getContext('2d'), gg = x.createRadialGradient(32, 32, 0, 32, 32, 32); gg.addColorStop(0, 'rgba(255,255,255,1)'); gg.addColorStop(.6, 'rgba(255,255,255,.5)'); gg.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = gg; x.fillRect(0, 0, 64, 64); PT2 = new THREE.CanvasTexture(cv); }
  const g = new THREE.Group(), sp = []; for (let i = 0; i < n; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: PT2, color: 0xe8e4dc, transparent: true, depthWrite: false })); g.add(s); sp.push(s); }
  g.userData.update = (dt, pos, dir = V3(1, 0, 0)) => sp.forEach((s, i) => { const r = rng(i * 7 + 3), f = (1 - Math.exp(-dt * 2.5)) * (.6 + r() * 1.4); s.position.set(pos.x + dir.x * f + (r() - .5) * dt * .5, pos.y + dt * (.15 + r() * .25) + (r() - .5) * .2, pos.z + dir.z * f + (r() - .5) * dt * .5); const sc = .25 + dt * (.5 + r() * .6); s.scale.set(sc, sc, 1); s.material.opacity = .85 * clamp(dt / .05) * clamp(1 - dt / 3.2); s.material.rotation = r() * 6; }); return g; }
// hand-held / attached props
export function inHand(m, obj, side = 1, pos = [.0, -.33, 0], rot = [0, 0, 0]) { const el = m.userData.rig.arms[side].el; obj.position.set(...pos); obj.rotation.set(...rot); el.add(obj); return obj; }
export function drum() { const g = new THREE.Group(); mesh(new THREE.CylinderGeometry(.2, .2, .32, 18), mat(0x22386e, .6), [0, 0, 0], [0, 0, 0], g); for (const y of [-.16, .16]) mesh(new THREE.CylinderGeometry(.21, .21, .04, 18), mat(0xb8241c, .6), [0, y, 0], [0, 0, 0], g); mesh(new THREE.CylinderGeometry(.2, .2, .01, 18), mat(0xe8e0cc, .7), [0, .18, 0], [0, 0, 0], g); return g; }
export function oldMan(seed, u = 'veteran', o = {}) { return S({ u, seed, old: true, height: .94 + (seed % 3) * .02, beard: o.beard, noMustache: o.noMustache ?? false, medal: o.medal, ...o }); }
// ======================= OFFICE 1857 =======================
export function officeSet() { const g = L.addSet('office', ...Z.POS.office); g.userData.name = 'office';
  g.add(Z.interior(14, 10, 4.6, { wall: 0xd8c8a4, panel: 0x6a4428, floor: 0x7a5a3a }));
  for (const x of [-3.6, 3.6]) add(g, Z.windowLit(1.6, 2.6, 0xe8eef4), x, 2.5, -4.88);
  U.n3 = add(g, Z.painting(1.3, 1.7, (x, w, h) => { Z.portraitDraw('#1a2440', '#2a2a30')(x, w, h); x.fillStyle = '#2a1e16'; x.fillRect(w * .47, h * .5, w * .06, h * .07); x.fillRect(w * .4, h * .47, w * .2, h * .02); }), 0, 2.7, -4.86);
  U.oFlag = add(g, P.flagStand(N.TRI, { vertical: true, w: .9, h: .6 }), -5.6, 0, -4.2);
  U.clock = add(g, Z.painting(.6, .6, (x, w, h) => { x.fillStyle = '#f0e8d4'; x.fillRect(0, 0, w, h); x.strokeStyle = '#2a1a10'; x.lineWidth = 6; x.beginPath(); x.arc(w / 2, h / 2, w * .42, 0, 7); x.stroke(); x.beginPath(); x.moveTo(w / 2, h / 2); x.lineTo(w / 2, h * .18); x.moveTo(w / 2, h / 2); x.lineTo(w * .72, h / 2); x.stroke(); }, 0x4a2a14), 4.6, 3.3, -4.86);
  add(g, N.table(2.2, 1.0), -1.5, 0, -2.0); U.ledger = add(g, N.ledger(18, { filled: 11, title: 'Médaille de Sainte-Hélène — Registre' }), -1.55, .795, -2.05); U.ledger.rotation.y = Math.PI;
  U.ink = add(g, N.inkwell(), -.75, .79, -2.25); add(g, N.chairN(), -1.5, 0, -2.85, -Math.PI / 2);
  U.off = add(g, S({ u: 'official', seed: 501, noMustache: false }), -1.55, 0, -2.85, face([0, 1])); U.quill = N.quill(); inHand(U.off, U.quill, 1, [.02, -.33, .02], [0, 0, -1.1]);
  U.clerk = add(g, S({ u: 'official', seed: 502, kit: { coat: 0x2a2a30 } }), -3.6, 0, -3.2, face([1, .6]));
  U.vet0 = add(g, N.soldier({ u: 'veteran', seed: 520, old: true, noMustache: false, height: .95 }), -1.5, 0, -.75, face([0, -1])); U.cane0 = N.cane(); inHand(U.vet0, U.cane0, 1, [0, -.3, 0]);
  U.queue = [...Array(7)].map((_, i) => { const u = ['veteran', 'demi', 'invalide', 'veteran', 'worker', 'veteran', 'demi'][i]; const m = N.soldier({ u, seed: 530 + i, old: true, noMustache: i % 3 === 2, beard: i === 4 ? .6 : 0, height: .93 + (i % 3) * .02, kit: u === 'worker' ? { hat: 'none' } : u === 'demi' ? { hat: 'none' } : {} }); add(g, m, .2 + i * .85, 0, .1 + (i % 2) * .15, face([-1, 0])); if (i % 2 === 0) { const c = N.cane(); inHand(m, c, 1, [0, -.3, 0]); m.userData.cane = c; } return m; });
  U.oBench = add(g, Z.bench(2.4), -6.3, 0, 0, Math.PI / 2); U.benchMen = [0, 1].map(i => add(g, N.soldier({ u: i ? 'invalide' : 'veteran', seed: 560 + i, old: true, noMustache: false }), -6.35, 0, -.6 + i * 1.2, face([1, 0])));
  U.oldShako = new THREE.Group(); { const hm = mat(0x1a1a1a, .6); mesh(new THREE.CylinderGeometry(.128, .114, .19, 20), hm, [0, .095, 0], [0, 0, 0], U.oldShako); mesh(new THREE.BoxGeometry(.01, .08, .07), mat(0xb8943a, .4, .7), [.126, .1, 0], [0, 0, .03], U.oldShako); mesh(new THREE.CylinderGeometry(.115, .115, .012, 20, 1, false, 0, Math.PI), mat(0x060606, .3), [.05, .0, 0], [0, 0, -.2], U.oldShako); } inHand(U.queue[1], U.oldShako, 0, [.08, -.36, -.1], [0, 0, -1.4]);
  U.medalBox = new THREE.Group(); mesh(new THREE.BoxGeometry(.16, .04, .12), mat(0x5a1a1a, .6), [0, .02, 0], [0, 0, 0], U.medalBox); const mm = N.medal(); mm.scale.setScalar(.045); mm.rotation.set(-Math.PI / 2, 0, 0); mm.position.set(0, .045, .01); U.medalBox.add(mm); add(g, U.medalBox, -2.2, .79, -1.75);
  return g; }
// ======================= WATERLOO FIELD =======================
export const hfField = (x, z) => 6 / (1 + Math.exp(-(x - 38) / 10)) + .6 * Math.sin(z * .021) + .45 * Math.sin(x * .031 + 1) + .25 * Math.sin(x * .09 + z * .07);
export function fieldSet() { const g = L.addSet('field', ...Z.POS.field); g.userData.name = 'field'; Z.H.field = hfField;
  U.fGround = Z.terrain(g, 1600, 200, hfField, 0xd8d890, 120);
  // trampled rye strips
  const r = rng(3); for (let i = 0; i < 40; i++) { const x = -140 + r() * 260, z = -150 + r() * 300, m = mesh(new THREE.PlaneGeometry(8 + r() * 14, 5 + r() * 10), toon([0xa8a060, 0x9a8a50, 0x8aa058][i % 3], { polygonOffset: true, polygonOffsetFactor: -2 }), [x, hfField(x, z) + .04, z], [-Math.PI / 2, 0, r() * 3], g); m.userData.noToon = true; m.receiveShadow = true; }
  // farm (La Haye Sainte-like) on the slope
  U.farm = new THREE.Group(); const fx0 = 28, fz0 = -34; U.farm.position.set(fx0, hfField(fx0, fz0) - .3, fz0); g.add(U.farm);
  for (const [x, z, w, d, ry] of [[0, -6, 14, 6, 0], [-7, 3, 6, 10, Math.PI / 2], [6, 4, 8, 5, 0]]) add(U.farm, Z.cottage({ w, d, h: 4, seed: x + 9, col: 0xe0d6c0, roof: 0x9a5a3a }), x, 0, z, ry);
  for (const [x, z, len, ry] of [[0, 10, 22, 0], [-11, 2, 16, Math.PI / 2], [11, 2, 16, Math.PI / 2]]) mesh(new THREE.BoxGeometry(len, 2.6, .5), mat(0xd8ccb0, .9), [x, 1.3, z], [0, ry, 0], U.farm);
  Z.trees(g, 40, -260, -120, 120, 300, 11, { h: 11 }); Z.trees(g, 30, 90, 200, -200, 200, 12, { h: 10 }); Z.trees(g, 14, -40, 20, -120, -70, 13, { h: 9, wide: 1.3 }); for (let i = 0; i < 6; i++) { const t = Z.tree({ h: 9, seed: 70 + i }); t.position.set(-6 + i * 5, hfField(-6 + i * 5, 48) - .1, 48); g.add(t); }
  // British line on the ridge
  U.bBlocks = [-120, -70, -20, 30, 80].map((z, i) => { const b = block(26, 2, { kind: 'british', seed: 30 + i, sp: 1.0 }); b.position.set(62, hfField(62, z), z); g.add(b); return b; });
  U.brits = [...Array(12)].map((_, i) => add(g, S({ u: 'british', seed: 100 + i, musket: true }), 0, 0, 0));
  U.ukFlag = N.pole(3.4, L.flag(1.6, 1.2, ['#1e2f6a'], { draw: N.unionDraw })); g.add(U.ukFlag);
  // French columns
  U.gBlocks = [0, 1, 2].map(i => { const b = block(9, 6, { kind: 'guard', seed: 40 + i, sp: 1.0 }); g.add(b); return b; });
  U.fBlocks = [0, 1, 2, 3].map(i => { const b = block(8, 8, { kind: i % 2 ? 'capote' : 'french', seed: 50 + i, sp: 1.0 }); g.add(b); return b; });
  U.guards = [...Array(15)].map((_, i) => add(g, S({ u: 'guard', seed: 200 + i, musket: true, noMustache: false }), 0, 0, 0));
  U.drummer = add(g, S({ u: 'guard', seed: 260 }), 0, 0, 0); U.drum = drum(); U.drum.position.set(.18, -.12, .14); U.drum.rotation.set(.3, 0, .15); U.drummer.userData.rig.spine.add(U.drum);
  U.eagleF = L.flag(1.3, 1.0, N.TRI, { vertical: true }); U.eagle = N.pole(2.8, U.eagleF, { eagle: true }); g.add(U.eagle);
  U.fren = [...Array(16)].map((_, i) => add(g, S({ u: ['capote', 'line', 'fusilier', 'capote'][i % 4], seed: 300 + i, musket: true }), 0, 0, 0));
  U.fOff = add(g, S({ u: 'officer', seed: 330 }), 0, 0, 0);
  // Prussians
  U.pBlocks = [0, 1, 2].map(i => { const b = block(6, 14, { kind: 'prussian', seed: 60 + i, sp: 1.0 }); g.add(b); return b; });
  U.pruss = [...Array(12)].map((_, i) => add(g, S({ u: 'prussian', seed: 400 + i, musket: true }), 0, 0, 0)); U.prFlag = N.pole(3.2, L.flag(1.4, 1.0, ['#f2f0ea'], { draw: N.prussiaDraw })); g.add(U.prFlag);
  U.cav = [0, 1, 2, 3].map(i => { const h = N.horse({ col: [0x3a2a1e, 0x5a3a24, 0x2a2420, 0x6a4a2a][i], cloth: 0x1a2238 }); const rd = S({ u: 'prussian', seed: 440 + i }); N.mount(h, rd); g.add(h); return h; });
  // guns
  U.fGuns = [0, 1, 2].map(i => { const c = N.cannon({ wood: 0x5a6a48 }); g.add(c); return c; }); U.bGuns = [0, 1].map(() => { const c = N.cannon({ wood: 0x6a7a8a }); g.add(c); return c; });
  U.brokenGun = N.cannon({ wood: 0x5a6a48 }); U.brokenGun.userData.wheels[1].rotation.x = 1.3; U.brokenGun.userData.wheels[1].position.y = .15; U.brokenGun.rotation.z = -.12; g.add(U.brokenGun);
  // smoke
  U.fSmoke = [...Array(8)].map(() => fx(L.smoke(V3(), { n: 26, color: 0xb8b0a4, wind: [1.2, .6], rise: 9, size: 4, grow: 3.5, life: 7, opacity: .55 })));
  U.volley = [...Array(12)].map(() => fx(puff()));
  U.flash = [...Array(12)].map(() => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: L.FIRE_T, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true })); s.scale.setScalar(.5); return fx(s); });
  // Lion mound (1826), hidden until the end
  U.lion = new THREE.Group(); const lx = 95, lz = 30; U.lion.position.set(lx, hfField(lx, lz) - .5, lz); g.add(U.lion);
  mesh(new THREE.ConeGeometry(60, 40, 40, 1, true), toon(0x8aa060), [0, 20, 0], [0, 0, 0], U.lion); mesh(new THREE.CylinderGeometry(3.2, 3.2, 1.5, 24), toon(0x8aa060), [0, 39.4, 0], [0, 0, 0], U.lion);
  mesh(new THREE.BoxGeometry(4, 5, 4), mat(0xb8b0a0, .8), [0, 42.5, 0], [0, 0, 0], U.lion); const lion = new THREE.Group(); lion.position.set(0, 45, 0); U.lion.add(lion); const bronze = mat(0x3a3a34, .5, .6);
  mesh(new THREE.CapsuleGeometry(.75, 2.0, 6, 12), bronze, [0, 1.1, 0], [0, 0, Math.PI / 2], lion); mesh(new THREE.SphereGeometry(1.0, 12, 10), bronze, [1.3, 2.0, 0], [0, 0, 0], lion); mesh(new THREE.BoxGeometry(.7, .6, .6), bronze, [2.1, 1.85, 0], [0, 0, 0], lion); for (const [x, z] of [[1, .45], [1, -.45], [-1, .45], [-1, -.45]]) mesh(new THREE.CylinderGeometry(.2, .2, 1, 8), bronze, [x, .4, z], [0, 0, 0], lion); mesh(new THREE.SphereGeometry(.45, 10, 8), bronze, [1.9, .35, .6], [0, 0, 0], lion);
  U.lion.visible = false;
  // wounded & prisoners
  U.wounded = [0, 1, 2].map(i => add(g, S({ u: ['line', 'capote', 'guard'][i], seed: 600 + i, noMustache: false }), 0, 0, 0));
  U.prison = [...Array(5)].map((_, i) => add(g, S({ u: ['line', 'capote', 'fusilier', 'line', 'capote'][i], seed: 620 + i }), 0, 0, 0));
  U.bandage = mesh(new THREE.CylinderGeometry(.118, .118, .05, 16), mat(0xf0ece4, .9), [0, .07, 0], [0, 0, 0]); U.wounded[0].userData.rig.head.add(U.bandage);
  U.fieldHorse = N.horse({ col: 0x2a2420, cloth: 0x22386e }); U.fieldRider = S({ u: 'officer', seed: 650 }); N.mount(U.fieldHorse, U.fieldRider); g.add(U.fieldHorse);
  return g; }
// ======================= ROAD =======================
export function roadSet() { const g = L.addSet('road', ...Z.POS.road); g.userData.name = 'road';
  U.rGround = Z.flatGround(g, 0xa8b070, 300); U.road = mesh(new THREE.PlaneGeometry(900, 6.5), toon(0x9a8466, { polygonOffset: true, polygonOffsetFactor: -2 }), [0, .02, 0], [-Math.PI / 2, 0, 0], g); U.road.userData.noToon = true; U.road.receiveShadow = true;
  const rd2 = mesh(new THREE.PlaneGeometry(5, 400), toon(0xb8a07a, { polygonOffset: true, polygonOffsetFactor: -2 }), [0, .021, -200], [-Math.PI / 2, 0, 0], g); rd2.userData.noToon = true; rd2.receiveShadow = true;
  for (let x = -300; x <= 300; x += 12) for (const z of [-6.5, 6.5]) { if (Math.abs(x) < 8 && z < 0) continue; const t = Z.tree({ poplar: true, h: 16, seed: x * 3 + z, leaf: 0x5a7a3a }); t.position.set(x + (z > 0 ? 6 : 0), 0, z); g.add(t); }
  Z.trees(g, 60, -400, 400, 40, 300, 21, { h: 10 }); Z.trees(g, 60, -400, 400, -300, -40, 22, { h: 10 }, (x, z) => Math.abs(x) < 10);
  for (let i = 0; i < 6; i++) { const h = Z.hedge(40, 1.3); at(h, -150 + i * 60, 0, 22 + (i % 2) * 6); g.add(h); }
  U.farmR = add(g, Z.cottage({ w: 9, d: 6, seed: 3 }), 40, 0, -26, 0); add(g, Z.cottage({ w: 6, d: 5, seed: 4 }), 52, 0, -30, .2);
  // signpost at the crossroads
  U.sign = new THREE.Group(); mesh(new THREE.CylinderGeometry(.08, .1, 3.2, 8), mat(0x6a5038, .9), [0, 1.6, 0], [0, 0, 0], U.sign);
  const arms = [['PARIS', 0], ['LA LOIRE', Math.PI / 2], ['MARSEILLE', Math.PI], ['LE HAVRE', -Math.PI / 2]]; arms.forEach(([s, a], i) => { const t = N.TT([s], { w: 512, h: 96, size: 54, bg: '#e8dcc0', fg: '#2a1a10' }); const arm = new THREE.Group(); arm.rotation.y = a; arm.position.y = 2.9 - i * .32; U.sign.add(arm); mesh(new THREE.BoxGeometry(1.3, .26, .05), mat(0xe8dcc0, .8), [.75, 0, 0], [0, 0, 0], arm); L.plate(1.24, .22, t, arm, [.75, 0, .03]); const t2 = N.TT([s], { w: 512, h: 96, size: 54, bg: '#e8dcc0', fg: '#2a1a10' }); L.plate(1.24, .22, t2, arm, [.75, 0, -.03], [0, Math.PI, 0]); });
  add(g, U.sign, 4.5, 0, -4.5);
  U.rWagon = add(g, N.wagon({ cover: true }), -24, 0, 2.2, .15); U.rWagonH = [0, 1].map(i => add(g, N.horse({ col: [0x5a3a24, 0x3a2a1e][i], saddle: false, harness: true }), -19.8, 0, 1.6 + i * .9 - .45, .15));
  U.cart = add(g, N.wagon({ load: true }), 30, 0, 9, -.6); U.cart.rotation.z = .08;
  U.walkers = [...Array(26)].map((_, i) => { const u = ['capote', 'line', 'capote', 'fusilier', 'guard', 'capote', 'line'][i % 7]; return add(g, S({ u, seed: 700 + i, musket: i % 5 !== 3 }), 0, -60, 0); });
  U.rBlocks = [0, 1].map(i => { const b = block(4, 24, { kind: 'capote', seed: 70 + i, jitter: .5 }); g.add(b); return b; });
  U.torches = [0, 1, 2, 3].map(() => { const t = N.torch(); return t; }); U.torches.forEach((t, i) => inHand(U.walkers[i * 5 + 1], t, 1, [.0, -.3, 0], [0, 0, 0]));
  U.nap = S({ u: 'napoleon', seed: 9, noMustache: true, height: .96 }); U.napHorse = N.horse({ col: 0xe8e4dc, cloth: 0x7a1a14 }); N.mount(U.napHorse, U.nap); g.add(U.napHorse);
  U.homeMan = add(g, S({ u: 'capote', seed: 790, kit: { hat: 'none', belts: undefined }, musket: false, noMustache: false }), 0, -60, 0);
  U.homePack = new THREE.Group(); mesh(new THREE.BoxGeometry(.13, .3, .3), mat(0x7a5a3a, .9), [0, 0, 0], [0, 0, 0], U.homePack); U.homePack.position.set(-.22, .28, 0); U.homeMan.userData.rig.spine.add(U.homePack);
  U.sleeper = add(g, S({ u: 'demi', seed: 795, worn: true }), 0, -60, 0);
  U.rSmoke = fx(L.smoke(V3(), { n: 30, color: 0x8a8070, wind: [2, .5], rise: 12, size: 4, grow: 3, life: 8, opacity: .5 }));
  return g; }
// ======================= SNOW 1812 =======================
export function snowSet() { const g = L.addSet('snow', ...Z.POS.snow); g.userData.name = 'snow';
  Z.flatGround(g, 0xf0f2f6, 200, 'snow_02'); Z.trees(g, 80, -300, 300, -300, -20, 31, { bare: true, h: 9, trunk: 0x3a3430 }); Z.trees(g, 40, -300, 300, 25, 200, 32, { pine: true, h: 12, leaf: 0x3a5048 });
  for (let i = 0; i < 30; i++) { const r = rng(i + 5); const m = mesh(new THREE.SphereGeometry(1 + r() * 2, 10, 6, 0, Math.PI * 2, 0, Math.PI / 2), toon(0xf4f6fa), [(r() - .5) * 200, -.2, (r() - .5) * 120], [0, 0, 0], g); m.scale.y = .3; }
  U.sGun = add(g, N.cannon({ wood: 0x5a6a48 }), 8, 0, -5, .6); U.sGun.rotation.z = .1; U.sGun.position.y = -.25;
  U.snowMen = [...Array(14)].map((_, i) => add(g, S({ u: 'capote', seed: 900 + i, musket: i % 3 !== 0, kit: { pack: i % 2 === 0 } }), 0, 0, 0));
  U.sBlock = block(5, 30, { kind: 'capote', seed: 91, jitter: .5 }); g.add(U.sBlock);
  U.snowfall = L.snowfall(6000, [80, 30, 80]); g.add(U.snowfall);
  return g; }
// ======================= PARIS =======================
export function parisSet() { const g = L.addSet('paris', ...Z.POS.paris); g.userData.name = 'paris';
  U.pGround = Z.flatGround(g, 0xb0a898, 300, 'gravel'); U.winP = N.toon(0x2a3440, { emissive: 0x000000 });
  U.palace = add(g, Z.palace({ winMat: U.winP, flag: N.triFlag(5, 3.4) }), 0, 0, -60); U.palBour = N.bourbonFlag(5, 3.4); U.palBour.position.copy(U.palace.userData.flag.position); U.palace.userData.pole.add(U.palBour); U.palBour.visible = false;
  // railings in front of the palace
  for (let x = -60; x <= 60; x += .5) { if (Math.abs(x) < 4) continue; mesh(new THREE.CylinderGeometry(.03, .03, 2.4, 5), mat(0x1a1a1a, .5, .5), [x, 1.2, -36], [0, 0, 0], g); } mesh(new THREE.BoxGeometry(120, .08, .08), mat(0xb8943a, .4, .7), [0, 2.2, -36], [0, 0, 0], g);
  for (const x of [-4.4, 4.4]) { mesh(new THREE.BoxGeometry(1, 3.6, 1), mat(0xe0d4b8, .8), [x, 1.8, -36], [0, 0, 0], g); mesh(new THREE.SphereGeometry(.5, 10, 8), mat(0xb8943a, .4, .7), [x, 3.9, -36], [0, 0, 0], g); }
  U.sentry = [-6, 6].map(x => { const b = new THREE.Group(); mesh(new THREE.BoxGeometry(1.2, 2.6, 1.2), mat(0x3a5a3a, .8), [0, 1.3, 0], [0, 0, 0], b); mesh(new THREE.ConeGeometry(1, .6, 4), mat(0x2a2a2a, .8), [0, 2.9, 0], [0, Math.PI / 4, 0], b); mesh(new THREE.BoxGeometry(.9, 2.1, .05), mat(0x14100c, 1), [0, 1.05, .61], [0, 0, 0], b); return add(g, b, x, 0, -38.5); });
  // streets
  const r = rng(8); for (const side of [-1, 1]) { let z = -18; for (let i = 0; i < 9; i++) { const w = 10 + r() * 5, fl = 4 + Math.floor(r() * 2); const h = Z.townhouse(w, fl, 10, { winMat: U.winP, shop: i % 2 === 0, col: [0xd8ccb0, 0xe0d4bc, 0xc8bca0, 0xd0c4a8][i % 4], shutter: [0x4a5a4a, 0x5a4a3a, 0x3a4a5a][i % 3], balcony: i % 3 === 0 }); at(h, side * 20, 0, z + w / 2, side > 0 ? -Math.PI / 2 : Math.PI / 2); g.add(h); z += w + .2; } }
  for (let i = 0; i < 5; i++) { const h = Z.townhouse(14, 5, 10, { winMat: U.winP, shop: true }); at(h, -70 + i * 14.2 + (i > 1 ? 112 - 28 : 0), 0, 80, Math.PI); if (i < 5) g.add(h); }
  U.lamps = [...Array(8)].map((_, i) => add(g, Z.lampPost(false), (i % 2 ? 13.5 : -13.5), 0, -10 + Math.floor(i / 2) * 22, i % 2 ? Math.PI : 0));
  // crowd
  U.crowd = [...Array(34)].map((_, i) => { const u = ['civil', 'civil2', 'woman', 'worker', 'woman2', 'civil'][i % 6]; return add(g, S({ u, seed: 1000 + i, noMustache: i % 3 === 0 }), 0, -60, 0); });
  U.crowdFlags = [0, 1, 2, 3, 4, 5].map((_, i) => { const f = L.flag(.5, .34, ['#f4f2ea'], { draw: N.bourbonDraw }); const p = N.pole(1.2, f, { col: 0x6a5038 }); p.scale.setScalar(.9); inHand(U.crowd[i * 5 + 1], p, 1, [0, -.32, 0], [0, 0, 0]); return p; });
  U.cBlock = block(10, 40, { kind: 'civil', seed: 77, jitter: .5, musket: false }); g.add(U.cBlock);
  // royal procession
  U.coach = add(g, N.carriage({ col: 0x1e2a5a, arms: true }), 0, -60, 0); U.coachH = [0, 1, 2, 3].map(i => add(g, N.horse({ col: 0xe8e4dc, saddle: false, harness: true, plume: 0xf4f2ea }), 0, -60, 0));
  U.escort = [0, 1, 2, 3].map(i => { const h = N.horse({ col: [0x3a2a1e, 0x2a2420][i % 2], cloth: 0xf2f0ea }); const rd = S({ u: 'royal', seed: 1100 + i, kit: { hat: 'bicorne' }, whiteCockade: true }); N.mount(h, rd); g.add(h); h.position.y = -60; return h; });
  U.royals = [...Array(12)].map((_, i) => add(g, S({ u: 'royal', seed: 1120 + i, musket: true, whiteCockade: true }), 0, -60, 0)); U.royalFlag = N.pole(3.2, N.bourbonFlag(1.5, 1.0)); g.add(U.royalFlag); U.royalFlag.position.y = -60;
  U.prussP = [...Array(14)].map((_, i) => add(g, S({ u: 'prussian', seed: 1150 + i, musket: true }), 0, -60, 0)); U.prBlockP = block(8, 6, { kind: 'prussian', seed: 79 }); g.add(U.prBlockP); U.prFlagP = N.pole(3.2, L.flag(1.4, 1.0, ['#f2f0ea'], { draw: N.prussiaDraw })); g.add(U.prFlagP);
  // white terror mob
  U.mob = [...Array(10)].map((_, i) => add(g, S({ u: ['worker', 'civil2', 'worker', 'civil'][i % 4], seed: 1200 + i, whiteCockade: true }), 0, -60, 0)); U.mobT = [0, 2, 4, 6, 8].map(i => { const t = N.torch(); inHand(U.mob[i], t, 1, [0, -.3, 0]); return t; });
  U.fugitive = add(g, S({ u: 'demi', seed: 1230 }), 0, -60, 0);
  U.spy = add(g, S({ u: 'civil2', seed: 1240, kit: { coat: 0x1a1a1a } }), 0, -60, 0); U.walker = add(g, S({ u: 'demi', seed: 1241, worn: true }), 0, -60, 0);
  U.gendarmes = [0, 1].map(i => add(g, S({ u: 'royal', seed: 1250 + i, kit: { hat: 'bicorne', coat: 0x1a2a4a, legs: 0xe6e2d6 }, whiteCockade: true }), 0, -60, 0));
  U.neyP = add(g, S({ u: 'ney', seed: 77, hairC: 0xa85a2a, noMustache: true, kit: { hat: 'top' } }), 0, -60, 0);
  U.pBench = add(g, Z.bench(2.6), 0, -60, 0); U.notice = new THREE.Group(); L.mesh(new THREE.BoxGeometry(1.6, 1.1, .08), L.mat(0x5a4028, .8), [0, 1.9, 0], [0, 0, 0], U.notice); for (const x of [-.7, .7]) L.mesh(new THREE.BoxGeometry(.08, 2.4, .08), L.mat(0x5a4028, .8), [x, 1.2, 0], [0, 0, 0], U.notice); L.plate(1.4, .9, N.TT(['AVIS', '', 'Régiments', '— complet —'], { w: 512, h: 340, size: 56, bg: '#f0e6cc', fg: '#2a1a10' }), U.notice, [0, 1.9, .05]); add(g, U.notice, 0, -60, 0);
  U.nCoach = add(g, N.carriage({ col: 0x2a2a2a }), 0, -60, 0); U.nCoachH = [0, 1].map(i => add(g, N.horse({ col: 0x2a2420, saddle: false, harness: true }), 0, -60, 0));
  return g; }
// ======================= STUDY (palace interior) =======================
export function studySet() { const g = L.addSet('study', ...Z.POS.study); g.userData.name = 'study';
  g.add(Z.interior(10, 8, 5, { wall: 0xb8c4b0, panel: 0xe8e0cc, floor: 0x7a5232, cornice: 0xd8b860 }));
  for (const z of [-2, 1.4]) add(g, Z.windowLit(1.3, 3, 0xdce4ec), -4.88, 2.4, z, Math.PI / 2);
  U.desk = add(g, N.table(2.0, 1.0, 0x4a2410), 0, 0, -1.2); mesh(new THREE.BoxGeometry(1.9, .03, .9), mat(0x2a4a2a, .9), [0, .795, -1.2], [0, 0, 0], g);
  U.sChair = add(g, N.chairN(0x7a1a14), 0, 0, -2.0, -Math.PI / 2);
  U.decree = mesh(new THREE.PlaneGeometry(.3, .42), new THREE.MeshToonMaterial({ map: N.TT(['DÉCLARATION', 'AU PEUPLE', 'FRANÇAIS', '', '22 juin 1815'], { w: 512, h: 720, size: 52, bg: '#f0e6cc', fg: '#2a1a10' }), gradientMap: GRAD }), [0, .815, -1.1], [-Math.PI / 2, 0, 0], g); U.decree.userData.noToon = true;
  add(g, N.inkwell(), .5, .79, -1.45); U.cands = [-.7, .75].map(x => add(g, Z.candle(), x, .79, -1.5));
  U.fire = new THREE.Group(); mesh(new THREE.BoxGeometry(2.2, 1.5, .5), mat(0xe8e0d0, .6), [0, .75, 0], [0, 0, 0], U.fire); mesh(new THREE.BoxGeometry(1.2, .9, .3), mat(0x14100c, 1), [0, .45, .15], [0, 0, 0], U.fire); mesh(new THREE.BoxGeometry(1.6, 1.4, .06), mat(0xc8d0d8, .1, .7), [0, 2.4, -.1], [0, 0, 0], U.fire); const ff = L.fire(8, .5); ff.position.set(0, .05, .2); U.fire.add(ff); U.fireF = ff; add(g, U.fire, 4.75, 0, 0, -Math.PI / 2);
  add(g, P.bookshelf(2.4, 3), -2.2, 0, -3.8); add(g, P.bookshelf(2.4, 3), 2.4, 0, -3.8);
  U.wallMap = add(g, Z.painting(2.2, 1.4, (x, w, h) => { x.fillStyle = '#e8dcb8'; x.fillRect(0, 0, w, h); x.strokeStyle = '#6a5a3a'; x.lineWidth = 2; x.beginPath(); x.moveTo(w * .2, h * .2); x.bezierCurveTo(w * .3, h * .6, w * .6, h * .3, w * .8, h * .8); x.stroke(); x.fillStyle = '#7a8a5a'; x.beginPath(); x.ellipse(w * .5, h * .5, w * .3, h * .3, .2, 0, 7); x.fill(); }), 0, 2.6, -3.88);
  U.armchair = new THREE.Group(); mesh(new THREE.BoxGeometry(.8, .45, .8), mat(0x7a1a1a, .8), [0, .3, 0], [0, 0, 0], U.armchair); mesh(new THREE.BoxGeometry(.15, 1.1, .8), mat(0xc8a040, .4, .7), [-.4, .7, 0], [0, 0, 0], U.armchair); mesh(new THREE.BoxGeometry(.12, 1.0, .7), mat(0x7a1a1a, .8), [-.32, .75, 0], [0, 0, 0], U.armchair); for (const z of [-.4, .4]) mesh(new THREE.BoxGeometry(.7, .12, .1), mat(0xc8a040, .4, .7), [0, .62, z], [0, 0, 0], U.armchair); add(g, U.armchair, -60, 0, 0);
  U.napS = add(g, S({ u: 'napoleon', seed: 9, noMustache: true, height: .96, kit: { hat: 'none' } }), 0, 0, -1.95, face([0, 1]));
  U.louis = add(g, S({ u: 'louis', seed: 31, old: true, noMustache: true, height: 1.0 }), -60, 0, 0); U.trunk = add(g, Z.trunk(), -60, 0, 0); U.offS = add(g, S({ u: 'officer', seed: 41, kit: { hat: 'none' } }), -60, 0, 0);
  U.sTri = add(g, P.flagStand(N.TRI, { vertical: true, w: .9, h: .6 }), -3.6, 0, -3.3); U.sBour = P.flagStand(['#f4f2ea'], { draw: N.bourbonDraw, w: .9, h: .6 }); add(g, U.sBour, -60, 0, -3.3);
  U.neyM = add(g, S({ u: 'marshal', seed: 77, hairC: 0xa85a2a, noMustache: true, kit: { hat: 'none' } }), -60, 0, 0);
  U.baton = new THREE.Group(); mesh(new THREE.CylinderGeometry(.022, .022, .5, 12), mat(0x1e2a6a, .7), [0, 0, 0], [0, 0, Math.PI / 2], U.baton); for (const x of [-.25, .25]) mesh(new THREE.CylinderGeometry(.026, .026, .04, 12), mat(0xd8b04a, .3, .9), [x, 0, 0], [0, 0, Math.PI / 2], U.baton); for (let i = 0; i < 6; i++) mesh(new THREE.SphereGeometry(.008, 6, 4), mat(0xd8b04a, .3, .9), [-.18 + i * .07, .02, 0], [0, 0, 0], U.baton); add(g, U.baton, -60, 0, 0);
  U.letter = mesh(new THREE.PlaneGeometry(.22, .3), new THREE.MeshToonMaterial({ map: N.TT(['Monseigneur,', '', 'J\'ai l\'honneur de', 'solliciter un emploi', '...'], { w: 512, h: 700, size: 44, bg: '#f2ead4', fg: '#2a2a40' }), gradientMap: GRAD }), [-60, 0, 0], [-Math.PI / 2, 0, 0], g); U.letter.userData.noToon = true;
  return g; }
// ======================= CHAMBER OF PEERS =======================
export function peersSet() { const g = L.addSet('peers', ...Z.POS.peers); g.userData.name = 'peers';
  g.add(Z.interior(30, 24, 11, { wall: 0xd8c8a0, panel: 0x6a2a1a, floor: 0x6a4a2a, cornice: 0xd8b860 }));
  for (let i = 0; i < 9; i++) mesh(new THREE.CylinderGeometry(.45, .5, 11, 14), mat(0xece4d0, .7), [-14 + i * 3.5, 5.5, -11.4], [0, 0, 0], g);
  for (const x of [-9, 9]) mesh(new THREE.BoxGeometry(5, 9, .1), mat(0x7a1a1a, .9), [x, 5.5, -11.7], [0, 0, 0], g);
  const dais = new THREE.Group(); mesh(new THREE.BoxGeometry(8, 1.2, 3), mat(0x5a3218, .7), [0, .6, 0], [0, 0, 0], dais); mesh(new THREE.BoxGeometry(5, 1.1, .8), mat(0x4a2410, .7), [0, 1.75, .9], [0, 0, 0], dais); mesh(new THREE.BoxGeometry(5.2, .1, 1.0), mat(0x2a4a2a, .8), [0, 2.32, .9], [0, 0, 0], dais); add(g, dais, 0, 0, -8.5);
  U.presid = add(g, S({ u: 'peer', seed: 1300, old: true }), 0, 1.2, -9.4, face([0, 1])); add(g, N.chairN(0x7a1a14), 0, 1.2, -9.5, -Math.PI / 2);
  const C = [0, -6]; U.peerMen = []; const r = rng(4);
  for (let row = 0; row < 3; row++) { const R = 6 + row * 2.2, y = row * .45; for (let k = 0; k < 15; k++) { const a = .25 + k / 14 * (Math.PI - .5); const x = C[0] + Math.cos(a) * R, z = C[1] + Math.sin(a) * R; mesh(new THREE.BoxGeometry(1.2, .45 + y, .5), mat(0x5a3218, .8), [x, (.45 + y) / 2, z], [0, -a + Math.PI / 2, 0], g); mesh(new THREE.BoxGeometry(1.2, .8, .1), mat(0x7a1a1a, .8), [x + Math.cos(a) * .35, .4 + y + .4, z + Math.sin(a) * .35], [0, -a + Math.PI / 2, 0], g);
      if (r() < .8) { const m = S({ u: r() < .3 ? 'marshal' : 'peer', seed: 1310 + row * 20 + k, old: r() < .5, kit: { hat: 'none' } }); at(m, x + Math.cos(a) * .05, y, z + Math.sin(a) * .05, face([-Math.cos(a), -Math.sin(a)])); g.add(m); m.userData.seatY = y; U.peerMen.push(m); } } }
  U.bar = mesh(new THREE.BoxGeometry(1.6, 1.0, .12), mat(0x4a2410, .7), [0, .5, -5.0], [0, 0, 0], g);
  U.neyT = add(g, S({ u: 'ney', seed: 77, hairC: 0xa85a2a, noMustache: true, beard: 0 }), 0, 0, -4.4, face([0, -1]));
  U.guardsT = [-1, 1].map(s => add(g, S({ u: 'royal', seed: 1400 + s, musket: true, whiteCockade: true }), s * 1.6, 0, -3.8, face([0, -1])));
  U.chand = [-6, 6].map(x => add(g, P.chandelier(), x, 10.9, -2));
  return g; }
// ======================= EXECUTION WALL =======================
export function execSet() { const g = L.addSet('exec', ...Z.POS.exec); g.userData.name = 'exec';
  Z.flatGround(g, 0x9a9488, 300); mesh(new THREE.BoxGeometry(80, 3.4, .7), L.pbr('grey_plaster_02', [12, 1], { color: 0xb8b0a0 }), [0, 1.7, -6], [0, 0, 0], g); mesh(new THREE.BoxGeometry(80.4, .25, 1.0), mat(0x8a8478, .9), [0, 3.5, -6], [0, 0, 0], g);
  Z.trees(g, 40, -60, 60, -40, -9, 41, { bare: true, h: 12, trunk: 0x2a2624 }); Z.trees(g, 20, -80, 80, 40, 120, 42, { bare: true, h: 12, trunk: 0x2a2624 });
  U.neyE = add(g, S({ u: 'ney', seed: 77, hairC: 0xa85a2a, noMustache: true, kit: { hat: 'none' } }), 0, 0, -4.6, face([0, 1]));
  U.squad = [...Array(12)].map((_, i) => add(g, S({ u: 'royal', seed: 1500 + i, musket: true, whiteCockade: true, kit: { coat: 0x1e3060 } }), -4.4 + (i % 6) * 1.0 + (i >= 6 ? .5 : 0), 0, 5.2 + (i >= 6 ? 1.0 : 0), face([0, -1])));
  U.eOff = add(g, S({ u: 'officer', seed: 1520, whiteCockade: true }), 5.6, 0, 4.0, face([-.6, -1]));
  U.eCoach = add(g, N.carriage({ col: 0x1a1a1e }), -16, 0, 8, .4); U.eCoachH = [0, 1].map(i => add(g, N.horse({ col: 0x2a2420, saddle: false, harness: true }), -16 + Math.cos(.4) * 4.2 - Math.sin(.4) * (i - .5) * .9, 0, 8 - Math.sin(.4) * 4.2 - Math.cos(.4) * (i - .5) * .9, .4));
  U.onlook = [0, 1, 2].map(i => add(g, S({ u: ['civil', 'civil2', 'worker'][i], seed: 1530 + i }), -9 - i * 1.2, 0, 2 + i * .8, face([1, -.4])));
  U.eSmoke = [...Array(12)].map(() => fx(puff(8)));
  U.birds = [...Array(9)].map(() => { const b = new THREE.Group(); for (const s of [-1, 1]) mesh(new THREE.BoxGeometry(.25, .02, .1), mat(0x141414, .8), [0, 0, s * .12], [s * .4, 0, 0], b); mesh(new THREE.SphereGeometry(.06, 6, 4), mat(0x141414, .8), [0, 0, 0], [0, 0, 0], b); g.add(b); return b; });
  U.hatE = mesh(new THREE.CylinderGeometry(.11, .105, .2, 16), mat(0x121212, .6), [-60, 0, 0], [0, 0, 0], g);
  return g; }
// ======================= LOIRE CAMP =======================
export function loireSet() { const g = L.addSet('loire', ...Z.POS.loire); g.userData.name = 'loire';
  U.lGround = Z.flatGround(g, 0xa8b070, 300); const river = mesh(new THREE.PlaneGeometry(2000, 70), toon(0x5a7a8a), [0, .06, 75], [-Math.PI / 2, 0, 0], g); river.userData.noToon = true; river.receiveShadow = true;
  for (const z of [39.5, 110.5]) { const b = mesh(new THREE.PlaneGeometry(2000, 3), toon(0xc8b890), [0, .07, z], [-Math.PI / 2, 0, 0], g); b.userData.noToon = true; }
  Z.trees(g, 90, -500, 500, 115, 220, 51, { h: 12 }); for (let x = -400; x < 400; x += 14) { const t = Z.tree({ poplar: true, h: 15, seed: x }); t.position.set(x, 0, 120); g.add(t); }
  // stone bridge
  const br = new THREE.Group(); for (let i = 0; i < 6; i++) { const z = 42 + i * 12.5; mesh(new THREE.BoxGeometry(8, 6, 3), mat(0xc8bca0, .9), [0, 3, z + 6], [0, 0, 0], br); } mesh(new THREE.BoxGeometry(8, 1.2, 76), mat(0xd0c4a8, .9), [0, 6.6, 75], [0, 0, 0], br); for (const x of [-3.8, 3.8]) mesh(new THREE.BoxGeometry(.4, 1, 76), mat(0xd8ccb0, .9), [x, 7.7, 75], [0, 0, 0], br); add(g, br, -120, 0, 0);
  // tents (near detailed, far instanced)
  U.tents = []; for (let i = 0; i < 24; i++) { const x = -60 + (i % 8) * 14, z = -36 + Math.floor(i / 8) * 14; U.tents.push(add(g, N.tent(), x, 0, z, Math.PI / 2)); }
  { const n = 900, r = rng(5), sh = new THREE.Shape(); sh.moveTo(-1.3, 0); sh.lineTo(0, 1.8); sh.lineTo(1.3, 0); const geo = new THREE.ExtrudeGeometry(sh, { depth: 3, bevelEnabled: false }); geo.translate(0, 0, -1.5); const im = new THREE.InstancedMesh(geo, toon(0xe0d6bc), n), M4 = new THREE.Matrix4(); let k = 0;
    for (let i = 0; i < n; i++) { const x = -700 + r() * 1400, z = -420 + r() * 360; if (Math.abs(x) < 80 && z > -60) { M4.makeTranslation(0, -60, 0); } else M4.compose(V3(x, 0, z), new THREE.Quaternion().setFromAxisAngle(V3(0, 1, 0), Math.PI / 2 + (r() - .5) * .2), V3(1, 1, 1)); im.setMatrixAt(k++, M4); } im.castShadow = true; im.userData.noToon = true; g.add(im); }
  U.fires = [[-25, -15], [3, -29], [17, -15], [-11, -1], [31, -29], [-39, -1]].map(([x, z]) => add(g, N.campfire(), x, 0, z)); U.potL = add(g, N.pot(), 3, 0, -29);
  U.stacks = [[-20, -14], [-6, -14], [8, -14], [22, -14], [36, -14]].map(([x, z]) => add(g, N.musketStack(4), x, 0, z));
  U.lBlocks = [[-60, -120], [0, -120], [60, -120], [-30, -170], [30, -170], [120, -140]].map(([x, z], i) => { const b = block(6, 16, { kind: i % 3 === 2 ? 'capote' : 'french', seed: 80 + i }); b.position.set(x, 0, z); g.add(b); return b; });
  U.lMen = [...Array(24)].map((_, i) => { const u = ['line', 'capote', 'fusilier', 'line', 'guard', 'capote'][i % 6]; return add(g, S({ u, seed: 1600 + i, musket: i % 4 !== 3 }), 0, -60, 0); });
  U.lOff = [0, 1].map(i => add(g, S({ u: 'officer', seed: 1650 + i }), 0, -60, 0));
  U.lEagleF = L.flag(1.3, 1.0, N.TRI, { vertical: true }); U.lEagle = N.pole(2.8, U.lEagleF, { eagle: true }); g.add(U.lEagle);
  U.lDrum = add(g, S({ u: 'line', seed: 1660 }), 0, -60, 0); { const d = drum(); d.position.set(.18, -.12, .14); d.rotation.set(.3, 0, .15); U.lDrum.userData.rig.spine.add(d); }
  U.lCourier = N.horse({ col: 0x3a2a1e, cloth: 0x22386e }); U.lCourierR = S({ u: 'officer', seed: 1670, kit: { hat: 'shako' } }); N.mount(U.lCourier, U.lCourierR); g.add(U.lCourier);
  U.regTable = add(g, N.table(2.4, 1.0), 30, 0, 22); U.regLedger = add(g, N.ledger(18, { filled: 9 }), 30, .795, 22); U.regChairs = [29.4, 30.6].map(x => add(g, N.chairN(), x, 0, 21.2, -Math.PI / 2));
  U.clerks = [29.4, 30.6].map((x, i) => add(g, S({ u: 'officer', seed: 1680 + i, whiteCockade: true }), x, 0, 21.2, face([0, 1])));
  U.awning = new THREE.Group(); for (const [x, z] of [[-2, -1.5], [2, -1.5], [-2, 1.5], [2, 1.5]]) mesh(new THREE.CylinderGeometry(.05, .05, 2.8, 6), mat(0x5a4028, .8), [x, 1.4, z], [0, 0, 0], U.awning); const aw = mesh(new THREE.BoxGeometry(4.4, .06, 3.4), mat(0xd8ceb0, .95), [0, 2.82, 0], [0, 0, .04], U.awning); add(g, U.awning, 30, 0, 22);
  U.pile = add(g, N.musketStack(6), 33.5, 0, 23.5);
  U.lHorses = [0, 1, 2].map(i => add(g, N.horse({ col: [0x5a3a24, 0x3a2a1e, 0x6a4a2a][i], cloth: 0x22386e }), -70 + i * 2.2, 0, 10, face([0, 1])));
  U.royalLine = [...Array(10)].map((_, i) => add(g, S({ u: 'royal', seed: 1700 + i, musket: true, whiteCockade: true }), 0, -60, 0)); U.lBour = N.pole(3.2, N.bourbonFlag(1.5, 1.0)); g.add(U.lBour); U.lBour.position.y = -60;
  U.lSmoke = U.fires.map(() => fx(L.smoke(V3(), { n: 14, color: 0x9a948a, wind: [1, .3], rise: 6, size: .8, grow: 3, life: 5, opacity: .45 })));
  return g; }
// ======================= VILLAGE =======================
export function villageSet() { const g = L.addSet('village', ...Z.POS.village); g.userData.name = 'village';
  U.vGround = Z.flatGround(g, 0xa8b878, 300); const lane = mesh(new THREE.PlaneGeometry(400, 5), toon(0xc0aa84, { polygonOffset: true, polygonOffsetFactor: -2 }), [0, .02, 0], [-Math.PI / 2, 0, 0], g); lane.userData.noToon = true; lane.receiveShadow = true;
  U.winV = N.toon(0x2a3038, { emissive: 0x000000 });
  U.homes = [[-30, -9, 0, 1], [-16, -10, 0, 2], [-2, -9.5, 0, 3], [14, -10, 0, 4], [28, -9, 0, 5], [-24, 10, Math.PI, 6], [-6, 10.5, Math.PI, 7], [20, 10, Math.PI, 8]].map(([x, z, ry, s]) => add(g, Z.cottage({ seed: s, winMat: U.winV }), x, 0, z, ry));
  U.church = add(g, Z.church(), 0, 0, -40); U.farmH = add(g, Z.cottage({ w: 12, d: 7, h: 4.2, seed: 11, col: 0xe0d4b8, winMat: U.winV }), 48, 0, -12, 0); U.hovel = add(g, Z.cottage({ w: 5, d: 4, h: 2.6, seed: 12, col: 0xa89a80, thatch: true, ruin: true, winMat: U.winV }), -52, 0, 12, Math.PI);
  // cemetery behind the church
  for (let i = 0; i < 18; i++) { const c = L.cross(1.1 + (i % 3) * .15, i % 4 ? 0x6a6458 : 0x4a3424); at(c, -28 + (i % 6) * 2.6, 0, -58 - Math.floor(i / 6) * 2.6, (i % 3 - 1) * .05); g.add(c); }
  mesh(new THREE.BoxGeometry(24, 1, .4), mat(0xb8ac94, .9), [-21, .5, -51], [0, 0, 0], g); U.grave = add(g, L.cross(1.2, 0x5a5a52), -23, 0, -53.5);
  // fields with furrows
  for (let i = 0; i < 30; i++) { const m = mesh(new THREE.BoxGeometry(60, .18, .5), toon(0x7a6a4a), [0, .09, 30 + i * 1.2], [0, 0, 0], g); }
  for (let i = 0; i < 5; i++) { const h = Z.hedge(30, 1.3); at(h, -100 + i * 50, 0, 24); g.add(h); }
  Z.trees(g, 60, -300, 300, 70, 260, 61, { h: 11 }); Z.trees(g, 40, -300, 300, -260, -70, 62, { h: 11 }); for (let i = 0; i < 8; i++) { const t = Z.tree({ h: 9, seed: 600 + i, wide: 1.2 }); t.position.set(-60 + i * 17, 0, -22 - (i % 2) * 4); g.add(t); }
  U.well = new THREE.Group(); mesh(new THREE.CylinderGeometry(.8, .85, .9, 16, 1, true), mat(0xb8ac94, .9, 0, { side: THREE.DoubleSide }), [0, .45, 0], [0, 0, 0], U.well); for (const x of [-.7, .7]) mesh(new THREE.BoxGeometry(.12, 2, .12), mat(0x5a4028, .9), [x, 1, 0], [0, 0, 0], U.well); mesh(new THREE.ConeGeometry(1.1, .7, 4), mat(0x8a5a3a, .9), [0, 2.3, 0], [0, Math.PI / 4, 0], U.well); add(g, U.well, 6, 0, 3);
  U.wife = add(g, S({ u: 'woman', seed: 2001 }), 0, -60, 0); U.kids = [0, 1].map(i => add(g, S({ u: 'child', seed: 2010 + i, child: true, kit: i ? { coat: 0x8a4a3a } : {} }), 0, -60, 0));
  U.vet = add(g, S({ u: 'capote', seed: 2020, kit: { hat: 'none', belts: undefined }, noMustache: false }), 0, -60, 0); U.vPack = new THREE.Group(); mesh(new THREE.BoxGeometry(.13, .3, .3), mat(0x7a5a3a, .9), [0, 0, 0], [0, 0, 0], U.vPack); U.vPack.position.set(-.22, .28, 0); U.vet.userData.rig.spine.add(U.vPack);
  U.farmer = add(g, S({ u: 'worker', seed: 2030, noMustache: false }), 0, -60, 0); U.plough = new THREE.Group(); mesh(new THREE.BoxGeometry(1.8, .08, .08), mat(0x5a4028, .9), [0, .7, 0], [0, 0, .35], U.plough); mesh(new THREE.BoxGeometry(.5, .2, .1), mat(0x3a3a3a, .5, .6), [.8, .15, 0], [0, 0, -.4], U.plough); for (const z of [-.25, .25]) mesh(new THREE.BoxGeometry(.06, .06, .7), mat(0x5a4028, .9), [-.75, 1.0, z * 0], [0, 0, 0], U.plough); add(g, U.plough, 0, -60, 0);
  U.vHorse = add(g, N.horse({ col: 0x7a5a3a, saddle: false, harness: true }), 0, -60, 0);
  U.oneArm = add(g, S({ u: 'worker', seed: 2040, kit: { hat: 'none', coat: 0x4a5a6a }, noMustache: false }), 0, -60, 0); U.oneArm.userData.rig.arms[0].el.visible = false;
  U.block = add(g, (() => { const b = new THREE.Group(); mesh(new THREE.CylinderGeometry(.35, .38, .6, 12), mat(0x7a5a3a, .9), [0, .3, 0], [0, 0, 0], b); for (let i = 0; i < 10; i++) mesh(new THREE.CylinderGeometry(.12, .12, .5, 6), mat(0x8a6a4a, .9), [1.2 + (i % 4) * .26, .12 + Math.floor(i / 4) * .22, -.4], [Math.PI / 2, 0, 0], b); return b; })(), -60, 0, 0);
  U.axe = new THREE.Group(); mesh(new THREE.CylinderGeometry(.018, .02, .75, 6), mat(0x8a6a4a, .8), [0, -.3, 0], [0, 0, 0], U.axe); mesh(new THREE.BoxGeometry(.04, .14, .14), mat(0x4a4a4e, .4, .7), [0, -.62, .06], [0, 0, 0], U.axe); inHand(U.oneArm, U.axe, 1, [0, -.32, 0], [0, 0, 0]);
  U.richFam = [...Array(5)].map((_, i) => add(g, S({ u: ['worker', 'woman', 'child', 'child', 'civil'][i], seed: 2050 + i, child: i === 2 || i === 3, old: i === 4 }), 0, -60, 0)); U.vTable = add(g, N.table(2.4, 1.0), -60, 0, 0); U.benches = [0, 1].map(() => add(g, Z.bench(2.4), -60, 0, 0));
  U.poor = add(g, S({ u: 'demi', seed: 2060, worn: true, kit: { hat: 'none' } }), 0, -60, 0);
  U.coins = new THREE.Group(); for (let i = 0; i < 3; i++) mesh(new THREE.CylinderGeometry(.014, .014, .003, 10), mat(0xc8c8c0, .3, .9), [i * .02, i * .003, 0], [0, 0, 0], U.coins);
  U.old = add(g, N.soldier({ u: 'veteran', seed: 2070, old: true, noMustache: false, medal: true }), 0, -60, 0);
  U.vSmoke = U.homes.slice(0, 3).map(() => fx(L.smoke(V3(), { n: 10, color: 0xb0a8a0, wind: [.8, .2], rise: 5, size: .7, grow: 2.5, life: 5, opacity: .4 })));
  U.cot = new THREE.Group(); g.add(U.cot); U.cot.position.set(0, -60, 0); // cottage interior with shako on the wall
  { const ci = Z.interior(6, 5, 3, { wall: 0xd8ccb0, panel: 0x6a4a2a, floor: 0x6a5038 }); U.cot.add(ci); const w = Z.windowLit(1.0, 1.2, 0xf0e8d8); at(w, -2.9, 1.7, 0, Math.PI / 2); U.cot.add(w);
    U.wallShako = new THREE.Group(); const hm = mat(0x1a1a1a, .6); mesh(new THREE.CylinderGeometry(.128, .114, .19, 20), hm, [0, 0, 0], [0, 0, 0], U.wallShako); mesh(new THREE.BoxGeometry(.01, .08, .07), mat(0xb8943a, .4, .7), [.126, 0, 0], [0, 0, .03], U.wallShako); mesh(new THREE.SphereGeometry(.03, 8, 6), mat(0xa82018, .8), [.11, .13, 0], [0, 0, 0], U.wallShako); U.wallShako.rotation.y = -Math.PI / 2; U.wallShako.position.set(0, 2.0, -2.35); U.cot.add(U.wallShako);
    mesh(new THREE.CylinderGeometry(.015, .015, .14, 6), mat(0x3a3a3a, .5, .5), [0, 2.17, -2.43], [Math.PI / 2, 0, 0], U.cot);
    const ms = N.musket(false); ms.position.set(0, 1.6, -2.38); U.cot.add(ms); const fp = new THREE.Group(); mesh(new THREE.BoxGeometry(1.6, 1.2, .5), mat(0xb8ac94, .9), [0, .6, 0], [0, 0, 0], fp); mesh(new THREE.BoxGeometry(.9, .7, .3), mat(0x14100c, 1), [0, .35, .12], [0, 0, 0], fp); const cf = L.fire(6, .35); cf.position.set(0, .05, .15); fp.add(cf); U.cotFire = cf; at(fp, 2.7, 0, 0, -Math.PI / 2); U.cot.add(fp);
    U.cotChair = N.chairN(); at(U.cotChair, 1.2, 0, .8, Math.PI * .8); U.cot.add(U.cotChair); U.cotTable = N.table(1.2, .8); at(U.cotTable, -.8, 0, .6); U.cot.add(U.cotTable); }
  return g; }
// ======================= CAFE =======================
export function cafeSet() { const g = L.addSet('cafe', ...Z.POS.cafe); g.userData.name = 'cafe';
  g.add(Z.interior(12, 9, 3.8, { wall: 0xb89a6a, panel: 0x4a2a16, floor: 0x5a3a22, ceil: 0x6a5038, cornice: 0x8a6a3a }));
  for (let i = 0; i < 6; i++) mesh(new THREE.BoxGeometry(.25, .25, 9), mat(0x3a2416, .8), [-5 + i * 2, 3.65, 0], [0, 0, 0], g);
  const bar = new THREE.Group(); mesh(new THREE.BoxGeometry(4, 1.1, .7), mat(0x4a2a16, .7), [0, .55, 0], [0, 0, 0], bar); mesh(new THREE.BoxGeometry(4.2, .06, .8), mat(0x6a4a2a, .5), [0, 1.13, 0], [0, 0, 0], bar); add(g, bar, 3, 0, -3);
  const shelf = new THREE.Group(); for (const y of [1.6, 2.2]) { mesh(new THREE.BoxGeometry(3.6, .05, .3), mat(0x4a2a16, .7), [0, y, 0], [0, 0, 0], shelf); for (let i = 0; i < 9; i++) mesh(new THREE.CylinderGeometry(.04, .045, .28, 8), mat([0x2a4a2a, 0x5a1a14, 0x3a2a14][i % 3], .2, .3), [-1.6 + i * .4, y + .16, 0], [0, 0, 0], shelf); } add(g, shelf, 3, 0, -4.3);
  for (const x of [-4.5, -1.5]) add(g, Z.windowLit(1.4, 1.8, 0xe8e0c8), x, 1.9, 4.38, Math.PI);
  U.napPrint = add(g, Z.painting(.7, .9, Z.portraitDraw('#6a7a6a', '#3a2e22', true)), -5.88, 2.2, -1.5, Math.PI / 2);
  U.tables = [[-3.6, -1.6], [-.5, 1.4], [-3.4, 2.2], [1.2, -1.2]].map(([x, z]) => add(g, N.table(1.2, .8, 0x4a2a14), x, 0, z));
  U.glasses = []; U.tables.forEach(t => { for (let i = 0; i < 3; i++) { const gl = mesh(new THREE.CylinderGeometry(.035, .03, .1, 10), mat(0xc8d8c8, .1, .2, { transparent: true, opacity: .7 }), [t.position.x - .3 + i * .3, .84, t.position.z + (i % 2 - .5) * .3], [0, 0, 0], g); U.glasses.push(gl); } add(g, Z.candle(), t.position.x, .79, t.position.z); });
  U.demis = [...Array(9)].map((_, i) => { const m = S({ u: 'demi', seed: 2100 + i, worn: true, noMustache: i % 3 === 0, old: false, kit: i % 2 ? { hat: 'none' } : {} }); g.add(m); return m; });
  U.cStools = [...Array(9)].map(() => add(g, N.stool(), 0, -60, 0));
  U.spyC = add(g, S({ u: 'civil2', seed: 2140, kit: { coat: 0x1a1a1a } }), 4.6, 0, 1.5, face([-1, 0]));
  U.paper = mesh(new THREE.PlaneGeometry(.4, .5), new THREE.MeshToonMaterial({ map: N.TT(['LE MONITEUR', '', '— — — —', '— — — —'], { w: 512, h: 640, size: 52, bg: '#efe6d0', fg: '#2a1a10' }), gradientMap: GRAD, side: THREE.DoubleSide }), [0, 0, 0], [0, 0, 0]); U.paper.userData.noToon = true; inHand(U.spyC, U.paper, 1, [.12, -.35, -.1], [0, Math.PI / 2, 0]);
  U.door = add(g, (() => { const d = new THREE.Group(); mesh(new THREE.BoxGeometry(1.1, 2.2, .08), mat(0x3a2414, .8), [.55, 1.1, 0], [0, 0, 0], d); return d; })(), -1, 0, -4.4);
  U.cafeOff = add(g, S({ u: 'officer', seed: 2150, worn: true, kit: { coat: 0x2a3456, epa: undefined, hat: 'none' } }), 0, -60, 0);
  U.cockadeW = mesh(new THREE.CylinderGeometry(.04, .04, .01, 14), mat(0xf6f6f0, .6), [-60, 0, 0], [0, 0, 0], g);
  U.proclam = mesh(new THREE.PlaneGeometry(.3, .4), new THREE.MeshToonMaterial({ map: N.TT(['DE PAR LE ROI', '', 'ORDONNANCE', '— — —'], { w: 512, h: 680, size: 50, bg: '#f2ecda', fg: '#2a1a10' }), gradientMap: GRAD, side: THREE.DoubleSide }), [0, 0, 0], [0, 0, 0]); U.proclam.userData.noToon = true;
  return g; }
// ======================= SEA & HARBOUR =======================
export function seaSet() { const g = L.addSet('sea', ...Z.POS.sea); g.userData.name = 'sea';
  U.seaM = Z.sea(g, 0x2e5068, 4000); U.brig = add(g, N.brig({ flag: N.triFlag(2.4, 1.6) }), 0, 0, 0); U.brig.position.y = .3;
  U.frig = add(g, N.brig({ hull: 0x141414, stripe: 0xe8e4dc, flag: N.triFlag(3, 2) }), -60, .3, 300); U.frig.scale.setScalar(1.3);
  // harbour quay
  U.quay = new THREE.Group(); g.add(U.quay); U.quay.position.set(-400, 0, 0);
  mesh(new THREE.BoxGeometry(200, 3, 40), L.pbr('gravel', [20, 4], { color: 0xb8b0a0 }), [0, 1.0, -26], [0, 0, 0], U.quay); mesh(new THREE.BoxGeometry(200, 2.4, .8), mat(0x9a9488, .9), [0, .6, -5.8], [0, 0, 0], U.quay);
  for (let i = 0; i < 10; i++) mesh(new THREE.CylinderGeometry(.2, .25, .6, 10), mat(0x2a2a2a, .5, .5), [-60 + i * 12, 2.8, -7], [0, 0, 0], U.quay);
  for (let i = 0; i < 8; i++) { const h = Z.townhouse(12, 4, 10, { col: [0xd8ccb0, 0xc8bca0, 0xe0d4bc][i % 3] }); at(h, -50 + i * 12.2, 2.5, -38); U.quay.add(h); }
  for (let i = 0; i < 6; i++) { const b = mesh(new THREE.CylinderGeometry(.35, .3, .9, 12), mat(0x7a5a3a, .8), [-20 + i * 1.1, 2.95, -10 - (i % 2)], [0, 0, 0], U.quay); } for (let i = 0; i < 5; i++) mesh(new THREE.BoxGeometry(.8, .7, .8), mat(0x8a6a4a, .8), [-8 + i * .9, 2.85, -12], [0, i, 0], U.quay);
  U.docked = add(U.quay, N.brig({ flag: N.triFlag(2.4, 1.6) }), 0, .3, 2.5);
  U.exiles = [...Array(5)].map((_, i) => { const m = S({ u: i === 0 ? 'demi' : ['civil', 'woman', 'civil2', 'demi'][i % 4], seed: 2200 + i }); U.quay.add(m); m.position.y = 2.5; return m; });
  U.portFolk = [...Array(6)].map((_, i) => { const m = S({ u: ['worker', 'civil', 'worker', 'woman2', 'civil2', 'worker'][i], seed: 2220 + i }); U.quay.add(m); m.position.y = 2.5; return m; });
  U.lalle = S({ u: 'officer', seed: 2250, kit: { hat: 'bicorne', coat: 0x22386e }, noMustache: false }); U.brig.add(U.lalle); U.deckMen = [0, 1, 2].map(i => { const m = S({ u: ['worker', 'demi', 'capote'][i], seed: 2260 + i }); U.brig.add(m); return m; });
  U.trunkS = Z.trunk(); U.quay.add(U.trunkS); U.trunkS.position.set(3, 2.5, -9);
  U.gulls = [...Array(7)].map(() => { const b = new THREE.Group(); for (const s of [-1, 1]) mesh(new THREE.BoxGeometry(.5, .03, .18), mat(0xf0f0ea, .8), [0, 0, s * .25], [s * .3, 0, 0], b); mesh(new THREE.SphereGeometry(.1, 6, 4), mat(0xf0f0ea, .8), [0, 0, 0], [0, 0, 0], b); g.add(b); return b; });
  U.coast = new THREE.Group(); g.add(U.coast); mesh(new THREE.BoxGeometry(3000, 40, 300), toon(0x6a7a5a), [0, 0, -900], [0, 0, 0], U.coast); for (let i = 0; i < 20; i++) mesh(new THREE.ConeGeometry(60 + i % 4 * 20, 60, 8), toon(0x5a6a4a), [-1400 + i * 150, 20, -820], [0, 0, 0], U.coast);
  return g; }
// ======================= TEXAS =======================
export function texasSet() { const g = L.addSet('texas', ...Z.POS.texas); g.userData.name = 'texas';
  U.tGround = Z.flatGround(g, 0xc0c07a, 300); const river = mesh(new THREE.PlaneGeometry(2000, 26), toon(0x5a7a6a), [0, .06, 48], [-Math.PI / 2, 0, 0], g); river.userData.noToon = true; for (const z of [34.5, 61.5]) { const b = mesh(new THREE.PlaneGeometry(2000, 3), toon(0x9a8a60), [0, .07, z], [-Math.PI / 2, 0, 0], g); b.userData.noToon = true; }
  Z.trees(g, 50, -400, 400, 64, 200, 71, { h: 13, wide: 1.6, moss: true, leaf: 0x4a6a3a }); Z.trees(g, 60, -400, 400, -300, -60, 72, { pine: true, h: 18, leaf: 0x3a5a3a }); Z.trees(g, 12, -160, 160, 10, 30, 73, { h: 11, wide: 1.8, moss: true, leaf: 0x4a6a3a }, (x, z) => Math.abs(x) < 75);
  for (let i = 0; i < 300; i++) { const r = rng(i + 3); const x = (r() - .5) * 300, z = -50 + r() * 82; if (Math.abs(x) < 22 && z > -30 && z < 12) continue; const m = mesh(new THREE.ConeGeometry(.25, .6 + r() * .4, 4), toon(0xa8a860), [x, .3, z], [0, r(), 0], g); m.castShadow = false; }
  U.fort = add(g, Z.palisade(36, 28), 0, 0, -10); U.fortFlagF = N.triFlag(1.8, 1.2); U.fortFlag = N.pole(9, U.fortFlagF); add(g, U.fortFlag, 0, 0, -10);
  U.cabins = [[-9, -18, 0], [8, -18, 0], [-10, -2, Math.PI], [9, -2, Math.PI]].map(([x, z, ry], i) => add(g, Z.cabin({ col: [0x7a5a3a, 0x6a4a2a][i % 2] }), x, 0, z, ry));
  U.newCabin = add(g, Z.cabin({ unfinished: true }), 34, 0, 6, .3); U.logs = new THREE.Group(); for (let i = 0; i < 9; i++) mesh(new THREE.CylinderGeometry(.17, .17, 5, 8), mat(0x7a5a3a, .9), [0, .17 + Math.floor(i / 4) * .3, (i % 4) * .36], [0, 0, Math.PI / 2], U.logs); add(g, U.logs, 30, 0, 12);
  U.stumps = [...Array(8)].map((_, i) => add(g, (() => { const s = new THREE.Group(); mesh(new THREE.CylinderGeometry(.3, .35, .4, 10), mat(0x6a5038, .9), [0, .2, 0], [0, 0, 0], s); return s; })(), 40 + (i % 4) * 4, 0, -6 + Math.floor(i / 4) * 6));
  U.settlers = [...Array(16)].map((_, i) => { const u = ['settler', 'capote', 'officer', 'settler', 'line', 'demi', 'settler', 'fusilier'][i % 8]; return add(g, S({ u, seed: 2300 + i, worn: true, musket: i % 3 === 0, kit: u === 'settler' ? {} : { pack: false } }), 0, -60, 0); });
  U.tAxes = [0, 3, 6].map(i => { const a = new THREE.Group(); mesh(new THREE.CylinderGeometry(.018, .02, .8, 6), mat(0x8a6a4a, .8), [0, -.3, 0], [0, 0, 0], a); mesh(new THREE.BoxGeometry(.04, .14, .16), mat(0x4a4a4e, .4, .7), [0, -.66, .07], [0, 0, 0], a); inHand(U.settlers[i], a, 1, [0, -.32, 0]); return a; });
  U.spanR = [0, 1, 2, 3, 4, 5].map(i => { const h = N.horse({ col: [0x5a3a24, 0x7a5a3a, 0x3a2a1e][i % 3], cloth: 0xb8241c }); const rd = S({ u: 'spanish', seed: 2400 + i, noMustache: false }); N.mount(h, rd); g.add(h); h.position.y = -60; h.userData.rd = rd; return h; });
  U.spanF = [...Array(10)].map((_, i) => add(g, S({ u: 'spanish', seed: 2420 + i, musket: true }), 0, -60, 0)); U.spFlag = N.pole(3.4, L.flag(1.5, 1.0, ['#f4f2ea'], { draw: N.spainDraw })); g.add(U.spFlag); U.spFlag.position.y = -60;
  U.spOff = add(g, S({ u: 'spanish', seed: 2440, kit: { hat: 'bicorne', coat: 0x2a3a6a, epa: 0xd8b04a, boots: true } }), 0, -60, 0); U.scope = new THREE.Group(); mesh(new THREE.CylinderGeometry(.02, .025, .4, 8), mat(0xb8943a, .3, .8), [0, 0, 0], [0, 0, Math.PI / 2], U.scope); inHand(U.spOff, U.scope, 1, [.1, -.32, 0], [0, 0, 0]);
  U.ridge = new THREE.Group(); mesh(new THREE.SphereGeometry(30, 24, 12, 0, Math.PI * 2, 0, Math.PI / 2), toon(0xa8a868), [0, -22, 0], [0, 0, 0], U.ridge); add(g, U.ridge, -150, 0, -120); // ridge top at y=8
  U.tSmoke = fx(L.smoke(V3(), { n: 12, color: 0xb0a898, wind: [.6, .2], rise: 6, size: .8, grow: 2.5, life: 5, opacity: .4 }));
  U.tFire = add(g, N.campfire(), 4, 0, -10);
  U.tBundles = [...Array(5)].map(() => { const b = new THREE.Group(); mesh(new THREE.BoxGeometry(.3, .22, .45), mat(0xb8a880, .95), [0, 0, 0], [0, 0, 0], b); return b; });
  U.sickBed = add(g, Z.bed(), -60, 0, 0);
  return g; }
// ======================= INVALIDES =======================
export function invalidesSet() { const g = L.addSet('invalides', ...Z.POS.invalides); g.userData.name = 'invalides';
  U.iGround = Z.flatGround(g, 0xc8bca0, 300, 'gravel'); U.winI = N.toon(0x2a3440, { emissive: 0x000000 });
  U.lawns = []; for (const x of [-30, 30]) for (let k = 0; k < 4; k++) { const l = mesh(new THREE.PlaneGeometry(40, 50), toon(0x7a9a52, { polygonOffset: true, polygonOffsetFactor: -2 }), [x, .03, 0 + k * 56], [-Math.PI / 2, 0, 0], g); l.userData.noToon = true; l.receiveShadow = true; U.lawns.push(l); }
  U.inv = add(g, Z.invalides({ winMat: U.winI }), 0, 0, -70);
  // moat & battery
  const moat = mesh(new THREE.BoxGeometry(200, 1.2, 1.0), mat(0xc8bc9c, .9), [0, .6, -48], [0, 0, 0], g); for (let i = 0; i < 12; i++) { if (Math.abs(-55 + i * 10) < 8) continue; const c = N.cannon({ wood: 0x3a4a3a }); at(c, -55 + i * 10, 1.2, -50, Math.PI / 2); g.add(c); }
  for (const s of [-1, 1]) for (let k = 0; k < 14; k++) { const t = Z.tree({ h: 11, seed: 800 + k + s * 50, wide: 1.1 }); t.position.set(s * 56, 0, -20 + k * 16); g.add(t); }
  U.pens = [...Array(14)].map((_, i) => { const m = S({ u: 'invalide', seed: 2500 + i, old: i % 3 !== 0, noMustache: i % 4 === 0 }); add(g, m, 0, -60, 0); if (i % 3 === 0) { const c = i % 2 ? N.crutch() : N.cane(); inHand(m, c, 1, [0, -.3, 0]); m.userData.stick = c; } return m; });
  U.pegLeg = U.pens[1]; U.pegLeg.userData.rig.legs[1].knee.children.forEach(c => c.visible = false); mesh(new THREE.CylinderGeometry(.03, .02, .45, 8), mat(0x6a4a2a, .8), [0, -.23, 0], [0, 0, 0], U.pegLeg.userData.rig.legs[1].knee);
  // 1840 ceremony
  U.chariot = add(g, N.chariot(), 0, -60, 0); U.chH = [...Array(8)].map((_, i) => add(g, N.horse({ col: 0x141210, saddle: false, harness: true, plume: 0x4a1a5a }), 0, -60, 0));
  U.liners = [...Array(16)].map((_, i) => add(g, S({ u: 'line', seed: 2600 + i, musket: true, kit: { coat: 0x22386e } }), 0, -60, 0));
  U.oldGuard = [...Array(6)].map((_, i) => add(g, S({ u: 'guard', seed: 2650 + i, old: true, noMustache: false, kit: { pack: false } }), 0, -60, 0));
  U.iCrowd = [...Array(24)].map((_, i) => add(g, S({ u: ['civil', 'civil2', 'woman', 'worker', 'woman2'][i % 5], seed: 2700 + i }), 0, -60, 0)); U.iCBlocks = [0, 1].map(i => { const b = block(6, 50, { kind: 'civil', seed: 90 + i, musket: false, jitter: .4 }); g.add(b); return b; });
  U.iFlags = [...Array(10)].map((_, i) => add(g, N.pole(8, N.triFlag(2.2, 1.5)), 0, -60, 0));
  U.iSnow = L.snowfall(7000, [90, 40, 90]); g.add(U.iSnow);
  // ward / refectory interior (closed room far behind)
  U.ward = new THREE.Group(); U.ward.position.set(0, 0, 400); g.add(U.ward); U.ward.add(Z.interior(32, 10, 6, { wall: 0xe0d8c4, panel: 0x6a5a3a, floor: 0x8a7a5a, cornice: 0xd8ccb0 }));
  for (let i = 0; i < 8; i++) { const b = Z.bed(); at(b, -14 + i * 2.2, 0, -3.8, -Math.PI / 2); U.ward.add(b); } for (let i = 0; i < 6; i++) { const w = Z.windowLit(1.2, 2.4, 0xe8eef0); at(w, -13 + i * 5, 3.2, -4.88); U.ward.add(w); }
  U.refT = [0, 1].map(k => { const t = N.table(8, 1.1, 0x5a3a20); at(t, 6, 0, -1 + k * 3); U.ward.add(t); return t; }); U.refB = [0, 1, 2, 3].map(k => { const b = Z.bench(8); at(b, 6, 0, -1.9 + Math.floor(k / 2) * 3 + (k % 2) * 1.8); U.ward.add(b); return b; });
  U.diners = [...Array(10)].map((_, i) => { const m = S({ u: 'invalide', seed: 2800 + i, old: i % 2 === 0, kit: { hat: 'none' } }); U.ward.add(m); return m; });
  U.bedMen = [0, 1, 2].map(i => { const m = S({ u: 'invalide', seed: 2850 + i, old: true, kit: { hat: 'none' } }); U.ward.add(m); return m; });
  U.bowls = []; for (let i = 0; i < 10; i++) { const b = mesh(new THREE.CylinderGeometry(.09, .06, .06, 10), mat(0xe8e0d0, .6), [0, 0, 0], [0, 0, 0], U.ward); U.bowls.push(b); }
  return g; }
// ======================= SAINT HELENA =======================
export function islandSet() { const g = L.addSet('island', ...Z.POS.island); g.userData.name = 'island';
  U.iSea = Z.sea(g, 0x264a66, 8000); U.isle = add(g, Z.rockIsland(), 0, 0, -2200);
  U.cliff = new THREE.Group(); g.add(U.cliff); U.cliff.position.set(600, 0, 600); { const geo = new THREE.BoxGeometry(80, 40, 60, 10, 6, 8), p = geo.attributes.position; for (let i = 0; i < p.count; i++) { const y = p.getY(i); if (y < 19.9) { p.setX(i, p.getX(i) + Math.sin(i * 1.3) * 1.5); p.setZ(i, p.getZ(i) + Math.cos(i * 2.1) * 1.5); } } geo.computeVertexNormals(); const m = mesh(geo, toon(0x6a5a4a, { flatShading: true }), [0, 20, 0], [0, 0, 0], U.cliff); m.userData.noToon = true; const top = mesh(new THREE.BoxGeometry(80, .4, 60), toon(0x6a8a4a), [0, 40.2, 0], [0, 0, 0], U.cliff); top.userData.noToon = true; }
  U.napI = S({ u: 'napoleon', seed: 9, noMustache: true, height: .96 }); U.cliff.add(U.napI); U.napI.position.set(-30, 40.4, 20);
  U.longwood = new THREE.Group(); mesh(new THREE.BoxGeometry(14, 4, 7), mat(0xe8e0d0, .9), [0, 2, 0], [0, 0, 0], U.longwood); mesh(new THREE.ConeGeometry(8.5, 3, 4), mat(0x6a6a6a, .9), [0, 5.5, 0], [0, Math.PI / 4, 0], U.longwood).scale.set(1.3, 1, .7); U.cliff.add(U.longwood); U.longwood.position.set(20, 40.4, -15);
  Z.trees(U.cliff, 0, 0, 0, 0, 0, 1); for (let i = 0; i < 6; i++) { const t = Z.tree({ h: 7, seed: 900 + i, leaf: 0x4a6a3a }); t.position.set(10 + i * 4, 40.4, -24 + (i % 2) * 3); U.cliff.add(t); }
  U.isShip = add(g, N.brig({ hull: 0x2a2018, flag: L.flag(2.4, 1.6, ['#1e2f6a'], { draw: N.unionDraw }) }), 300, .3, -400, .3);
  return g; }
// ======================= STUDIO =======================
export function studioSet() { const g = L.addSet('studio', ...Z.POS.studio); g.userData.name = 'studio';
  mesh(new THREE.BoxGeometry(30, .1, 30), mat(0x1a1410, 1), [0, -.05, 0], [0, 0, 0], g); mesh(new THREE.PlaneGeometry(30, 14), mat(0x2a1e16, 1), [0, 7, -6], [0, 0, 0], g);
  U.velvet = mesh(new THREE.BoxGeometry(3.4, .05, 2.2), mat(0x4a1018, .95), [0, .8, 0], [0, 0, 0], g); add(g, N.table(3.2, 2.0, 0x3a2010), 0, 0, 0);
  U.medal = N.medal(); add(g, U.medal, 0, .9, 0); U.medal.scale.setScalar(.12);
  U.ckTri = new THREE.Group(); [[.06, 0xc8241c], [.042, 0xf2f0ea], [.022, 0x1e3a8a]].forEach(([rr, c], i) => mesh(new THREE.CylinderGeometry(rr, rr, .012, 24), mat(c, .6), [0, .006 + i * .004, 0], [0, 0, 0], U.ckTri)); add(g, U.ckTri, -.4, .825, .2);
  U.ckWhite = new THREE.Group(); mesh(new THREE.CylinderGeometry(.06, .06, .012, 24), mat(0xf6f6f0, .6), [0, .006, 0], [0, 0, 0], U.ckWhite); for (let i = 0; i < 12; i++) mesh(new THREE.BoxGeometry(.055, .014, .006), mat(0xe8e8e0, .6), [Math.cos(i / 12 * Math.PI * 2) * .03, .014, Math.sin(i / 12 * Math.PI * 2) * .03], [0, -i / 12 * Math.PI * 2, 0], U.ckWhite); add(g, U.ckWhite, .4, .825, .2);
  U.shakoT = new THREE.Group(); { const hm = mat(0x1a1a1a, .6); mesh(new THREE.CylinderGeometry(.128, .114, .19, 24), hm, [0, .095, 0], [0, 0, 0], U.shakoT); mesh(new THREE.BoxGeometry(.01, .08, .07), mat(0xb8943a, .4, .7), [.126, .1, 0], [0, 0, .03], U.shakoT); mesh(new THREE.SphereGeometry(.03, 8, 6), mat(0xa82018, .8), [.11, .22, 0], [0, 0, 0], U.shakoT); mesh(new THREE.CylinderGeometry(.115, .115, .012, 20, 1, false, 0, Math.PI), mat(0x060606, .3), [.05, .006, 0], [0, 0, -.2], U.shakoT); } add(g, U.shakoT, 0, .825, -.35, -Math.PI / 2);
  U.hands = S({ u: 'veteran', seed: 2900, old: true, noMustache: false }); add(g, U.hands, -60, 0, 0);
  U.cert = mesh(new THREE.PlaneGeometry(.42, .56), new THREE.MeshToonMaterial({ map: N.TT(['MÉDAILLE', 'DE SAINTE-HÉLÈNE', '', 'Brevet', '— — — —', '— — — —'], { w: 512, h: 680, size: 48, bg: '#f0e6c8', fg: '#2a1a10' }), gradientMap: GRAD }), [-60, 0, 0], [-Math.PI / 2, 0, 0], g); U.cert.userData.noToon = true;
  U.sCand = add(g, Z.candle(), .9, .825, -.5);
  return g; }
