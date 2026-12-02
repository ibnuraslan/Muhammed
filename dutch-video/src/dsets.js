// ===================== dsets.js: shared sets for the 1672 water-line film =====================
import * as L from './lib3.js';
import * as P from './props.js';
import * as X from './dutch.js';
const { THREE, S, cam, U, SKY, V3, at, mesh, mat, rng, lerp, clamp, ease, pose, facing, SETS, fx, camTo, GRAD } = L;
const { toon, ptoon } = X;
export const POS = { polder: [0, 0], town: [4000, 0], front: [8000, 0], sea: [12000, 0], hq: [0, 4000], utrecht: [4000, 4000], winter: [8000, 4000], modern: [12000, 4000] };
export const ct = (set, lt, d, a, b, fov = [35, 35], shake = 0) => { const o = SETS[set].position; camTo(lt, d, [a[0] + o.x, a[1] + o.y, a[2] + o.z, a[3] + o.x, a[4] + o.y, a[5] + o.z], [b[0] + o.x, b[1] + o.y, b[2] + o.z, b[3] + o.x, b[4] + o.y, b[5] + o.z], fov, shake); };
export const wp = (set, x, y, z) => { const o = SETS[set].position; return V3(x + o.x, y + o.y, z + o.z); };
export const light = (k, set, x, y, z, i, col = 0xffb060, dist = 18) => { const l = [L.pl1, L.pl2, L.pl3][k]; const p = wp(set, x, y, z); l.position.copy(p); l.intensity = i; l.color.set(col); l.distance = dist; l.decay = 1.5; };
export const hide = (...objs) => objs.flat(3).forEach(o => o && (o.position.y = -80));
export function skies() {
  const big = [[300, 560, 760, 330, 80], [1050, 500, 900, 300, 90], [1700, 590, 620, 340, 70]];
  SKY.day = L.paintSky('#3f78c0', '#dce8f2', '#ffffff', '#d8e0ea', '#97a6be', 3, { banks: big });
  SKY.morning = L.paintSky('#6a96c8', '#f2e2c8', '#fff6e4', '#dcd2c8', '#9aa0b0', 5, { sun: [1450, 760], banks: big });
  SKY.golden = L.paintSky('#5a7ab0', '#f4d098', '#fff0d0', '#e8c8a0', '#a08a8a', 7, { sun: [1500, 820], banks: big });
  SKY.dusk = L.paintSky('#2e3460', '#e8925a', '#ffcf98', '#c8807a', '#6a5a7a', 9, { sun: [640, 840] });
  SKY.night = L.paintSky('#070d1e', '#1e2a44', '#3a4a6e', '#28344e', '#161e30', 11, { stars: true });
  SKY.storm = L.paintSky('#2a3038', '#6a7078', '#8a9098', '#5a6068', '#3a3e46', 13, { banks: [[200, 400, 900, 380, 110], [900, 380, 1000, 360, 120], [1600, 420, 900, 380, 100]] });
  SKY.grey = L.paintSky('#7a8894', '#c8ccd0', '#e0e2e4', '#b0b4b8', '#8a8e94', 17);
  SKY.winter = L.paintSky('#8a9cb4', '#e4e8ee', '#f4f6f8', '#ccd4dc', '#9aa4b4', 19, { sun: [1300, 820] });
  SKY.wnight = L.paintSky('#0c1426', '#2e3c58', '#50607e', '#3a4864', '#222c44', 21, { stars: true });
  SKY.smoke = L.paintSky('#4a3a34', '#b0826a', '#d8b090', '#9a7468', '#5a4a48', 23);
  SKY.sea = L.paintSky('#5a84b8', '#e0e4e8', '#fcfcfc', '#d4d8e0', '#9aa2b2', 25, { banks: big });
}
// ---------- shared materials ----------
function rippleTex(base, hi, seed = 3, n = 140) { const cv = document.createElement('canvas'); cv.width = cv.height = 256; const x = cv.getContext('2d'), r = rng(seed); x.fillStyle = base; x.fillRect(0, 0, 256, 256);
  for (let i = 0; i < n; i++) { x.strokeStyle = hi; x.globalAlpha = .08 + r() * .22; x.lineWidth = 1 + r() * 1.5; const px = r() * 256, py = r() * 256, l = 8 + r() * 26; x.beginPath(); x.moveTo(px, py); x.quadraticCurveTo(px + l / 2, py - 2, px + l, py); x.stroke(); } x.globalAlpha = 1;
  const t = new THREE.CanvasTexture(cv); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; }
U.wTex = [];
export function waterMat(o = {}) { const t = rippleTex(o.base || '#5e7e8c', o.hi || '#c8dce4', o.seed || 3); t.repeat.set(...(o.rep || [60, 60])); U.wTex.push([t, o.flow || [.004, .002]]);
  const m = ptoon(0xffffff, { map: t, transparent: !!o.opacity, opacity: o.opacity ?? 1 }); m.polygonOffset = true; m.polygonOffsetFactor = o.off ?? -2; m.polygonOffsetUnits = (o.off ?? -2) * 2; return m; }
export function waterPlane(w, d, mt, parent, pos) { const m = mesh(new THREE.PlaneGeometry(w, d), mt, pos, [-Math.PI / 2, 0, 0], parent); m.userData.noToon = true; m.castShadow = false; m.receiveShadow = true; return m; }
function fieldTex(seed, o = {}) { const S2 = 2048, cv = document.createElement('canvas'); cv.width = cv.height = S2; const x = cv.getContext('2d'), r = rng(seed);
  x.fillStyle = o.base || '#6e8a46'; x.fillRect(0, 0, S2, S2); const cols = o.cols || ['#6e8a46', '#7a9650', '#86a058', '#62803e', '#8a9a52', '#a8a860', '#5e7a3a'];
  let xx = 0; while (xx < S2) { const w = 28 + r() * 46; let yy = 0; while (yy < S2) { const h = 240 + r() * 500; x.fillStyle = cols[Math.floor(r() * cols.length)]; x.fillRect(xx, yy, w, h); for (let k = 0; k < 40; k++) { x.fillStyle = `rgba(${r() < .5 ? '40,60,20' : '200,210,150'},${r() * .1})`; x.fillRect(xx + r() * w, yy + r() * h, 2 + r() * 4, 2 + r() * 8); } yy += h; x.fillStyle = o.ditch || '#4a6a70'; x.fillRect(xx, yy - 2, w, 3); } x.fillStyle = o.ditch || '#4a6a70'; x.fillRect(xx + w - 2, 0, 3, S2); xx += w; }
  const t = new THREE.CanvasTexture(cv); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; }
export function fieldGround(set, o = {}) { const t = fieldTex(o.seed || 5, o); const size = o.size || 3000; t.repeat.set(size / (o.tile || 700), size / (o.tile || 700));
  const m = ptoon(0xffffff, { map: t }); m.polygonOffset = true; m.polygonOffsetFactor = 4; m.polygonOffsetUnits = 8; const g = mesh(new THREE.PlaneGeometry(size, size), m, [0, 0, 0], [-Math.PI / 2, 0, 0], set); g.userData.noToon = true; g.castShadow = false; g.receiveShadow = true;
  if (o.detail !== false) { const dt = detailTex(o.snow); dt.repeat.set(size / 3, size / 3); const dm = ptoon(0xffffff, { map: dt, transparent: true, depthWrite: false }); const d = mesh(new THREE.PlaneGeometry(size, size), dm, [0, .02, 0], [-Math.PI / 2, 0, 0], set); d.userData.noToon = true; d.castShadow = false; d.receiveShadow = true; d.renderOrder = -1; g.userData.detail = d; }
  return g; }
let DT = {}; function detailTex(snow) { if (DT[!!snow]) return DT[!!snow]; const cv = document.createElement('canvas'); cv.width = cv.height = 128; const x = cv.getContext('2d'), r = rng(12);
  for (let i = 0; i < 420; i++) { const px = r() * 128, py = r() * 128, l = 3 + r() * 6; x.strokeStyle = snow ? (r() < .6 ? 'rgba(120,140,170,.25)' : 'rgba(255,255,255,.5)') : (r() < .6 ? 'rgba(30,50,15,.35)' : 'rgba(210,225,150,.28)'); x.lineWidth = 1.2; x.beginPath(); x.moveTo(px, py); x.lineTo(px + (r() - .5) * 2.5, py - l); x.stroke(); }
  const t = new THREE.CanvasTexture(cv); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return DT[!!snow] = t; }
function noiseTex(c1, c2, seed = 2, n = 3000) { const cv = document.createElement('canvas'); cv.width = cv.height = 256; const x = cv.getContext('2d'), r = rng(seed); x.fillStyle = c1; x.fillRect(0, 0, 256, 256); for (let i = 0; i < n; i++) { x.fillStyle = c2; x.globalAlpha = r() * .25; x.fillRect(r() * 256, r() * 256, 2 + r() * 3, 2 + r() * 3); } const t = new THREE.CanvasTexture(cv); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; return t; }
const GR = {}; export const grassMat = (rep = [20, 4], col = '#6a8a44') => { const k = col + rep; if (!GR[k]) { const t = noiseTex(col, '#2a3a1a', 4); t.repeat.set(...rep); GR[k] = toon(0xffffff, { map: t }); } return GR[k]; };
export const snowMat = (rep = [20, 4]) => { const t = noiseTex('#eef2f6', '#9aa8c0', 6, 1500); t.repeat.set(...rep); return toon(0xffffff, { map: t }); };
// dike along x (profile in z), segment from x0 to x1; returns group. Top at y=h; o.snow for winter
export function dikeSeg(x0, x1, o = {}) { const g = new THREE.Group(), h = o.h || 3, b = o.b || 7, tw = o.tw || 2, len = x1 - x0; const sh = new THREE.Shape(); sh.moveTo(-b, 0); sh.lineTo(-tw, h); sh.lineTo(tw, h); sh.lineTo(b, 0); sh.closePath();
  const geo = new THREE.ExtrudeGeometry(sh, { depth: len, bevelEnabled: false }); geo.rotateY(Math.PI / 2); geo.translate(x0, 0, 0);
  // fix UVs so the grass texture tiles in metres
  const p = geo.attributes.position, uv = geo.attributes.uv; for (let i = 0; i < p.count; i++) uv.setXY(i, p.getX(i) / 6, (p.getZ(i) + p.getY(i)) / 6);
  const m = o.snow ? snowMat([1, 1]) : grassMat([1, 1], o.col || '#6a8a44'); m.map.repeat.set(1, 1); const dm = mesh(geo, m, [0, 0, 0], [0, 0, 0], g);
  const road = mesh(new THREE.BoxGeometry(len, .12, tw * 1.6), toon(o.snow ? 0xe8ecf2 : 0xa08a62), [x0 + len / 2, h + .02, 0], [0, 0, 0], g); road.receiveShadow = true;
  g.userData.h = h; return g; }
// cascade of water pouring through a gap: from (z0,y0) to (z1,y1), width w
export function cascade(w, z0, y0, z1, y1) { const t = rippleTex('#7a9aa8', '#f2fafc', 9, 500); t.repeat.set(2, 3); U.wTex.push([t, [0, -.06]]); const m = ptoon(0xffffff, { map: t, side: THREE.DoubleSide });
  const len = Math.hypot(z1 - z0, y1 - y0), ang = Math.atan2(y0 - y1, z1 - z0); const g = new THREE.Group(); const pl = mesh(new THREE.PlaneGeometry(w, len, 1, 8), m, [0, (y0 + y1) / 2, (z0 + z1) / 2], [-Math.PI / 2 + ang, 0, 0], g); pl.userData.noToon = true;
  const pp = pl.geometry.attributes.position; for (let i = 0; i < pp.count; i++) { const v = pp.getY(i) / len + .5; pp.setZ(i, Math.sin(v * Math.PI) * .6); } pl.geometry.computeVertexNormals();
  const foam = fx(L.smoke(V3(), { n: 24, color: 0xf2f6f8, wind: [0, 1.2], rise: 1.5, size: 1.2, grow: 2.5, life: 1.6, opacity: .7 })); g.userData.foam = foam; g.userData.foot = V3(0, y1 + .2, z1); return g; }
// ---------- people factories ----------
export function crowd(n, seed, mk) { return [...Array(n)].map((_, i) => mk(i, seed + i)); }
U.fires = [];
export function regFires(list) { list.forEach(m => { if (m.userData.flame) U.fires.push(m.userData.flame); }); }
// per-frame animation of shared things (water flow, torch fires, mills)
export function tick(t) { U.wTex.forEach(([tx, f]) => { tx.offset.set((t * f[0]) % 1, (t * f[1]) % 1); }); U.fires.forEach(f => f.userData.update(t)); (U.mills || []).forEach(m => m.userData.update(t, m.userData.speed ?? 1)); (U.flagsAll || []).forEach(f => f.userData.update(t, .15)); }
const mills = (...m) => { U.mills = U.mills || []; U.mills.push(...m); };
const flags = (...f) => { U.flagsAll = U.flagsAll || []; U.flagsAll.push(...f); };
export function poleFlag(h, stripes, o = {}) { const g = new THREE.Group(); mesh(new THREE.CylinderGeometry(.05, .07, h, 8), mat(0x5a4030, .8), [0, h / 2, 0], [0, 0, 0], g); mesh(new THREE.SphereGeometry(.09, 8, 6), mat(0xc9a24d, .3, .9), [0, h + .04, 0], [0, 0, 0], g); const f = L.flag(o.w || 1.6, o.h || 1.05, Array.isArray(stripes) ? stripes : ['#fff'], Array.isArray(stripes) ? {} : { draw: stripes }); f.position.set(.05, h - .02, 0); g.add(f); g.userData.flag = f; flags(f); return g; }
// carried standard (flag on a staff held by an ensign) - attach to figure's hand
export function ensign(m, stripes) { const p = new THREE.Group(); mesh(new THREE.CylinderGeometry(.025, .03, 3.2, 6), mat(0x5a4030, .8), [0, .9, 0], [0, 0, 0], p); const f = L.flag(1.3, 1.0, Array.isArray(stripes) ? stripes : ['#fff'], Array.isArray(stripes) ? {} : { draw: stripes }); f.position.set(.03, 2.48, 0); p.add(f); flags(f); const hg = new THREE.Group(); hg.position.set(.005, -.3, 0); m.userData.rig.arms[1].el.add(hg); hg.add(p); m.userData.pike = hg; return f; }
export const farmers = (n, seed, o = {}) => crowd(n, seed, (i, s) => X.figure({ u: i % 3 === 2 && o.women !== false ? 'woman' : 'farmer', seed: s, ...(o.f ? o.f(i) : {}) }));
export const frenchmen = (n, seed, o = {}) => crowd(n, seed, (i, s) => X.figure({ u: 'french', seed: s, pike: o.pikes && i % 4 === 3, ...(o.f ? o.f(i) : {}) }));
export const dutchmen = (n, seed, o = {}) => crowd(n, seed, (i, s) => X.figure({ u: 'dutch', seed: s, pike: o.pikes && i % 4 === 3, coat: o.coat, ...(o.f ? o.f(i) : {}) }));
const addAll = (g, list) => { list.flat().forEach(m => g.add(m)); return list; };

// ===================== POLDER near Schoonhoven (summer) =====================
// dike along x at z=-30 (river Lek to the north, polder to the south). Breach at x=0, sluice at x=60, town on a terp at x=-200..-95
export const DZ = -30;
export function polderSet() { const g = L.addSet('polder', ...POS.polder); fieldGround(g, { seed: 5 });
  const dk = o => { const d = dikeSeg(o[0], o[1]); d.position.z = DZ; g.add(d); return d; };
  U.dikeL = dk([-1500, -5]); U.dikeR1 = dk([5, 56.4]); U.dikeR2 = dk([63.6, 1500]); U.plug = dk([-5, 5]);
  const far = dikeSeg(-1500, 1500); far.position.z = -200; g.add(far);
  U.river = waterPlane(3000, 160, waterMat({ base: '#5a7a88', hi: '#d0e2ea', rep: [90, 5], flow: [.01, 0] }), g, [0, 1.8, -115.7]);
  U.pw = mesh(new THREE.CircleGeometry(1, 72), waterMat({ base: '#6a8a92', hi: '#d8e8ec', rep: [3, 3], flow: [.002, .001], seed: 7 }), [0, .5, DZ + 7], [-Math.PI / 2, 0, 0], g); U.pw.userData.noToon = true; U.pw.castShadow = false;
  U.pw.material.map.repeat.set(1, 1); U.pwTex = U.pw.material.map;
  U.flood = (R, level = .5) => { U.pw.visible = R > .1; U.pw.scale.set(Math.max(.1, R), Math.max(.1, R), 1); U.pw.position.y = level; U.pwTex.repeat.set(R / 18, R / 18); U.pwTex.offset.set(.5 - R / 36, .5 - R / 36); };
  U.casc = cascade(9, DZ - 5.7, 1.8, DZ + 6, .45); g.add(U.casc);
  // sluice
  U.sl = X.sluice({ h: 3, w: 4, d: 14 }); at(U.sl, 60, 0, DZ); g.add(U.sl);
  U.slChan = waterPlane(4, 12.6, waterMat({ base: '#5e7e8c', rep: [1, 4], flow: [0, .02] }), g, [60, .3, DZ + .9]);
  U.slCasc = cascade(4, DZ - 5.6, 1.8, DZ + 2, .35); U.slCasc.position.x = 60; g.add(U.slCasc);
  U.canal = waterPlane(5, 120, waterMat({ base: '#5e7e8c', rep: [1, 20], flow: [0, .01] }), g, [60, .25, DZ + 67]);
  // farm: farmhouse, hay barrack, willows, fences, cows
  U.farm = X.farmhouse({ seed: 2 }); at(U.farm, -30, 0, 30, -Math.PI / 2 + .1); g.add(U.farm);
  U.hay = X.hayBarrack(); at(U.hay, -12, 0, 22); g.add(U.hay); const hay2 = X.hayBarrack({ hy: 1.6 }); at(hay2, -46, 0, 50); g.add(hay2);
  for (let i = 0; i < 16; i++) { const w = X.willow(i + 3); at(w, -52 + (i % 2) * 1.5, 0, -16 + i * 9); g.add(w); }
  for (let i = 0; i < 26; i++) { const p = X.poplar(i + 40); at(p, -260 + i * 22, 0, 130 + (i % 2) * 2); g.add(p); }
  for (let i = 0; i < 6; i++) { const f = X.fencePosts(24); at(f, 10 + i * 0, 0, 40 + i * 6, 0); f.position.x = 22; f.rotation.y = 0; if (i % 2) g.add(f); }
  U.cows = [...Array(7)].map((_, i) => { const c = X.cow(i + 1); at(c, 6 + (i % 4) * 7 + (i > 3 ? 3 : 0), 0, 52 + Math.floor(i / 4) * 9 + (i % 2) * 2, i * .9); g.add(c); return c; });
  // windmills
  U.mill = X.windmill({ cloth: true }); at(U.mill, 45, 0, 38, Math.PI); g.add(U.mill); U.mill.userData.cap.rotation.y = Math.PI / 2 - .3;
  U.mill2 = X.windmill({ h: 12 }); at(U.mill2, 220, 0, 160, 0); g.add(U.mill2); U.mill3 = X.windmill({ h: 13, cloth: true }); at(U.mill3, -320, 0, 200, 0); g.add(U.mill3); U.mill4 = X.windmill({ h: 12 }); at(U.mill4, 420, 0, 60, 0); g.add(U.mill4); mills(U.mill, U.mill2, U.mill3, U.mill4);
  // town on a terp (Schoonhoven)
  const tp = new THREE.Shape(); tp.moveTo(-60, 0); tp.lineTo(-52, 1.6); tp.lineTo(52, 1.6); tp.lineTo(60, 0); tp.closePath(); const tg = new THREE.ExtrudeGeometry(tp, { depth: 64, bevelEnabled: false }); tg.translate(0, 0, -32); const terp = mesh(tg, grassMat([20, 6], '#7a8a58'), [-150, 0, 0], [0, 0, 0], g);
  mesh(new THREE.BoxGeometry(100, .1, 6), toon(0x9a9284), [-150, 1.62, 2], [0, 0, 0], g);
  U.houses = []; for (let i = 0; i < 12; i++) { const h = X.gableHouse({ seed: 30 + i, w: 5.5 + (i % 3), h: 6 + (i % 2) * 2, d: 9 }); at(h, -196 + i * 7.6, 1.6, -2, 0); g.add(h); U.houses.push(h); }
  for (let i = 0; i < 12; i++) { const h = X.gableHouse({ seed: 60 + i, w: 5.5 + (i % 2), h: 6 + (i % 3), d: 9 }); at(h, -192 + i * 7.6, 1.6, 6, Math.PI); g.add(h); U.houses.push(h); }
  U.church = X.church({ th: 30 }); at(U.church, -150, 1.6, -18, 0); g.add(U.church);
  // people
  U.crowd = addAll(g, farmers(14, 100, { f: i => ({ torch: i % 3 === 0, fork: i % 3 === 1 }) })); regFires(U.crowd);
  U.officials = addAll(g, crowd(2, 150, (i, s) => X.figure({ u: 'official', seed: s })));
  U.diggers = addAll(g, dutchmen(6, 160, { f: i => ({ spade: i < 4, musket: i >= 4 }) }));
  U.fam = addAll(g, [X.figure({ u: 'farmer', seed: 181, hat: 'felt' }), X.figure({ u: 'woman', seed: 182 }), X.figure({ u: 'farmer', seed: 183, child: true, hat: 'cap' }), X.figure({ u: 'woman', seed: 184, child: true })]);
  U.pHorse = X.horse({ col: 0x6a4a2a, saddle: false }); g.add(U.pHorse); U.pCart = X.cart({ seed: 3 }); g.add(U.pCart);
  U.pBoat = X.boat({ len: 7, cargo: 4 }); g.add(U.pBoat);
  U.flood(0); hide(U.pBoat);
  return g; }

// ===================== FRONT: flooded belt, fortified town, causeway, river with gunboats =====================
export function frontSet(o = {}) { const g = L.addSet('front', ...POS.front); fieldGround(g, { seed: 9, cols: ['#62803e', '#6e8a46', '#7a9650'] });
  U.fw = waterPlane(3000, 3000, waterMat({ base: '#62828e', hi: '#d4e4ea', rep: [140, 140], flow: [.002, .001], seed: 11 }), g, [-1300, .5, 0]); U.fw.geometry = new THREE.PlaneGeometry(2800, 3000); U.fw.position.x = -1100 + 360;
  // dry land to the east (x > 250): plateau with a soft edge
  const pl = new THREE.Shape(); pl.moveTo(0, 0); pl.lineTo(14, 1.4); pl.lineTo(900, 1.4); pl.lineTo(900, 0); pl.closePath(); const pg = new THREE.ExtrudeGeometry(pl, { depth: 3000, bevelEnabled: false }); pg.translate(0, 0, -1500); mesh(pg, grassMat([200, 300], '#7a9050'), [255, 0, 0], [0, 0, 0], g);
  // causeway (raised dike road) from the fortress gate east to the dry land
  U.cause = dikeSeg(-70, 270, { h: 2.4, b: 5, tw: 2 }); g.add(U.cause);
  // river between two levees at z = 70..110 (higher water), boats on it
  for (const z of [70, 112]) { const d = dikeSeg(-1500, 1500, { h: 2.6, b: 5, tw: 1.6 }); d.position.z = z; g.add(d); }
  U.frRiver = waterPlane(3000, 38, waterMat({ base: '#557482', hi: '#d0e0e8', rep: [100, 2], flow: [.008, 0], seed: 13 }), g, [0, 1.6, 91]);
  // fortified town (bastioned earth ramparts), centre at x=-150
  const FX0 = -150; U.fortC = V3(FX0, 0, 0);
  const pts = []; for (let i = 0; i < 6; i++) { const a = i / 6 * Math.PI * 2 + Math.PI / 6; pts.push([FX0 + Math.cos(a) * 62, Math.sin(a) * 62]); }
  for (let i = 0; i < 6; i++) { const [x0, z0] = pts[i], [x1, z1] = pts[(i + 1) % 6]; const len = Math.hypot(x1 - x0, z1 - z0); const r = X.rampart(len + 4, { h: 4, b: 12, top: 5 }); r.position.set((x0 + x1) / 2, 0, (z0 + z1) / 2); r.rotation.y = -Math.atan2(z1 - z0, x1 - x0); g.add(r);
    const bs = new THREE.Shape(); bs.moveTo(-9, 0); bs.lineTo(0, 13); bs.lineTo(9, 0); bs.lineTo(0, -6); bs.closePath(); const bg = new THREE.ExtrudeGeometry(bs, { depth: 4.2, bevelEnabled: false }); bg.rotateX(-Math.PI / 2); const b = mesh(bg, toon(0x6a8a44), [x0, 0, z0], [0, 0, 0], g); b.rotation.y = -Math.atan2(z0, x0 - FX0) + Math.PI / 2; }
  const town = new THREE.Group(); town.position.set(FX0, 0, 0); g.add(town); mesh(new THREE.CylinderGeometry(56, 56, 1.4, 6), grassMat([30, 2], '#7a8a58'), [0, .7, 0], [0, Math.PI / 6, 0], town);
  for (let i = 0; i < 22; i++) { const r = rng(i + 5); const a = i / 22 * Math.PI * 2, rr = 18 + (i % 3) * 9; const h = X.gableHouse({ seed: 300 + i, w: 6, h: 6 + (i % 3) * 1.5, d: 9 }); at(h, Math.cos(a) * rr, 1.4, Math.sin(a) * rr, -a + Math.PI / 2 * 0 + (i % 2 ? Math.PI : 0) - Math.PI / 2); town.add(h); }
  const ch = X.church({ th: 26 }); at(ch, -6, 1.4, -4, .3); town.add(ch);
  const gate = new THREE.Group(); const bm = X.brickMat('#8a4a34', [3, 2]); mesh(new THREE.BoxGeometry(10, 9, 12), bm, [0, 4.5, 0], [0, 0, 0], gate); mesh(new THREE.BoxGeometry(.2, 4.2, 4), mat(0x1a1410, .9), [5.02, 2.1, 0], [0, 0, 0], gate); const gr = new THREE.Shape(); gr.moveTo(-6, 0); gr.lineTo(0, 5); gr.lineTo(6, 0); gr.closePath(); mesh(new THREE.ExtrudeGeometry(gr, { depth: 10.4, bevelEnabled: false }), X.tileMat('#8a3a2a', [4, 2]), [-5.2, 9, 0], [0, Math.PI / 2, 0], gate); at(gate, FX0 + 60, 0, 0); g.add(gate); U.fGate = gate;
  U.fFlag = poleFlag(7, X.flagsDraw.states); at(U.fFlag, FX0 + 60, 9, -4); g.add(U.fFlag);
  // battery on the causeway in front of the gate + bridge
  mesh(new THREE.BoxGeometry(14, 2.6, 6), toon(0x8a6a44), [FX0 + 72, 1.3, 0], [0, 0, 0], g);
  U.bat = X.rampart(10, { h: 1.4, b: 4, top: 1.6, parapet: false }); at(U.bat, -38, 2.4, 0, Math.PI / 2); g.add(U.bat);
  U.guns = [0, 1].map(i => { const c = X.cannon(); at(c, -44, 2.4, -2.5 + i * 5, 0); g.add(c); return c; });
  // half-drowned farms, trees, mills, stakes
  for (const [x, z, ry] of [[40, -60, .4], [120, -140, -.2], [-30, 170, 1.2], [160, 40, 2.0], [-60, -180, .1]]) { const f = X.farmhouse({ seed: Math.abs(x) }); at(f, x, 0, z, ry); g.add(f); }
  for (let i = 0; i < 40; i++) { const r = rng(i + 70); const w = X.willow(i + 70); at(w, -300 + r() * 540, 0, -260 + r() * 240 + (r() < .5 ? 0 : 380), r() * 6); g.add(w); }
  for (let i = 0; i < 18; i++) { const w = X.willow(i + 200); at(w, -20 + i * 15, 0, 7 + (i % 2) * 2); if (i % 3) g.add(w); }
  U.fMills = [[60, -120], [-280, 60], [200, -260], [-200, -300]].map(([x, z], i) => { const m = X.windmill({ h: 12 + i, cloth: i % 2 === 0 }); at(m, x, 0, z, i); g.add(m); return m; }); mills(...U.fMills);
  for (let i = 0; i < 12; i++) { const f = X.fencePosts(30, { rail: false }); at(f, 20 + (i % 4) * 34, 0, -20 - Math.floor(i / 4) * 30, 0); g.add(f); }
  U.stk = X.stakes(14, { seed: 3 }); at(U.stk, 30, 1.6, 91, Math.PI / 2); g.add(U.stk); U.stk2 = X.stakes(10, { seed: 5 }); at(U.stk2, -10, .5, -30, .3); g.add(U.stk2);
  // boats: gunboat on the river, supply boat aground, rowboat
  U.gunboat = X.boat({ len: 12, beam: 3.4, gun: true, flag: X.flagsDraw.prince }); at(U.gunboat, 0, 1.6 - .25, 91, 0); g.add(U.gunboat); flags(U.gunboat.userData.flag);
  U.gunboat2 = X.boat({ len: 10, beam: 3, gun: true, flag: X.flagsDraw.states }); at(U.gunboat2, -80, 1.6 - .25, 96, 0); g.add(U.gunboat2); flags(U.gunboat2.userData.flag);
  U.supply = X.boat({ len: 9, beam: 2.8, cargo: 10, mast: true }); g.add(U.supply);
  U.rowboat = X.boat({ len: 6, beam: 2 }); g.add(U.rowboat);
  // French camp on the dry land
  for (let i = 0; i < 14; i++) { const t = X.tent({ col: 0xe8e2d0, r: 2.2 }); at(t, 320 + (i % 7) * 9, 1.4, -40 + Math.floor(i / 7) * 14 - 30); g.add(t); }
  U.frFlag = poleFlag(8, X.flagsDraw.french); at(U.frFlag, 300, 1.4, -10); g.add(U.frFlag);
  U.frFarm = X.farmhouse({ seed: 77 }); at(U.frFarm, 430, 1.4, 70, .3); g.add(U.frFarm); U.frFire = [0, 1, 2].map(i => { const f = L.fire(16, 4.5); f.position.set(424 + i * 6, 7, 70 + (i - 1) * 2); g.add(f); U.fires.push(f); return f; });
  U.frSmoke = fx(L.smoke(V3(), { n: 40, color: 0x2a2624, wind: [3, .5], rise: 28, size: 3, grow: 4, life: 7, opacity: .85 }));
  for (let i = 0; i < 24; i++) { const p = X.poplar(i + 480); at(p, 300 + i * 18, 1.4, 52 + (i % 2) * 2); g.add(p); }
  mesh(new THREE.BoxGeometry(900, .06, 5), toon(0xa08a62), [720, 1.43, 58], [0, 0, 0], g);
  // people
  U.fr = addAll(g, frenchmen(24, 400, { pikes: true }));
  U.du = addAll(g, dutchmen(14, 500, { pikes: true, f: i => ({ officer: i === 0, sword: i === 0 }) }));
  U.frOfficer = X.figure({ u: 'french', seed: 450, hat: 'plume', sword: true, officer: true, musket: false }); g.add(U.frOfficer);
  U.frHorses = [0, 1].map(i => { const h = X.horse({ col: [0x3a2a1e, 0x7a5a3a][i], saddle: false }); g.add(h); return h; });
  U.frCannon = X.cannon(); g.add(U.frCannon); U.frCart = X.cart({ seed: 8 }); g.add(U.frCart); U.frCart2 = X.cart({ seed: 9 }); g.add(U.frCart2);
  U.frRider = X.horse({ col: 0x2a1e16, cloth: 0x1e2a6a }); g.add(U.frRider); U.frRiderMan = X.figure({ u: 'marshal', seed: 451, sword: true, musket: false, boots: true }); X.mount(U.frRider, U.frRiderMan);
  U.spain = addAll(g, crowd(10, 600, (i, s) => X.figure({ u: 'spanish', seed: s, pike: i % 2 === 0, musket: i % 2 === 1 })));
  U.beggars = addAll(g, crowd(8, 650, (i, s) => X.figure({ u: 'beggar', seed: s, musket: true })));
  U.spFlag = poleFlag(4, X.flagsDraw.spain); g.add(U.spFlag);
  U.splash = fx(L.smoke(V3(), { n: 18, color: 0xe8f2f6, wind: [0, 0], rise: 2.2, size: .4, grow: 2, life: 1, opacity: .8 }));
  U.gsmoke = [0, 1, 2].map(() => fx(L.smoke(V3(), { n: 26, color: 0x8a8a84, wind: [2, .5], rise: 3, size: 1.2, grow: 4, life: 3, opacity: .85 })));
  hide(U.fr, U.du, U.frOfficer, U.frHorses, U.frCannon, U.frCart, U.frCart2, U.spain, U.beggars, U.supply, U.rowboat, U.frRider, U.spFlag);
  return g; }

// ===================== TOWN: Gouda market square + canal quay =====================
export function townSet() { const g = L.addSet('town', ...POS.town); { const ct2 = noiseTex('#b0a898', '#5a5248', 8, 5000); ct2.repeat.set(600, 600); const m = ptoon(0xffffff, { map: ct2 }); m.polygonOffset = true; m.polygonOffsetFactor = 4; m.polygonOffsetUnits = 8; for (const [x0, x1] of [[-1500, 152.5], [167.5, 1500]]) { const gp = mesh(new THREE.PlaneGeometry(x1 - x0, 3000), m, [(x0 + x1) / 2, 0, 0], [-Math.PI / 2, 0, 0], g); gp.userData.noToon = true; gp.castShadow = false; } }
  U.hall = X.townHall(); at(U.hall, 0, 0, 0); g.add(U.hall);
  // ring of houses around the square (square ~ 70 x 60)
  const ring = []; for (let i = 0; i < 10; i++) ring.push([-45 + i * 9.5, -46, 0]); for (let i = 0; i < 9; i++) ring.push([-40 + i * 9.5, 40, Math.PI]); for (let i = 0; i < 8; i++) { ring.push([-50, -34 + i * 9.5, Math.PI / 2]); ring.push([50, -34 + i * 9.5, -Math.PI / 2]); }
  U.tHouses = ring.map(([x, z, ry], i) => { const h = X.gableHouse({ seed: 700 + i, w: 7 + (i % 3) * .8, h: 7 + (i % 4) * 1.4, d: 10, bell: i % 4 === 1, shutter: i % 3 === 0 ? 0x2a5a3a : (i % 3 === 1 ? 0xb81e1e : undefined) }); at(h, x, 0, z, ry); g.add(h); return h; });
  const ch = X.church({ th: 36, spire: 20 }); at(ch, -20, 0, -75, 0); g.add(ch);
  // canal quay to the east (x = 150): two rows of merchant houses facing a canal
  const cx = 160; U.cnl = waterPlane(14, 400, waterMat({ base: '#4e6e7c', hi: '#c8dae2', rep: [2, 60], flow: [0, .004], seed: 17 }), g, [cx, -1.2, 0]);
  for (const s of [-1, 1]) { mesh(new THREE.BoxGeometry(1, 2.4, 400), X.brickMat('#7a3a2a', [1, 80]), [cx + s * 7.5, -1.0, 0], [0, 0, 0], g); mesh(new THREE.BoxGeometry(1.4, .2, 400), toon(0x9a9284), [cx + s * 7.7, .1, 0], [0, 0, 0], g); }
  mesh(new THREE.BoxGeometry(14, 3, 400), toon(0x3a3028), [cx, -2.9, 0], [0, 0, 0], g);
  U.qHouses = []; for (let i = 0; i < 22; i++) for (const s of [-1, 1]) { const h = X.gableHouse({ seed: 800 + i * 2 + (s > 0 ? 1 : 0), w: 7 + (i % 3), h: 9 + (i % 4) * 1.6, d: 12, bell: (i + (s > 0 ? 1 : 0)) % 3 === 0 }); at(h, cx + s * 16, 0, -150 + i * 9 * 1.0 + (s > 0 ? 3 : 0), s > 0 ? -Math.PI / 2 : Math.PI / 2); g.add(h); U.qHouses.push(h); }
  U.qBoats = [0, 1, 2].map(i => { const b = X.boat({ len: 9, cargo: 8, mast: i !== 1, col: [0x5a4028, 0x3a4a3a, 0x6a3a22][i] }); at(b, cx + (i - 1) * 3.5 * 0 + (i === 1 ? 2.5 : -2.5), -1.2 - .25, -40 + i * 40, Math.PI / 2); g.add(b); return b; });
  U.goods = []; for (let i = 0; i < 14; i++) { const p = i % 3 === 0 ? X.barrel() : i % 3 === 1 ? X.crate() : X.sack(); at(p, cx - 9.5 - (i % 2) * .9, .2, -30 + i * 2.2, i); g.add(p); U.goods.push(p); }
  // people
  U.mob = addAll(g, farmers(16, 1000, { women: false, f: i => ({ fork: i % 3 === 0, pike: i % 3 === 1, musket: i % 3 === 2 }) }));
  U.tSol = addAll(g, dutchmen(16, 1100, { pikes: true }));
  U.tFolk = addAll(g, farmers(12, 1200, { f: i => ({ bundle: i % 4 === 0 }) }));
  U.merch = addAll(g, crowd(6, 1300, (i, s) => X.figure({ u: i % 2 ? 'official' : 'farmer', seed: s, hat: 'tall' })));
  U.tCart = X.cart({ seed: 11, load: false }); g.add(U.tCart); U.tHorse = X.horse({ col: 0x5a3a22, saddle: false }); g.add(U.tHorse);
  U.coffin = mesh(new THREE.BoxGeometry(2, .45, .6), toon(0x3a2a1e), [0, 0, 0], [0, 0, 0], g);
  U.stretch = new THREE.Group(); for (const s of [-.3, .3]) mesh(new THREE.CylinderGeometry(.025, .025, 2.6, 6), mat(0x8a6a3a, .9), [0, 0, s], [0, 0, Math.PI / 2], U.stretch); mesh(new THREE.BoxGeometry(1.9, .04, .58), mat(0xb8a888, 1), [0, 0, 0], [0, 0, 0], U.stretch); const pat = X.figure({ u: 'farmer', seed: 1350, hat: 'none' }); pat.rotation.z = Math.PI / 2; pat.position.set(.95, .14, 0); U.stretch.add(pat); mesh(new THREE.BoxGeometry(1.1, .12, .52), mat(0x8a7a6a, 1), [.4, .2, 0], [0, 0, 0], U.stretch); g.add(U.stretch);
  U.tFlag = poleFlag(6, X.flagsDraw.prince); at(U.tFlag, 4.5, 4.6, .8); g.add(U.tFlag);
  U.chalk = []; for (let i = 0; i < 6; i++) { const c = L.plate(.6, .3, X.TT(['III · K'], { w: 256, h: 128, bg: '#2a4a2a', fg: '#f4f2ea', size: 60, border: false }), g, [0, -80, 0]); c.material.transparent = true; U.chalk.push(c); }
  hide(U.mob, U.tSol, U.tFolk, U.merch, U.tCart, U.tHorse, U.coffin, U.stretch);
  return g; }

// ===================== UTRECHT: city gate, wall, Dom tower =====================
export function utrechtSet() { const g = L.addSet('utrecht', ...POS.utrecht); L.ground(g, 'grass');
  const bm = X.brickMat('#8a4a34', [10, 2]); mesh(new THREE.BoxGeometry(6, 8, 300), bm, [0, 4, 0], [0, 0, 0], g); for (let i = 0; i < 30; i++) mesh(new THREE.BoxGeometry(6.4, 1, 1.4), bm, [0, 8.5, -150 + i * 10], [0, 0, 0], g);
  const gate = new THREE.Group(); mesh(new THREE.BoxGeometry(14, 16, 16), bm, [0, 8, 0], [0, 0, 0], gate); mesh(new THREE.BoxGeometry(.3, 6, 5), mat(0x0e0a08, 1), [7.02, 3, 0], [0, 0, 0], gate); const gr = new THREE.Shape(); gr.moveTo(-8.5, 0); gr.lineTo(0, 8); gr.lineTo(8.5, 0); gr.closePath(); mesh(new THREE.ExtrudeGeometry(gr, { depth: 14.4, bevelEnabled: false }), X.tileMat('#3a3e44', [4, 2]), [-7.2, 16, 0], [0, Math.PI / 2, 0], gate);
  for (const s of [-1, 1]) { mesh(new THREE.CylinderGeometry(3, 3, 18, 12), bm, [3, 9, s * 9], [0, 0, 0], gate); mesh(new THREE.ConeGeometry(3.6, 6, 12), X.tileMat('#3a3e44', [3, 3]), [3, 21, s * 9], [0, 0, 0], gate); } g.add(gate); at(gate, 0, 0, 0);
  U.uDom = X.domTower(); at(U.uDom, -90, 0, -20); g.add(U.uDom);
  for (let i = 0; i < 26; i++) { const r = rng(i + 50); const h = X.gableHouse({ seed: 1400 + i, w: 6.5, h: 7 + r() * 4, d: 9 }); at(h, -16 - (i % 5) * 13, 0, -60 + Math.floor(i / 5) * 24, Math.PI / 2 * (i % 2 ? 1 : -1)); g.add(h); }
  const moat = waterPlane(16, 300, waterMat({ base: '#557482', rep: [2, 40], seed: 19 }), g, [12, .3, 0]); mesh(new THREE.BoxGeometry(16, 1, 7), toon(0x8a6a44), [12, .6, 0], [0, 0, 0], g);
  for (let i = 0; i < 20; i++) { const p = X.poplar(i + 1500); at(p, 40 + (i % 2) * 14, 0, -200 + i * 22); g.add(p); }
  U.uFr = addAll(g, frenchmen(30, 1500, { pikes: true })); U.uEnsign = X.figure({ u: 'french', seed: 1540, musket: false }); g.add(U.uEnsign); ensign(U.uEnsign, X.flagsDraw.frenchReg);
  U.uOff = X.horse({ col: 0xe8e4dc, cloth: 0x1e2a6a }); g.add(U.uOff); U.uOffMan = X.figure({ u: 'marshal', seed: 1541, musket: false, sword: true, boots: true }); X.mount(U.uOff, U.uOffMan);
  U.uCiv = addAll(g, farmers(8, 1560));
  U.uFlagD = poleFlag(5, X.flagsDraw.states); at(U.uFlagD, 3, 16, 0); g.add(U.uFlagD); U.uFlagF = poleFlag(5, X.flagsDraw.french); at(U.uFlagF, 3, 16, 0); g.add(U.uFlagF);
  hide(U.uFr, U.uCiv); return g; }

// ===================== HQ interior (William's headquarters) + a farmhouse kitchen =====================
function mapTex() { const cv = document.createElement('canvas'); cv.width = 1024; cv.height = 768; const x = cv.getContext('2d'); x.fillStyle = '#e8dcbc'; x.fillRect(0, 0, 1024, 768); x.fillStyle = '#9ab0b8'; x.fillRect(0, 0, 140, 768);
  x.strokeStyle = '#6a8090'; x.lineWidth = 6; x.beginPath(); x.moveTo(140, 520); x.bezierCurveTo(400, 500, 600, 560, 1024, 520); x.stroke(); x.beginPath(); x.moveTo(140, 300); x.bezierCurveTo(400, 320, 700, 280, 1024, 330); x.stroke();
  x.fillStyle = 'rgba(70,120,170,.55)'; x.beginPath(); x.moveTo(560, 60); x.bezierCurveTo(600, 250, 520, 400, 600, 700); x.lineTo(680, 700); x.bezierCurveTo(600, 420, 690, 240, 640, 60); x.closePath(); x.fill();
  x.fillStyle = '#5a2a1e'; for (const [px, py] of [[300, 200], [260, 420], [420, 300], [590, 380], [380, 560], [800, 330]]) { x.beginPath(); x.arc(px, py, 10, 0, 7); x.fill(); }
  x.font = 'bold 44px DejaVu Serif, serif'; x.fillStyle = '#3a2a1a'; x.fillText('HOLLANDIA', 220, 120); x.strokeStyle = '#3a2a1a'; x.lineWidth = 8; x.strokeRect(10, 10, 1004, 748);
  const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; }
export function hqSet() { const g = L.addSet('hq', ...POS.hq);
  const rm = P.room(12, 9, 4.2, { wall: 0xc8b89a, floor: 0x6a4a30, panel: 0x3a2414 }); g.add(rm);
  const tab = new THREE.Group(); mesh(new THREE.BoxGeometry(3.6, .1, 1.8), mat(0x4a2c16, .6), [0, .82, 0], [0, 0, 0], tab); for (const [x, z] of [[-1.6, -.75], [1.6, -.75], [-1.6, .75], [1.6, .75]]) mesh(new THREE.BoxGeometry(.12, .8, .12), mat(0x3a2210, .6), [x, .4, z], [0, 0, 0], tab); mesh(new THREE.BoxGeometry(3.7, .02, 1.9), mat(0x2a4a2a, .9), [0, .875, 0], [0, 0, 0], tab); g.add(tab); U.hqTable = tab;
  U.hqMap = L.plate(2.2, 1.5, mapTex(), tab, [0, .89, 0], [-Math.PI / 2, 0, 0]);
  U.cands = [[-1.5, -.6], [1.5, -.6], [1.5, .6]].map(([x, z]) => { const c = X.candle(); at(c, x, .88, z); tab.add(c); return c; });
  U.hg = X.hourglass(); at(U.hg, -1.4, .88, .55); tab.add(U.hg);
  U.inkwell = mesh(new THREE.CylinderGeometry(.05, .06, .08, 10), mat(0x1a1a1a, .3), [1.2, .92, .3], [0, 0, 0], tab);
  const fp = new THREE.Group(); mesh(new THREE.BoxGeometry(2.4, 2.2, .7), X.brickMat('#7a3a2a', [1, 1]), [0, 1.1, 0], [0, 0, 0], fp); mesh(new THREE.BoxGeometry(1.4, 1.1, .2), mat(0x0e0806, 1), [0, .55, .3], [0, 0, 0], fp); mesh(new THREE.BoxGeometry(2.8, .18, .9), mat(0x5a3a1e, .7), [0, 2.25, .05], [0, 0, 0], fp); at(fp, -5.6, 0, 0, Math.PI / 2); g.add(fp);
  U.hqFire = L.fire(10, .8); U.hqFire.position.set(-5.4, .2, 0); g.add(U.hqFire); U.fires.push(U.hqFire);
  const win = new THREE.Group(); mesh(new THREE.BoxGeometry(1.6, 2.2, .1), new THREE.MeshBasicMaterial({ color: 0xa8c0d0 }), [0, 0, 0], [0, 0, 0], win).userData.noToon = true; for (const [x, y, w, h] of [[0, 1.1, 1.8, .14], [0, -1.1, 1.8, .14], [-.85, 0, .14, 2.2], [.85, 0, .14, 2.2], [0, 0, .07, 2.2], [0, 0, 1.6, .07]]) mesh(new THREE.BoxGeometry(w, h, .14), mat(0x3a2414, .7), [x, y, .05], [0, 0, 0], win); at(win, 2.5, 2.2, -4.42); g.add(win); const win2 = win.clone(); win2.position.x = -2.5; g.add(win2);
  const flg = P.flagStand ? null : null; U.hqStand = poleFlag(2.8, X.flagsDraw.prince, { w: 1.1, h: .75 }); at(U.hqStand, 4.6, 0, -3.6); g.add(U.hqStand);
  const port = L.plate(1.2, 1.5, X.TT(['', ''], { w: 256, h: 320, bg: '#3a2a1e', draw: (x) => { x.fillStyle = '#6a5a4a'; x.beginPath(); x.ellipse(128, 130, 50, 64, 0, 0, 7); x.fill(); x.fillStyle = '#2a1a12'; x.fillRect(60, 200, 136, 120); x.strokeStyle = '#c9a24d'; x.lineWidth = 14; x.strokeRect(8, 8, 240, 304); } }), g, [-2.2, 2.6, -4.4]);
  U.chairs = [[-1, -1.3, 0], [1, -1.3, 0], [0, 1.3, Math.PI]].map(([x, z, ry]) => { const c = P.chair(); at(c, x, 0, z, ry + Math.PI / 2); g.add(c); return c; });
  U.will = X.figure({ u: 'william', seed: 2000, sword: true, boots: true, musket: false, height: 1.0, noMustache: false, beard: 0 }); g.add(U.will);
  U.officers = [0, 1].map(i => { const m = X.figure({ u: 'dutch', seed: 2010 + i, officer: true, sword: true, musket: false, hat: 'felt', boots: true }); g.add(m); return m; });
  U.clerk = X.figure({ u: 'official', seed: 2020, hat: 'none' }); g.add(U.clerk);
  U.dep = [0, 1, 2].map(i => { const m = X.figure({ u: 'farmer', seed: 2030 + i, hat: 'none', coat: [0x4a3e30, 0x3a3a40, 0x5a4a34][i] }); g.add(m); return m; });
  U.guards = [0, 1].map(i => { const m = X.figure({ u: 'dutch', seed: 2040 + i, pike: true }); g.add(m); return m; });
  // farmhouse kitchen (z offset 40)
  const hm = new THREE.Group(); hm.position.z = 40; g.add(hm); U.home = hm; hm.add(P.room(9, 7, 3.2, { wall: 0xd8ccb0, floor: 0x7a5a3a, panel: 0x2a4a5a }));
  const hearth = new THREE.Group(); mesh(new THREE.BoxGeometry(2.6, 1.0, 1.0), X.brickMat('#7a3a2a', [1, 1]), [0, .5, 0], [0, 0, 0], hearth); mesh(new THREE.BoxGeometry(2.8, .2, 1.2), mat(0x5a3a1e, .7), [0, 2.1, .1], [0, 0, 0], hearth); mesh(new THREE.BoxGeometry(2.4, 1.1, .2), X.brickMat('#7a3a2a', [1, 1]), [0, 2.75, -.3], [0, 0, 0], hearth); at(hearth, 0, 0, -3.0); hm.add(hearth);
  U.homeFire = L.fire(10, .7); U.homeFire.position.set(0, 1.0, -3.0); hm.add(U.homeFire); U.fires.push(U.homeFire);
  const kt = new THREE.Group(); mesh(new THREE.BoxGeometry(2.4, .08, 1.1), mat(0x6a4a2a, .7), [0, .76, 0], [0, 0, 0], kt); for (const [x, z] of [[-1.1, -.45], [1.1, -.45], [-1.1, .45], [1.1, .45]]) mesh(new THREE.BoxGeometry(.08, .76, .08), mat(0x5a3a1e, .7), [x, .38, z], [0, 0, 0], kt); at(kt, 0, 0, .3); hm.add(kt); U.kTable = kt;
  for (let i = 0; i < 4; i++) { const b = mesh(new THREE.CylinderGeometry(.1, .07, .06, 10), mat(0xd8d0c0, .5), [-.8 + i * .55, .83, .3 + (i % 2 ? .25 : -.25)], [0, 0, 0], hm); } mesh(new THREE.BoxGeometry(.3, .18, .2), mat(0xc8a060, .9), [0, .88, .3], [0, 0, 0], hm);
  for (const x of [-1.6, 1.6]) { const b = mesh(new THREE.BoxGeometry(.4, .45, 2.2), mat(0x5a3a1e, .7), [x, .22, .3], [0, 0, 0], hm); }
  const dresser = new THREE.Group(); mesh(new THREE.BoxGeometry(1.8, 2, .5), mat(0x4a2a16, .7), [0, 1, 0], [0, 0, 0], dresser); for (let i = 0; i < 5; i++) mesh(new THREE.CylinderGeometry(.12, .12, .02, 14), mat(0x3a5a9a, .4), [-.7 + i * .35, 1.55, .26], [Math.PI / 2, 0, 0], dresser); at(dresser, 3.4, 0, -3.2); hm.add(dresser);
  const hw = new THREE.Group(); mesh(new THREE.BoxGeometry(1.2, 1.2, .1), new THREE.MeshBasicMaterial({ color: 0xb8c8d0 }), [0, 0, 0], [0, 0, 0], hw).userData.noToon = true; for (const [x, y, w, h] of [[0, .6, 1.3, .1], [0, -.6, 1.3, .1], [-.6, 0, .1, 1.2], [.6, 0, .1, 1.2], [0, 0, .06, 1.2], [0, 0, 1.2, .06]]) mesh(new THREE.BoxGeometry(w, h, .12), mat(0x2a4a5a, .7), [x, y, .05], [0, 0, 0], hw); at(hw, -2.8, 1.8, -3.42); hm.add(hw);
  U.hFam = [X.figure({ u: 'farmer', seed: 2101, hat: 'none' }), X.figure({ u: 'woman', seed: 2102 }), X.figure({ u: 'woman', seed: 2103, child: true }), X.figure({ u: 'farmer', seed: 2104, child: true, hat: 'none' })]; U.hFam.forEach(m => hm.add(m));
  U.hSol = [0, 1, 2].map(i => { const m = X.figure({ u: 'dutch', seed: 2110 + i, musket: false, hat: i === 2 ? 'felt' : 'none' }); hm.add(m); return m; });
  U.hMusket = L.lowRifle(); U.hMusket.scale.setScalar(1.15); at(U.hMusket, 2.6, .9, -3.3, 0); U.hMusket.rotation.set(0, 0, 1.25); hm.add(U.hMusket); U.hMusket2 = U.hMusket.clone(); U.hMusket2.position.x = 2.85; hm.add(U.hMusket2);
  return g; }

// ===================== WINTER: frozen inundation between Woerden (east) and Bodegraven (west) =====================
function iceTex(seed = 4, thaw = 0) { const cv = document.createElement('canvas'); cv.width = cv.height = 512; const x = cv.getContext('2d'), r = rng(seed); x.fillStyle = thaw ? '#a8bcc8' : '#d4e2ea'; x.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 70; i++) { x.fillStyle = `rgba(255,255,255,${r() * .35})`; x.beginPath(); x.ellipse(r() * 512, r() * 512, 20 + r() * 70, 6 + r() * 20, r() * 3, 0, 7); x.fill(); }
  x.strokeStyle = thaw ? 'rgba(40,60,80,.5)' : 'rgba(120,150,170,.45)'; x.lineWidth = thaw ? 2 : 1.2; for (let i = 0; i < (thaw ? 60 : 26); i++) { let px = r() * 512, py = r() * 512; x.beginPath(); x.moveTo(px, py); for (let k = 0; k < 6; k++) { px += (r() - .5) * 70; py += (r() - .5) * 70; x.lineTo(px, py); } x.stroke(); }
  if (thaw) for (let i = 0; i < 40; i++) { x.fillStyle = `rgba(70,100,120,${.3 + r() * .4})`; x.beginPath(); x.ellipse(r() * 512, r() * 512, 8 + r() * 30, 4 + r() * 14, r() * 3, 0, 7); x.fill(); }
  const t = new THREE.CanvasTexture(cv); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; }
export function winterSet() { const g = L.addSet('winter', ...POS.winter); L.ground(g, 'snow');
  U.iceTex = iceTex(4, 0); U.iceTex.repeat.set(80, 80); U.thawTex = iceTex(5, 1); U.thawTex.repeat.set(80, 80);
  U.iceM = ptoon(0xffffff, { map: U.iceTex }); U.iceM.polygonOffset = true; U.iceM.polygonOffsetFactor = -2; U.iceM.polygonOffsetUnits = -4;
  U.ice = waterPlane(2000, 2000, U.iceM, g, [0, .5, 0]);
  U.iceDark = waterPlane(2000, 2000, waterMat({ base: '#3e5a68', hi: '#a8c0cc', rep: [100, 100], seed: 23 }), g, [0, .48, 0]); U.iceDark.visible = false;
  // Woerden (east): walls + gate on dry ground (x 150..)
  const pl = new THREE.Shape(); pl.moveTo(0, 0); pl.lineTo(12, 1.4); pl.lineTo(700, 1.4); pl.lineTo(700, 0); pl.closePath(); const pg = new THREE.ExtrudeGeometry(pl, { depth: 2000, bevelEnabled: false }); pg.translate(0, 0, -1000); mesh(pg, snowMat([120, 200]), [150, 0, 0], [0, 0, 0], g);
  const bm = X.brickMat('#7a4232', [8, 2]); mesh(new THREE.BoxGeometry(5, 7, 160), bm, [200, 4.4, 0], [0, 0, 0], g); mesh(new THREE.BoxGeometry(5.2, .3, 160), toon(0xf2f4f8), [200, 8, 0], [0, 0, 0], g);
  const gate = new THREE.Group(); mesh(new THREE.BoxGeometry(10, 13, 12), bm, [0, 6.5, 0], [0, 0, 0], gate); mesh(new THREE.BoxGeometry(.3, 5, 4.4), mat(0x2a1a10, .9), [-5.02, 2.5 + 1.4, 0], [0, 0, 0], gate); const gr = new THREE.Shape(); gr.moveTo(-6.4, 0); gr.lineTo(0, 6); gr.lineTo(6.4, 0); gr.closePath(); mesh(new THREE.ExtrudeGeometry(gr, { depth: 10.4, bevelEnabled: false }), snowMat([1, 1]), [-5.2, 13, 0], [0, Math.PI / 2, 0], gate); at(gate, 198, 1.4, 0); g.add(gate);
  U.wFlag = poleFlag(6, X.flagsDraw.french); at(U.wFlag, 198, 14.4 + 6, 3); g.add(U.wFlag);
  for (let i = 0; i < 10; i++) { const h = X.gableHouse({ seed: 2200 + i, w: 6, h: 6 + (i % 3) * 1.5, d: 9, roof: '#e8ecf2', lit: true }); at(h, 215 + (i % 5) * 9, 1.4, -30 + Math.floor(i / 5) * 60, -Math.PI / 2); g.add(h); }
  const wc = X.church({ th: 28 }); at(wc, 240, 1.4, -8, 0); g.add(wc);
  // causeway road from Woerden west across the ice
  U.wCause = dikeSeg(-260, 160, { h: 1.6, b: 4, tw: 1.6, snow: true }); U.wCause.position.z = 40; g.add(U.wCause);
  // Bodegraven (west) on a low mound
  const bp = new THREE.Shape(); bp.moveTo(-50, 0); bp.lineTo(-42, 1.4); bp.lineTo(42, 1.4); bp.lineTo(50, 0); bp.closePath(); const bpg = new THREE.ExtrudeGeometry(bp, { depth: 80, bevelEnabled: false }); bpg.translate(0, 0, -40); mesh(bpg, snowMat([20, 10]), [-300, 0, 40], [0, 0, 0], g);
  U.bHouses = []; for (let i = 0; i < 12; i++) { const h = X.gableHouse({ seed: 2300 + i, w: 6, h: 5.5 + (i % 3), d: 8, roof: '#e8ecf2' }); at(h, -330 + (i % 6) * 11, 1.4, 22 + Math.floor(i / 6) * 22, Math.floor(i / 6) ? Math.PI : 0); g.add(h); U.bHouses.push(h); }
  const bc = X.church({ th: 22, spire: 12 }); at(bc, -300, 1.4, 70, 0); g.add(bc);
  U.bFire = [0, 1, 2, 3].map(i => { const f = L.fire(16, 5); f.position.set(-325 + i * 14, 6, 26 + (i % 2) * 20); g.add(f); U.fires.push(f); return f; });
  U.bSmoke = [0, 1, 2].map(() => fx(L.smoke(V3(), { n: 40, color: 0x2a2624, wind: [2, .5], rise: 26, size: 3, grow: 4, life: 7, opacity: .8 })));
  U.ruin = [0, 1, 2].map(i => { const r = new THREE.Group(), ch = mat(0x3a2e28, 1), br = X.brickMat('#5a3428', [2, 1]); mesh(new THREE.BoxGeometry(6, 2.4, .4), br, [0, 1.2, -4], [0, 0, .05], r); mesh(new THREE.BoxGeometry(.4, 3.2, 8), br, [3, 1.6, 0], [0, 0, -.06], r); for (let k = 0; k < 6; k++) mesh(new THREE.BoxGeometry(.2, .2, 3), ch, [(k - 3) * .9, .3, (k % 2) * 1.5], [k, k * .7, .3], r); g.add(r); return r; });
  // landscape: bare willows, windmills with snow, poplars
  for (let i = 0; i < 50; i++) { const r = rng(i + 2400); const w = X.willow(i + 2400, { bare: true }); at(w, -250 + r() * 420, 0, -200 + r() * 400, r() * 6); if (Math.abs(w.position.z - 40) > 8) g.add(w); }
  for (let i = 0; i < 20; i++) { const w = X.willow(i + 2500, { bare: true }); at(w, -240 + i * 20, 1.6, 44.5); if (Math.abs(-240 + i * 20) > 25) g.add(w); }
  U.wMills = [[-120, -80], [60, -150], [-200, -200], [100, 160]].map(([x, z], i) => { const m = X.windmill({ h: 12, snow: true }); at(m, x, 0, z, i * .7); g.add(m); m.userData.speed = .15; return m; }); mills(...U.wMills);
  for (let i = 0; i < 30; i++) { const r = rng(i + 2600); const p = X.poplar(i + 2600, { bare: true }); at(p, 300 + r() * 400, 1.4, -300 + r() * 600); g.add(p); }
  // ice holes and work
  U.holes = [...Array(8)].map((_, i) => { const m = mesh(new THREE.CircleGeometry(1, 20), waterMat({ base: '#2a4250', rep: [1, 1], seed: 30 + i, off: -6 }), [0, .53, 0], [-Math.PI / 2, 0, 0], g); m.userData.noToon = true; m.castShadow = false; m.position.y = -80; return m; });
  U.channel = waterPlane(3, 160, waterMat({ base: '#2e4856', hi: '#90a8b4', rep: [1, 30], seed: 41, off: -6 }), g, [-40, .53, 0]); U.channel.visible = false;
  U.floes = []; for (let i = 0; i < 20; i++) { const f = mesh(new THREE.BoxGeometry(.6 + (i % 3) * .3, .1, .5 + (i % 2) * .4), toon(0xe4eef4), [0, -80, 0], [0, i, 0], g); U.floes.push(f); }
  U.crack = mesh(new THREE.PlaneGeometry(1, 1), ptoon(0x203038, { transparent: true, opacity: .8 }), [0, -80, 0], [-Math.PI / 2, 0, 0], g); U.crack.userData.noToon = true; U.crack.material.polygonOffset = true; U.crack.material.polygonOffsetFactor = -8; U.crack.material.polygonOffsetUnits = -16;
  // people
  U.wFr = addAll(g, frenchmen(36, 2700, { pikes: true, f: i => ({ torch: i % 6 === 2 }) })); regFires(U.wFr);
  U.wEns = X.figure({ u: 'french', seed: 2750, musket: false }); g.add(U.wEns); ensign(U.wEns, X.flagsDraw.frenchReg);
  U.lux = X.horse({ col: 0x2a1e16, cloth: 0x1e2a6a }); g.add(U.lux); U.luxMan = X.figure({ u: 'marshal', seed: 2751, musket: false, sword: true, boots: true }); X.mount(U.lux, U.luxMan);
  U.wWork = addAll(g, farmers(10, 2800, { women: false, f: i => ({ axe: true, hat: i % 2 ? 'cap' : 'felt' }) }));
  U.wDu = addAll(g, dutchmen(10, 2850, { pikes: true }));
  U.wOff = X.figure({ u: 'official', seed: 2870, lantern: true }); g.add(U.wOff);
  U.skaters = addAll(g, farmers(6, 2900));
  U.wCiv = addAll(g, farmers(10, 2950, { f: i => ({ bundle: i % 2 === 0 }) }));
  U.wLoot = addAll(g, frenchmen(6, 3000, { f: i => ({ musket: i % 2 === 0, bundle: true }) }));
  U.wSmoke = [0, 1].map(() => fx(L.smoke(V3(), { n: 26, color: 0xd8d8d0, wind: [-2, .3], rise: 3, size: 1.2, grow: 4, life: 3, opacity: .85 })));
  U.wSled = X.cart({ seed: 21, load: true }); g.add(U.wSled);
  hide(U.wFr, U.wEns, U.lux, U.wWork, U.wDu, U.wOff, U.skaters, U.wCiv, U.wLoot, U.wSled);
  return g; }

// ===================== SEA =====================
export function seaSet() { const g = L.addSet('sea', ...POS.sea); U.seaM = P.sea(2400, 0x3a6276); g.add(U.seaM);
  U.dShips = [0, 1, 2].map(i => { const s = X.warship({ flag: i === 1 ? X.flagsDraw.prince : X.flagsDraw.states, hull: 0x5a3a22 }); g.add(s); flags(...s.userData.flags); return s; });
  U.eShips = [0, 1].map(i => { const s = X.warship({ flag: ['#c8241c', '#c8241c', '#c8241c'], hull: 0x4a3426, band: 0xd8b04a, stern: 0x2a3a6a }); s.userData.flags.forEach(f => { f.material.map = new THREE.CanvasTexture((() => { const cv = document.createElement('canvas'); cv.width = 256; cv.height = 160; const x = cv.getContext('2d'); x.scale(2, 2); X.flagsDraw.english(x); return cv; })()); f.material.map.colorSpace = THREE.SRGBColorSpace; }); g.add(s); flags(...s.userData.flags); return s; });
  U.fShip = X.warship({ hull: 0x3a2e26, band: 0xc9a24d, stern: 0x1e2a6a }); U.fShip.userData.flags.forEach(f => { const cv = document.createElement('canvas'); cv.width = 256; cv.height = 160; const x = cv.getContext('2d'); x.scale(2, 2); X.flagsDraw.french(x); f.material.map = new THREE.CanvasTexture(cv); f.material.map.colorSpace = THREE.SRGBColorSpace; }); g.add(U.fShip); flags(...U.fShip.userData.flags);
  U.seaSmoke = [...Array(8)].map(() => fx(L.smoke(V3(), { n: 30, color: 0xe8e8e0, wind: [4, 1], rise: 5, size: 3, grow: 4, life: 4, opacity: .9 })));
  U.flash = [...Array(8)].map(() => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: L.FIRE_T, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true })); s.scale.setScalar(4); g.add(s); return s; });
  return g; }

// ===================== MODERN: 19th-century fort on the New Dutch Water Line, today =====================
export function modernSet() { const g = L.addSet('modern', ...POS.modern); fieldGround(g, { seed: 31, cols: ['#6e9a46', '#7aa650', '#86ae58', '#629040'] });
  U.fort = X.fort19(); at(U.fort, 0, 0, 0); g.add(U.fort);
  U.moat = mesh(new THREE.RingGeometry(38, 48, 64), waterMat({ base: '#4e7484', rep: [6, 6], seed: 51 }), [0, .25, 0], [-Math.PI / 2, 0, 0], g); U.moat.userData.noToon = true;
  mesh(new THREE.BoxGeometry(4, .6, 14), toon(0x8a7a62), [0, .5, 43], [0, 0, 0], g);
  for (let i = 0; i < 40; i++) { const a = i / 40 * Math.PI * 2; const t = X.willow(i + 3100); at(t, Math.cos(a) * 54, 0, Math.sin(a) * 54); if (i % 2) g.add(t); }
  U.mFlag = poleFlag(9, ['#ae1c28', '#ffffff', '#21468b']); at(U.mFlag, 0, 8.6, 0); g.add(U.mFlag);
  U.sign = new THREE.Group(); mesh(new THREE.BoxGeometry(.1, 1.4, .1), mat(0x3a3a3a, .5), [-.7, .7, 0], [0, 0, 0], U.sign); mesh(new THREE.BoxGeometry(.1, 1.4, .1), mat(0x3a3a3a, .5), [.7, .7, 0], [0, 0, 0], U.sign); L.plate(1.8, 1.1, X.TT(['DUTCH WATER', 'DEFENCE LINES', 'UNESCO WORLD HERITAGE'], { w: 512, h: 320, bg: '#1e3a6a', fg: '#f4f2ea', size: 44 }), U.sign, [0, 1.6, .06]); at(U.sign, 4, 0, 60, .2); g.add(U.sign);
  U.visitors = addAll(g, crowd(8, 3200, (i, s) => X.figure({ u: 'modern', seed: s, hat: 'none' })));
  U.bikes = [0, 1, 2].map(() => { const b = new THREE.Group(), m = mat(0x2a2a2a, .5, .4); for (const x of [-.55, .55]) mesh(new THREE.TorusGeometry(.34, .03, 6, 20), m, [x, .35, 0], [0, 0, 0], b); mesh(new THREE.CylinderGeometry(.02, .02, 1.1, 6), m, [0, .62, 0], [0, 0, Math.PI / 2], b); mesh(new THREE.CylinderGeometry(.02, .02, .6, 6), m, [.25, .5, 0], [0, 0, .7], b); mesh(new THREE.CylinderGeometry(.02, .02, .6, 6), m, [-.25, .5, 0], [0, 0, -.7], b); mesh(new THREE.CylinderGeometry(.02, .02, .5, 6), m, [.55, .75, 0], [0, 0, 0], b); mesh(new THREE.BoxGeometry(.25, .05, .1), m, [-.3, .82, 0], [0, 0, 0], b); g.add(b); return b; });
  U.mSluice = X.sluice({ h: 3, w: 3, d: 10 }); at(U.mSluice, 90, 0, 20, Math.PI / 2); g.add(U.mSluice); const md = dikeSeg(-400, 85, { h: 3 }); md.position.z = 20; md.rotation.y = 0; g.add(md);
  U.mMill = X.windmill({ h: 13, cloth: true }); at(U.mMill, -110, 0, -70, .5); g.add(U.mMill); mills(U.mMill);
  return g; }
