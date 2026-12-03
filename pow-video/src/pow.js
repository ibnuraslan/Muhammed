// ===================== pow.js: characters and props for the Soviet POW film =====================
import * as L from './lib3.js';
import * as P from './props.js';
import * as X from './lao.js';
const { THREE, mesh, mat, rng, lerp, clamp, GRAD } = L;
const V3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
export const toon = (c, o = {}) => new THREE.MeshToonMaterial({ color: c, gradientMap: GRAD, ...o });
// text texture whose lines auto-shrink to fit 88% of the width (never overflows its sign/paper)
const MC = document.createElement('canvas').getContext('2d');
export const TT = (lines, o = {}) => { const w = o.w || 1024, h = o.h || 256; let sz = o.size || 64; MC.font = `bold ${sz}px DejaVu Serif, serif`; const mw = Math.max(...lines.map(l => MC.measureText(l).width)); if (mw > w * .88) sz = Math.floor(sz * w * .88 / mw);
  sz = Math.min(sz, h * .8 / Math.max(1, lines.length * 1.15)); return L.textTex(lines.map((l, i) => [l, sz, h / 2 + (i - (lines.length - 1) / 2) * sz * 1.15 + sz * .35]), { ...o, w, h }); };

// ---------- headgear (added to rig.head; face looks along +x) ----------
function star(head, x, y, s = .022) { const sh = new THREE.Shape(); for (let i = 0; i < 10; i++) { const a = i / 10 * Math.PI * 2 - Math.PI / 2, r = i % 2 ? s * .42 : s; i ? sh.lineTo(Math.cos(a) * r, Math.sin(a) * r) : sh.moveTo(Math.cos(a) * r, Math.sin(a) * r); }
  const m = mesh(new THREE.ShapeGeometry(sh), mat(0xc8241c, .5, 0, { side: THREE.DoubleSide }), [x, y, 0], [0, Math.PI / 2, 0], head); m.userData.noOutline = true; return m; }
export function hat(head, kind, o = {}) {
  const c = o.col;
  if (kind === 'pilotka') { // Soviet side cap: boat shape front-to-back, star on the front
    const m = mat(c ?? 0x7a7450, .9); const b = mesh(new THREE.BoxGeometry(.25, .075, .13), m, [-.005, .12, 0], [0, 0, -.12], head); b.geometry.translate(0, 0, 0);
    mesh(new THREE.BoxGeometry(.25, .04, .145), m, [-.005, .095, 0], [0, 0, -.12], head); star(head, .127, .105, .017); }
  else if (kind === 'ssh40') { // Soviet steel helmet: rounded dome, short flared rim
    const m = mat(c ?? 0x4a5638, .55, .2); mesh(new THREE.SphereGeometry(.142, 20, 12, 0, Math.PI * 2, 0, Math.PI / 2), m, [-.01, .045, 0], [0, 0, 0], head).scale.set(1.04, .95, 1);
    mesh(new THREE.CylinderGeometry(.148, .158, .03, 22, 1, true), m, [-.01, .045, 0], [0, 0, 0], head).material.side = THREE.DoubleSide; star(head, .14, .1, .02); }
  else if (kind === 'stahl') { // German steel helmet: dome + flared skirt lower at the back and sides
    const m = mat(c ?? 0x4e534a, .55, .2); mesh(new THREE.SphereGeometry(.14, 20, 12, 0, Math.PI * 2, 0, Math.PI / 2), m, [-.01, .05, 0], [0, 0, 0], head).scale.set(1.05, 1, 1);
    const sk = mesh(new THREE.CylinderGeometry(.147, .182, .08, 22, 1, true), m, [-.025, .02, 0], [0, 0, .12], head); sk.material.side = THREE.DoubleSide;
    mesh(new THREE.CylinderGeometry(.15, .16, .02, 22, 1, true, -Math.PI * .3, Math.PI * .6), m, [.0, .05, 0], [0, 0, -.05], head).material.side = THREE.DoubleSide; }
  else if (kind === 'm1') { const m = mat(c ?? 0x4e5634, .6, .15); mesh(new THREE.SphereGeometry(.15, 20, 12, 0, Math.PI * 2, 0, Math.PI / 2), m, [-.005, .035, 0], [0, 0, 0], head).scale.set(1.06, .92, 1.02);
    mesh(new THREE.TorusGeometry(.155, .012, 6, 24), m, [-.005, .035, 0], [Math.PI / 2, 0, 0], head).scale.set(1.06, 1.02, 1); }
  else if (kind === 'brodie') { const m = mat(c ?? 0x5a5a3a, .6, .15); mesh(new THREE.SphereGeometry(.12, 18, 10, 0, Math.PI * 2, 0, Math.PI / 2), m, [-.005, .075, 0], [0, 0, 0], head).scale.set(1, .8, 1);
    mesh(new THREE.CylinderGeometry(.21, .21, .012, 24), m, [-.005, .078, 0], [0, 0, 0], head); }
  else if (kind === 'peaked' || kind === 'nkvd' || kind === 'gerOff' || kind === 'general') { // peaked cap with band and visor
    const crown = kind === 'nkvd' ? 0x2a4a9a : kind === 'gerOff' ? 0x5c6258 : (c ?? 0x6e6a48), band = kind === 'gerOff' ? 0x2a3a2a : kind === 'general' || kind === 'nkvd' ? 0xa01c18 : 0x8a1a16;
    const top = mesh(new THREE.CylinderGeometry(kind === 'gerOff' ? .15 : .142, .116, .075, 24), mat(crown, .85), [-.01, .14, 0], [0, 0, kind === 'gerOff' ? .1 : .05], head);
    mesh(new THREE.CylinderGeometry(.118, .118, .035, 24), mat(band, .7), [-.005, .1, 0], [0, 0, 0], head);
    mesh(new THREE.CylinderGeometry(.11, .11, .01, 20, 1, false, 0, Math.PI), mat(0x0c0c0c, .3, .2), [.045, .086, 0], [0, 0, -.18], head);
    if (kind !== 'gerOff') star(head, .121, .104, .016); else mesh(new THREE.SphereGeometry(.012, 8, 6), mat(0xc0c0b8, .3, .8), [.12, .105, 0], [0, 0, 0], head); }
  else if (kind === 'feld') { const m = mat(c ?? 0x5e6658, .9); mesh(new THREE.BoxGeometry(.24, .08, .13), m, [-.005, .115, 0], [0, 0, -.1], head); mesh(new THREE.BoxGeometry(.1, .02, .135), m, [.1, .085, 0], [0, 0, -.25], head); }
  else if (kind === 'ushanka') { const m = mat(c ?? 0x5a4a3a, 1); mesh(new THREE.SphereGeometry(.135, 18, 10, 0, Math.PI * 2, 0, Math.PI / 2), m, [-.01, .06, 0], [0, 0, 0], head).scale.set(1.05, .95, 1.05);
    for (const s of [-1, 1]) mesh(new THREE.BoxGeometry(.13, .14, .03), m, [-.01, .0, s * .125], [0, 0, 0], head); mesh(new THREE.BoxGeometry(.04, .07, .22), m, [.11, .12, 0], [0, 0, 0], head); star(head, .135, .12, .014); }
  else if (kind === 'flatcap') { const m = mat(c ?? 0x3a3a3c, .9); mesh(new THREE.CylinderGeometry(.13, .12, .05, 20), m, [.005, .12, 0], [0, 0, -.1], head); mesh(new THREE.CylinderGeometry(.11, .11, .012, 20, 1, false, 0, Math.PI), m, [.06, .105, 0], [0, 0, -.2], head); }
  else if (kind === 'scarf') { const m = mat(c ?? 0x8a2a2a, .9); const s = mesh(new THREE.SphereGeometry(.128, 18, 12, 0, Math.PI * 2, 0, Math.PI * .62), m, [-.01, .025, 0], [0, 0, -.25], head); s.scale.set(1.05, 1.05, 1.06);
    mesh(new THREE.ConeGeometry(.06, .12, 8), m, [-.11, -.07, 0], [0, 0, -.5], head); mesh(new THREE.BoxGeometry(.04, .05, .05), m, [-.02, -.11, .0], [0, 0, 0], head); }
}
// remove the default hair cap clipping under helmets: nothing needed (hats sit above), but hide buildFace hair spikes if any
// ---------- uniformed people (person2 under the hood; faces +x) ----------
export const UNI = {
  sov:    { coat: 0x8c8458, trou: 0x6e6846, hat: 'pilotka', long: false },
  sovH:   { coat: 0x8c8458, trou: 0x6e6846, hat: 'ssh40', long: false },
  sovGC:  { coat: 0x6a6650, trou: 0x5e5a42, hat: 'ushanka', long: true },          // winter greatcoat
  sovOff: { coat: 0x7e7652, trou: 0x3a3a52, hat: 'peaked', long: false },
  general:{ coat: 0x6a6650, trou: 0x2a2a3a, hat: 'general', long: true },
  nkvd:   { coat: 0x6c6648, trou: 0x2a2a44, hat: 'nkvd', long: false },
  ger:    { coat: 0x606857, trou: 0x565b50, hat: 'stahl', long: false },
  gerOff: { coat: 0x646a5e, trou: 0x4a4e48, hat: 'gerOff', long: true },
  gi:     { coat: 0x6a6440, trou: 0x5e5a3e, hat: 'm1', long: false },
  tommy:  { coat: 0x7a6a44, trou: 0x6a5a3a, hat: 'brodie', long: false },
  pow:    { coat: 0x77705a, trou: 0x5e5848, hat: 'pilotka', long: false, gaunt: true, col: 0x6e6852 },
  powBare:{ coat: 0x6e6852, trou: 0x58534a, hat: 'none', long: false, gaunt: true },
  collab: { coat: 0x5e6656, trou: 0x52574c, hat: 'feld', long: false },
  civ:    { coat: 0x3a3a3e, trou: 0x2e2e32, hat: 'flatcap', long: false },
  judge:  { coat: 0x5a5a4a, trou: 0x2a2a3a, hat: 'none', long: false },
};
// eyes sit deep in sockets and vanish at film distance: bring forward (idempotent)
export function eyeFix(m) { m.traverse(o => { const ey = o.userData && o.userData.eyes; if (!ey || o.userData.eyeFix) return; o.userData.eyeFix = 1; const S0 = ey[0].geometry.parameters.radius / .14;
  ey.forEach((e, k) => { e.position.x += .09 * S0; e.scale.setScalar(1.15); const l = o.userData.lids && o.userData.lids[k]; if (l) { l.position.x += .09 * S0; l.scale.setScalar(1.15); } }); }); return m; }
export function soldier(kind = 'sov', o = {}) {
  const u = UNI[kind]; const m = L.man({ u: 'suit', kit: { coat: u.coat, trou: u.trou, hat: 'none' }, seed: o.seed || 1, beard: o.beard ?? 0, noMustache: o.noMustache ?? (rng(o.seed || 1)() < .6), long: o.long ?? u.long, rifle: o.rifle ?? (kind === 'sov' || kind === 'sovH' || kind === 'ger' || kind === 'gi' || kind === 'tommy' || kind === 'sovGC'), hero: o.hero, height: o.height });
  const r = m.userData.rig; if ((o.hat ?? u.hat) !== 'none') hat(r.head, o.hat ?? u.hat, { col: o.hatC ?? u.col });
  if (u.gaunt || o.gaunt) { r.spine.scale.set(.86, 1, .86); r.legs.forEach(l => l.hip.scale.set(.85, 1, .85)); r.head.scale.setScalar(.97);
    
    // ragged hem + patches
    const rag = mat(0x5a5444, .95); for (let i = 0; i < 5; i++) mesh(new THREE.BoxGeometry(.07, .08, .02), rag, [.16, -.04 - (i % 2) * .03, -.14 + i * .07], [0, 0, (i % 2 ? .3 : -.2)], r.spine); }
  if (kind === 'sovOff' || kind === 'general' || kind === 'nkvd') { mesh(new THREE.TorusGeometry(.2, .012, 6, 24), mat(0x3a2414, .5), [0, .23, 0], [1.1, 0, 0], r.spine).scale.set(.85, 1, 1); } // Sam Browne strap
  if (kind === 'general') for (const s of [-1, 1]) mesh(new THREE.BoxGeometry(.12, .015, .06), mat(0xb82018, .5), [0, .52, s * .2], [0, 0, 0], r.spine);
  if (kind === 'gi' || kind === 'tommy') mesh(new THREE.BoxGeometry(.04, .3, .4), mat(0x5a5434, .9), [-.19, .25, 0], [0, 0, 0], r.spine); // pack
  if (kind === 'sov' || kind === 'sovH') { const roll = mesh(new THREE.TorusGeometry(.2, .045, 8, 20), mat(0x6a6650, .95), [0, .3, 0], [1.2, 0, .1], r.spine); roll.scale.set(.85, 1, 1); } // rolled greatcoat
  if (kind === 'nkvd' || kind === 'sovOff' || kind === 'general') { const bx = mesh(new THREE.BoxGeometry(.1, .1, .05), mat(0x3a2414, .5), [.08, -.02, .2], [0, 0, 0], r.spine); } // holster
  m.userData.kind = kind; return eyeFix(m);
}
// civilians (Soviet faces: fair skin)
const FAIR = [0xe8c0a0, 0xdcb090, 0xf0c8a8, 0xd8a888, 0xe4b898];
export function woman(o = {}) { const r = rng((o.seed || 1) * 7 + 1); const w = X.villager({ seed: o.seed || 1, skin: o.skin ?? FAIR[Math.floor(r() * 5)], hairC: o.hairC ?? [0x6a4a2a, 0x3a2a1a, 0x8a6a3a][Math.floor(r() * 3)], skirt: true, longSleeve: true, shirt: o.shirt ?? [0x6a5a4a, 0x5a6a7a, 0x8a7a6a, 0x4a4a5a][Math.floor(r() * 4)], lower: o.lower ?? [0x3a3a3a, 0x4a3a2a, 0x2a3a4a][Math.floor(r() * 3)], bandC: o.lower ?? 0x2a2a2a, child: o.child, height: o.height });
  if (o.scarf !== false && !o.child) hat(w.userData.rig.head, 'scarf', { col: o.scarfC ?? [0x8a2a2a, 0x5a5a7a, 0xc8b890, 0x3a5a3a][Math.floor(r() * 4)] }); return eyeFix(w); }
export function peasant(o = {}) { const r = rng((o.seed || 1) * 5 + 2); const m = X.villager({ seed: o.seed || 1, skin: FAIR[Math.floor(r() * 5)], hairC: [0x6a4a2a, 0x3a2a1a, 0x9a8a6a][Math.floor(r() * 3)], shirt: o.shirt ?? [0xd8d0c0, 0x6a5a4a, 0x5a6a5a][Math.floor(r() * 3)], lower: o.lower ?? 0x3a3630, longSleeve: true, boots: true, mustache: o.mustache ?? r() < .5, child: o.child, height: o.height });
  if (o.hat !== 'none' && !o.child) hat(m.userData.rig.head, o.hat || 'flatcap', { col: 0x3a3632 }); return m; }

// ---------- instanced crowd (thousands of men, cheap) ----------
// area [x0,x1]x[z0,z1]; o: {sit: fraction sitting, cols: [coat colours], hat: colour, seed, face: angle}
export function crowd(n, x0, x1, z0, z1, o = {}) {
  const g = new THREE.Group(), r = rng(o.seed || 7), cols = o.cols || [0x7a7258, 0x6e6852, 0x847a5e, 0x6a6450, 0x5e5a48];
  const geos = { body: new THREE.CylinderGeometry(.2, .25, 1.0, 7), legs: new THREE.CylinderGeometry(.17, .14, .8, 6), head: new THREE.SphereGeometry(.12, 8, 6), cap: new THREE.BoxGeometry(.24, .07, .13) };
  const ims = {}; for (const [k, geo] of Object.entries(geos)) { const im = new THREE.InstancedMesh(geo, toon(0xffffff), n); im.castShadow = true; im.receiveShadow = true; g.add(im); ims[k] = im; }
  const M4 = new THREE.Matrix4(), Q = new THREE.Quaternion(), Sv = V3(1, 1, 1), Pv = V3(), C = new THREE.Color();
  const pts = []; for (let i = 0; i < n; i++) pts.push({ x: lerp(x0, x1, r()), z: lerp(z0, z1, r()), sit: r() < (o.sit ?? .4), ry: (o.face ?? 0) + (r() - .5) * (o.spread ?? 2.5), c: cols[Math.floor(r() * cols.length)], s: .92 + r() * .14, ph: r() * 6 });
  g.userData.pts = pts;
  g.userData.update = (t = 0) => { pts.forEach((p, i) => { Q.setFromAxisAngle(V3(0, 1, 0), p.ry); const sy = p.sit ? .62 : 1, sway = Math.sin(t * .8 + p.ph) * .02;
    const put = (im, y, sx = 1, sz = 1, syy = 1, dx = 0) => { Pv.set(p.x + Math.cos(p.ry) * dx, y * p.s, p.z - Math.sin(p.ry) * dx); Sv.set(p.s * sx, p.s * syy, p.s * sz); M4.compose(Pv, Q, Sv); im.setMatrixAt(i, M4); };
    if (p.sit) { put(ims.legs, .22, 1, 1.1, .45, .18); put(ims.body, .78, 1, 1, .85, sway); put(ims.head, 1.32 + sway, 1, 1, 1, .05); put(ims.cap, 1.42, 1, 1, 1, .05); }
    else { put(ims.legs, .4); put(ims.body, 1.25, 1, 1, 1, sway); put(ims.head, 1.88, 1, 1, 1, sway); put(ims.cap, 1.98, 1, 1, 1, sway); }
    ims.body.setColorAt(i, C.set(p.c)); ims.legs.setColorAt(i, C.set(p.c).multiplyScalar(.8)); ims.head.setColorAt(i, C.set(FAIR[i % 5])); ims.cap.setColorAt(i, C.set(o.hat ?? p.c).multiplyScalar(o.hat ? 1 : .85)); });
    Object.values(ims).forEach(im => { im.instanceMatrix.needsUpdate = true; if (im.instanceColor) im.instanceColor.needsUpdate = true; }); };
  g.userData.update(0); return g; }

// ---------- camp & prison props ----------
// barbed-wire fence from point a to b (local x/z); posts every 3 m, angled top arm
export function wireLine(a, b, o = {}) { const g = new THREE.Group(), len = Math.hypot(b[0] - a[0], b[1] - a[1]), h = o.h || 2.6, post = toon(0x4a3a2a), wire = toon(0x2a2a2a); const n = Math.max(1, Math.ceil(len / 3));
  for (let i = 0; i <= n; i++) { mesh(new THREE.BoxGeometry(.12, h, .12), post, [i * len / n, h / 2, 0], [0, 0, 0], g); mesh(new THREE.BoxGeometry(.08, .6, .08), post, [i * len / n, h + .2, .18], [.6, 0, 0], g); }
  for (let k = 0; k < (o.strands || 7); k++) mesh(new THREE.BoxGeometry(len, .02, .02), wire, [len / 2, .25 + k * (h - .3) / ((o.strands || 7) - 1), 0], [0, 0, 0], g);
  for (let k = 0; k < 2; k++) mesh(new THREE.BoxGeometry(len, .02, .02), wire, [len / 2, h + .3 + k * .18, .3 + k * .12], [0, 0, 0], g);
  g.position.set(a[0], 0, a[1]); g.rotation.y = -Math.atan2(b[1] - a[1], b[0] - a[0]); return g; }
export function wireRect(x0, z0, x1, z1, o = {}) { const g = new THREE.Group(); [[[x0, z0], [x1, z0]], [[x1, z0], [x1, z1]], [[x1, z1], [x0, z1]], [[x0, z1], [x0, z0]]].forEach(([a, b]) => g.add(wireLine(a, b, o))); return g; }
export function watchtower(o = {}) { const g = new THREE.Group(), w = toon(0x5a4632), dk = toon(0x3a2e22), H = o.h || 7;
  for (const [x, z] of [[-1.2, -1.2], [1.2, -1.2], [-1.2, 1.2], [1.2, 1.2]]) mesh(new THREE.BoxGeometry(.2, H, .2), w, [x * (1 - .0), H / 2, z], [x * .03 * 0, 0, 0], g);
  for (const y of [H * .35, H * .7]) for (const [x, z, ry] of [[0, -1.2, 0], [0, 1.2, 0], [-1.2, 0, Math.PI / 2], [1.2, 0, Math.PI / 2]]) mesh(new THREE.BoxGeometry(2.6, .1, .1), dk, [x, y, z], [0, ry, .5], g);
  mesh(new THREE.BoxGeometry(3.2, .2, 3.2), w, [0, H, 0], [0, 0, 0], g); for (const [x, z, ry] of [[0, -1.55, 0], [0, 1.55, 0], [-1.55, 0, Math.PI / 2], [1.55, 0, Math.PI / 2]]) mesh(new THREE.BoxGeometry(3.2, 1.0, .08), w, [x, H + .6, z], [0, ry, 0], g);
  for (const [x, z] of [[-1.5, -1.5], [1.5, -1.5], [-1.5, 1.5], [1.5, 1.5]]) mesh(new THREE.BoxGeometry(.12, 2.2, .12), w, [x, H + 1.1, z], [0, 0, 0], g);
  mesh(new THREE.ConeGeometry(2.6, 1.1, 4), dk, [0, H + 2.75, 0], [0, Math.PI / 4, 0], g);
  for (let i = 0; i < 8; i++) mesh(new THREE.BoxGeometry(.06, .06, .7), dk, [1.3, .5 + i * H / 8.5, 0], [0, 0, 0], g); // ladder rungs
  const sl = new THREE.Group(); sl.position.set(1.4, H + 1.25, 0); g.add(sl); mesh(new THREE.CylinderGeometry(.22, .26, .45, 14), toon(0x2a2a2a), [.2, 0, 0], [0, 0, Math.PI / 2], sl);
  const lens = mesh(new THREE.CircleGeometry(.2, 16), new THREE.MeshBasicMaterial({ color: 0xfff6d8 }), [.43, 0, 0], [0, Math.PI / 2, 0], sl); lens.userData.noToon = true;
  const beam = mesh(new THREE.ConeGeometry(4, 40, 20, 1, true), new THREE.MeshBasicMaterial({ color: 0xfff0c8, transparent: true, opacity: .12, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending }), [20.4, 0, 0], [0, 0, Math.PI / 2], sl); beam.userData.noToon = true; beam.userData.noOutline = true; beam.visible = !!o.beam;
  g.userData.light = sl; g.userData.beam = beam; return g; }
export function hut(w = 16, d = 6, o = {}) { const g = L.barrack(w, d); if (o.col) g.traverse(m => { if (m.isMesh && m.geometry.parameters && m.geometry.parameters.height === 2.6) m.material = toon(o.col); }); return g; }
export function fieldKitchen() { const g = new THREE.Group(), m = toon(0x4a5038), dk = toon(0x1a1a18); mesh(new THREE.CylinderGeometry(.55, .5, .9, 16), m, [0, 1.25, 0], [0, 0, 0], g); mesh(new THREE.CylinderGeometry(.58, .58, .06, 16), dk, [0, 1.72, 0], [0, 0, 0], g);
  mesh(new THREE.CylinderGeometry(.08, .08, 1.2, 8), dk, [-.5, 2.1, 0], [0, 0, 0], g); mesh(new THREE.BoxGeometry(1.8, .12, .9), m, [0, .78, 0], [0, 0, 0], g); for (const s of [-1, 1]) mesh(new THREE.CylinderGeometry(.42, .42, .1, 14), dk, [0, .42, s * .55], [Math.PI / 2, 0, 0], g); mesh(new THREE.BoxGeometry(1.4, .06, .06), dk, [1.3, .7, 0], [0, 0, .25], g); return g; }
// files, stamp, interrogation furniture
export function folder(o = {}) { const g = new THREE.Group(); mesh(new THREE.BoxGeometry(.24, .02, .32), toon(o.col ?? 0xc8b088), [0, .01, 0], [0, 0, 0], g); if (o.label !== false) L.plate(.16, .05, TT([o.label || 'ДЕЛО №', ''], { w: 256, h: 80, size: 28, bg: '#efe6d0', fg: '#2a1a10' }), g, [0, .022, -.06], [-Math.PI / 2, 0, 0]); return g; }
export function stamp() { const g = new THREE.Group(); mesh(new THREE.CylinderGeometry(.03, .035, .08, 12), toon(0x4a2a1a), [0, .1, 0], [0, 0, 0], g); mesh(new THREE.SphereGeometry(.035, 10, 8), toon(0x4a2a1a), [0, .16, 0], [0, 0, 0], g); mesh(new THREE.BoxGeometry(.08, .04, .05), toon(0x2a2a2a), [0, .03, 0], [0, 0, 0], g); return g; }
export function bareBulb(lit = true) { const g = new THREE.Group(); mesh(new THREE.CylinderGeometry(.005, .005, 1.2, 4), toon(0x1a1a1a), [0, -.6, 0], [0, 0, 0], g); const b = mesh(new THREE.SphereGeometry(.06, 10, 8), new THREE.MeshBasicMaterial({ color: lit ? 0xfff0c0 : 0x555555 }), [0, -1.25, 0], [0, 0, 0], g); b.userData.noToon = true;
  mesh(new THREE.ConeGeometry(.22, .14, 16, 1, true), toon(0x2a3a2a, { side: THREE.DoubleSide }), [0, -1.18, 0], [0, 0, 0], g); return g; }
export function interrogationDesk(o = {}) { const g = new THREE.Group(); g.add(P.desk(1.6, .85)); const lp = P.deskLamp(o.lit !== false); lp.position.set(-.55, .79, -.25); g.add(lp); g.userData.lamp = lp;
  const f = folder({ label: o.label || 'ДЕЛО №' }); f.position.set(.05, .79, .05); g.add(f); g.userData.folder = f; const pp = P.papers(3, 5); pp.position.set(.45, 0, .1); g.add(pp);
  const st = stamp(); st.position.set(.6, .79, -.25); g.add(st); g.userData.stamp = st; const ink = mesh(new THREE.BoxGeometry(.12, .02, .08), toon(0x2a1a3a), [.45, .8, -.28], [0, 0, 0], g);
  const pen = mesh(new THREE.CylinderGeometry(.006, .008, .15, 8), toon(0x1a1a1a), [.2, .8, .2], [0, 0, Math.PI / 2], g); return g; }
export const chair = P.chair;
// flags (texture draw callbacks for L.flag); NO swastikas anywhere
export function sovDraw(x) { x.fillStyle = '#c8201a'; x.fillRect(0, 0, 128, 80); x.fillStyle = '#f2d040'; x.save(); x.translate(22, 20);
  x.lineWidth = 3; x.strokeStyle = '#f2d040'; x.beginPath(); x.arc(0, 4, 8, -2.2, 1.2); x.stroke(); x.save(); x.rotate(-.8); x.fillRect(-1.5, -6, 3, 14); x.fillRect(-5, -8, 10, 4); x.restore();
  x.beginPath(); for (let i = 0; i < 10; i++) { const a = i / 10 * Math.PI * 2 - Math.PI / 2, r = i % 2 ? 1.6 : 4; i ? x.lineTo(Math.cos(a) * r, -14 + Math.sin(a) * r) : x.moveTo(Math.cos(a) * r, -14 + Math.sin(a) * r); } x.closePath(); x.lineWidth = 1; x.stroke(); x.restore(); }
export function usDraw(x) { for (let i = 0; i < 13; i++) { x.fillStyle = i % 2 ? '#f2f0ea' : '#b8241c'; x.fillRect(0, i * 80 / 13, 128, 80 / 13 + .5); } x.fillStyle = '#2a3a78'; x.fillRect(0, 0, 54, 43); x.fillStyle = '#fff'; for (let r = 0; r < 5; r++) for (let c = 0; c < 6; c++) x.fillRect(4 + c * 8.5 + (r % 2) * 4, 4 + r * 8, 2, 2); }
export function ukDraw(x) { x.fillStyle = '#1e2c6a'; x.fillRect(0, 0, 128, 80); x.strokeStyle = '#f2f0ea'; x.lineWidth = 14; x.beginPath(); x.moveTo(0, 0); x.lineTo(128, 80); x.moveTo(128, 0); x.lineTo(0, 80); x.stroke(); x.strokeStyle = '#c8241c'; x.lineWidth = 5; x.stroke(); x.fillStyle = '#f2f0ea'; x.fillRect(52, 0, 24, 80); x.fillRect(0, 28, 128, 24); x.fillStyle = '#c8241c'; x.fillRect(57, 0, 14, 80); x.fillRect(0, 33, 128, 14); }
export function balkenkreuz(x, cx = 64, cy = 40, s = 18) { x.fillStyle = '#f2f0ea'; x.fillRect(cx - s, cy - s * .35, s * 2, s * .7); x.fillRect(cx - s * .35, cy - s, s * .7, s * 2); x.fillStyle = '#141414'; x.fillRect(cx - s * .8, cy - s * .18, s * 1.6, s * .36); x.fillRect(cx - s * .18, cy - s * .8, s * .36, s * 1.6); }
export function flagPole(h, draw, o = {}) { const g = new THREE.Group(); mesh(new THREE.CylinderGeometry(.06, .07, h, 8), toon(o.pole ?? 0xd8d8d0), [0, h / 2, 0], [0, 0, 0], g); mesh(new THREE.SphereGeometry(.1, 10, 8), toon(0xc9a24d), [0, h + .08, 0], [0, 0, 0], g);
  const f = L.flag(o.w || 1.8, o.fh || 1.2, ['#c8201a'], { draw }); f.position.set(.06, h - .05, 0); g.add(f); g.userData.flag = f; return g; }
// ---------- vehicles ----------
function tracks(g, len, z, m) { mesh(new THREE.BoxGeometry(len, .7, .5), m, [0, .45, z], [0, 0, 0], g); for (let i = 0; i < 5; i++) mesh(new THREE.CylinderGeometry(.34, .34, .52, 12), toon(0x2a2a26), [-len / 2 + .5 + i * (len - 1) / 4, .4, z], [Math.PI / 2, 0, 0], g); }
export function t34(o = {}) { const g = new THREE.Group(), m = toon(o.col ?? 0x4a5a32), dk = toon(0x1e1e1a); for (const z of [-1.3, 1.3]) tracks(g, 6, z, dk);
  const hull = new THREE.Shape(); hull.moveTo(-3, 0); hull.lineTo(3.1, 0); hull.lineTo(2.3, .75); hull.lineTo(-2.7, .75); hull.lineTo(-3, .4); const hg = new THREE.ExtrudeGeometry(hull, { depth: 2.9, bevelEnabled: false }); hg.translate(0, 0, -1.45); mesh(hg, m, [0, .8, 0], [0, 0, 0], g);
  const tur = new THREE.Group(); tur.position.set(.3, 1.55, 0); g.add(tur); const tg = new THREE.CylinderGeometry(.95, 1.15, .65, 8); mesh(tg, m, [0, .32, 0], [0, 0, 0], tur); mesh(new THREE.CylinderGeometry(.09, .1, 3, 10), m, [1.9, .35, 0], [0, 0, Math.PI / 2], tur); mesh(new THREE.CylinderGeometry(.3, .3, .2, 10), m, [-.2, .72, .3], [0, 0, 0], tur);
  if (o.star !== false) { const st = L.plate(.5, .5, L.textTex([['★', 120, 105]], { w: 128, h: 128, bg: '#4a5a32', fg: '#c8241c', border: false }), tur, [0, .35, 1.07], [0, 0, 0]); }
  g.userData.turret = tur; return g; }
export function panzer(o = {}) { const g = new THREE.Group(), m = toon(o.col ?? 0x5a5e58), dk = toon(0x1e1e1a); for (const z of [-1.3, 1.3]) tracks(g, 5.6, z, dk);
  mesh(new THREE.BoxGeometry(5.4, .9, 2.6), m, [0, 1.2, 0], [0, 0, 0], g); mesh(new THREE.BoxGeometry(5.8, .12, 3.3), m, [0, 1.0, 0], [0, 0, 0], g);
  const tur = new THREE.Group(); tur.position.set(-.1, 1.65, 0); g.add(tur); mesh(new THREE.BoxGeometry(2.2, .8, 2), m, [0, .4, 0], [0, 0, 0], tur); mesh(new THREE.CylinderGeometry(.08, .09, 2.4, 10), m, [2.2, .4, 0], [0, 0, Math.PI / 2], tur); mesh(new THREE.CylinderGeometry(.3, .3, .3, 12), m, [-.5, .95, 0], [0, 0, 0], tur);
  for (const s of [-1, 1]) L.plate(.6, .6, L.textTex([['', 10, 10]], { w: 128, h: 128, bg: '#5a5e58', border: false, draw: x => balkenkreuz(x, 64, 64, 40) }), g, [0, 1.25, s * 1.31], [0, s < 0 ? Math.PI : 0, 0]);
  g.userData.turret = tur; return g; }
export const truck = (o = {}) => X.truck({ col: o.col ?? 0x4e5a36 });
export function jeep(o = {}) { const g = new THREE.Group(), m = toon(o.col ?? 0x4e5634), dk = toon(0x1a1a18); mesh(new THREE.BoxGeometry(3.2, .6, 1.6), m, [0, .75, 0], [0, 0, 0], g); mesh(new THREE.BoxGeometry(1.0, .3, 1.5), m, [1.1, 1.15, 0], [0, 0, 0], g); mesh(new THREE.BoxGeometry(.05, .5, 1.4), toon(0x5a7a8a, { transparent: true, opacity: .6 }), [.55, 1.3, 0], [0, 0, .2], g);
  for (const x of [1.1, -1.1]) for (const s of [-1, 1]) mesh(new THREE.CylinderGeometry(.38, .38, .3, 14), dk, [x, .38, s * .82], [Math.PI / 2, 0, 0], g);
  L.plate(.5, .5, L.textTex([['★', 110, 100]], { w: 128, h: 128, bg: '#4e5634', fg: '#f2f0ea', border: false }), g, [-.4, .8, .81], [0, 0, 0]); return g; }
export const train = L.train;
// ---------- interiors ----------
export function bench(len = 5) { const g = new THREE.Group(), m = toon(0x4a2a16); mesh(new THREE.BoxGeometry(len, 1.1, .9), m, [0, .55, 0], [0, 0, 0], g); mesh(new THREE.BoxGeometry(len + .1, .08, 1.1), toon(0x3a2010), [0, 1.14, 0], [0, 0, 0], g); return g; }
export function tribunal() { const g = new THREE.Group(); const plat = mesh(new THREE.BoxGeometry(7, .4, 3), toon(0x5a3a22), [0, .2, 0], [0, 0, 0], g); const b = bench(6); b.position.set(0, .4, .4); g.add(b);
  for (let i = -1; i <= 1; i++) { const c = P.chair(0x3a1e10); c.position.set(i * 1.8, .4, -.5); c.rotation.y = Math.PI / 2; c.scale.set(1, 1.25, 1); g.add(c); }
  const emb = L.plate(1.4, 1.4, L.textTex([['', 10, 10]], { w: 256, h: 256, bg: '#7a1a14', border: false, draw: x => { x.fillStyle = '#d8b040'; x.beginPath(); x.arc(128, 128, 90, 0, 7); x.lineWidth = 10; x.strokeStyle = '#d8b040'; x.stroke(); x.font = 'bold 120px serif'; x.textAlign = 'center'; x.fillText('★', 128, 170); } }), g, [0, 3.4, -1.45], [0, 0, 0]); return g; }
export function cell(o = {}) { const g = new THREE.Group(), w = o.w || 3, d = o.d || 4, h = 3.2, wall = toon(0x7a766a), fl = toon(0x4a4844);
  mesh(new THREE.BoxGeometry(w, .1, d), fl, [0, -.05, 0], [0, 0, 0], g); mesh(new THREE.BoxGeometry(w, .1, d), wall, [0, h, 0], [0, 0, 0], g);
  mesh(new THREE.BoxGeometry(w, h, .2), wall, [0, h / 2, -d / 2], [0, 0, 0], g); for (const s of [-1, 1]) mesh(new THREE.BoxGeometry(.2, h, d), wall, [s * w / 2, h / 2, 0], [0, 0, 0], g);
  // barred window high on the back wall (open hole + bars)
  const win = mesh(new THREE.PlaneGeometry(.8, .55), new THREE.MeshBasicMaterial({ color: o.night ? 0x2a3a5a : 0xd8e4ec }), [.3, 2.5, -d / 2 + .11], [0, 0, 0], g); win.userData.noToon = true;
  for (let i = 0; i < 5; i++) mesh(new THREE.BoxGeometry(.03, .6, .03), toon(0x1a1a1a), [.3 - .32 + i * .16, 2.5, -d / 2 + .13], [0, 0, 0], g);
  const cot = new THREE.Group(); mesh(new THREE.BoxGeometry(.8, .1, 1.9), toon(0x5a4a3a), [0, .45, 0], [0, 0, 0], cot); mesh(new THREE.BoxGeometry(.75, .08, 1.8), toon(0x6a6a5a), [0, .54, 0], [0, 0, 0], cot); for (const [x, z] of [[-.35, -.9], [.35, -.9], [-.35, .9], [.35, .9]]) mesh(new THREE.BoxGeometry(.06, .45, .06), toon(0x2a2a2a), [x, .22, z], [0, 0, 0], cot);
  cot.position.set(-w / 2 + .55, 0, 0); g.add(cot); g.userData.cot = cot;
  // door wall with bars (front, z=+d/2), camera can look through
  for (let i = 0; i < 12; i++) mesh(new THREE.BoxGeometry(.04, h, .04), toon(0x1a1a1a), [-w / 2 + .15 + i * (w - .3) / 11, h / 2, d / 2], [0, 0, 0], g);
  for (const y of [.1, 1.6, 3.1]) mesh(new THREE.BoxGeometry(w, .06, .06), toon(0x1a1a1a), [0, y, d / 2], [0, 0, 0], g);
  const bucket = mesh(new THREE.CylinderGeometry(.15, .12, .3, 12), toon(0x4a4a44), [w / 2 - .4, .15, -d / 2 + .4], [0, 0, 0], g); return g; }
export function izba(o = {}) { const g = new THREE.Group(), w = o.w || 7, d = o.d || 5.5, h = 2.8, log = toon(o.col ?? 0x7a5a3a), dk = toon(0x4a3420);
  for (let i = 0; i < 11; i++) { for (const z of [-d / 2, d / 2]) mesh(new THREE.CylinderGeometry(.14, .14, w + .5, 8), log, [0, .14 + i * .26, z], [0, 0, Math.PI / 2], g); for (const x of [-w / 2, w / 2]) mesh(new THREE.CylinderGeometry(.14, .14, d + .5, 8), log, [x, .27 + i * .26, 0], [Math.PI / 2, 0, 0], g); }
  mesh(new THREE.BoxGeometry(w - .2, h, d - .2), dk, [0, h / 2, 0], [0, 0, 0], g);
  const sh = new THREE.Shape(); sh.moveTo(-d / 2 - .6, 0); sh.lineTo(0, 2.2); sh.lineTo(d / 2 + .6, 0); const rg = new THREE.ExtrudeGeometry(sh, { depth: w + .8, bevelEnabled: false }); rg.translate(0, 0, -w / 2 - .4); mesh(rg, toon(o.roof ?? 0x5a5040), [0, h + .1, 0], [0, Math.PI / 2, 0], g);
  const gab = new THREE.Shape(); gab.moveTo(-d / 2, 0); gab.lineTo(0, 2.0); gab.lineTo(d / 2, 0); mesh(new THREE.ShapeGeometry(gab), log, [w / 2 + .01, h + .1, 0], [0, Math.PI / 2, 0], g).material = toon(o.col ?? 0x7a5a3a, { side: THREE.DoubleSide });
  for (const z of [-1.3, 1.3]) { mesh(new THREE.BoxGeometry(.1, .9, .75), toon(o.lit ? 0xffc870 : 0x1c2630, o.lit ? { emissive: 0xffa040, emissiveIntensity: 1 } : {}), [w / 2 + .3, 1.5, z], [0, 0, 0], g); mesh(new THREE.BoxGeometry(.14, 1.15, 1.0), toon(0x2a6a8a), [w / 2 + .28, 1.5, z], [0, 0, 0], g).scale.set(1, 1, 1); mesh(new THREE.BoxGeometry(.1, .9, .75), toon(o.lit ? 0xffc870 : 0x1c2630, o.lit ? { emissive: 0xffa040, emissiveIntensity: 1 } : {}), [w / 2 + .35, 1.5, z], [0, 0, 0], g); }
  mesh(new THREE.BoxGeometry(.12, 2.0, .95), toon(0x3a2414), [-w / 2 - .33, 1.0, 1.2], [0, 0, 0], g); g.userData.door = V3(-w / 2 - .5, 0, 1.2);
  mesh(new THREE.BoxGeometry(.6, 1.2, .6), toon(0x6a5a4a), [-1, h + 1.4, -1], [0, 0, 0], g); return g; }
export function portraitFrame(o = {}) { const g = new THREE.Group(); mesh(new THREE.BoxGeometry(.08, 1.3, 1.0), toon(0x6a4a1a), [0, 0, 0], [0, 0, 0], g); L.plate(.84, 1.12, L.textTex([['', 10, 10]], { w: 256, h: 340, bg: '#3a3028', border: false, draw: x => { x.fillStyle = '#6a5a4a'; x.beginPath(); x.ellipse(128, 130, 55, 70, 0, 0, 7); x.fill(); x.fillStyle = '#4a4038'; x.fillRect(48, 210, 160, 130); } }), g, [.05, 0, 0], [0, Math.PI / 2, 0]); return g; }
export function star3d(r = 1, col = 0xe8301e) { const sh = new THREE.Shape(); for (let i = 0; i < 10; i++) { const a = i / 10 * Math.PI * 2 + Math.PI / 2, q = i % 2 ? r * .42 : r; i ? sh.lineTo(Math.cos(a) * q, Math.sin(a) * q) : sh.moveTo(Math.cos(a) * q, Math.sin(a) * q); }
  const g = new THREE.Group(); const geo = new THREE.ExtrudeGeometry(sh, { depth: r * .25, bevelEnabled: false }); geo.translate(0, 0, -r * .125); mesh(geo, toon(col, { emissive: col, emissiveIntensity: .35 }), [0, 0, 0], [0, 0, 0], g); const g2 = g.children[0].clone(); g2.rotation.y = Math.PI / 2; g.add(g2); return g; }
// 2D-texture helpers for documents on desks
export function docTex(lines, o = {}) { return TT(lines, { w: 512, h: 720, size: o.size || 38, bg: o.bg || '#ece2c8', fg: o.fg || '#2a1a10', font: o.font, draw: o.draw }); }
