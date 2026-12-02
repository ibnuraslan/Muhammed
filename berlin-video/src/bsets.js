// ===================== bsets.js: shared sets for the Berlin film =====================
import * as L from './lib3.js';
import * as B from './berlin.js';
const { THREE, S, cam, U, SKY, at, mesh, mat, rng, lerp, clamp, ease, pose, facing, SETS, fx, camTo, GRAD } = L;
const { toon, V3 } = B;
export const POS = { bern: [0, 0], street: [3000, 0], under: [6000, 0], strip: [9000, 0], check: [0, 3000], room: [3000, 3000], xroom: [3300, 3000], office: [3600, 3000], gov: [6000, 3000], factory: [9000, 3000], rail: [0, 6000], gate: [3000, 6000] };
export const ct = (set, lt, d, a, b, fov = [35, 35], shake = 0) => { const o = SETS[set].position; camTo(lt, d, [a[0] + o.x, a[1] + o.y, a[2] + o.z, a[3] + o.x, a[4] + o.y, a[5] + o.z], [b[0] + o.x, b[1] + o.y, b[2] + o.z, b[3] + o.x, b[4] + o.y, b[5] + o.z], fov, shake); };
export const wp = (set, x, y, z) => { const o = SETS[set].position; return V3(x + o.x, y + o.y, z + o.z); };
export const light = (k, set, x, y, z, i, col = 0xffb060, dist = 18) => { const l = [L.pl1, L.pl2, L.pl3][k]; const p = wp(set, x, y, z); l.position.copy(p); l.intensity = i; l.color.set(col); l.distance = dist; l.decay = 1.5; };
export const hide = (...objs) => objs.flat().forEach(o => o && (o.position.y = -80));
// screen projection of a set-local point
export const scr = (set, x, y, z) => { const v = wp(set, x, y, z).project(cam); return [(v.x + 1) / 2 * L.W, (1 - v.y) / 2 * L.H, v.z]; };
export function skies() {
  SKY.day = L.paintSky('#5a88c0', '#d8e4ec', '#fff8ee', '#d0dce8', '#9aa8c0', 3);
  SKY.summer = L.paintSky('#4a80c8', '#e0ecf4', '#ffffff', '#dce6f0', '#a8b4c8', 4);
  SKY.morning = L.paintSky('#6a96c8', '#f0e0c8', '#fff4e0', '#d8d0c8', '#9aa0b0', 5, { sun: [1400, 760] });
  SKY.dusk = L.paintSky('#3e4474', '#f2a868', '#ffd8a0', '#d89a8a', '#7a6a8a', 9, { sun: [700, 820] });
  SKY.night = L.paintSky('#070c1c', '#1c2840', '#3a4868', '#283450', '#161e30', 11, { stars: true });
  SKY.dawn = L.paintSky('#4a5a8a', '#f0b890', '#ffe0c0', '#d0a8a0', '#8a7a90', 13, { sun: [1500, 860] });
  SKY.grey = L.paintSky('#7a8088', '#c0c0bc', '#d8d8d2', '#a8a8a4', '#84848a', 17);
  SKY.winter = L.paintSky('#8a96a8', '#d8dce0', '#eef0f2', '#c4c8cc', '#9aa0a8', 19);
  SKY.autumn = L.paintSky('#6a8ab0', '#e8d8c0', '#fff0dc', '#d8c8b4', '#a09088', 23, { sun: [300, 700] });
  SKY.black = (() => { const cv = document.createElement('canvas'); cv.width = 4; cv.height = 4; const x = cv.getContext('2d'); x.fillStyle = '#060504'; x.fillRect(0, 0, 4, 4); const t = new THREE.CanvasTexture(cv); return t; })();
}
const plane = (w, d, m, parent, pos) => { const p = mesh(new THREE.PlaneGeometry(w, d), m, pos, [-Math.PI / 2, 0, 0], parent); p.receiveShadow = true; p.castShadow = false; p.userData.noOutline = true; return p; };
const texMat = (t, rx, ry, col = 0xffffff) => { const tt = t.clone(); tt.needsUpdate = true; tt.repeat.set(rx, ry); return toon(col, { map: tt }); };
export function crowd(set, n, seed, o = {}) { const g = SETS[set]; return [...Array(n)].map((_, i) => { const m = B.civ(seed + i, o); g.add(m); return m; }); }

// ---------------- BERNAUER STRASSE (1961) ----------------
// south side tenements (East) fronts at z=0, west pavement z 0..4.5, road 4.5..13.5, north pavement 13.5..17.5, north buildings (West)
export function bernSet() { const g = L.addSet('bern', ...POS.bern); L.ground(g, 'cobble').position.y = -.05;
  const cob = B.cobbleTex(), slab = B.slabTex(), mos = B.mosaicTex();
  plane(260, 9, texMat(cob, 60, 2.2), g, [0, .01, 9]);
  for (const [z0, z1] of [[0, 4.5], [13.5, 17.5]]) { const p = plane(260, z1 - z0, texMat(slab, 260 / 4, 1), g, [0, .14, (z0 + z1) / 2]); mesh(new THREE.BoxGeometry(260, .14, z1 - z0), toon(0x8a8680), [0, .07, (z0 + z1) / 2], [0, 0, 0], g).userData.noOutline = true; }
  for (const z of [4.5, 13.5]) mesh(new THREE.BoxGeometry(260, .18, .25), toon(0xb8b4aa), [0, .09, z], [0, 0, 0], g);
  // south (East) row: Ida's house No. 48 at x=0
  const row = [[-75, 15, 5, 44], [-60, 15, 5, 45], [-45, 16, 5, 46], [-30, 14, 4, 47], [-15, 16, 5, 49], [0, 15, 5, 48], [15, 16, 5, 50], [30, 14, 4, 51], [45, 16, 5, 52], [60, 15, 5, 53], [75, 15, 5, 54]];
  const nums = [38, 39, 40, 41, 46, 48, 49, 50, 51, 52, 53];
  const HOLES = { 4: [[1, 1]], 5: [[3, 2], [1, 3]], 6: [[1, 3]], 3: [[2, 1]] };
  U.south = row.map(([x, w, n], i) => { const b = B.tenement({ w, floors: n, holes: HOLES[i], col: [0xc8b89a, 0xb8a88a, 0xd0c0a0, 0xa89a88, 0xc8a88a, 0xd6c6a2, 0xb0a090, 0xc0b498, 0xa89888, 0xc8b8a0, 0xb4a690][i], seed: i + 1, number: nums[i], brickFloors: 3 }); at(b, x, 0, -6); g.add(b); return b; });
  U.ida = U.south[5];
  U.north = [[-70, 16, 5], [-52, 16, 5], [-35, 15, 4], [-18, 16, 5], [0, 17, 5], [18, 16, 5], [35, 15, 5], [52, 16, 4], [70, 16, 5]].map(([x, w, n], i) => { const b = B.tenement({ w, floors: n, col: [0xd8c8a8, 0xc0b090, 0xb8b0a0, 0xd0b898, 0xc8c0a8, 0xb8a890, 0xd0c4a4, 0xc0a888, 0xd8ccb0][i], seed: 40 + i, lit: .15, door: true, brickFloors: 0 }); at(b, x, 0, 23.5, Math.PI); g.add(b); return b; });
  // lamps and trees on the west pavement
  U.bLamps = []; for (let x = -80; x <= 80; x += 20) { const l = B.gasLamp(); at(l, x + 7, .14, 3.9); g.add(l); U.bLamps.push(l); }
  for (let x = -90; x <= 90; x += 15) { const t = new THREE.Group(); mesh(new THREE.CylinderGeometry(.14, .2, 3.4, 7), toon(0x4a3a2a), [0, 1.7, 0], [0, 0, 0], t); for (let k = 0; k < 4; k++) mesh(new THREE.IcosahedronGeometry(1.4, 1), toon([0x4a6a32, 0x5a7a3a, 0x3e5e2c][k % 3]), [Math.sin(k * 2) * .8, 4.2 + (k % 2) * .8, Math.cos(k * 2) * .8], [0, 0, 0], t); at(t, x + 3, .14, 15.6); g.add(t); }
  // French sector sign at the side street
  U.frSign = B.sign(['VOUS SORTEZ DU SECTEUR FRANÇAIS', 'SIE VERLASSEN DEN FRANZÖSISCHEN SEKTOR'], { w: 2.6, h: .7, size: 46, y: 2.0 }); at(U.frSign, 8.5, .14, 3.2, 0); g.add(U.frSign);
  // fire brigade, net, bundles, flowers (positioned by shots)
  U.fireTruck = B.fireTruck(); at(U.fireTruck, -14, 0, 9.5); g.add(U.fireTruck);
  U.net = B.jumpNet(); g.add(U.net);
  U.firemen = [...Array(6)].map((_, i) => { const m = B.person({ seed: 900 + i, shirt: 0x1e2a3a, lower: 0x1e2a3a, hat: 'fireman' }); g.add(m); return m; });
  U.bundles = [0xd8d0c0, 0x8a6a5a, 0xc8c0d8].map(c => { const b = B.bundle(c); g.add(b); return b; });
  U.idaP = B.person({ seed: 48, skirt: true, fem: true, hairC: 0x9a948c, shirt: 0x3a3a48, lower: 0x2a2a38, height: .92 }); g.add(U.idaP);
  U.sister = B.person({ seed: 49, skirt: true, fem: true, hairC: 0x8a847c, shirt: 0x5a4a5a, lower: 0x3a3040, coat: 0x6a5a5a, height: .9 }); g.add(U.sister);
  U.bPeople = crowd('bern', 14, 100);
  U.bGuards = [...Array(4)].map((_, i) => { const m = B.guard61(150 + i); g.add(m); return m; });
  U.flowers = B.flowers(); g.add(U.flowers); U.candles = [0, 1, 2].map(() => { const c = B.candle(); g.add(c); return c; }); U.wreath = B.wreath(); g.add(U.wreath);
  U.sheetRope = new THREE.Group(); for (let i = 0; i < 9; i++) mesh(new THREE.BoxGeometry(.18, .95, .03), toon([0xe8e4dc, 0xd8d0e0, 0xe0dcd0][i % 3]), [0, -i * .9, 0], [0, 0, (i % 2 - .5) * .1], U.sheetRope); g.add(U.sheetRope);
  // demolished state: ground-floor facade remnants with bricked openings, and a later wall
  U.remnants = new THREE.Group(); g.add(U.remnants); const rb = toon(0xffffff, { map: B.brickTex('#8a5a44', [12, 3]) });
  row.forEach(([x, w], i) => { const pm = toon(0xffffff, { map: B.plasterTex([0xc8b89a, 0xb8a88a, 0xd0c0a0, 0xa89a88][i % 4], i + 60) }); pm.map.repeat.set(w / 8, .5); mesh(new THREE.BoxGeometry(w, 3.6, .5), pm, [x, 1.8, -.25], [0, 0, 0], U.remnants);
    const cols = Math.max(3, Math.round(w / 2.9)); for (let c = 0; c < cols; c++) mesh(new THREE.BoxGeometry(1.25, c === Math.floor(cols / 2) ? 2.9 : 1.8, .08), rb, [x - w / 2 + (c + .5) * w / cols, c === Math.floor(cols / 2) ? 1.45 : 2.05, .04], [0, 0, 0], U.remnants);
    mesh(new THREE.BoxGeometry(w, .2, .7), toon(0x8a8478), [x, 3.7, -.25], [0, 0, 0], U.remnants); });
  U.idaPlaque = (() => { const p = new THREE.Group(); const t = B.TT(['IDA SIEKMANN', '23.8.1902 – 22.8.1961'], { w: 512, h: 256, bg: '#2a2a2a', fg: '#e8e2d0', size: 48 }); mesh(new THREE.BoxGeometry(1.0, .52, .05), toon(0x1a1a1a), [0, 0, 0], [0, 0, 0], p); L.plate(.94, .46, t, p, [0, 0, .03]); return p; })(); g.add(U.idaPlaque);
  U.rubble = new THREE.Group(); { const r = rng(8); for (let i = 0; i < 140; i++) { const s = .3 + r() * .9; mesh(new THREE.BoxGeometry(s, s * .6, s * .8), toon([0x8a7a6a, 0x9a8a78, 0x6a5a4a, 0xa89888][i % 4]), [(r() - .5) * 150, s * .25, -2 - r() * 10], [r(), r() * 3, r()], U.rubble); } } g.add(U.rubble);
  U.bWall = B.wall75(170); at(U.bWall, 0, 0, .1); g.add(U.bWall);
  U.dust = [0, 1, 2].map(() => fx(L.smoke(V3(), { n: 30, color: 0xb8a890, wind: [1, .5], rise: 10, size: 6, grow: 3, life: 5, opacity: .85 })));
  U.bTruck = B.truckW50(); g.add(U.bTruck);
  U.furn = [B.wardrobe(), B.chair(), B.table(1.2, .8), B.suitcase(), B.suitcase(0x3a4a5a)]; U.furn.forEach(f => g.add(f));
  U.idaOpen = B.openWindow(U.ida, 3, 2, true); U.idaOpen.visible = false;
  U.openWins = [[U.south[4], 1, 1], [U.south[6], 1, 3], [U.south[3], 2, 1]].map(([b, f, c]) => { const w = B.openWindow(b, f, c); w.visible = false; return w; });
  return g; }
export function bernReset(o = {}) { const g = SETS.bern; U.south.forEach(b => { b.visible = true; b.position.y = 0; b.userData.bricks.forEach(p => B.brickSet(p, o.bricked || 0)); if (b.userData.doorBricks) B.brickSet(b.userData.doorBricks, o.doors ?? 0); if (b.userData.door) b.userData.door.visible = true; });
  U.remnants.visible = !!o.remnants; U.rubble.visible = !!o.rubble; U.bWall.visible = !!o.wall; U.idaPlaque.visible = !!o.plaque; at(U.idaPlaque, 0, 2.1, .6);
  hide(U.fireTruck, U.net, U.firemen, U.bundles, U.idaP, U.sister, U.bPeople, U.bGuards, U.flowers, U.candles, U.wreath, U.sheetRope, U.bTruck, U.furn); U.idaOpen.visible = false; U.openWins.forEach(w => w.visible = false); U.frSign.visible = o.sign !== false; }
export const IDA_WIN = () => { const w = U.ida.userData.wins[3][2]; return { x: w.x, y: w.y, z: 0 }; };

// ---------------- STREET (Aug 13 closure; also open 1950s street) ----------------
// street runs along x; sector line at x=0 across the street (z -9..9); east is x<0, west x>0
export function streetSet() { const g = L.addSet('street', ...POS.street); L.ground(g, 'cobble').position.y = -.05;
  const cob = B.cobbleTex(), slab = B.slabTex(), asph = B.asphaltTex();
  plane(300, 18, texMat(asph, 70, 4), g, [0, .01, 0]);
  for (const s of [-1, 1]) { plane(300, 5, texMat(slab, 75, 1), g, [0, .14, s * 11.5]); mesh(new THREE.BoxGeometry(300, .14, 5), toon(0x8a8680), [0, .07, s * 11.5], [0, 0, 0], g).userData.noOutline = true; mesh(new THREE.BoxGeometry(300, .18, .25), toon(0xb8b4aa), [0, .09, s * 9], [0, 0, 0], g); }
  for (const z of [-1.5, -.1, .1, 1.5]) mesh(new THREE.BoxGeometry(300, .04, .07), toon(0x8a8a88, { metalness: .5 }), [0, .03, z * 1.0 + (z > 0 ? .6 : -.6)], [0, 0, 0], g); // tram rails
  U.sLine = mesh(new THREE.BoxGeometry(.25, .02, 18), toon(0xf2f0ea), [0, .03, 0], [0, 0, 0], g);
  const xs = [...Array(16)].map((_, k) => -8.25 + 16.5 * (k - 7)); U.sRows = [];
  for (const s of [-1, 1]) xs.forEach((x, i) => { const b = B.tenement({ w: 16.5, floors: 4 + (i % 2), col: [0xc8b89a, 0xb8a88a, 0xd0c0a0, 0xa89a88, 0xc8a88a, 0xb0a090, 0xd8c8a8][(i + (s > 0 ? 3 : 0)) % 7], seed: i + (s > 0 ? 20 : 0), lit: .3, brickFloors: 0 }); at(b, x, 0, s * 20, s > 0 ? Math.PI : 0); g.add(b); U.sRows.push(b); });
  for (const s of [-1, 1]) { const b = B.tenement({ w: 32, floors: 5, col: 0xb8a890, seed: 88 + s, lit: .3, brickFloors: 0 }); at(b, s * 136, 0, 0, s > 0 ? -Math.PI / 2 : Math.PI / 2); g.add(b); }
  U.sLamps = []; for (let x = -120; x <= 120; x += 24) for (const s of [-1, 1]) { const l = B.gasLamp(); at(l, x + 12, .14, s * 9.6); g.add(l); U.sLamps.push(l); }
  // the border: wire on X-posts across the street at x = 0, coils, early block wall (by courses)
  U.wire = B.wireLine(-13.9, 13.9, { x: true, h: 1.6 }); at(U.wire, -.6, 0, 0, Math.PI / 2); g.add(U.wire);
  U.coils = [-8, 0, 8].map(z => { const c = B.coil(8, .42); at(c, -2.2, 0, z, Math.PI / 2); g.add(c); return c; });
  U.courses = []; const bm = toon(0xffffff, { map: B.blockTex([28 / 2.6, .26 / 1.3]) }); for (let i = 0; i < 8; i++) { const c = mesh(new THREE.BoxGeometry(.3, .25, 27.8), bm, [-1.2, .125 + i * .25, 0], [0, 0, 0], g); U.courses.push(c); }
  U.wallTop = new THREE.Group(); { const pm = toon(0x3a3a38); for (let i = 0; i <= 10; i++) { const z = -13.5 + i * 2.7; for (const s of [-1, 1]) mesh(new THREE.BoxGeometry(.04, .7, .04), pm, [-1.2 + s * .16, 2.3, z], [0, 0, -s * .45], U.wallTop); } for (const s of [-1, 1]) for (let k = 0; k < 3; k++) mesh(new THREE.BoxGeometry(.015, .015, 27.6), pm, [-1.2 + s * (.08 + k * .09), 2.12 + k * .2, 0], [0, 0, 0], U.wallTop); } g.add(U.wallTop);
  U.debris = new THREE.Group(); { const r = rng(4); for (let i = 0; i < 70; i++) { const s = .15 + r() * .35; mesh(new THREE.BoxGeometry(s, s * .4, s * .8), toon([0x3a3a3a, 0x6a6660, 0x4e4c4a][i % 3]), [-3.5 - r() * 3, s * .2, (r() - .5) * 16], [r(), r() * 3, r()], U.debris); } } g.add(U.debris);
  U.trench = mesh(new THREE.BoxGeometry(2.2, .05, 17), toon(0x3a2e24), [-4.5, .02, 0], [0, 0, 0], g); U.trench.userData.noOutline = true;
  U.sGuards = [...Array(10)].map((_, i) => { const m = B.guard61(200 + i); g.add(m); return m; });
  U.workers = [...Array(6)].map((_, i) => { const m = B.person({ seed: 260 + i, shirt: [0x4a5a6a, 0x5a5a50, 0x3a4a5a][i % 3], lower: 0x2a2a30, hat: i % 2 ? 'flatcap' : 'none' }); g.add(m); return m; });
  U.hammers = [0, 1, 2].map(() => { const j = B.jackhammer(); g.add(j); return j; });
  U.sCrowd = crowd('street', 26, 300);
  U.sTrucks = [0, 1].map(i => { const t = B.truckW50({ lights: true }); g.add(t); return t; });
  U.posts = new THREE.Group(); for (let i = 0; i < 12; i++) mesh(new THREE.BoxGeometry(.15, .15, 2.4), toon(0x9a968c), [0, .08 + Math.floor(i / 4) * .16, (i % 4) * .2], [0, 0, 0], U.posts); g.add(U.posts);
  U.wireRolls = new THREE.Group(); for (let i = 0; i < 9; i++) mesh(new THREE.CylinderGeometry(.35, .35, .6, 14, 1, true), toon(0x5a5852, { side: THREE.DoubleSide }), [(i % 3) * .75, .35 + Math.floor(i / 3) * .7, 0], [Math.PI / 2, 0, 0], U.wireRolls); g.add(U.wireRolls);
  U.floods = [0, 1].map(() => { const f = new THREE.Group(); mesh(new THREE.CylinderGeometry(.05, .05, 3, 6), toon(0x2a2a28), [0, 1.5, 0], [0, 0, 0], f); mesh(new THREE.BoxGeometry(.5, .4, .3), toon(0x2a2a28), [0, 3.1, 0], [0, 0, 0], f); mesh(new THREE.PlaneGeometry(.42, .32), toon(0xfff8e0, { emissive: 0xfff4d0, emissiveIntensity: 1.3 }), [.16, 3.1, 0], [0, Math.PI / 2, 0], f); const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: L.FIRE_T, color: 0xfff0d0, blending: THREE.AdditiveBlending, transparent: true, opacity: .5, depthWrite: false })); s.scale.set(3, 2.4, 1); s.position.set(.4, 3.1, 0); f.add(s); g.add(f); return f; });
  U.tram = (() => { const t = B.railcar({ lo: 0xe8d8a8, up: 0xe8d8a8, len: 11, seed: 7 }); t.scale.set(1, .9, .85); g.add(t); return t; })();
  U.endSign = B.sign(['ENDSTATION'], { w: 1.6, h: .5, size: 90, y: 2.2, bg: '#f2e050', fg: '#1a1a1a' }); g.add(U.endSign);
  U.bike = (() => { const b = new THREE.Group(), m = toon(0x2a2a2a); for (const x of [-.55, .55]) mesh(new THREE.TorusGeometry(.33, .025, 6, 18), m, [x, .35, 0], [0, 0, 0], b); mesh(new THREE.BoxGeometry(1.0, .04, .04), m, [0, .6, 0], [0, 0, -.2], b); mesh(new THREE.BoxGeometry(.04, .5, .04), m, [-.2, .55, 0], [0, 0, .2], b); mesh(new THREE.BoxGeometry(.04, .04, .45), m, [.5, .95, 0], [0, 0, 0], b); g.add(b); return b; })();
  U.sCase = B.suitcase(); g.add(U.sCase); U.runner = B.person({ seed: 333, shirt: 0xe8e2d4, lower: 0x2a2a40, hat: 'none' }); g.add(U.runner);
  U.uEntrance = (() => { const e = new THREE.Group(), rail = toon(0x2a3a34); mesh(new THREE.BoxGeometry(5, .9, .08), rail, [0, .6, 1.3], [0, 0, 0], e); mesh(new THREE.BoxGeometry(5, .9, .08), rail, [0, .6, -1.3], [0, 0, 0], e); mesh(new THREE.BoxGeometry(.08, .9, 2.6), rail, [-2.5, .6, 0], [0, 0, 0], e);
    for (let i = 0; i < 8; i++) mesh(new THREE.BoxGeometry(.6, .2, 2.5), toon(0x8a8680), [2.2 - i * .6, .05 - i * .2, 0], [0, 0, 0], e); mesh(new THREE.BoxGeometry(5.2, .15, 2.7), toon(0x6a6864), [0, .18, 0], [0, 0, 0], e);
    const pole = new THREE.Group(); mesh(new THREE.CylinderGeometry(.05, .05, 2.6, 8), rail, [0, 1.3, 0], [0, 0, 0], pole); const sq = mesh(new THREE.BoxGeometry(.7, .7, .08), toon(0x2a5aa8), [0, 2.75, 0], [0, 0, 0], pole); e.userData.signU = sq; const scar = mesh(new THREE.BoxGeometry(.7, .7, .02), toon(0x6a6a66), [0, 2.75, 0], [0, 0, 0], pole); scar.visible = false; e.userData.scar = scar; at(pole, 2.7, 0, 1.4); e.add(pole);
    const lid = mesh(new THREE.BoxGeometry(5.0, .25, 2.6), toon(0x8a8a84), [0, .32, 0], [0, 0, 0], e); e.userData.lid = lid; at(e, -40, .14, -12); g.add(e); return e; })();
  U.flyer = mesh(new THREE.PlaneGeometry(.3, .42), toon(0xf2ece0), [0, 0, 0], [0, 0, 0], g); U.flyer.material.side = THREE.DoubleSide;
  return g; }
export function streetReset(o = {}) { const k = o.courses ?? 0; U.courses.forEach((c, i) => c.visible = i < k); U.wallTop.visible = !!o.wallTop; U.wire.visible = o.wire !== false; U.coils.forEach(c => c.visible = o.coils !== false); U.debris.visible = !!o.debris; U.trench.visible = !!o.debris; U.sLine.visible = !!o.line;
  hide(U.runner, U.sGuards, U.workers, U.hammers, U.sCrowd, U.sTrucks, U.posts, U.wireRolls, U.floods, U.tram, U.endSign, U.bike, U.sCase, U.flyer); U.uEntrance.userData.lid.visible = !!o.sealed; U.uEntrance.userData.signU.visible = !o.sealed; U.uEntrance.userData.scar.visible = !!o.sealed;
  U.sLamps.forEach(l => l.userData.glow.material.emissiveIntensity = o.night ? 1.4 : .2); }

// ---------------- GHOST STATION (U-Bahn under East Berlin) ----------------
export function underSet() { const g = L.addSet('under', ...POS.under);
  const tile = B.tileTex('#3a6a5a', '#cfcab8'); const L0 = 120;
  plane(L0, 30, toon(0x3a3630), g, [0, 0, 0]);
  mesh(new THREE.BoxGeometry(L0, 1.0, 8), toon(0x8a8478), [0, .5, 0], [0, 0, 0], g); plane(L0, 8, texMat(B.slabTex(), L0 / 4, 2, 0xb8b0a0), g, [0, 1.01, 0]);
  for (const s of [-1, 1]) mesh(new THREE.BoxGeometry(L0, .03, .3), toon(0xe8d020), [0, 1.02, s * 3.75], [0, 0, 0], g);
  for (const s of [-1, 1]) { const w = mesh(new THREE.BoxGeometry(L0, 6.5, .4), texMat(tile, L0 / 4, 1), [0, 3.25, s * 9.2], [0, 0, 0], g); }
  mesh(new THREE.BoxGeometry(L0, .4, 19), toon(0x5a5650), [0, 6.6, 0], [0, 0, 0], g);
  for (const s of [-1, 1]) for (const zz of [-.72, .72]) mesh(new THREE.BoxGeometry(L0, .12, .08), toon(0x6a6a68, { metalness: .5 }), [0, .06, s * 6.2 + zz], [0, 0, 0], g);
  for (const s of [-1, 1]) for (let x = -L0 / 2; x < L0 / 2; x += .8) mesh(new THREE.BoxGeometry(.2, .1, 2.4), toon(0x3a2a22), [x, .02, s * 6.2], [0, 0, 0], g);
  for (let x = -54; x <= 54; x += 6) { mesh(new THREE.BoxGeometry(.35, 5.6, .35), toon(0x2a4a5a), [x, 3.8, 0], [0, 0, 0], g); }
  U.uLamps = []; for (let x = -54; x <= 54; x += 12) { const l = mesh(new THREE.BoxGeometry(1.6, .12, .3), toon(0xfff0c0, { emissive: 0xffe0a0, emissiveIntensity: .9 }), [x + 3, 6.3, 0], [0, 0, 0], g); U.uLamps.push(l); }
  // removed station-name sign: pale rectangle where the sign hung
  for (const s of [-1, 1]) for (let x = -40; x <= 40; x += 40) { mesh(new THREE.BoxGeometry(4, .8, .05), toon(0xe8e4d4), [x, 3.6, s * 8.98], [0, 0, 0], g); }
  // stairs at both ends, bricked at the top
  for (const s of [-1, 1]) { for (let i = 0; i < 10; i++) mesh(new THREE.BoxGeometry(.4, .2 + i * .25, 3), toon(0x9a948a), [s * (50 + i * .4), 1.0 + (.2 + i * .25) / 2, 0], [0, 0, 0], g); mesh(new THREE.BoxGeometry(.3, 3, 3.4), toon(0xffffff, { map: B.brickTex('#8a5a44', [3, 3]) }), [s * 54.2, 4.6, 0], [0, 0, 0], g); }
  U.grille = new THREE.Group(); for (let i = 0; i < 14; i++) mesh(new THREE.BoxGeometry(.06, 4.2, .06), toon(0x3a3a3a), [0, 2.1, -2.6 + i * .4], [0, 0, 0], U.grille); for (const y of [.4, 2, 3.8]) mesh(new THREE.BoxGeometry(.08, .08, 5.4), toon(0x3a3a3a), [0, y, 0], [0, 0, 0], U.grille); g.add(U.grille);
  U.trains = [0, 1].map(i => { const t = new THREE.Group(); for (let k = 0; k < 3; k++) { const c = B.railcar({ seed: 10 + k + i * 3 }); c.position.x = -k * 15.4; t.add(c); } g.add(t); return t; });
  U.uGuards = [0, 1, 2].map(i => { const m = B.guard61(400 + i); g.add(m); return m; });
  U.torch = new THREE.Sprite(new THREE.SpriteMaterial({ map: L.FIRE_T, color: 0xfff4d0, blending: THREE.AdditiveBlending, transparent: true, opacity: .8, depthWrite: false })); U.torch.scale.set(.6, .6, 1); g.add(U.torch);
  // cutaway section above the tunnel: soil, street surface, wall on top (seen from the side)
  U.cut = new THREE.Group(); mesh(new THREE.BoxGeometry(L0, 6, 2), toon(0x6a5440), [0, 9.8, 9.2], [0, 0, 0], U.cut); mesh(new THREE.BoxGeometry(L0, .3, 30), toon(0x6a6660), [0, 12.95, 0], [0, 0, 0], U.cut); const ww = B.blockWall(30, 2.2); at(ww, 0, 13.1, 0, Math.PI / 2); U.cut.add(ww); g.add(U.cut);
  return g; }

// ---------------- BORDER STRIP (1970s-80s) ----------------
// east hinterland at z<0, outer wall at z=0 facing west (+z)
export function stripSet() { const g = L.addSet('strip', ...POS.strip); L.ground(g, 'grass').position.y = -.06;
  { const gm = L.groundMat('grass'); const mk = (w, d, z) => { const m = gm.clone(); m.map = gm.map.clone(); m.map.needsUpdate = true; m.map.repeat.set(w / 15, d / 15); const p = plane(w, d, m, g, [0, .02, z]); p.userData.noToon = true; }; mk(400, 200, 100); mk(400, 170, -115); }
  plane(400, 30, texMat(B.sandTex(), 100, 8), g, [0, .02, -15]);
  plane(400, 5, texMat(B.asphaltTex(), 80, 1, 0xa8a8a0), g, [0, .04, -24]);
  U.outer = B.wall75(400, { graffiti: true, seed: 5 }); at(U.outer, 0, 0, 0); g.add(U.outer);
  U.hinter = B.hinterWall(400); at(U.hinter, 0, 0, -40); g.add(U.hinter);
  U.sig = B.signalFence(400); at(U.sig, 0, 0, -33); g.add(U.sig);
  U.lamps = []; for (let x = -180; x <= 180; x += 30) { const l = B.borderLamp(); at(l, x, 0, -27, Math.PI / 2); g.add(l); U.lamps.push(l); }
  U.traps = []; for (let x = -180; x <= 180; x += 4) { const h = B.hedgehog(); at(h, x, 0, -11 + (Math.abs(x) % 8 ? .6 : -.6), x); g.add(h); U.traps.push(h); }
  U.towers = [-60, 30, 120].map(x => { const t = B.watchtower({ lit: true }); at(t, x, 0, -30); g.add(t); return t; });
  U.ditch = mesh(new THREE.BoxGeometry(400, .1, 2.5), toon(0x5a4a38), [0, .03, -6], [0, 0, 0], g);
  // west side: viewing platform, white crosses
  U.platform = new THREE.Group(); mesh(new THREE.BoxGeometry(4, .2, 3), toon(0x6a4a2a), [0, 2.8, 0], [0, 0, 0], U.platform); for (const [x, z] of [[-1.8, -1.3], [1.8, -1.3], [-1.8, 1.3], [1.8, 1.3]]) mesh(new THREE.BoxGeometry(.15, 2.8, .15), toon(0x5a3a22), [x, 1.4, z], [0, 0, 0], U.platform); for (let i = 0; i < 9; i++) mesh(new THREE.BoxGeometry(1.2, .1, .3), toon(0x6a4a2a), [2.6, .3 * i + .15, 1.2 - i * .28], [0, 0, 0], U.platform); mesh(new THREE.BoxGeometry(4, .8, .06), toon(0x6a4a2a), [0, 3.3, -1.5], [0, 0, 0], U.platform); at(U.platform, 20, 0, 6); g.add(U.platform);
  U.crosses = new THREE.Group(); for (let i = 0; i < 7; i++) { const c = new THREE.Group(); mesh(new THREE.BoxGeometry(.12, 1.6, .08), toon(0xf2f0ea), [0, .8, 0], [0, 0, 0], c); mesh(new THREE.BoxGeometry(.7, .12, .08), toon(0xf2f0ea), [0, 1.2, 0], [0, 0, 0], c); at(c, -6 + i * 1.6, 0, 1.6); U.crosses.add(c); } const wr = B.wreath(); wr.scale.setScalar(.8); at(wr, -1, .02, 2.4); U.crosses.add(wr); at(U.crosses, -40, 0, 0); g.add(U.crosses);
  U.stGuards = [0, 1, 2, 3].map(i => { const m = B.guard89(500 + i, { gun: true }); g.add(m); return m; });
  U.stPeople = crowd('strip', 8, 520, { coat: undefined });
  U.kids = [0, 1, 2].map(i => { const k = B.person({ seed: 560 + i, child: true, shirt: [0xc8402a, 0x2a5a9a, 0xe8c040][i], lower: 0x2a2a40 }); g.add(k); return k; });
  U.ball = mesh(new THREE.SphereGeometry(.12, 12, 8), toon(0xd8402a), [0, .12, 0], [0, 0, 0], g);
  U.ladder = new THREE.Group(); for (const s of [-1, 1]) mesh(new THREE.BoxGeometry(.06, 4.2, .06), toon(0x6a4a2a), [0, 2.1, s * .25], [0, 0, 0], U.ladder); for (let i = 0; i < 12; i++) mesh(new THREE.BoxGeometry(.05, .05, .5), toon(0x6a4a2a), [0, .3 + i * .33, 0], [0, 0, 0], U.ladder); g.add(U.ladder);
  U.crane = new THREE.Group(); { const m = toon(0xd8a820); mesh(new THREE.BoxGeometry(2.5, 1.5, 4), m, [0, 1.2, 0], [0, 0, 0], U.crane); for (const s of [-1, 1]) mesh(new THREE.BoxGeometry(2.6, .7, .7), toon(0x2a2a2a), [0, .35, s * 1.6], [0, 0, 0], U.crane); const boomG = new THREE.Group(); boomG.position.set(0, 2, 0); U.crane.add(boomG); mesh(new THREE.BoxGeometry(.4, .4, 14), m, [0, 0, 7], [0, 0, 0], boomG); U.crane.userData.boom = boomG; const cab = mesh(new THREE.CylinderGeometry(.02, .02, 1, 4), toon(0x2a2a2a), [0, 0, 0], [0, 0, 0], g); U.crane.userData.cable = cab; } g.add(U.crane);
  U.seg = (() => { const s = new THREE.Group(); mesh(new THREE.BoxGeometry(1.18, 3.4, .16), toon(0xffffff, { map: B.graffitiTex(9) }), [0, 1.7, 0], [0, 0, 0], s); mesh(new THREE.BoxGeometry(1.18, .12, 1.4), toon(0xd2d0c6), [0, .06, -.6], [0, 0, 0], s); g.add(s); return s; })();
  U.gapCover = mesh(new THREE.BoxGeometry(1.3, 3.7, .5), toon(0x9a9a92), [0, 1.8, 0], [0, 0, 0], g);
  return g; }

// ---------------- CHECKPOINT (1963 winter / 1989 night) ----------------
// road along x; border at x=0; east x<0; west x>0
export function checkSet() { const g = L.addSet('check', ...POS.check); L.ground(g, 'cobble').position.y = -.05;
  U.chkGroundSnow = mesh(new THREE.PlaneGeometry(400, 400), L.groundMat('snow').clone(), [0, .02, 0], [-Math.PI / 2, 0, 0], g); U.chkGroundSnow.userData.noToon = true; U.chkGroundSnow.receiveShadow = true;
  plane(300, 12, texMat(B.asphaltTex(), 70, 3), g, [0, .03, 0]);
  for (const s of [-1, 1]) { plane(300, 5, texMat(B.slabTex(), 75, 1), g, [0, .16, s * 8.5]); mesh(new THREE.BoxGeometry(300, .16, 5), toon(0x8a8680), [0, .08, s * 8.5], [0, 0, 0], g).userData.noOutline = true; }
  U.cLine = mesh(new THREE.BoxGeometry(.4, .02, 12), toon(0xf2f0ea), [0, .045, 0], [0, 0, 0], g);
  for (const s of [-1, 1]) { const w = B.wall75(60); at(w, -1.5, 0, s * 41, Math.PI / 2); g.add(w); }
  U.eBooths = [[-14, -4], [-14, 4], [-30, 0]].map(([x, z]) => { const b = B.booth({ lit: true, col: 0xc8ccc0 }); at(b, x, .03, z); g.add(b); return b; });
  U.wBooth = B.booth({ lit: true, col: 0xe8e4d8 }); at(U.wBooth, 18, .16, -8.5); g.add(U.wBooth);
  U.booms = [-1, 1].map(s => { const b = B.boom(5.6); at(b, -8, .03, s * 5.9, s > 0 ? Math.PI / 2 : -Math.PI / 2); g.add(b); return b; });
  U.cLamps = []; for (let x = -60; x <= 60; x += 15) for (const s of [-1, 1]) { const l = B.borderLamp(); at(l, x, 0, s * 6.8, s > 0 ? -Math.PI / 2 : Math.PI / 2); g.add(l); U.cLamps.push(l); }
  U.cSign = B.sign(['YOU ARE LEAVING', 'THE AMERICAN SECTOR'], { w: 3.2, h: 1.3, size: 84, y: 2.2 }); at(U.cSign, 10, .16, 7.4, -Math.PI / 2); g.add(U.cSign);
  U.cSignE = B.sign(['HALT!', 'STAATSGRENZE'], { w: 2.4, h: 1.0, size: 90, y: 2.0, bg: '#f2f0ea', fg: '#a8140c' }); at(U.cSignE, -4, .03, -7.2, Math.PI / 2); g.add(U.cSignE);
  for (const s of [-1, 1]) for (const x of [-120, -100, -80, 60, 80, 100, 120]) { const b = B.tenement({ w: 18, floors: 4, col: [0xb8a890, 0xc8b898, 0xa89a88][Math.abs(x / 20) % 3], seed: x + s * 7, lit: .4, brickFloors: 0 }); at(b, x, 0, s * 20, s > 0 ? Math.PI : 0); g.add(b); }
  U.cGuards = [...Array(6)].map((_, i) => { const m = B.guard89(600 + i, { gun: i < 2 }); g.add(m); return m; });
  U.cGuards61 = [...Array(3)].map((_, i) => { const m = B.guard61(650 + i, { gun: false, hat: 'peaked', hatC: 0x5e6450 }); g.add(m); return m; });
  U.cCrowd = crowd('check', 60, 700);
  U.cars = [0x8aa0a8, 0xe8e0c8, 0x6a8a5a, 0xc8a050, 0x3a5a8a].map(c => { const t = B.trabant(c); g.add(t); return t; });
  U.snow = fx(L.snowfall(5000, [80, 30, 60], [0, 0, 0])); U.snow.material.size = .07;
  U.gifts = [0xc8241c, 0x2a6a3a, 0xe8c040].map(c => { const b = mesh(new THREE.BoxGeometry(.34, .26, .26), toon(c), [0, 0, 0], [0, 0, 0], g); mesh(new THREE.BoxGeometry(.35, .27, .05), toon(0xf2f0ea), [0, 0, 0], [0, 0, 0], b); return b; });
  U.fireworks = [0, 1, 2].map(() => { const s = L.sparks(80); g.add(s); return s; });
  U.office = (() => { const o = new THREE.Group(); const b = B.tenement({ w: 26, floors: 3, col: 0xb89878, seed: 91, door: true, brickFloors: 0, lit: .6 }); o.add(b); const s = B.sign(['PASSIERSCHEINSTELLE'], { w: 4.4, h: .6, size: 80, post: false, y: 3.8 }); at(s, 0, 0, 6.1); o.add(s); at(o, 60, .16, -26); g.add(o); return o; })();
  return g; }
export function checkReset(o = {}) { U.chkGroundSnow.visible = !!o.snow; hide(U.cGuards, U.cGuards61, U.cCrowd, U.cars, U.gifts); U.fireworks.forEach(f => f.visible = false); U.booms.forEach(b => b.userData.arm.rotation.z = 0);
  U.cLamps.forEach(l => l.userData.glow.material.emissiveIntensity = o.night ? 1.6 : .3); }

// ---------------- INTERIOR ROOMS ----------------
function roomBox(set, w, d, h, o = {}) { const g = SETS[set]; const wallM = toon(0xffffff, { map: wallpaper(o.paper || '#b8a888', o.seed || 1) }); wallM.map.repeat.set(w / 2, 1.2);
  plane(w, d, L.pbr('old_wood_floor', [w / 2, d / 2], { color: 0x9a7a5a }), g, [0, .01, 0]);
  mesh(new THREE.BoxGeometry(w, .2, d), toon(0xe8e2d4), [0, h + .1, 0], [0, 0, 0], g);
  mesh(new THREE.BoxGeometry(w, h, .2), wallM, [0, h / 2, -d / 2], [0, 0, 0], g); mesh(new THREE.BoxGeometry(.2, h, d), wallM, [-w / 2, h / 2, 0], [0, 0, 0], g);
  // window wall at +x with a real opening (window at z=0)
  const ww = 1.3, wh = 1.8, wy = 1.0; for (const [z0, z1] of [[-d / 2, -ww / 2], [ww / 2, d / 2]]) mesh(new THREE.BoxGeometry(.2, h, z1 - z0), wallM, [w / 2, h / 2, (z0 + z1) / 2], [0, 0, 0], g);
  mesh(new THREE.BoxGeometry(.2, wy, ww), wallM, [w / 2, wy / 2, 0], [0, 0, 0], g); mesh(new THREE.BoxGeometry(.2, h - wy - wh, ww), wallM, [w / 2, h - (h - wy - wh) / 2, 0], [0, 0, 0], g);
  mesh(new THREE.BoxGeometry(.32, .08, ww + .2), toon(0xe8e2d4), [w / 2 - .05, wy, 0], [0, 0, 0], g);
  for (const s of [-1, 1]) mesh(new THREE.BoxGeometry(.1, wh, .08), toon(0xe8e2d4), [w / 2, wy + wh / 2, s * ww / 2], [0, 0, 0], g);
  mesh(new THREE.BoxGeometry(.8, .5, .02), toon(0x6a5a44), [-w / 2 + .12, 1.8, -.8], [0, Math.PI / 2, 0], g); // picture frame
  return { w, d, h }; }
function wallpaper(col, seed) { const cv = document.createElement('canvas'); cv.width = 256; cv.height = 256; const x = cv.getContext('2d'); x.fillStyle = col; x.fillRect(0, 0, 256, 256); const c = new THREE.Color(col).multiplyScalar(.85); x.fillStyle = '#' + c.getHexString(); for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) { x.beginPath(); x.ellipse(i * 64 + 32 + (j % 2) * 32, j * 64 + 32, 10, 18, 0, 0, 7); x.fill(); } for (let i = 0; i < 8; i++) x.fillRect(i * 32, 0, 2, 256); const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; return t; }
export function roomSet() { const g = L.addSet('room', ...POS.room); roomBox('room', 6, 5, 3, { paper: '#a8a088', seed: 2 });
  U.rBed = B.bed(); at(U.rBed, -1.6, 0, -1.7); g.add(U.rBed); U.rWard = B.wardrobe(); at(U.rWard, -2.6, 0, 1.2); g.add(U.rWard); U.rTable = B.table(1.2, .8, 0x6a4a2a); at(U.rTable, .4, 0, 1.4); g.add(U.rTable); U.rChairs = [B.chair(), B.chair()]; at(U.rChairs[0], -.4, 0, 1.4); at(U.rChairs[1], 1.2, 0, 1.4, Math.PI); U.rChairs.forEach(c => g.add(c));
  U.radio = new THREE.Group(); mesh(new THREE.BoxGeometry(.5, .32, .25), toon(0x6a3a1e), [0, .16, 0], [0, 0, 0], U.radio); mesh(new THREE.BoxGeometry(.3, .18, .02), toon(0xd8c890, { emissive: 0x806020, emissiveIntensity: .4 }), [0, .18, .13], [0, 0, 0], U.radio); at(U.radio, .4, .79, 1.4); g.add(U.radio);
  U.tv = new THREE.Group(); mesh(new THREE.BoxGeometry(.7, .55, .5), toon(0x4a3a2a), [0, .28, 0], [0, 0, 0], U.tv); U.tvScreen = L.plate(.5, .38, B.TT(['', ''], { w: 256, h: 192, bg: '#9aa8a8' }), U.tv, [0, .3, .26]); U.tvScreen.material = new THREE.MeshBasicMaterial({ map: U.tvScreen.material.map }); U.tvScreen.userData.noToon = true; mesh(new THREE.BoxGeometry(.6, .7, .45), toon(0x5a4a3a), [0, -.35, 0], [0, 0, 0], U.tv); at(U.tv, -2.5, .7, -.4, Math.PI / 2); g.add(U.tv);
  U.rBundles = [0xd8d0c0, 0x8a6a5a].map(c => { const b = B.bundle(c); g.add(b); return b; }); U.rCase = B.suitcase(); g.add(U.rCase);
  U.rPeople = [B.person({ seed: 48, skirt: true, fem: true, hairC: 0x9a948c, shirt: 0x3a3a48, lower: 0x2a2a38, height: .92 }), B.civ(801, { coat: false }), B.civ(802, { skirt: true, coat: false }), B.person({ seed: 803, child: true, shirt: 0x3a6a9a, lower: 0x2a2a30 })]; U.rPeople.forEach(p => g.add(p));
  U.outside = mesh(new THREE.PlaneGeometry(12, 8), new THREE.MeshBasicMaterial({ map: SKY.day }), [8, 2, 0], [0, -Math.PI / 2, 0], g); U.outside.userData.noToon = true;
  return g; }
export function xroomSet() { const g = L.addSet('xroom', ...POS.xroom); roomBox('xroom', 6, 5, 3, { paper: '#b89a7a', seed: 4 });
  U.tree = B.xmasTree(); at(U.tree, -2.2, 0, -1.7); g.add(U.tree); U.xTable = B.table(1.8, 1.0, 0x5a3a22); at(U.xTable, .2, 0, .3); g.add(U.xTable); mesh(new THREE.BoxGeometry(1.7, .01, .9), toon(0xf2f0ea), [.2, .8, .3], [0, 0, 0], g);
  U.xCandles = [0, 1].map(i => { const c = B.candle(); at(c, -.1 + i * .6, .8, .3); g.add(c); return c; }); U.xSofa = B.sofa(); at(U.xSofa, -2.4, 0, 1.2); g.add(U.xSofa);
  U.xPeople = [B.civ(820, { skirt: true, coat: false, hairC: 0x9a948c }), B.civ(821, { skirt: false, coat: false, hat: 'none', hairC: 0xa8a49c }), B.civ(822, { skirt: true, coat: 0x6a3a3a, hat: 'none' }), B.civ(823, { skirt: false, coat: 0x3a3a48, hat: 'none' }), B.person({ seed: 824, child: true, shirt: 0xc8402a, lower: 0x2a2a30 })]; U.xPeople.forEach(p => g.add(p));
  U.xOutside = mesh(new THREE.PlaneGeometry(12, 8), new THREE.MeshBasicMaterial({ map: SKY.winter }), [8, 2, 0], [0, -Math.PI / 2, 0], g); U.xOutside.userData.noToon = true;
  return g; }
export function officeSet() { const g = L.addSet('office', ...POS.office); roomBox('office', 9, 7, 3.4, { paper: '#8a8a7a', seed: 6 });
  U.oTable = B.table(4.2, 1.6, 0x4a2a16); at(U.oTable, 0, 0, 0); g.add(U.oTable); mesh(new THREE.BoxGeometry(4.1, .01, 1.5), toon(0x2a4a2a), [0, .8, 0], [0, 0, 0], g);
  U.oMap = L.plate(2.8, 2.0, B.TT([''], { w: 512, h: 368 }), g, [-4.38, 1.9, 0], [0, Math.PI / 2, 0]);
  U.oFlag = (() => { const p = new THREE.Group(); mesh(new THREE.CylinderGeometry(.03, .03, 2.4, 8), toon(0x3a2a1a), [0, 1.2, 0], [0, 0, 0], p); const f = L.flag(.9, .55, ['#1a1a1a', '#c8241c', '#e8c020'], { draw: gdrEmblem }); f.position.set(0, 2.38, 0); p.add(f); p.userData.flag = f; at(p, -4.0, 0, -2.6); g.add(p); return p; })();
  U.oChairs = []; for (let i = 0; i < 6; i++) { const c = B.chair(0x3a2a1a); const s = i < 3 ? -1 : 1; at(c, -1.4 + (i % 3) * 1.4, 0, s * 1.15, s < 0 ? -Math.PI / 2 : Math.PI / 2); g.add(c); U.oChairs.push(c); }
  U.oMen = [...Array(6)].map((_, i) => { const m = B.person({ seed: 840 + i, shirt: [0x2a2a30, 0x3a3a40, 0x2e3440][i % 3], lower: 0x2a2a30, coat: [0x2a2a30, 0x3a3a40, 0x2e3440][i % 3] }); g.add(m); return m; });
  U.oPapers = new THREE.Group(); for (let i = 0; i < 7; i++) mesh(new THREE.BoxGeometry(.3, .005, .42), toon(0xf2ece0), [-1.6 + i * .5, .815, (i % 2 - .5) * .5], [0, (i - 3) * .2, 0], U.oPapers); g.add(U.oPapers);
  U.oLamp = (() => { const l = new THREE.Group(); mesh(new THREE.CylinderGeometry(.01, .01, 1.2, 6), toon(0x2a2a2a), [0, -.6, 0], [0, 0, 0], l); mesh(new THREE.ConeGeometry(.4, .3, 16, 1, true), toon(0x2a4a2a, { side: THREE.DoubleSide }), [0, -1.25, 0], [0, 0, 0], l); at(l, 0, 3.4, 0); g.add(l); return l; })();
  return g; }
export function gdrEmblem(x) { x.save(); x.translate(64, 40); x.fillStyle = '#c8241c'; x.beginPath(); x.arc(0, 0, 15, 0, 7); x.fill(); x.strokeStyle = '#e8c020'; x.lineWidth = 3; x.beginPath(); x.arc(0, 0, 13, Math.PI * .65, Math.PI * 2.35); x.stroke(); x.fillStyle = '#e8c020'; x.fillRect(-1.5, -9, 3, 14); x.fillRect(-6, -9, 12, 3); x.beginPath(); x.arc(0, 2, 8, Math.PI * .1, Math.PI * .9); x.lineWidth = 2.5; x.stroke(); x.restore(); }
// ---------------- GOVERNMENT QUARTER (East Berlin, 1950s) ----------------
export function govSet() { const g = L.addSet('gov', ...POS.gov); L.ground(g, 'cobble').position.y = -.05; plane(200, 40, texMat(B.slabTex(), 50, 10, 0xc8c4b8), g, [0, .02, 10]);
  const hall = new THREE.Group(), m = toon(0xd8ccb0), dk = toon(0xb8ac90); mesh(new THREE.BoxGeometry(70, 18, 18), toon(0xffffff, { map: B.plasterTex(0xd8ccb0, 31) }), [0, 9, -12], [0, 0, 0], hall);
  for (let i = 0; i < 14; i++) mesh(new THREE.CylinderGeometry(.6, .7, 12, 12), m, [-26 + i * 4, 7, -2.6], [0, 0, 0], hall); mesh(new THREE.BoxGeometry(60, 1.6, 4), dk, [0, 13.8, -2.5], [0, 0, 0], hall); mesh(new THREE.BoxGeometry(60, 1.0, 5), dk, [0, .5, -2.5], [0, 0, 0], hall);
  for (let f = 0; f < 3; f++) for (let i = 0; i < 16; i++) mesh(new THREE.PlaneGeometry(1.6, 2.2), toon(0x2a3440), [-30 + i * 4, 3 + f * 4.5, -2.95 - .1], [0, 0, 0], hall);
  for (let i = 0; i < 16; i++) mesh(new THREE.BoxGeometry(1.4, 3.2, .1), toon(0x2a3440), [-30 + i * 4, 15.2 + 1.0, -2.9], [0, 0, 0], hall);
  bakeHall(hall); g.add(hall);
  U.govFlags = [-20, 0, 20].map(x => { const p = new THREE.Group(); mesh(new THREE.CylinderGeometry(.08, .1, 10, 8), toon(0xd8d8d0), [0, 5, 0], [0, 0, 0], p); mesh(new THREE.SphereGeometry(.14, 8, 6), toon(0xc9a24d), [0, 10.1, 0], [0, 0, 0], p); const f = L.flag(3.0, 1.8, ['#1a1a1a', '#c8241c', '#e8c020'], { draw: gdrEmblem }); f.position.set(.08, 9.95, 0); p.add(f); p.userData.flag = f; at(p, x, .02, 8); g.add(p); return p; });
  U.govCars = [0x1a1a1a, 0x3a3a3a].map(c => { const t = B.beetle(c); g.add(t); return t; }); U.govPeople = crowd('gov', 8, 870);
  return g; }
function bakeHall(h) { B.bake(h); }
// ---------------- FACTORY (West Berlin) ----------------
export function factorySet() { const g = L.addSet('factory', ...POS.factory); L.ground(g, 'cobble');
  const f = new THREE.Group(); mesh(new THREE.BoxGeometry(50, 12, 20), toon(0xffffff, { map: B.brickTex('#9a5a40', [30, 8]) }), [0, 6, -14], [0, 0, 0], f); for (let i = 0; i < 10; i++) mesh(new THREE.PlaneGeometry(2.6, 3.6), toon(0x2a3440), [-22 + i * 4.9, 7, -3.95], [0, 0, 0], f);
  for (let i = 0; i < 5; i++) { const s = new THREE.Shape(); s.moveTo(-5, 0); s.lineTo(5, 0); s.lineTo(5, 2.5); s.lineTo(-5, 0); mesh(new THREE.ExtrudeGeometry(s, { depth: 20, bevelEnabled: false }), toon(0x6a6a68), [-20 + i * 10, 12, -24], [0, 0, 0], f); }
  mesh(new THREE.CylinderGeometry(1.0, 1.4, 24, 14), toon(0xffffff, { map: B.brickTex('#8a4a34', [4, 10]) }), [18, 12, -20], [0, 0, 0], f); B.bake(f); g.add(f);
  U.fSign = B.sign(['SIEMENS-STADT · WERK III'], { w: 6, h: .9, size: 78, post: false, y: 9.6 }); at(U.fSign, 0, 0, -3.9); g.add(U.fSign);
  U.gatePosts = new THREE.Group(); for (const s of [-1, 1]) mesh(new THREE.BoxGeometry(1, 3.6, 1), toon(0xffffff, { map: B.brickTex('#9a5a40', [1, 3]) }), [s * 4, 1.8, 6], [0, 0, 0], U.gatePosts); g.add(U.gatePosts);
  U.gateL = new THREE.Group(); for (let i = 0; i < 10; i++) mesh(new THREE.BoxGeometry(.05, 2.4, .05), toon(0x2a2a2a), [i * .35 + .2, 1.3, 0], [0, 0, 0], U.gateL); for (const y of [.4, 2.3]) mesh(new THREE.BoxGeometry(3.5, .07, .07), toon(0x2a2a2a), [1.75, y, 0], [0, 0, 0], U.gateL); at(U.gateL, -3.5, 0, 6); g.add(U.gateL);
  U.clock = (() => { const c = new THREE.Group(); mesh(new THREE.BoxGeometry(.6, 1.0, .35), toon(0x5a5a50), [0, 1.5, 0], [0, 0, 0], c); mesh(new THREE.CircleGeometry(.2, 20), toon(0xf2f0ea), [0, 1.75, .18], [0, 0, 0], c); const h = mesh(new THREE.BoxGeometry(.02, .15, .01), toon(0x1a1a1a), [0, 1.8, .19], [0, 0, 0], c); c.userData.hand = h;
    const rack = new THREE.Group(); for (let i = 0; i < 24; i++) mesh(new THREE.BoxGeometry(.08, .22, .01), toon(0xe8e2cc), [-.6 + (i % 8) * .17, 1.2 + Math.floor(i / 8) * .3, .2], [0, 0, 0], rack); at(rack, 1.0, 0, 0); c.add(rack); mesh(new THREE.BoxGeometry(1.5, 1.0, .1), toon(0x6a5a44), [1.0, 1.5, .12], [0, 0, 0], c); at(c, 0, 0, -3.6); g.add(c); return c; })();
  U.fWorkers = crowd('factory', 6, 890, { skirt: false });
  return g; }
// ---------------- RAIL embankment (S-Bahn cut at the border) ----------------
export function railSet() { const g = L.addSet('rail', ...POS.rail); L.ground(g, 'grass');
  mesh(new THREE.BoxGeometry(300, 3, 12), toon(0x7a6a52), [0, 1.5, 0], [0, 0, 0], g); plane(300, 9, toon(0x6a625a), g, [0, 3.02, 0]);
  for (const z of [-2, 2]) { for (const zz of [-.72, .72]) mesh(new THREE.BoxGeometry(300, .12, .08), toon(0x6a6a68, { metalness: .5 }), [0, 3.12, z + zz], [0, 0, 0], g); }
  { const sl = new THREE.BoxGeometry(.24, .1, 2.4), im = new THREE.InstancedMesh(sl, toon(0x3a2a22), 2 * 375), d = new THREE.Object3D(); let k = 0; for (const z of [-2, 2]) for (let x = -150; x < 150; x += .8) { d.position.set(x, 3.06, z); d.updateMatrix(); im.setMatrixAt(k++, d.matrix); } im.count = k; g.add(im); }
  for (let x = -140; x <= 140; x += 20) { const p = new THREE.Group(); mesh(new THREE.BoxGeometry(.25, 6, .25), toon(0x3a4a3a), [0, 3, 0], [0, 0, 0], p); mesh(new THREE.BoxGeometry(.2, .2, 7), toon(0x3a4a3a), [0, 5.9, 0], [0, 0, 0], p); at(p, x, 3, 4.6); g.add(p); }
  mesh(new THREE.BoxGeometry(300, .03, .03), toon(0x2a2a2a), [0, 8.7, -2], [0, 0, 0], g); mesh(new THREE.BoxGeometry(300, .03, .03), toon(0x2a2a2a), [0, 8.7, 2], [0, 0, 0], g);
  U.rWire = B.wireLine(-8, 8, { x: true, h: 1.6 }); at(U.rWire, 8, 3.05, 0, Math.PI / 2); g.add(U.rWire);
  U.buffer = new THREE.Group(); mesh(new THREE.BoxGeometry(.6, 1.2, 3.2), toon(0x8a2a1e), [0, .6, 0], [0, 0, 0], U.buffer); for (const s of [-1, 1]) mesh(new THREE.CylinderGeometry(.2, .2, .4, 10), toon(0x2a2a2a), [-.4, .9, s * .7], [0, 0, Math.PI / 2], U.buffer); at(U.buffer, 5, 3.05, 2); g.add(U.buffer);
  U.rTrain = new THREE.Group(); for (let k = 0; k < 2; k++) { const c = B.railcar({ seed: 30 + k, lit: false }); c.position.x = -k * 15.4; U.rTrain.add(c); } g.add(U.rTrain);
  for (let i = 0; i < 6; i++) { const b = B.tenement({ w: 18, floors: 5, col: [0xb8a890, 0xc8b898, 0xa89a88][i % 3], seed: 300 + i, brickFloors: 0 }); at(b, -80 + i * 32, 0, -30); g.add(b); }
  U.rGuard = B.guard61(950); g.add(U.rGuard);
  return g; }
// ---------------- BRANDENBURG GATE ----------------
export function gateSet() { const g = L.addSet('gate', ...POS.gate); L.ground(g, 'cobble').position.y = -.05; plane(200, 120, texMat(B.slabTex(), 40, 24, 0xb8b4aa), g, [0, .02, 0]);
  U.bgate = B.brandenburgGate(); at(U.bgate, 0, 0, -40, 0); g.add(U.bgate);
  // thick flat-topped wall in front of the gate (1961 onward) and early wire variant
  U.gWall = new THREE.Group(); mesh(new THREE.BoxGeometry(80, 2.4, 2.2), toon(0xd8d6cc), [0, 1.2, 0], [0, 0, 0], U.gWall); mesh(new THREE.BoxGeometry(80, .1, 2.3), toon(0xb8b6ac), [0, 2.45, 0], [0, 0, 0], U.gWall); at(U.gWall, 0, 0, -12); g.add(U.gWall);
  U.gWire = B.wireLine(-40, 40, { x: true, h: 1.6 }); at(U.gWire, 0, 0, -10); g.add(U.gWire);
  U.gPeople = crowd('gate', 40, 980);
  U.gGuards = [0, 1, 2, 3].map(i => { const m = B.guard61(990 + i); g.add(m); return m; });
  U.gSparks = [0, 1, 2, 3].map(() => { const s = L.sparks(70); g.add(s); return s; });
  U.chisels = [0, 1].map(() => { const h = new THREE.Group(); mesh(new THREE.CylinderGeometry(.02, .02, .35, 6), toon(0x5a3a22), [0, -.15, 0], [0, 0, 0], h); mesh(new THREE.BoxGeometry(.12, .07, .07), toon(0x3a3a3a), [0, .04, 0], [0, 0, 0], h); return h; });
  for (let i = -4; i <= 4; i++) { if (!i) continue; const l = B.gasLamp(); at(l, i * 9, .02, 2); g.add(l); }
  return g; }
// ---------------- looks (sky, fog, light) per set ----------------
const P0 = k => POS[k];
export function dayLook(set, sky = 'summer', o = {}) { const p = P0(set); L.look(sky, o.fog === false ? null : [o.fogC ?? 0xd8e0e8, o.fogD ?? .0025], o.hemi ?? 1.5, o.sun ?? 2.6, o.sunC ?? 0xfff0d8, o.sunPos ?? [-40, 60, 50], [p[0] + (o.tx || 0), 0, p[1] + (o.tz || 0)]); }
export function nightLook(set, o = {}) { const p = P0(set); L.look('night', [0x0a1020, o.fogD ?? .012], o.hemi ?? .55, o.sun ?? .45, 0x8898c8, o.sunPos ?? [30, 60, 40], [p[0] + (o.tx || 0), 0, p[1] + (o.tz || 0)], [0x6070a0, 0x1a1820]); }
export function bernLook(sky = 'summer', o = {}) { L.show('bern'); if (sky === 'night') nightLook('bern', o); else dayLook('bern', sky, { sunPos: [-30, 55, 60], ...o }); bernReset(o); }
export function streetLook(sky = 'summer', o = {}) { L.show('street'); if (sky === 'night') nightLook('street', o); else dayLook('street', sky, { sunPos: [40, 50, 35], ...o }); streetReset({ night: sky === 'night', ...o }); }
export function checkLook(sky = 'winter', o = {}) { L.show('check'); if (sky === 'night') nightLook('check', o); else dayLook('check', sky, { fogC: sky === 'winter' ? 0xd8dce0 : 0xd8e0e8, sun: sky === 'winter' ? 1.6 : 2.6, hemi: sky === 'winter' ? 1.8 : 1.5, ...o }); checkReset({ night: sky === 'night', ...o }); }
