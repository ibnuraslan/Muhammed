// ===================== nwsets.js: shared sets for the Night Witches film =====================
import * as L from './lib3.js';
import * as P from './props.js';
import * as X from './nw.js';
const { THREE, S, cam, U, SKY, V3, at, mesh, mat, rng, lerp, clamp, ease, pose, facing, SETS, fx, camTo, GRAD } = L;
const toon = (c, o = {}) => new THREE.MeshToonMaterial({ color: c, gradientMap: GRAD, ...o });
export const POS = { af: [0, 0], sky: [3000, 0], tg: [6000, 0], club: [9000, 0], farm: [9000, 3000], off: [0, 3000], hq: [3000, 3000], dep: [6000, 3000], eng: [9000, 6000], home: [0, 6000], bk: [3000, 6000], dsky: [12000, 0] };
export const ct = (set, lt, d, a, b, fov = [35, 35], shake = 0) => { const o = SETS[set].position; camTo(lt, d, [a[0] + o.x, a[1] + o.y, a[2] + o.z, a[3] + o.x, a[4] + o.y, a[5] + o.z], [b[0] + o.x, b[1] + o.y, b[2] + o.z, b[3] + o.x, b[4] + o.y, b[5] + o.z], fov, shake); };
export const wp = (set, x, y, z) => { const o = SETS[set].position; return V3(x + o.x, y + o.y, z + o.z); };
export const light = (k, set, x, y, z, i, col = 0xffb060, dist = 18) => { const l = [L.pl1, L.pl2, L.pl3][k]; const p = wp(set, x, y, z); l.position.copy(p); l.intensity = i; l.color.set(col); l.distance = dist; l.decay = 1.3; };
export const hide = (...objs) => objs.flat().forEach(o => o && (o.position.y = -500));
export const hideChars = () => hide(U.crew, U.mech, U.popova, U.popNav, U.skyCrew, U.ger, U.cadets, U.engInstr, U.youth, U.instr, U.aviatrix, U.farmers, U.meadowMech, U.sleepers);
export const camAt = (p, q, fov = 35) => { cam.position.copy(p); cam.lookAt(q); cam.fov = fov; cam.updateProjectionMatrix(); };
// place a plane (root group) in a set: x,y,z, heading (radians, 0 = nose along +x), flight params
export function plane(pl, set, x, y, z, hdg, t, p = {}) { pl.position.set(x, y, z); pl.rotation.set(0, hdg, 0); pl.userData.set(t, p); pl.visible = true; }
export function crewIn(pl, crew, t, o = {}) { pl.userData.body.children.forEach(ch => { if (ch.userData.rig && !crew.includes(ch)) ch.position.y = -500; }); crew.forEach((m, i) => { if (!m) return; if (m.parent !== pl.userData.body) pl.userData.body.add(m); m.position.copy(X.SEAT[i]); m.rotation.set(0, 0, 0); pose(m, t + i, { look: (o.look || [0, 0])[i] ?? 0 }); X.act(m, t + i, 'cockpit', { lean: (o.lean || [0, 0])[i] ?? 0 }); }); }
export function crewOut(set, crew) { crew.forEach(m => { if (m.parent !== SETS[set]) SETS[set].add(m); }); }
export function skies() {
  SKY.day = L.paintSky('#4a7ec0', '#d8e8f0', '#fff8e8', '#c8d8e8', '#8a9ab8', 3);
  SKY.summer = L.paintSky('#3e78c8', '#e0ecf4', '#fffaf0', '#d0dcea', '#90a0bc', 23, { sun: [1500, 300] });
  SKY.winter = L.paintSky('#8a9cb8', '#e4e8ee', '#f4f6f8', '#c8d0dc', '#9aa4b4', 29);
  SKY.dusk = L.paintSky('#2a2e5a', '#e8946a', '#ffcf98', '#c8848a', '#6a5a80', 9, { sun: [1300, 860] });
  SKY.night = L.paintSky('#050a1a', '#1a2440', '#4a5a80', '#2a3456', '#141a30', 11, { stars: true });
  SKY.nightLow = L.paintSky('#050a1a', '#24304e', '#56668a', '#323e60', '#1a2038', 31, { stars: true, banks: [[300, 640, 700, 200, 60], [1000, 600, 800, 160, 60], [1650, 660, 600, 220, 60]] });
  SKY.nightClear = L.paintSky('#040816', '#18223c', '#2a3452', '#202a46', '#141a2e', 37, { stars: true, banks: [[400, 900, 500, 90, 30], [1500, 920, 600, 80, 30]] });
  SKY.dawn = L.paintSky('#3a4a7a', '#f0b890', '#ffe0c0', '#d0a8a0', '#8a7a90', 13, { sun: [1500, 860] });
  SKY.grey = L.paintSky('#6a7280', '#b8bcc0', '#d8dadc', '#a0a4a8', '#80848a', 17);
  SKY.storm = L.paintSky('#0a0e18', '#1e2430', '#3a4050', '#262c38', '#14181e', 41, { banks: [[300, 300, 900, 300, 90], [1100, 250, 1000, 320, 90], [1700, 320, 700, 300, 80]] });
  SKY.wall = (() => { const cv = document.createElement('canvas'); cv.width = 16; cv.height = 16; const x = cv.getContext('2d'); x.fillStyle = '#1a1410'; x.fillRect(0, 0, 16, 16); const t = new THREE.CanvasTexture(cv); return t; })();
}
// night looks
export const nightLook = (o = {}) => L.look(o.sky || 'night', o.fog === false ? null : [o.fogC ?? 0x0c1428, o.fogD ?? .004], o.hemi ?? .75, o.moon ?? 1.0, 0x9ab4e8, o.moonPos || [-60, 80, -40], o.target || [0, 0, 0], [0x7a90c8, 0x1a1810]);
// moon sprite
let MOON_T = null; function moonTex() { if (MOON_T) return MOON_T; const cv = document.createElement('canvas'); cv.width = cv.height = 128; const x = cv.getContext('2d'); const g = x.createRadialGradient(64, 64, 20, 64, 64, 64); g.addColorStop(0, 'rgba(240,240,220,1)'); g.addColorStop(.42, 'rgba(240,240,220,1)'); g.addColorStop(.48, 'rgba(200,210,240,.35)'); g.addColorStop(1, 'rgba(160,180,240,0)'); x.fillStyle = g; x.fillRect(0, 0, 128, 128); x.fillStyle = 'rgba(180,180,160,.5)'; for (const [a, b, r] of [[54, 56, 7], [74, 70, 5], [60, 78, 4], [72, 52, 3]]) { x.beginPath(); x.arc(a, b, r, 0, 7); x.fill(); } return MOON_T = new THREE.CanvasTexture(cx(x)); }
const cx = x => x.canvas;
export function moon(set, x, y, z, s = 60) { const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: moonTex(), transparent: true, depthWrite: false, fog: false })); sp.position.set(x, y, z); sp.scale.setScalar(s); SETS[set].add(sp); return sp; }
// soft cloud puff sprites for flight scenes
let PUFF2 = null; function puffTex() { if (PUFF2) return PUFF2; const cv = document.createElement('canvas'); cv.width = cv.height = 128; const x = cv.getContext('2d'), r = rng(9); for (let i = 0; i < 30; i++) { const px = 64 + (r() - .5) * 60, py = 70 + (r() - .5) * 34, rr = 16 + r() * 22; const g = x.createRadialGradient(px, py, 0, px, py, rr); g.addColorStop(0, 'rgba(255,255,255,.55)'); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.beginPath(); x.arc(px, py, rr, 0, 7); x.fill(); } return PUFF2 = new THREE.CanvasTexture(cv); }
export function cloudField(set, n, box, col = 0x56688e, seed = 5, size = [40, 110], op = .7) { const g = new THREE.Group(), r = rng(seed); for (let i = 0; i < n; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: puffTex(), color: col, transparent: true, depthWrite: false, opacity: op * (.6 + r() * .4), fog: true })); s.position.set(lerp(box[0], box[1], r()), lerp(box[2], box[3], r()), lerp(box[4], box[5], r())); const sc = lerp(size[0], size[1], r()); s.scale.set(sc * 1.6, sc * .7, 1); g.add(s); } SETS[set].add(g); return g; }
// ---------- terrain helpers ----------
function strip(w, d, col, y = .02) { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, d), new THREE.MeshToonMaterial({ color: col, gradientMap: GRAD, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -2 })); m.rotation.x = -Math.PI / 2; m.position.y = y; m.receiveShadow = true; m.userData.noToon = true; return m; }
export function riverMesh(pts, w, col = 0x1e2c44) { const shape = []; const L2 = pts.map(p => V3(p[0], 0, p[1])); const geo = new THREE.BufferGeometry(), pos = [], idx = [];
  for (let i = 0; i < L2.length; i++) { const a = L2[Math.max(0, i - 1)], b = L2[Math.min(L2.length - 1, i + 1)], d = b.clone().sub(a).normalize(), nrm = V3(-d.z, 0, d.x); const p = L2[i]; pos.push(p.x + nrm.x * w / 2, .05, p.z + nrm.z * w / 2, p.x - nrm.x * w / 2, .05, p.z - nrm.z * w / 2); if (i) { const k = i * 2; idx.push(k - 2, k, k - 1, k - 1, k, k + 1); } }
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setIndex(idx); geo.computeVertexNormals(); const m = new THREE.Mesh(geo, new THREE.MeshToonMaterial({ color: col, gradientMap: GRAD, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -4 })); m.userData.noToon = true; m.receiveShadow = true; return m; }
function village(g, cx0, cz0, n, seed, o = {}) { const r = rng(seed), list = []; for (let i = 0; i < n; i++) { const h = P.room ? null : null; const w = 6 + r() * 3, d = 5 + r() * 2; const hs = L.house(w, 3, d, { color: o.wall ?? [0xb8a888, 0xa89878, 0xc8b898][i % 3], roof: o.roof ?? 0x6a5a48, lit: o.lit && r() < .4, roofTex: 'clay_roof_tiles' }); at(hs, cx0 + (i % 4) * 14 + (r() - .5) * 4, 0, cz0 + Math.floor(i / 4) * 16 + (r() - .5) * 4, (r() - .5) * .3); g.add(hs); list.push(hs); } return list; }
// isba: Russian log house
export function isba(o = {}) { const g = new THREE.Group(), log = mat(o.col ?? 0x6a4a30, .9), w = o.w || 7, d = o.d || 5.5, h = 2.8; for (let i = 0; i < 9; i++) { const y = .15 + i * .3; for (const s of [-1, 1]) { mesh(new THREE.CylinderGeometry(.15, .15, w + .5, 8), log, [0, y, s * d / 2], [0, 0, Math.PI / 2], g); mesh(new THREE.CylinderGeometry(.15, .15, d + .5, 8), log, [s * w / 2, y + .15, 0], [Math.PI / 2, 0, 0], g); } }
  mesh(new THREE.BoxGeometry(w - .2, h, d - .2), mat(0x3a2a1c, .9), [0, h / 2, 0], [0, 0, 0], g);
  const sh = new THREE.Shape(); sh.moveTo(-d / 2 - .5, 0); sh.lineTo(0, 2.4); sh.lineTo(d / 2 + .5, 0); sh.closePath(); const rg = new THREE.ExtrudeGeometry(sh, { depth: w + .8, bevelEnabled: false }); rg.translate(0, 0, -(w + .8) / 2); mesh(rg, mat(o.roof ?? 0x5a5040, .9), [0, h, 0], [0, Math.PI / 2, 0], g);
  const win = mat(o.lit ? 0xffc870 : 0x141820, .3, 0, { emissive: o.lit ? 0xffa040 : 0, emissiveIntensity: 1.3 }); for (const x of [-w / 4, w / 4]) { mesh(new THREE.BoxGeometry(.8, .9, .1), win, [x, 1.6, d / 2 + .17], [0, 0, 0], g); mesh(new THREE.BoxGeometry(1.0, .1, .14), mat(0xd8d0b8, .7), [x, 2.1, d / 2 + .2], [0, 0, 0], g); }
  if (o.snow) mesh(rg.clone(), mat(0xf0f4f8, .9), [0, h + .08, 0], [0, Math.PI / 2, 0], g).scale.set(1.01, 1.0, 1.0);
  mesh(new THREE.BoxGeometry(.5, 1.4, .5), mat(0x6a5a4a, .9), [w / 4, h + 1.6, -.6], [0, 0, 0], g); return g; }
// ---------- SETS ----------
export function airfieldSet() { const g = L.addSet('af', ...POS.af); const gr0 = L.ground(g, 'grass'); gr0.material.color.set(0x6a7650); U.afGround = gr0;
  g.add(strip(300, 26, 0x7e8a5e));
  U.flarePots = []; for (let x = -120; x <= 120; x += 20) for (const z of [-13, 13]) { const f = X.flarePot(); at(f, x, 0, z); g.add(f); U.flarePots.push(f); }
  for (const [x, z] of [[-128, 0], [-128, -4], [-128, 4], [-132, 0], [-136, 0]]) { const f = X.flarePot(); at(f, x, 0, z); g.add(f); U.flarePots.push(f); } // landing T
  U.parked = [-44, -28, -12, 4, 20, 36].map((x, i) => { const p = X.po2({ seed: i }); at(p, x, 0, -32, -Math.PI / 2); p.userData.set(0, { ground: true, propA: .3 + i }); g.add(p); return p; });
  U.lorry = X.lorry({ tank: true }); at(U.lorry, -66, 0, -46, .3); g.add(U.lorry);
  U.lorry2 = X.lorry({ tarp: true }); at(U.lorry2, 58, 0, -50, -2.6); g.add(U.lorry2);
  U.carts = [0, 1, 2, 3].map(i => { const c = X.bombCart(2); at(c, -40 + i * 16, 0, -24, Math.PI / 2); g.add(c); return c; });
  for (let i = 0; i < 6; i++) { const d = X.fuelDrum(); at(d, -60 + (i % 3) * .65, 0, -40 + Math.floor(i / 3) * .65); g.add(d); }
  const cr = [0, 1, 2, 3, 4].map(i => { const c = mesh(new THREE.BoxGeometry(1.2, .5, .5), mat(0x5a4a2e, .8), [50 + (i % 3) * 1.25, .25 + Math.floor(i / 3) * .5, -40], [0, 0, 0], g); return c; });
  U.dug = X.dugout(5, 4); at(U.dug, 30, 0, -58, Math.PI / 2); g.add(U.dug);
  U.tents = [[-20, -60], [-6, -62], [8, -60]].map(([x, z], i) => { const t = X.tent(4, 3); at(t, x, 0, z, Math.PI / 2); g.add(t); return t; });
  for (let i = 0; i < 26; i++) { const b = X.birch(8 + (i % 4) * 2, i + 3); at(b, -150 + i * 12 + (i % 3) * 3, 0, -84 - (i % 4) * 5); g.add(b); }
  g.add(X.pineRow(90, -400, 400, -260, -110, 11)); g.add(X.pineRow(60, -400, 400, 90, 220, 12));
  U.sock = X.windsock(); at(U.sock, 70, 0, -22); g.add(U.sock);
  U.afLamps = [[-30, -27], [-6, -27], [18, -27], [42, -40], [26, -52]].map(([x, z]) => { const l = X.lampPost(2.4); at(l, x, 0, z); g.add(l); return l; });
  U.lanterns = [0, 1, 2].map(i => { const l = X.lantern(); g.add(l); return l; });
  U.stands = [0, 1].map(i => { const s = X.stand(1.6, .9); g.add(s); return s; });
  U.ladder = X.ladder(1.8); g.add(U.ladder);
  // hero aircraft + crews
  U.hp = X.po2({ seed: 9 }); g.add(U.hp); U.hp2 = X.po2({ seed: 10 }); g.add(U.hp2); U.pop = X.po2({ seed: 11, holes: true }); g.add(U.pop);
  U.crew = [0, 1, 2, 3, 4, 5].map(i => { const m = X.person({ kit: i % 3 === 2 ? 'suit' : 'flight', seed: 40 + i, mapcase: i % 2 === 1 }); g.add(m); return m; });
  U.popova = X.person({ kit: 'flight', seed: 7, hairC: 0x3a2214, eye: '#4a6a7a' }); g.add(U.popova);
  U.popNav = X.person({ kit: 'flight', seed: 8, hairC: 0x8a6a3a, mapcase: true }); g.add(U.popNav);
  U.mech = [0, 1, 2, 3, 4, 5, 6, 7].map(i => { const m = X.person({ kit: i % 3 === 1 ? 'armourer' : 'mech', seed: 60 + i, wrench: i % 3 === 0 }); g.add(m); return m; });
  U.afBombs = [0, 1, 2, 3].map(() => { const b = X.bomb(); g.add(b); return b; });
  U.hose = mesh(new THREE.CylinderGeometry(.035, .035, 1, 6), mat(0x1a1a18, .7), [0, 0, 0], [0, 0, 0], g);
}
export function skySet() { const g = L.addSet('sky', ...POS.sky);
  const gr = L.ground(g, 'grass', 9000); gr.material = gr.material.clone(); gr.material.color.set(0x3a4a2c);
  for (let i = 0; i < 40; i++) { const r = rng(i + 70); const f = strip(80 + r() * 120, 60 + r() * 90, [0x5a5a38, 0x4a5a30, 0x6a5a3a][i % 3], .03); f.position.set((r() - .5) * 2400, .03 + i * .002, (r() - .5) * 2400); f.rotation.z = r() * 3; g.add(f); }
  g.add(X.pineRow(500, -1600, 1600, -1600, -200, 21, { h: 14, hv: 10 })); g.add(X.pineRow(400, -1600, 1600, 300, 1600, 22, { h: 14, hv: 10 }));
  g.add(riverMesh([[-1800, 120], [-1200, 60], [-700, 160], [-200, 60], [300, -40], [800, 40], [1300, -60], [1900, 20]], 34));
  village(g, -300, -120, 8, 3, { lit: false }); village(g, 500, 140, 6, 4, { lit: false });
  U.skyClouds = cloudField('sky', 70, [-1500, 1500, 230, 330, -1500, 1500], 0x5a6c94, 5, [60, 160], .55);
  U.skyClouds2 = cloudField('sky', 40, [-1500, 1500, 480, 560, -1500, 1500], 0x6a7ca4, 6, [80, 200], .45);
  U.moon = moon('sky', -900, 900, -1800, 160);
  U.skyP = [0, 1, 2].map(i => { const p = X.po2({ seed: 70 + i }); g.add(p); return p; }); U.sky3 = U.skyP; U.skyQ = [0, 1, 2].map(i => { const p = X.po2({ seed: 80 + i }); g.add(p); p.visible = false; return p; });
  U.fallBombs = [0, 1, 2, 3].map(() => { const b = X.bomb(); g.add(b); return b; });
  U.skyCrew = [0, 1, 2, 3].map(i => { const m = X.person({ kit: i % 2 ? 'suit' : 'flight', seed: 90 + i }); g.add(m); m.position.y = -500; return m; });
  U.skySnow = L.snowfall(2500, [30, 16, 30], [0, 0, 0]); g.add(U.skySnow);
}
export function targetSet() { const g = L.addSet('tg', ...POS.tg); L.ground(g, 'mud');
  U.tgHouses = []; for (let i = 0; i < 9; i++) { const r = rng(i + 30); const h = isba({ col: [0x5a4030, 0x6a4a30, 0x4e3a2a][i % 3], lit: false }); at(h, -70 + (i % 5) * 22 + r() * 5, 0, -50 - Math.floor(i / 5) * 18 + r() * 5, (r() - .5) * .4); g.add(h); U.tgHouses.push(h); }
  // trench line with sandbags
  { const berm = mesh(new THREE.CylinderGeometry(1, 1, 80, 12, 1, false, 0, Math.PI), mat(0x4a3e2e, 1), [0, 0, 32], [0, 0, Math.PI / 2], g); berm.scale.set(.95, 1, 1.6); const sb = L.sandbags(80, 2); at(sb, 0, .55, 31.4); g.add(sb); }
  // supply dump: crates and drums under camouflage net
  U.dump = new THREE.Group(); at(U.dump, 40, 0, -10); g.add(U.dump); for (let i = 0; i < 18; i++) { const r = rng(i + 90); mesh(new THREE.BoxGeometry(1.2, .7, .8), mat(0x4e4a34, .8), [(i % 6) * 1.3 - 3, .35 + Math.floor(i / 12) * .7, Math.floor(i / 6) % 2 * 1.0], [0, (r() - .5) * .2, 0], U.dump); }
  for (let i = 0; i < 10; i++) { const d = X.fuelDrum(0x3a3e34); at(d, 5 + (i % 5) * .7, 0, -1.8 - Math.floor(i / 5) * .7); U.dump.add(d); }
  const net = mesh(new THREE.ConeGeometry(9, 3.2, 4, 1, true), mat(0x3e4630, .95, 0, { side: THREE.DoubleSide }), [1, 1.6, 0], [0, Math.PI / 4, 0], U.dump); net.scale.set(1.2, 1, .7);
  // trucks and tents
  U.tgTrucks = [0, 1, 2].map(i => { const t = X.lorry({ col: 0x4e524a, tarp: true }); at(t, -20 + i * 9, 0, 6, .1 * i); g.add(t); return t; });
  U.tgTents = [0, 1, 2, 3].map(i => { const t = X.tent(5, 3.5, 0x4e5244); at(t, -50 + i * 8, 0, 10, Math.PI / 2); g.add(t); return t; });
  // railway with wagons
  const tk = L.track2(500, -250); at(tk, 0, 0, -90); g.add(tk); U.wagons = [0, 1, 2, 3, 4].map(i => { const b = L.boxcar2({ stove: false, tint: [0x5a4a3e, 0x4e4438][i % 2] }); at(b, -30 + i * 9, 0, -90); g.add(b); return b; });
  // searchlights, flak, soldiers
  U.sl = [[-30, 0, 45], [25, 0, 50], [70, 0, 20], [-75, 0, 15]].map(([x, y, z]) => { const s = X.searchlight(); at(s, x, y, z); g.add(s); return s; });
  U.fk = [[-8, 0, 48], [45, 0, 40]].map(([x, y, z]) => { const f = X.flak(); at(f, x, y, z); g.add(f); return f; });
  U.ger = [...Array(12)].map((_, i) => { const m = X.person({ kit: i % 4 === 3 ? 'germanCap' : 'german', seed: 120 + i, mustache: i % 3 === 0 }); g.add(m); return m; });
  U.tgFires = [0, 1, 2].map(() => { const f = L.fire(16, 4); g.add(f); return f; });
  U.tgBlasts = [0, 1, 2, 3, 4].map(() => { const b = L.blast({ size: 6, smokeCol: 0x2a2624 }); g.add(b); return b; });
  U.tracers = [0, 1, 2].map(() => { const t = X.tracers(16); g.add(t); return t; });
  U.bursts = [...Array(8)].map(() => { const b = X.burst(); g.add(b); return b; });
  g.add(X.pineRow(120, -500, 500, -300, -130, 31)); g.add(X.pineRow(80, -500, 500, 120, 300, 32));
  U.tgMoon = moon('tg', -500, 600, -1400, 110);
  U.tgPlanes = [0, 1, 2].map(i => { const p = X.po2({ seed: 20 + i }); g.add(p); return p; });
}
export function clubSet() { const g = L.addSet('club', ...POS.club); L.ground(g, 'grass'); const gr = g.children[g.children.length - 1];
  U.hangar = X.hangar(20, 16, 7); at(U.hangar, -10, 0, -30); g.add(U.hangar);
  const banner = X.TT(['АЭРОКЛУБ'], { w: 1024, h: 160, bg: '#b8241c', fg: '#f8f0e0', size: 110 }); L.plate(9, 1.4, banner, g, [-10, 5.4, -21.9]);
  U.clubPlanes = [0, 1].map(i => { const p = X.po2({ seed: 30 + i, col: 0x8a9a86, under: 0xc8ccc4 }); p.userData.bombs.forEach(b => b.visible = false); g.add(p); return p; });
  U.cSock = X.windsock(); at(U.cSock, 30, 0, -26); g.add(U.cSock);
  // parachute tower
  const tw = new THREE.Group(); for (const [x, z] of [[-1.5, -1.5], [1.5, -1.5], [-1.5, 1.5], [1.5, 1.5]]) X.strut([x, 0, z], [x * .3, 24, z * .3], .12, mat(0x8a8a86, .5, .5), tw); mesh(new THREE.BoxGeometry(2.2, .3, 2.2), mat(0x8a8a86, .5, .5), [0, 24, 0], [0, 0, 0], tw); mesh(new THREE.BoxGeometry(8, .25, .25), mat(0x8a8a86, .5, .5), [3, 24.4, 0], [0, 0, 0], tw); at(tw, 45, 0, -60); g.add(tw);
  for (let i = 0; i < 14; i++) { const b = X.birch(9 + (i % 3) * 2, i + 50); at(b, -70 + i * 11, 0, -70 - (i % 3) * 6); g.add(b); }
  g.add(X.pineRow(60, -400, 400, -300, -110, 41, { col: 0x2e4a30 }));
  // flag on a pole: flag top at pole top
  const pole = L.poleWithFlag(10, L.flag(2.4, 1.6, ['#c8241c'], { draw: x => { x.fillStyle = '#e8c040'; x.font = 'bold 22px serif'; x.fillText('☭', 10, 28); } })); at(pole, 8, 0, -24); g.add(pole); U.clubFlag = pole.children[pole.children.length - 1];
  U.youth = [...Array(10)].map((_, i) => { const kits = ['dress', 'dress2', 'dress3', 'civilM', 'dress', 'civilM', 'dress2', 'tunicT', 'dress3', 'civilM']; const m = X.person({ kit: kits[i], seed: 200 + i, bun: i % 2 === 0, over: i === 4 ? { top: 0x4a6a3a, low: 0x4a6a3a } : i === 8 ? { top: 0xe8e0c8, low: 0x2a3a5a } : {} }); g.add(m); return m; });
  U.instr = X.person({ kit: 'pilotM', seed: 222 }); g.add(U.instr);
  U.aviatrix = X.person({ kit: 'flight', seed: 233, hairC: 0x2a1a12 }); g.add(U.aviatrix);
  U.podium = mesh(new THREE.BoxGeometry(3, .5, 2), mat(0xb8241c, .8), [0, .25, 0], [0, 0, 0], g);
  U.flowers = new THREE.Group(); for (let i = 0; i < 7; i++) mesh(new THREE.SphereGeometry(.045, 8, 6), mat([0xe84040, 0xf0e060, 0xf8f8f0][i % 3], .7), [(i % 3 - 1) * .05, .12 + Math.floor(i / 3) * .04, (i % 2 - .5) * .06], [0, 0, 0], U.flowers); mesh(new THREE.ConeGeometry(.08, .24, 8), mat(0x4a7a3a, .8), [0, 0, 0], [Math.PI, 0, 0], U.flowers); g.add(U.flowers);
}
export function farmSet() { const g = L.addSet('farm', ...POS.farm); L.ground(g, 'grass');
  for (let i = 0; i < 16; i++) { const f = strip(70, 36, [0xc8b060, 0xb8a050, 0x8a9a50, 0xa89448][i % 4], .03 + i * .002); f.position.set(-140 + (i % 4) * 74, f.position.y, -60 + Math.floor(i / 4) * 38); g.add(f); for (let k = 0; k < 6; k++) { const s = strip(70, .6, 0x8a7a40, .035 + i * .002); s.position.set(f.position.x, s.position.y, f.position.z - 15 + k * 6); g.add(s); } }
  U.farmIsbas = [0, 1, 2, 3].map(i => { const h = isba({ col: 0x7a5a3a, roof: 0x8a7a5a }); at(h, -120 + i * 12, 0, -110, (i % 2) * .2); g.add(h); return h; });
  g.add(X.pineRow(80, -500, 500, -320, -150, 51, { col: 0x2e4a30 })); for (let i = 0; i < 10; i++) { const b = X.birch(10, i + 80); at(b, -60 + i * 14, 0, 100); g.add(b); }
  U.farmPlane = X.po2({ seed: 40, col: 0x9aa48a, under: 0xc8ccc4 }); U.farmPlane.userData.bombs.forEach(b => b.visible = false); g.add(U.farmPlane);
  U.dust = L.smoke(V3(), { n: 40, color: 0xe8e4d0, wind: [0, -1], rise: -1.5, size: 2.2, grow: 4, life: 3, opacity: .55 }); g.add(U.dust);
  U.farmers = [0, 1, 2].map(i => { const m = X.person({ kit: i === 1 ? 'civilM' : 'dress3', seed: 260 + i }); g.add(m); return m; });
  U.farmPlane2 = X.po2({ seed: 41, col: 0x46603a }); U.farmPlane2.userData.bombs.forEach(b => b.visible = false); g.add(U.farmPlane2);
  U.meadowMech = [0, 1].map(i => { const m = X.person({ kit: 'mech', seed: 270 + i, wrench: i === 0 }); g.add(m); return m; });
}
export function officeSet() { const g = L.addSet('off', ...POS.off);
  const rm = P.room(7, 6, 3.4, { wall: 0xc8b894, floor: 0x7a5a3a }); g.add(rm);
  const win = P.windowPane(2.2, 1.6, P.nightCity(5, { top: '#8aa8c8', bot: '#d8dce0' }), false); at(win, 0, 1.9, -2.92); g.add(win); win.children[0].material.map = (() => { const cv = document.createElement('canvas'); cv.width = 512; cv.height = 512; const x = cv.getContext('2d'), gr = x.createLinearGradient(0, 0, 0, 512); gr.addColorStop(0, '#9ab8d8'); gr.addColorStop(1, '#e8e4d8'); x.fillStyle = gr; x.fillRect(0, 0, 512, 512); x.fillStyle = '#7a8088'; for (let i = 0; i < 10; i++) { const bh = 120 + (i * 53) % 160; x.fillRect(i * 52, 512 - bh, 46, bh); } x.fillStyle = '#8a3a2a'; x.beginPath(); x.moveTo(300, 330); x.lineTo(330, 150); x.lineTo(360, 330); x.fill(); x.fillStyle = '#c8241c'; x.beginPath(); x.moveTo(330, 120); for (let k = 0; k < 10; k++) { const a = -Math.PI / 2 + k * Math.PI / 5, rr = k % 2 ? 6 : 14; x.lineTo(330 + Math.cos(a) * rr, 130 + Math.sin(a) * rr); } x.fill(); const t = new THREE.CanvasTexture(x.canvas); t.colorSpace = THREE.SRGBColorSpace; return t; })();
  U.desk = P.desk(1.8, .9); at(U.desk, 0, 0, -.6); g.add(U.desk); const ch = P.chair(); at(ch, 0, 0, -1.5, -Math.PI / 2); g.add(ch); U.offChair = ch;
  U.lamp = P.deskLamp(true); at(U.lamp, -.65, .79, -.75); g.add(U.lamp);
  const ph = new THREE.Group(); mesh(new THREE.BoxGeometry(.22, .08, .18), mat(0x141210, .4), [0, .04, 0], [0, 0, 0], ph); mesh(new THREE.CapsuleGeometry(.025, .16, 4, 8), mat(0x141210, .4), [0, .12, 0], [0, 0, Math.PI / 2], ph); at(ph, .6, .79, -.7); g.add(ph); U.phone = ph;
  U.letters = new THREE.Group(); for (let i = 0; i < 40; i++) { const r = rng(i + 5); mesh(new THREE.BoxGeometry(.16, .006, .11), mat([0xeae0c8, 0xe0d4b8, 0xf0e8d8][i % 3], .9), [(r() - .5) * .5, i * .007, (r() - .5) * .3], [0, (r() - .5) * .8, 0], U.letters); } at(U.letters, .1, .79, -.45); g.add(U.letters);
  const shelf = P.bookshelf(2, 2.4); at(shelf, -3.3, 0, -1, Math.PI / 2); g.add(shelf);
  const fs = P.flagStand(['#c8241c'], { w: 1.0, h: .66, draw: x => { x.fillStyle = '#e8c040'; x.font = 'bold 22px serif'; x.fillText('☭', 10, 28); } }); at(fs, 2.4, 0, -2.3); g.add(fs); U.offFlag = fs.userData.flag;
  // wall map of the USSR & an aircraft photograph
  const mp = X.TT([''], { w: 1024, h: 640, bg: '#d8cca8', draw: (x) => { x.fillStyle = '#c8b48a'; x.beginPath(); x.moveTo(60, 300); for (let i = 0; i < 40; i++) x.lineTo(60 + i * 23, 300 - Math.sin(i * .5) * 60 - (i % 7) * 8 - 120 * Math.sin(i / 40 * Math.PI)); x.lineTo(980, 480); x.lineTo(60, 520); x.fill(); x.strokeStyle = '#8a2a1a'; x.lineWidth = 6; x.setLineDash([16, 10]); x.beginPath(); x.moveTo(150, 330); x.quadraticCurveTo(500, 180, 900, 300); x.stroke(); } });
  L.plate(2.4, 1.5, mp, g, [-1.6, 2.1, -2.9]); L.plate(.6, .45, X.TT(['', ''], { w: 256, h: 192, bg: '#6a6458', draw: x => { x.fillStyle = '#2a2620'; x.fillRect(40, 70, 170, 14); x.fillRect(110, 50, 30, 60); x.fillRect(60, 100, 130, 8); } }), g, [1.6, 2.1, -2.9]);
  U.raskova = X.person({ kit: 'raskova', seed: 300, hairC: 0x2a1a12, goldStar: true, medals: 2, bun: true }); g.add(U.raskova);
  U.visitor = [0, 1].map(i => { const m = X.person({ kit: i ? 'dress' : 'tunicT', seed: 310 + i }); g.add(m); return m; });
}
export function hqSet() { const g = L.addSet('hq', ...POS.hq);
  const rm = P.room(12, 8, 4, { wall: 0xb8a888, floor: 0x6a4a2a, panel: 0x3a2412 }); g.add(rm);
  const tb = P.longTable(6, 1.6); g.add(tb); U.hqChairs = []; for (let i = 0; i < 6; i++) for (const s of [-1, 1]) { const c = P.chair(); at(c, -2.5 + i * 1.0, 0, s * 1.2, s > 0 ? Math.PI / 2 : -Math.PI / 2); g.add(c); U.hqChairs.push(c); }
  g.add(at(P.papers(10, 4), 0, 0, 0));
  U.hqMen = [...Array(6)].map((_, i) => { const m = X.person({ kit: 'officer', seed: 330 + i, mustache: i % 2 === 0, medals: 1 + (i % 3) }); g.add(m); return m; });
  U.hqRaskova = X.person({ kit: 'raskova', seed: 300, hairC: 0x2a1a12, goldStar: true, medals: 2, bun: true }); g.add(U.hqRaskova);
  const fs = P.flagStand(['#c8241c'], { w: 1.2, h: .8 }); at(fs, -5, 0, -3.3); g.add(fs); U.hqFlag = fs.userData.flag;
  L.plate(3.4, 2.2, X.TT([''], { w: 1024, h: 680, bg: '#d4c8a4', draw: x => { x.fillStyle = '#b8a47c'; x.fillRect(40, 40, 944, 600); x.strokeStyle = '#8a1a10'; x.lineWidth = 8; x.beginPath(); x.moveTo(300, 100); x.lineTo(380, 300); x.lineTo(320, 520); x.stroke(); x.fillStyle = '#2a4a8a'; for (let i = 0; i < 5; i++) { x.beginPath(); x.moveTo(200 + i * 30, 150 + i * 80); x.lineTo(280 + i * 20, 170 + i * 80); x.lineTo(210 + i * 30, 190 + i * 80); x.fill(); } } }), g, [1, 2.3, -3.9]);
  for (const x of [-4, 4]) { const w = P.windowPane(1.4, 2.0, P.nightCity(8, { top: '#8aa8c8', bot: '#c8ccd0' }), false); at(w, x, 2.2, -3.92); g.add(w); }
}
export function depotSet() { const g = L.addSet('dep', ...POS.dep);
  const rm = P.room(12, 8, 3.6, { wall: 0x9a9078, floor: 0x5a4a3a }); g.add(rm);
  const counter = mesh(new THREE.BoxGeometry(6, 1.0, .7), P.room ? mat(0x5a3a22, .8) : null, [0, .5, -1.5], [0, 0, 0], g);
  for (let s = 0; s < 3; s++) { const sh = new THREE.Group(); at(sh, -3 + s * 3, 0, -3.6); g.add(sh); mesh(new THREE.BoxGeometry(2.6, 2.6, .5), mat(0x4a3420, .9), [0, 1.3, -.1], [0, 0, 0], sh);
    for (let r = 0; r < 4; r++) { mesh(new THREE.BoxGeometry(2.5, .04, .5), mat(0x6a4a2a, .8), [0, .3 + r * .6, .05], [0, 0, 0], sh); for (let k = 0; k < 6; k++) { if (s === 1) { mesh(new THREE.BoxGeometry(.36, .14, .42), mat([0x6a6a46, 0x5a5a3c, 0x7a7650][k % 3], .9), [-1.05 + k * .42, .39 + r * .6, .07], [0, 0, 0], sh); mesh(new THREE.BoxGeometry(.36, .12, .42), mat(0x6a6a46, .9), [-1.05 + k * .42, .52 + r * .6, .07], [0, 0, 0], sh); } else { const bt = new THREE.Group(); at(bt, -1.05 + k * .42, .32 + r * .6, .1); sh.add(bt); mesh(new THREE.CylinderGeometry(.07, .08, .34, 10), mat(0x1a1410, .5), [0, .17, 0], [0, 0, 0], bt); mesh(new THREE.BoxGeometry(.3, .08, .11), mat(0x1a1410, .5), [.06, .04, 0], [0, 0, 0], bt); } } } }
  U.bigBoots = [0, 1].map(i => { const bt = new THREE.Group(); mesh(new THREE.CylinderGeometry(.095, .1, .44, 12), mat(0x1a1410, .5), [0, .22, 0], [0, 0, 0], bt); mesh(new THREE.BoxGeometry(.4, .1, .14), mat(0x1a1410, .5), [.09, .05, 0], [0, 0, 0], bt); g.add(bt); return bt; });
  U.coat = new THREE.Group(); { const cm = mat(0x6a6a46, .95); const bd = mesh(new THREE.CylinderGeometry(.22, .42, 1.25, 16), cm, [0, 0, 0], [0, 0, 0], U.coat); bd.scale.set(1, 1, .35); for (const s2 of [-1, 1]) mesh(new THREE.CylinderGeometry(.08, .1, .72, 10), cm, [s2 * .36, .14, 0], [0, 0, s2 * .18], U.coat); mesh(new THREE.BoxGeometry(.32, .12, .2), mat(0x5a5a3c, .95), [0, .62, 0], [0, 0, 0], U.coat); for (let i = 0; i < 4; i++) mesh(new THREE.SphereGeometry(.02, 6, 4), mat(0xc9a24d, .3, .9), [0, .4 - i * .2, .15], [0, 0, 0], U.coat); } g.add(U.coat);
  U.cloth = mesh(new THREE.SphereGeometry(.08, 8, 6), mat(0xe8e0c8, .9), [0, 0, 0], [0, 0, 0], g);
  U.bench = new THREE.Group(); mesh(new THREE.BoxGeometry(2.2, .06, .4), mat(0x6a4a2a, .9), [0, .44, 0], [0, 0, 0], U.bench); for (const x of [-1, 1]) mesh(new THREE.BoxGeometry(.06, .44, .36), mat(0x6a4a2a, .9), [x, .22, 0], [0, 0, 0], U.bench); at(U.bench, -3, 0, 1.6); g.add(U.bench);
  U.qm = X.person({ kit: 'officer', seed: 350, mustache: true, over: { hat: 'none' } }); g.add(U.qm);
  U.recruits = [...Array(6)].map((_, i) => { const m = X.person({ kit: ['dress', 'dress2', 'dress3', 'tunic', 'dress', 'tunicT'][i], seed: 360 + i, bun: i % 2 === 1 }); g.add(m); return m; });
  const lampB = mesh(new THREE.SphereGeometry(.12, 10, 8), new THREE.MeshBasicMaterial({ color: 0xfff0c0 }), [0, 3.3, 0], [0, 0, 0], g); lampB.userData.noToon = true;
}
export function engelsSet() { const g = L.addSet('eng', ...POS.eng); L.ground(g, 'snow');
  U.engPlanes = [-36, -20, -4, 12, 28].map((x, i) => { const p = X.po2({ seed: 50 + i }); at(p, x, 0, -24, -Math.PI / 2); p.userData.set(0, { ground: true, propA: i }); p.userData.bombs.forEach(b => b.visible = false); g.add(p); return p; });
  for (const [x, z] of [[-30, -52], [-6, -54], [18, -52]]) { const b = P.room ? L.barrack(14, 6) : null; at(b, x, 0, z); g.add(b); const sn = mesh(new THREE.BoxGeometry(14.6, .12, 3.6), mat(0xf0f4f8, .9), [x, 3.2, z - 1.6], [.5, 0, 0], g); const sn2 = mesh(new THREE.BoxGeometry(14.6, .12, 3.6), mat(0xf0f4f8, .9), [x, 3.2, z + 1.6], [-.5, 0, 0], g); }
  g.add(X.pineRow(90, -400, 400, -260, -90, 61, { snow: true })); g.add(X.pineRow(60, -400, 400, 90, 260, 62, { snow: true }));
  const pole = L.poleWithFlag(9, L.flag(2.2, 1.4, ['#c8241c'], { draw: x => { x.fillStyle = '#e8c040'; x.font = 'bold 22px serif'; x.fillText('☭', 10, 28); } })); at(pole, -46, 0, -40); g.add(pole); U.engFlag = pole.children[pole.children.length - 1];
  U.cadets = [...Array(16)].map((_, i) => { const m = X.person({ kit: i % 4 === 3 ? 'mech' : (i % 4 === 2 ? 'tunicT' : 'suit'), seed: 400 + i, over: i % 4 === 3 ? {} : { hat: i % 2 ? 'pilotka' : 'leather' } }); g.add(m); return m; });
  U.engInstr = X.person({ kit: 'raskova', seed: 300, hairC: 0x2a1a12, goldStar: true, medals: 2, bun: true }); g.add(U.engInstr);
  U.engTable = new THREE.Group(); mesh(new THREE.BoxGeometry(2.4, .06, 1.2), mat(0x6a4a2a, .8), [0, .78, 0], [0, 0, 0], U.engTable); for (const [x, z] of [[-1.1, -.5], [1.1, -.5], [-1.1, .5], [1.1, .5]]) mesh(new THREE.BoxGeometry(.06, .78, .06), mat(0x6a4a2a, .8), [x, .39, z], [0, 0, 0], U.engTable); const mp = L.plate(1.9, 1.0, X.TT([''], { w: 512, h: 270, bg: '#d8cca8', draw: x => { x.strokeStyle = '#2a4a6a'; x.lineWidth = 3; x.beginPath(); x.moveTo(20, 200); x.bezierCurveTo(150, 120, 300, 260, 500, 100); x.stroke(); x.fillStyle = '#5a7a4a'; for (let i = 0; i < 12; i++) x.fillRect(30 + i * 38, 40 + (i * 37) % 120, 26, 18); x.strokeStyle = '#a82418'; x.beginPath(); x.moveTo(60, 230); x.lineTo(380, 80); x.stroke(); } }), U.engTable, [0, .815, 0], [-Math.PI / 2, 0, 0]); at(U.engTable, 0, 0, 6); g.add(U.engTable);
  U.compass = new THREE.Group(); mesh(new THREE.CylinderGeometry(.09, .09, .03, 18), mat(0x2a2a26, .4, .6), [0, 0, 0], [0, 0, 0], U.compass); mesh(new THREE.CircleGeometry(.08, 18), mat(0xe8e4d0, .5), [0, .016, 0], [-Math.PI / 2, 0, 0], U.compass); mesh(new THREE.BoxGeometry(.13, .004, .012), mat(0xc8241c, .5), [0, .02, 0], [0, 0, 0], U.compass); at(U.compass, .6, .83, 6.2); g.add(U.compass);
  U.engSnow = L.snowfall(3000, [80, 30, 80], [0, 0, 0]); g.add(U.engSnow);
}
export function homeSet() { const g = L.addSet('home', ...POS.home);
  const rm = P.room(6, 5, 2.9, { wall: 0xd8c8a0, floor: 0x7a5a3a, panel: 0x6a4a2a }); g.add(rm);
  const win = P.windowPane(1.6, 1.5, P.nightCity(12, { top: '#a8c0d8', bot: '#e8e0d0' }), false); at(win, 1.2, 1.7, -2.42); g.add(win);
  U.armchair = new THREE.Group(); const cm = mat(0x6a2a2a, .9); mesh(new THREE.BoxGeometry(.8, .45, .8), cm, [0, .25, 0], [0, 0, 0], U.armchair); mesh(new THREE.BoxGeometry(.2, .9, .8), cm, [-.4, .6, 0], [0, 0, 0], U.armchair); for (const s of [-1, 1]) mesh(new THREE.BoxGeometry(.8, .25, .15), cm, [0, .55, s * .42], [0, 0, 0], U.armchair); at(U.armchair, -.6, 0, -.6, .3); g.add(U.armchair);
  const tb = P.desk(1.2, .6); at(tb, 1.6, 0, -1.7); g.add(tb); U.homeLamp = P.deskLamp(true); at(U.homeLamp, 2.0, .79, -1.8); g.add(U.homeLamp);
  U.frames = [0, 1, 2].map(i => { const f = L.plate(.36, .46, X.TT([''], { w: 256, h: 320, bg: '#c8b890', draw: x => { x.fillStyle = '#6a5a44'; x.fillRect(20, 20, 216, 280); x.fillStyle = '#d8c8a0'; x.beginPath(); x.arc(128, 120, 40, 0, 7); x.fill(); x.fillRect(78, 170, 100, 110); } }), g, [-1.6 + i * .55, 1.9 + (i % 2) * .1, -2.42]); return f; });
  U.photo = L.plate(.2, .15, X.TT([''], { w: 256, h: 192, bg: '#d8ccb0', draw: x => { x.fillStyle = '#5a5244'; x.fillRect(12, 12, 232, 168); x.fillStyle = '#c8bca0'; x.fillRect(40, 90, 170, 10); x.fillRect(110, 70, 26, 50); x.beginPath(); x.arc(70, 120, 14, 0, 7); x.fill(); } }), g, [0, 0, 0]);
  U.oldPopova = X.person({ kit: 'oldw', seed: 7, eye: '#4a6a7a', medals: 4, goldStar: true }); g.add(U.oldPopova);
  const sh = P.bookshelf(1.6, 2.2); at(sh, -2.8, 0, .6, Math.PI / 2); g.add(sh);
}
export function bunkerSet() { const g = L.addSet('bk', ...POS.bk);
  const rm = P.room(5, 4, 2.2, { wall: 0x5a4632, floor: 0x3a2e22, panel: 0x4a3626, closed: false }); g.add(rm);
  for (let i = 0; i < 9; i++) mesh(new THREE.CylinderGeometry(.11, .11, 5, 8), mat(0x4a3424, .9), [0, 2.1, -1.8 + i * .45], [0, 0, Math.PI / 2], g);
  U.bunks = [0, 1].map(i => { const b = new THREE.Group(); for (const y of [.35, 1.25]) { mesh(new THREE.BoxGeometry(2.0, .08, .8), mat(0x5a4430, .9), [0, y, 0], [0, 0, 0], b); mesh(new THREE.BoxGeometry(1.9, .1, .7), mat(0x5a5a48, .95), [0, y + .08, 0], [0, 0, 0], b); } for (const [x, z] of [[-1, -.38], [1, -.38], [-1, .38], [1, .38]]) mesh(new THREE.BoxGeometry(.08, 1.6, .08), mat(0x4a3424, .9), [x, .8, z], [0, 0, 0], b); at(b, -1.2 + i * 2.5, 0, -1.4); g.add(b); return b; });
  U.sleepers = [0, 1, 2, 3].map(i => { const m = X.person({ kit: 'germanCap', seed: 140 + i, over: { hat: 'none' }, mustache: i % 2 === 0 }); g.add(m); return m; });
  U.bkLamp = X.lantern(); at(U.bkLamp, .2, .8, -1.6); g.add(U.bkLamp); const box = mesh(new THREE.BoxGeometry(.8, .8, .6), mat(0x4e4a34, .8), [.2, .4, -1.6], [0, 0, 0], g);
  U.dustFall = fx(L.smoke(V3(), { n: 30, color: 0x8a7a60, wind: [0, 0], rise: -2.0, size: .35, grow: 2, life: 1.2, opacity: .7 }));
  U.helmets = [0, 1].map(i => { const h = mesh(new THREE.SphereGeometry(.14, 14, 8, 0, Math.PI * 2, 0, Math.PI / 2), mat(0x4e5448, .55, .3), [-1.8 + i * .4, 0, 1.3], [0, 0, 0], g); return h; });
}
export function dayskySet() { const g = L.addSet('dsky', ...POS.dsky); const gr = L.ground(g, 'grass', 9000); gr.material = gr.material.clone(); gr.material.color.set(0x7a8a50);
  for (let i = 0; i < 40; i++) { const r = rng(i + 170); const f = strip(80 + r() * 120, 60 + r() * 90, [0xc8b060, 0x8a9a50, 0xa89448, 0x6a8a40][i % 4], .03); f.position.set((r() - .5) * 2400, .03 + i * .002, (r() - .5) * 2400); f.rotation.z = r() * 3; g.add(f); }
  g.add(X.pineRow(300, -1600, 1600, -1600, -300, 71, { col: 0x2e4a30, h: 14, hv: 10 })); g.add(riverMesh([[-1800, 220], [-900, 160], [-200, 260], [600, 140], [1900, 200]], 30, 0x4a6a8a));
  village(g, 100, -80, 8, 5, {}); cloudField('dsky', 40, [-1500, 1500, 300, 420, -1500, 1500], 0xf8f8f4, 7, [60, 150], .8);
  U.dskyPlanes = [0, 1, 2].map(i => { const p = X.po2({ seed: 60 + i, col: i === 0 ? 0x8a9a86 : 0x46603a }); p.userData.bombs.forEach(b => b.visible = false); g.add(p); return p; });
}
// ---------- shot helpers ----------
export const headPos = m => { const p = V3(); m.updateMatrixWorld(true); m.userData.rig.head.getWorldPosition(p); return p; };
export const fade = (lt, d, a = .4) => clamp(lt / a) * (1 - clamp((lt - d + a) / a));
export function standIn(set, m, x, z, ry = 0, y = 0) { if (m.parent !== SETS[set]) SETS[set].add(m); m.position.set(x, y, z); m.rotation.set(0, ry, 0); return m; }
// world position of a local point on a plane's body
export const onPlane = (pl, x, y, z) => { pl.updateMatrixWorld(true); return pl.userData.body.localToWorld(V3(x, y, z)); };
// camera relative to a plane's frame (follow cam): offsets in plane-local coords (heading only)
export function chase(pl, off, look, fov = 40) { pl.updateMatrixWorld(true); const q = new THREE.Quaternion().setFromEuler(new THREE.Euler(0, pl.rotation.y, 0)); const p = V3(...off).applyQuaternion(q).add(pl.getWorldPosition(V3())); const l = V3(...look).applyQuaternion(q).add(pl.getWorldPosition(V3())); cam.position.copy(p); cam.lookAt(l); cam.fov = fov; cam.updateProjectionMatrix(); }
export function chaseLerp(pl, a, b, la, lb, k, fov = 40) { chase(pl, a.map((v, i) => lerp(v, b[i], k)), la.map((v, i) => lerp(v, lb[i], k)), fov); }

// a spot on the ground in front of the lower wing's leading edge (body x=1.95), plus the facing that looks back under the wing
export function frontOfWing(pl, z) { const set = pl.parent; const a = pl.userData.body.localToWorld(V3(1.95, 0, z)), b = pl.userData.body.localToWorld(V3(.8, 0, z)); pl.updateMatrixWorld(true); const A = pl.userData.body.localToWorld(V3(1.95, 0, z)), B = pl.userData.body.localToWorld(V3(.8, 0, z)); const o = set.position; return { x: A.x - o.x, z: A.z - o.z, ry: facing([B.x - A.x, B.z - A.z]) }; }
export function wingCrouch(m, t, i = 0) { X.act(m, t, 'crouch'); const r = m.userData.rig; r.arms.forEach(a => { a.sh.rotation.z = 1.5 + Math.sin(t * 3 + i) * .08; a.el.rotation.z = .25; }); r.head.rotation.z = -.1; }
