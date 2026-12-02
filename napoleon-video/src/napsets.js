// ===================== napsets.js: sets for "What happened to Napoleon's soldiers" =====================
import * as L from './lib3.js';
import * as P from './props.js';
import * as N from './nap.js';
const { THREE, U, SKY, V3, at, mesh, mat, rng, lerp, clamp, SETS, fx, camTo, GRAD } = L;
const toon = N.toon;
export const POS = { office: [0, 0], field: [3000, 0], road: [6000, 0], snow: [9000, 0], paris: [12000, 0], study: [0, 3000], peers: [3000, 3000], exec: [6000, 3000], loire: [9000, 3000], village: [12000, 3000], cafe: [0, 6000], sea: [3000, 6000], texas: [6000, 6000], invalides: [9000, 6000], island: [12000, 6000], studio: [0, 9000] };
export const ct = (set, lt, d, a, b, fov = [35, 35], shake = 0) => { const o = SETS[set].position; camTo(lt, d, [a[0] + o.x, a[1] + o.y, a[2] + o.z, a[3] + o.x, a[4] + o.y, a[5] + o.z], [b[0] + o.x, b[1] + o.y, b[2] + o.z, b[3] + o.x, b[4] + o.y, b[5] + o.z], fov, shake); };
export const wp = (set, x, y, z) => { const o = SETS[set].position; return V3(x + o.x, y + o.y, z + o.z); };
export const light = (k, set, x, y, z, i, col = 0xffb060, dist = 18) => { const l = [L.pl1, L.pl2, L.pl3][k]; const p = wp(set, x, y, z); l.position.copy(p); l.intensity = i; l.color.set(col); l.distance = dist; l.decay = 1.5; };
export const hide = (...objs) => objs.flat().forEach(o => o && (o.position.y = -60));
export const H = {}; // height functions per set
export const hAt = (set, x, z) => H[set] ? H[set](x, z) : 0;
// place a character on the set's terrain
export const put = (set, m, x, z, ry = 0, dy = 0) => { m.position.set(x, hAt(set, x, z) + dy, z); m.rotation.y = ry; return m; };
export function skies() {
  SKY.day = L.paintSky('#4a7ec0', '#d8e8f0', '#fff8e8', '#c8d8e8', '#8a9ab8', 3);
  SKY.summer = L.paintSky('#3c78c8', '#e0ecf0', '#fffaf0', '#d8e0e8', '#98a8c0', 23, { banks: [[300, 560, 500, 200, 50], [1300, 520, 600, 220, 60]] });
  SKY.morning = L.paintSky('#6a96c8', '#f0e0c8', '#fff4e0', '#d8d0c8', '#9aa0b0', 5, { sun: [1400, 760] });
  SKY.evening = L.paintSky('#3a3a62', '#f0a060', '#ffd090', '#d0806a', '#6a4a5a', 9, { sun: [1500, 820], banks: [[250, 600, 700, 240, 70], [1100, 520, 800, 200, 70], [1700, 620, 500, 200, 50]] });
  SKY.battle = L.paintSky('#5a4a52', '#e08a50', '#f0b880', '#a8705a', '#5a4048', 29, { sun: [1450, 860], banks: [[300, 620, 900, 320, 90], [1200, 600, 900, 300, 90]] });
  SKY.night = L.paintSky('#0a1228', '#28344e', '#4a5a7e', '#323e5c', '#1e263c', 11, { stars: true });
  SKY.dawn = L.paintSky('#4a5a8a', '#f0b890', '#ffe0c0', '#d0a8a0', '#8a7a90', 13, { sun: [1500, 860] });
  SKY.grey = L.paintSky('#7a8290', '#c8c8c4', '#e0e0da', '#b0b0ac', '#8a8a88', 17);
  SKY.winter = L.paintSky('#8a96a8', '#d8dce0', '#eef0f2', '#c4c8cc', '#9aa0a8', 31, { banks: [[400, 560, 1000, 300, 90], [1400, 540, 900, 300, 90]] });
  SKY.storm = L.paintSky('#3a3e4a', '#8a8a88', '#a8a8a4', '#6a6c70', '#3e4048', 19, { banks: [[300, 420, 900, 360, 90], [1200, 380, 1000, 340, 90], [1750, 460, 600, 300, 60]] });
  SKY.texas = L.paintSky('#3a80c8', '#f0e8d0', '#fffaf0', '#e8dcc8', '#a8a8b8', 37, { banks: [[400, 640, 600, 160, 40], [1400, 620, 700, 150, 40]] });
  SKY.sunset = L.paintSky('#2a3060', '#f08848', '#ffc878', '#d87058', '#5a3a50', 41, { sun: [960, 880] });
  SKY.interior = L.paintSky('#1a1410', '#2a2018', '#3a2a20', '#2a2018', '#1a1410', 43, { banks: [] });
}
// ---------- terrain ----------
export function terrain(set, size, seg, hf, col, rep = 60, tex = 'dirt') { const geo = new THREE.PlaneGeometry(size, size, seg, seg); geo.rotateX(-Math.PI / 2); const p = geo.attributes.position; for (let i = 0; i < p.count; i++) p.setY(i, hf(p.getX(i), p.getZ(i))); geo.computeVertexNormals();
  const t = L.pbr(tex, [rep, rep]); const m = new THREE.Mesh(geo, new THREE.MeshToonMaterial({ map: t.map, color: col, gradientMap: GRAD })); m.receiveShadow = true; m.userData.noToon = true; set.add(m); return m; }
export function flatGround(set, col, rep = 300, tex = 'dirt', size = 3000) { const t = L.pbr(tex, [rep, rep]); const m = new THREE.Mesh(new THREE.PlaneGeometry(size, size), new THREE.MeshToonMaterial({ map: t.map, color: col, gradientMap: GRAD, polygonOffset: true, polygonOffsetFactor: 4, polygonOffsetUnits: 8 })); m.rotation.x = -Math.PI / 2; m.receiveShadow = true; m.userData.noToon = true; set.add(m); return m; }
// ---------- vegetation ----------
export function tree(o = {}) { const g = new THREE.Group(), r = rng(o.seed || 1), h = o.h || 8, tr = toon(o.trunk ?? 0x5a4632), lf = toon(o.leaf ?? 0x5a7a3a);
  mesh(new THREE.CylinderGeometry(h * .025, h * .04, h * .55, 7), tr, [0, h * .27, 0], [0, 0, 0], g);
  if (o.bare) { for (let i = 0; i < 7; i++) { const a = i / 7 * Math.PI * 2 + r(), tilt = .5 + r() * .4, len = h * (.3 + r() * .15), y0 = h * (.4 + r() * .25); const br = new THREE.Group(); br.position.set(0, y0, 0); br.rotation.set(0, a, 0); g.add(br); const b = mesh(new THREE.CylinderGeometry(h * .008, h * .02, len, 5), tr, [0, len / 2, 0], [0, 0, 0]); const piv = new THREE.Group(); piv.rotation.z = tilt; piv.add(b); br.add(piv); const tw = mesh(new THREE.CylinderGeometry(h * .004, h * .009, len * .6, 4), tr, [0, len * .25, 0], [0, 0, 0]); const piv2 = new THREE.Group(); piv2.position.y = len * .7; piv2.rotation.z = -.6; piv2.add(tw); piv.add(piv2); } return g; }
  if (o.poplar) { const c = mesh(new THREE.SphereGeometry(h * .16, 10, 8), lf, [0, h * .62, 0], [0, 0, 0], g); c.scale.set(1, 2.6, 1); return g; }
  if (o.pine) { for (let i = 0; i < 4; i++) mesh(new THREE.ConeGeometry(h * (.22 - i * .04), h * .3, 8), lf, [0, h * (.38 + i * .17), 0], [0, 0, 0], g); return g; }
  const n = o.n || 7; for (let i = 0; i < n; i++) { const s = h * (.16 + r() * .1); mesh(new THREE.IcosahedronGeometry(s, 1), lf, [(r() - .5) * h * .35 * (o.wide || 1), h * (.6 + r() * .25), (r() - .5) * h * .35 * (o.wide || 1)], [r(), r(), r()], g).scale.set(o.wide || 1, .8, o.wide || 1); }
  if (o.moss) for (let i = 0; i < 8; i++) { const mm = mesh(new THREE.ConeGeometry(.12, 1.2, 4, 1, true), toon(0x9aa090, { side: THREE.DoubleSide }), [(r() - .5) * h * .5 * (o.wide || 1), h * .5, (r() - .5) * h * .5 * (o.wide || 1)], [Math.PI, 0, 0], g); }
  return g; }
export function trees(set, n, x0, x1, z0, z1, seed, o = {}, avoid) { const r = rng(seed), g = new THREE.Group(); for (let i = 0; i < n; i++) { const x = lerp(x0, x1, r()), z = lerp(z0, z1, r()); if (avoid && avoid(x, z)) continue; const t = tree({ ...o, seed: seed * 100 + i, h: (o.h || 8) * (.75 + r() * .5) }); t.position.set(x, hAt(set.userData.name, x, z) - .1, z); t.rotation.y = r() * 6; g.add(t); } set.add(g); return g; }
export function hedge(len, h = 1.2, col = 0x4a6a32) { const g = new THREE.Group(); const m = mesh(new THREE.BoxGeometry(len, h, .9), toon(col), [0, h / 2, 0], [0, 0, 0], g); return g; }
// ---------- architecture ----------
const stoneM = (c = 0xd8ccb0) => L.pbr('grey_plaster_02', [2, 2], { color: c });
export function townhouse(w = 10, floors = 4, d = 10, o = {}) { const g = new THREE.Group(), fh = 3.3, h = floors * fh + 1, wall = mat(o.col ?? 0xd8ccb0, .9), trim = mat(0xe8e0cc, .8), slate = mat(o.roof ?? 0x4a5058, .8), shutter = mat(o.shutter ?? 0x5a6a5a, .8);
  mesh(new THREE.BoxGeometry(w, h, d), wall, [0, h / 2, 0], [0, 0, 0], g); mesh(new THREE.BoxGeometry(w + .2, .3, d + .2), trim, [0, h, 0], [0, 0, 0], g); mesh(new THREE.BoxGeometry(w + .1, .25, d + .1), trim, [0, 1 + fh * .7, 0], [0, 0, 0], g);
  const sh = new THREE.Shape(); sh.moveTo(-d / 2, 0); sh.lineTo(-d / 2 + 1.2, 2.6); sh.lineTo(d / 2 - 1.2, 2.6); sh.lineTo(d / 2, 0); const rg = new THREE.ExtrudeGeometry(sh, { depth: w, bevelEnabled: false }); rg.translate(0, 0, -w / 2); mesh(rg, slate, [0, h + .15, 0], [0, Math.PI / 2, 0], g);
  for (const x of [-w / 2 + .8, w / 2 - .8]) mesh(new THREE.BoxGeometry(.7, 1.8, .9), mat(0xb8a890, .9), [x, h + 2.4, 0], [0, 0, 0], g);
  const cols = Math.max(2, Math.floor(w / 2.4)), win = o.winMat || N.toon(0x2a3440);
  for (let f = 0; f < floors; f++) for (let c = 0; c < cols; c++) { const x = -w / 2 + (c + .5) * w / cols, y = 1 + f * fh + 1.7; if (f === 0) { if (c === Math.floor(cols / 2)) { mesh(new THREE.BoxGeometry(1.5, 2.8, .12), mat(o.door ?? 0x3a2418, .7), [x, 1.4, d / 2 + .02], [0, 0, 0], g); continue; } if (o.shop) { mesh(new THREE.BoxGeometry(1.8, 2.2, .1), win, [x, 1.4, d / 2 + .03], [0, 0, 0], g); mesh(new THREE.BoxGeometry(2.1, .25, .2), mat(o.shopCol ?? 0x6a2a20, .7), [x, 2.7, d / 2 + .1], [0, 0, 0], g); continue; } }
    mesh(new THREE.BoxGeometry(1.0, 1.9, .1), win, [x, y, d / 2 + .02], [0, 0, 0], g); mesh(new THREE.BoxGeometry(1.25, .12, .2), trim, [x, y - 1.0, d / 2 + .06], [0, 0, 0], g); mesh(new THREE.BoxGeometry(1.2, .14, .14), trim, [x, y + 1.02, d / 2 + .05], [0, 0, 0], g);
    if (f > 0) for (const s of [-1, 1]) mesh(new THREE.BoxGeometry(.5, 1.9, .06), shutter, [x + s * .78, y, d / 2 + .05], [0, s * .25, 0], g); if (f === 1 && o.balcony) mesh(new THREE.BoxGeometry(1.4, .6, .5), mat(0x1a1a1a, .5, .5), [x, y - .75, d / 2 + .3], [0, 0, 0], g); }
  for (let c = 0; c < cols; c++) { const x = -w / 2 + (c + .5) * w / cols; mesh(new THREE.BoxGeometry(.9, 1.1, .9), slate, [x, h + 1.0, d / 2 - .9], [0, 0, 0], g); mesh(new THREE.BoxGeometry(.55, .7, .05), win, [x, h + 1.0, d / 2 - .43], [0, 0, 0], g); }
  return g; }
export function palace(o = {}) { const g = new THREE.Group(), wall = mat(0xe0d4b8, .85), trim = mat(0xf0e8d4, .8), slate = mat(0x485058, .8), win = o.winMat || N.toon(0x2a3440), W = 140, Hh = 16, D = 18;
  mesh(new THREE.BoxGeometry(W, Hh, D), wall, [0, Hh / 2, 0], [0, 0, 0], g); mesh(new THREE.BoxGeometry(W + .4, .5, D + .4), trim, [0, Hh, 0], [0, 0, 0], g);
  const sh = new THREE.Shape(); sh.moveTo(-D / 2, 0); sh.lineTo(-D / 2 + 3, 5); sh.lineTo(D / 2 - 3, 5); sh.lineTo(D / 2, 0); const rg = new THREE.ExtrudeGeometry(sh, { depth: W, bevelEnabled: false }); rg.translate(0, 0, -W / 2); mesh(rg, slate, [0, Hh + .2, 0], [0, Math.PI / 2, 0], g);
  for (let c = 0; c < 36; c++) { const x = -W / 2 + 2 + c * 3.9; if (Math.abs(x) < 9) continue; for (let f = 0; f < 3; f++) { mesh(new THREE.BoxGeometry(1.4, 2.8, .12), win, [x, 2.6 + f * 4.8, D / 2 + .03], [0, 0, 0], g); mesh(new THREE.BoxGeometry(1.7, .2, .25), trim, [x, 4.15 + f * 4.8, D / 2 + .1], [0, 0, 0], g); } mesh(new THREE.BoxGeometry(.4, Hh, .3), trim, [x + 1.95, Hh / 2, D / 2 + .12], [0, 0, 0], g); }
  // central pavilion with square dome + flagpole
  mesh(new THREE.BoxGeometry(18, 24, D + 4), wall, [0, 12, 0], [0, 0, 0], g); mesh(new THREE.BoxGeometry(18.6, .6, D + 4.6), trim, [0, 24, 0], [0, 0, 0], g);
  for (let c = 0; c < 4; c++) mesh(new THREE.CylinderGeometry(.55, .6, 15, 12), trim, [-6 + c * 4, 7.5, D / 2 + 2.6], [0, 0, 0], g);
  for (let c = 0; c < 3; c++) { mesh(new THREE.BoxGeometry(2.4, 5.2, .15), c === 1 ? mat(0x3a2418, .7) : win, [-4 + c * 4, 2.6, D / 2 + 2.05], [0, 0, 0], g); mesh(new THREE.BoxGeometry(2, 3, .12), win, [-4 + c * 4, 18, D / 2 + 2.05], [0, 0, 0], g); }
  const pedi = new THREE.Shape(); pedi.moveTo(-9, 0); pedi.lineTo(0, 4); pedi.lineTo(9, 0); mesh(new THREE.ExtrudeGeometry(pedi, { depth: 1, bevelEnabled: false }), trim, [0, 15.2, D / 2 + 2], [0, 0, 0], g);
  const dome = mesh(new THREE.ConeGeometry(12, 9, 4), slate, [0, 28.5, 0], [0, Math.PI / 4, 0], g); dome.scale.set(1, 1, 1.0);
  mesh(new THREE.BoxGeometry(2.2, 2.4, 2.2), slate, [0, 34, 0], [0, 0, 0], g);
  const fl = o.flag || N.triFlag(5, 3.4); const pl = N.pole(8, fl); pl.position.set(0, 35.2, 0); g.add(pl); g.userData.flag = fl; g.userData.pole = pl; g.userData.flagTop = V3(0, 43.2, 0);
  return g; }
export function cottage(o = {}) { const g = new THREE.Group(), r = rng(o.seed || 1), w = o.w || 7, d = o.d || 5, h = o.h || 3.2, wall = mat(o.col ?? [0xd8c8a8, 0xc8b898, 0xe0d0b4][Math.floor(r() * 3)], .95), roof = L.pbr('clay_roof_tiles', [2, 1], { color: o.roof ?? 0xa86a4a });
  mesh(new THREE.BoxGeometry(w, h, d), wall, [0, h / 2, 0], [0, 0, 0], g);
  const sh = new THREE.Shape(); sh.moveTo(-d / 2 - .4, 0); sh.lineTo(0, d * .45); sh.lineTo(d / 2 + .4, 0); const rg = new THREE.ExtrudeGeometry(sh, { depth: w + .5, bevelEnabled: false }); rg.translate(0, 0, -w / 2 - .25); mesh(rg, o.thatch ? mat(0x9a8a5a, 1) : roof, [0, h, 0], [0, Math.PI / 2, 0], g);
  if (o.ruin) { mesh(new THREE.BoxGeometry(w * .4, .2, d * .6), mat(0x3a2a1a, 1), [w * .2, h + .5, 0], [0, 0, .4], g); }
  mesh(new THREE.BoxGeometry(1.1, 2.1, .1), mat(o.doorCol ?? 0x5a3a22, .8), [-w * .18, 1.05, d / 2 + .03], [0, 0, 0], g);
  const win = o.winMat || N.toon(0x2a3038); for (const x of [w * .18, w * .38]) { mesh(new THREE.BoxGeometry(.9, 1.0, .1), win, [x, 1.6, d / 2 + .03], [0, 0, 0], g); for (const s of [-1, 1]) mesh(new THREE.BoxGeometry(.45, 1.0, .06), mat(o.shutter ?? 0x4a6a8a, .8), [x + s * .68, 1.6, d / 2 + .05], [0, 0, 0], g); }
  mesh(new THREE.BoxGeometry(.8, 2.2, .8), wall, [w / 2 - .7, h + d * .3, -d * .15], [0, 0, 0], g); g.userData.chimney = V3(w / 2 - .7, h + d * .3 + 1.2, -d * .15); g.userData.door = V3(-w * .18, 0, d / 2 + .6);
  return g; }
export function church() { const g = new THREE.Group(), wall = mat(0xc8bca0, .9), roof = mat(0x4a5058, .8);
  mesh(new THREE.BoxGeometry(18, 8, 9), wall, [0, 4, 0], [0, 0, 0], g); const sh = new THREE.Shape(); sh.moveTo(-5, 0); sh.lineTo(0, 4.5); sh.lineTo(5, 0); const rg = new THREE.ExtrudeGeometry(sh, { depth: 18.4, bevelEnabled: false }); rg.translate(0, 0, -9.2); mesh(rg, roof, [0, 8, 0], [0, Math.PI / 2, 0], g);
  mesh(new THREE.BoxGeometry(4.5, 16, 4.5), wall, [11, 8, 0], [0, 0, 0], g); mesh(new THREE.ConeGeometry(3.4, 9, 4), roof, [11, 20.5, 0], [0, Math.PI / 4, 0], g); mesh(new THREE.BoxGeometry(.15, 1.6, .15), mat(0x2a2a2a, .5, .5), [11, 25.8, 0], [0, 0, 0], g); mesh(new THREE.BoxGeometry(.15, .15, .9), mat(0x2a2a2a, .5, .5), [11, 26.1, 0], [0, 0, 0], g);
  for (const x of [-5, 0, 5]) mesh(new THREE.BoxGeometry(1.1, 3, .1), N.toon(0x2a3048), [x, 4.4, 4.53], [0, 0, 0], g); mesh(new THREE.BoxGeometry(1.6, 3, .1), mat(0x4a2a1a, .8), [13.27, 1.5, 0], [0, Math.PI / 2, 0], g); return g; }
export function cabin(o = {}) { const g = new THREE.Group(), log = mat(o.col ?? 0x7a5a3a, .9), w = o.w || 5, d = o.d || 4, h = 2.4;
  for (let i = 0; i < 8; i++) { const y = .16 + i * .3; mesh(new THREE.CylinderGeometry(.16, .16, w + .4, 8), log, [0, y, d / 2], [0, 0, Math.PI / 2], g); mesh(new THREE.CylinderGeometry(.16, .16, w + .4, 8), log, [0, y, -d / 2], [0, 0, Math.PI / 2], g); mesh(new THREE.CylinderGeometry(.16, .16, d + .4, 8), log, [w / 2, y + .15, 0], [Math.PI / 2, 0, 0], g); mesh(new THREE.CylinderGeometry(.16, .16, d + .4, 8), log, [-w / 2, y + .15, 0], [Math.PI / 2, 0, 0], g); }
  mesh(new THREE.BoxGeometry(w - .2, h, d - .2), mat(0x4a3420, 1), [0, h / 2, 0], [0, 0, 0], g);
  if (!o.unfinished) { const sh = new THREE.Shape(); sh.moveTo(-d / 2 - .5, 0); sh.lineTo(0, 1.6); sh.lineTo(d / 2 + .5, 0); const rg = new THREE.ExtrudeGeometry(sh, { depth: w + .6, bevelEnabled: false }); rg.translate(0, 0, -w / 2 - .3); mesh(rg, mat(0x6a5a40, 1), [0, h + .2, 0], [0, Math.PI / 2, 0], g); }
  mesh(new THREE.BoxGeometry(1, 1.9, .1), mat(0x2a1a10, 1), [0, .95, d / 2 + .18], [0, 0, 0], g); return g; }
export function palisade(w, d, h = 3.2, gate = 4) { const g = new THREE.Group(), m = mat(0x6a5038, .9), r = rng(7);
  const side = (x0, z0, x1, z1, skipMid) => { const len = Math.hypot(x1 - x0, z1 - z0), n = Math.floor(len / .34); for (let i = 0; i <= n; i++) { const k = i / n, x = lerp(x0, x1, k), z = lerp(z0, z1, k); if (skipMid && Math.abs(k - .5) * len < gate / 2) continue; const hh = h + (r() - .5) * .4; mesh(new THREE.CylinderGeometry(.16, .17, hh, 6), m, [x, hh / 2, z], [0, 0, 0], g); mesh(new THREE.ConeGeometry(.16, .4, 6), m, [x, hh + .2, z], [0, 0, 0], g); } };
  side(-w / 2, -d / 2, w / 2, -d / 2); side(-w / 2, d / 2, w / 2, d / 2); side(-w / 2, -d / 2, -w / 2, d / 2); side(w / 2, -d / 2, w / 2, d / 2, true);
  for (const [x, z] of [[-w / 2, -d / 2], [w / 2, d / 2]]) { mesh(new THREE.BoxGeometry(4, 3, 4), m, [x, 4.5, z], [0, 0, 0], g); for (const [a, b] of [[-1.6, -1.6], [1.6, -1.6], [-1.6, 1.6], [1.6, 1.6]]) mesh(new THREE.CylinderGeometry(.18, .18, 3, 6), m, [x + a, 1.5, z + b], [0, 0, 0], g); mesh(new THREE.ConeGeometry(3.3, 1.6, 4), mat(0x5a4a34, 1), [x, 6.8, z], [0, Math.PI / 4, 0], g); }
  return g; }
// Les Invalides: long facade, central portal, gilded dome behind
export function invalides(o = {}) { const g = new THREE.Group(), stone = mat(0xd8ceb4, .85), trim = mat(0xece4d0, .8), slate = mat(0x4a525a, .8), gold = toon(0xe0b048, { emissive: 0x3a2808 }), win = o.winMat || N.toon(0x2a3440);
  const FW = 190, FH = 18, FD = 14; mesh(new THREE.BoxGeometry(FW, FH, FD), stone, [0, FH / 2, 0], [0, 0, 0], g); mesh(new THREE.BoxGeometry(FW + .6, .7, FD + .6), trim, [0, FH, 0], [0, 0, 0], g);
  const sh = new THREE.Shape(); sh.moveTo(-FD / 2, 0); sh.lineTo(-FD / 2 + 2.5, 5); sh.lineTo(FD / 2 - 2.5, 5); sh.lineTo(FD / 2, 0); const rg = new THREE.ExtrudeGeometry(sh, { depth: FW, bevelEnabled: false }); rg.translate(0, 0, -FW / 2); mesh(rg, slate, [0, FH + .3, 0], [0, Math.PI / 2, 0], g);
  for (let c = 0; c < 44; c++) { const x = -FW / 2 + 3 + c * 4.3; if (Math.abs(x) < 13) continue; for (let f = 0; f < 4; f++) mesh(new THREE.BoxGeometry(1.4, 2.3, .12), win, [x, 2.4 + f * 4.2, FD / 2 + .03], [0, 0, 0], g); mesh(new THREE.BoxGeometry(1.1, 1.4, 1.2), slate, [x, FH + 2.2, FD / 2 - 1.4], [0, 0, 0], g); }
  for (const x of [-FW / 2 + 6, FW / 2 - 6]) mesh(new THREE.BoxGeometry(12, FH + 2, FD + 2), stone, [x, (FH + 2) / 2, 0], [0, 0, 0], g);
  mesh(new THREE.BoxGeometry(24, FH + 8, FD + 3), stone, [0, (FH + 8) / 2, 0], [0, 0, 0], g); const arch = mesh(new THREE.CylinderGeometry(4, 4, .4, 24, 1, false, 0, Math.PI), mat(0x2a2420, .9), [0, 10, FD / 2 + 1.6], [Math.PI / 2, Math.PI / 2, 0], g); mesh(new THREE.BoxGeometry(8, 10, .3), mat(0x2a2420, .9), [0, 5, FD / 2 + 1.6], [0, 0, 0], g);
  const pedi = new THREE.Shape(); pedi.moveTo(-12, 0); pedi.lineTo(0, 6); pedi.lineTo(12, 0); mesh(new THREE.ExtrudeGeometry(pedi, { depth: 1, bevelEnabled: false }), trim, [0, FH + 8, FD / 2 + .4], [0, 0, 0], g);
  for (const s of [-1, 1]) for (let c = 0; c < 2; c++) mesh(new THREE.CylinderGeometry(.7, .75, FH + 6, 12), trim, [s * (7 + c * 3.5), (FH + 6) / 2, FD / 2 + 1.8], [0, 0, 0], g);
  // dome church behind
  const D = new THREE.Group(); D.position.set(0, 0, -95); g.add(D); mesh(new THREE.BoxGeometry(56, 26, 56), stone, [0, 13, 0], [0, 0, 0], D); mesh(new THREE.BoxGeometry(57, 1, 57), trim, [0, 26, 0], [0, 0, 0], D);
  for (let c = 0; c < 8; c++) mesh(new THREE.CylinderGeometry(.9, 1, 22, 12), trim, [-14 + c * 4, 11, 29], [0, 0, 0], D); const ped2 = new THREE.Shape(); ped2.moveTo(-17, 0); ped2.lineTo(0, 7); ped2.lineTo(17, 0); mesh(new THREE.ExtrudeGeometry(ped2, { depth: 1, bevelEnabled: false }), trim, [0, 26.5, 28.4], [0, 0, 0], D);
  mesh(new THREE.CylinderGeometry(20, 21, 22, 40), stone, [0, 37, 0], [0, 0, 0], D); for (let c = 0; c < 40; c++) { const a = c / 40 * Math.PI * 2; mesh(new THREE.CylinderGeometry(.75, .8, 16, 8), trim, [Math.cos(a) * 21.5, 36, Math.sin(a) * 21.5], [0, 0, 0], D); if (c % 2) mesh(new THREE.BoxGeometry(1.6, 4, .3), win, [Math.cos(a) * 20.3, 37, Math.sin(a) * 20.3], [0, -a + Math.PI / 2, 0], D); }
  mesh(new THREE.CylinderGeometry(22.3, 22.3, 1.2, 40), trim, [0, 48, 0], [0, 0, 0], D);
  const dg = new THREE.SphereGeometry(20, 40, 20, 0, Math.PI * 2, 0, Math.PI / 2); const dome = mesh(dg, gold, [0, 48.5, 0], [0, 0, 0], D); dome.scale.set(1, 1.45, 1);
  for (let c = 0; c < 12; c++) { const a = c / 12 * Math.PI * 2; const rib = mesh(new THREE.TorusGeometry(20.1, .35, 6, 20, Math.PI / 2), toon(0x8a6a2a), [0, 48.5, 0], [0, -a, 0], D); rib.scale.set(1, 1.45, 1); rib.rotation.set(0, a, Math.PI / 2 * 0); rib.rotation.order = 'YXZ'; rib.rotation.set(0, a, 0); rib.geometry.rotateX(0); }
  mesh(new THREE.CylinderGeometry(3.2, 3.6, 7, 16), gold, [0, 80.5, 0], [0, 0, 0], D); mesh(new THREE.SphereGeometry(3.2, 16, 10, 0, Math.PI * 2, 0, Math.PI / 2), gold, [0, 84, 0], [0, 0, 0], D);
  mesh(new THREE.ConeGeometry(1.2, 12, 10), gold, [0, 92, 0], [0, 0, 0], D); mesh(new THREE.SphereGeometry(.8, 10, 8), gold, [0, 98.4, 0], [0, 0, 0], D); mesh(new THREE.BoxGeometry(.4, 3, .4), gold, [0, 100.5, 0], [0, 0, 0], D); mesh(new THREE.BoxGeometry(1.8, .4, .4), gold, [0, 101.2, 0], [0, 0, 0], D);
  g.userData.dome = D; return g; }
// ---------- interiors ----------
export function interior(w, d, h, o = {}) { const g = new THREE.Group(), wall = mat(o.wall ?? 0xc8bca0, .9), fl = L.pbr('old_wood_floor', [w / 3, d / 3], { color: o.floor ?? 0x8a6a4a }), pan = mat(o.panel ?? 0x5a3a22, .8);
  mesh(new THREE.BoxGeometry(w, .1, d), fl, [0, -.05, 0], [0, 0, 0], g); mesh(new THREE.BoxGeometry(w, .1, d), mat(o.ceil ?? 0xb8ac94, .9), [0, h + .05, 0], [0, 0, 0], g);
  const walls = [[0, h / 2, -d / 2, w, 0], [-w / 2, h / 2, 0, d, Math.PI / 2], [w / 2, h / 2, 0, d, Math.PI / 2], [0, h / 2, d / 2, w, 0]];
  walls.forEach(([x, y, z, len, ry], i) => { const wm = mesh(new THREE.BoxGeometry(len, h, .2), wall, [x, y, z], [0, ry, 0], g); const inward = i === 0 ? [0, 0, 1] : i === 1 ? [1, 0, 0] : i === 2 ? [-1, 0, 0] : [0, 0, -1];
    mesh(new THREE.BoxGeometry(len, 1.0, .1), pan, [x + inward[0] * .14, .5, z + inward[2] * .14], [0, ry, 0], g); mesh(new THREE.BoxGeometry(len, .1, .14), pan, [x + inward[0] * .16, 1.04, z + inward[2] * .16], [0, ry, 0], g); mesh(new THREE.BoxGeometry(len, .2, .14), mat(o.cornice ?? 0xe8dcc4, .8), [x + inward[0] * .16, h - .1, z + inward[2] * .16], [0, ry, 0], g); });
  return g; }
export function windowLit(w, h, col = 0xdde8f0) { const g = new THREE.Group(); const p = mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: col }), [0, 0, 0], [0, 0, 0], g); p.userData.noToon = true; const fr = mat(0xe8e0d0, .7);
  for (const [x, y, ww, hh] of [[0, h / 2, w + .2, .14], [0, -h / 2, w + .2, .14], [-w / 2, 0, .14, h], [w / 2, 0, .14, h], [0, 0, .08, h], [0, h / 6, w, .08], [0, -h / 6, w, .08]]) mesh(new THREE.BoxGeometry(ww, hh, .12), fr, [x, y, .05], [0, 0, 0], g); return g; }
export function painting(w, h, draw, frame = 0xb08a3a) { const cv = document.createElement('canvas'); cv.width = 256; cv.height = Math.round(256 * h / w); const x = cv.getContext('2d'); draw(x, cv.width, cv.height); const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; const g = new THREE.Group(); L.plate(w, h, t, g, [0, 0, .04]); mesh(new THREE.BoxGeometry(w + .16, h + .16, .06), mat(frame, .4, .7), [0, 0, 0], [0, 0, 0], g); return g; }
export const portraitDraw = (uniform = '#22386e', bg = '#3a2e22', hat = false) => (x, w, h) => { x.fillStyle = bg; x.fillRect(0, 0, w, h); const g = x.createRadialGradient(w / 2, h * .35, 10, w / 2, h * .4, w * .7); g.addColorStop(0, 'rgba(255,220,160,.35)'); g.addColorStop(1, 'rgba(0,0,0,0)'); x.fillStyle = g; x.fillRect(0, 0, w, h);
  x.fillStyle = uniform; x.beginPath(); x.moveTo(w * .15, h); x.quadraticCurveTo(w * .2, h * .6, w * .5, h * .58); x.quadraticCurveTo(w * .8, h * .6, w * .85, h); x.fill(); x.fillStyle = '#d8a882'; x.beginPath(); x.ellipse(w * .5, h * .4, w * .13, h * .14, 0, 0, 7); x.fill();
  x.fillStyle = '#2a1e16'; x.beginPath(); x.ellipse(w * .5, h * .3, w * .14, h * .08, 0, Math.PI, 0); x.fill(); x.fillRect(w * .44, h * .47, w * .12, h * .015); x.fillRect(w * .48, h * .49, w * .04, h * .05); x.fillStyle = '#f0e8d8'; x.fillRect(w * .45, h * .56, w * .1, h * .05); x.fillStyle = '#d8b04a'; x.fillRect(w * .2, h * .64, w * .12, h * .03); x.fillRect(w * .68, h * .64, w * .12, h * .03);
  if (hat) { x.fillStyle = '#121212'; x.beginPath(); x.moveTo(w * .25, h * .3); x.quadraticCurveTo(w * .5, h * .05, w * .75, h * .3); x.fill(); } };
export function trunk() { const g = new THREE.Group(); mesh(new THREE.BoxGeometry(1.0, .55, .6), mat(0x5a3a20, .8), [0, .275, 0], [0, 0, 0], g); const lid = new THREE.Group(); lid.position.set(0, .55, -.3); g.add(lid); mesh(new THREE.BoxGeometry(1.02, .12, .62), mat(0x4a2e18, .8), [0, .06, .31], [0, 0, 0], lid); for (const x of [-.35, .35]) mesh(new THREE.BoxGeometry(.06, .57, .62), mat(0x2a2a2a, .5, .6), [x, .28, 0], [0, 0, 0], g); g.userData.lid = lid; return g; }
export function bed() { const g = new THREE.Group(); mesh(new THREE.BoxGeometry(2, .3, .9), mat(0x6a4a2a, .8), [0, .4, 0], [0, 0, 0], g); mesh(new THREE.BoxGeometry(1.95, .15, .86), mat(0xe8e2d4, .9), [0, .62, 0], [0, 0, 0], g); mesh(new THREE.BoxGeometry(1.2, .1, .88), mat(0x3a4a6a, .9), [.3, .72, 0], [0, 0, 0], g); mesh(new THREE.BoxGeometry(.35, .12, .6), mat(0xf0ece4, .9), [-.75, .74, 0], [0, 0, 0], g); for (const x of [-.95, .95]) for (const z of [-.4, .4]) mesh(new THREE.BoxGeometry(.06, .4, .06), mat(0x6a4a2a, .8), [x, .2, z], [0, 0, 0], g); mesh(new THREE.BoxGeometry(.06, .9, .9), mat(0x6a4a2a, .8), [-1.0, .65, 0], [0, 0, 0], g); return g; }
export function bench(len = 2) { const g = new THREE.Group(), m = mat(0x6a4a2a, .9); mesh(new THREE.BoxGeometry(len, .06, .38), m, [0, .45, 0], [0, 0, 0], g); for (const x of [-len / 2 + .15, len / 2 - .15]) mesh(new THREE.BoxGeometry(.06, .45, .34), m, [x, .225, 0], [0, 0, 0], g); return g; }
export function candle() { const g = new THREE.Group(); mesh(new THREE.CylinderGeometry(.05, .06, .03, 12), mat(0xc9a24d, .3, .9), [0, .015, 0], [0, 0, 0], g); mesh(new THREE.CylinderGeometry(.018, .018, .16, 8), mat(0xf0e8d0, .6), [0, .11, 0], [0, 0, 0], g); const f = new THREE.Sprite(new THREE.SpriteMaterial({ map: L.FIRE_T, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true })); f.scale.set(.05, .09, 1); f.position.y = .22; g.add(f); return g; }
export function lampPost(lit = false) { const g = new THREE.Group(), m = mat(0x1a1a1a, .5, .5); mesh(new THREE.CylinderGeometry(.06, .09, 3.6, 8), m, [0, 1.8, 0], [0, 0, 0], g); mesh(new THREE.BoxGeometry(.9, .06, .06), m, [.3, 3.6, 0], [0, 0, 0], g); const lamp = new THREE.Group(); lamp.position.set(.6, 3.2, 0); g.add(lamp); mesh(new THREE.BoxGeometry(.3, .4, .3), m, [0, 0, 0], [0, 0, 0], lamp); const gl = mesh(new THREE.BoxGeometry(.24, .3, .24), new THREE.MeshBasicMaterial({ color: lit ? 0xffd890 : 0x8a8a80 }), [0, 0, 0], [0, 0, 0], lamp); gl.userData.noToon = true; g.userData.glass = gl; return g; }
export function rockIsland() { const g = new THREE.Group(), geo = new THREE.IcosahedronGeometry(1, 5), p = geo.attributes.position, r = rng(9);
  for (let i = 0; i < p.count; i++) { const v = V3(p.getX(i), p.getY(i), p.getZ(i)); const n = Math.sin(v.x * 5 + 1) * Math.cos(v.z * 4) * .12 + Math.sin(v.x * 13 + v.z * 9) * .05 + Math.sin(v.y * 7) * .06; v.multiplyScalar(1 + n); if (v.y > .45) v.y = .45 + (v.y - .45) * .35; p.setXYZ(i, v.x, v.y, v.z); }
  geo.computeVertexNormals(); const cols = []; for (let i = 0; i < p.count; i++) { const y = p.getY(i); const c = new THREE.Color(y > .42 ? 0x6a8a4a : y > .2 ? 0x7a6a52 : 0x5a4a3e); cols.push(c.r, c.g, c.b); } geo.setAttribute('color', new THREE.Float32BufferAttribute(cols, 3));
  const m = new THREE.Mesh(geo, new THREE.MeshToonMaterial({ vertexColors: true, gradientMap: GRAD, flatShading: true })); m.userData.noToon = true; m.scale.set(1400, 520, 1000); m.position.y = -140; m.castShadow = m.receiveShadow = true; g.add(m); return g; }
export function sea(set, col = 0x2a4a62, size = 6000) { const m = P.sea(size, col); set.add(m); return m; }
// ---------- lighting presets ----------
export const looks = {
  office: () => L.look('interior', null, 1.4, 1.6, 0xfff0dc, [-30, 20, 10], [0, 0, 0], [0xf0e8dc, 0x6a5a48]),
};
