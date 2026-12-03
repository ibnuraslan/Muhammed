// ===================== powsets.js: shared sets for the Soviet POW film =====================
import * as L from './lib3.js';
import * as P from './props.js';
import * as X from './lao.js';
import * as W from './pow.js';
const { THREE, S, cam, U, SKY, V3, at, mesh, mat, rng, lerp, clamp, ease, SETS, camTo, GRAD } = L;
const toon = W.toon;
// world offsets of each set (x, z); all sets sit at y = 0
export const POS = {
  front41: [0, 0], pocket: [3000, 0], enclosure: [6000, 0], filtration: [9000, 0], elbe: [12000, 0],
  interrog: [0, 3000], office: [3000, 3000], court: [6000, 3000], cell: [9000, 3000], dpcamp: [12000, 3000],
  station: [0, 6000], village: [3000, 6000], parade: [6000, 6000], reichstag: [9000, 6000],
};
export const ct = (set, lt, d, a, b, fov = [35, 35], shake = 0) => { const o = SETS[set].position; camTo(lt, d, [a[0] + o.x, a[1] + o.y, a[2] + o.z, a[3] + o.x, a[4] + o.y, a[5] + o.z], [b[0] + o.x, b[1] + o.y, b[2] + o.z, b[3] + o.x, b[4] + o.y, b[5] + o.z], fov, shake); };
export const wp = (set, x, y, z) => { const o = SETS[set].position; return V3(x + o.x, y + o.y, z + o.z); };
export const light = (k, set, x, y, z, i, col = 0xffb060, dist = 18) => { const l = [L.pl1, L.pl2, L.pl3][k]; l.position.copy(wp(set, x, y, z)); l.intensity = i; l.color.set(col); l.distance = dist; l.decay = 1.5; };
export const hide = (...objs) => objs.flat().forEach(o => o && (o.position.y = -60));
export function skies() {
  SKY.day = L.paintSky('#4a7ec0', '#d8e8f0', '#fff8e8', '#c8d8e8', '#8a9ab8', 3);
  SKY.summer = L.paintSky('#5a8ac8', '#e8e4d0', '#fff6e0', '#d0d4d8', '#9aa4b8', 4, { sun: [1500, 700] });
  SKY.dusk = L.paintSky('#3e4474', '#f2a868', '#ffd8a0', '#d89a8a', '#7a6a8a', 9, { sun: [700, 820] });
  SKY.night = L.paintSky('#0a1228', '#28344e', '#4a5a7e', '#323e5c', '#1e263c', 11, { stars: true });
  SKY.grey = L.paintSky('#7a8088', '#c0c0bc', '#d8d8d2', '#a8a8a4', '#808082', 17);
  SKY.smoke = L.paintSky('#4a3e3a', '#a07a5a', '#d0a880', '#8a6a58', '#4a3e3c', 19);
  SKY.winter = L.paintSky('#8a96a8', '#d8dce0', '#f0f0ee', '#c0c4ca', '#8a909a', 23);
  SKY.spring = L.paintSky('#6a9ad0', '#e0e8e8', '#fffaf0', '#c8d4dc', '#94a4bc', 29, { sun: [1300, 640] });
}
// recommended lighting per set (call in a shot; pass a sky name to override)
const MOOD = {
  front41: ['summer', [0xd8d4c4, .0016], 1.5, 2.6, 0xfff0d8], pocket: ['smoke', [0x8a6a58, .004], 1.3, 1.6, 0xffc890], enclosure: ['grey', [0xb0b0ac, .0035], 1.6, 1.3, 0xe8e8e0],
  filtration: ['day', [0xc8d4e0, .002], 1.6, 2.2, 0xfff0dc], elbe: ['spring', [0xd0dce4, .0015], 1.6, 2.4, 0xfff4e0], dpcamp: ['day', [0xc8d4e0, .002], 1.6, 2.3, 0xfff0dc],
  station: ['grey', [0xb8b8b4, .003], 1.5, 1.6, 0xf0ece0], village: ['summer', [0xd8d4c4, .0018], 1.6, 2.4, 0xfff0d8], parade: ['grey', [0xb8bcc0, .0018], 1.7, 1.6, 0xf0f0ea],
  reichstag: ['smoke', [0x7a6458, .005], 1.3, 1.8, 0xffc080],
  interrog: [null, null, .35, 0, 0xffffff], office: [null, null, 1.0, 0, 0xffffff], court: [null, null, 1.1, 0, 0xffffff], cell: [null, null, .5, 0, 0xffffff],
};
export function mood(set, o = {}) { const m = MOOD[set], p = SETS[set].position; L.show(set);
  L.look(o.sky ?? m[0] ?? 'grey', o.fog === undefined ? m[1] : o.fog, o.hemi ?? m[2], o.sun ?? m[3], m[4], o.sunPos || [-40, 60, 30], [p.x, 0, p.z], o.hemiCols || [0xdfe6f0, 0x6a5a48]);
  if (!m[0]) { S.background = new THREE.Color(0x0a0806); S.fog = null; } }
const birch = (h = 9, seed = 1) => { const g = new THREE.Group(), r = rng(seed); mesh(new THREE.CylinderGeometry(.12, .17, h, 8), toon(0xe8e4dc), [0, h / 2, 0], [0, 0, (r() - .5) * .06], g);
  for (let i = 0; i < 6; i++) mesh(new THREE.BoxGeometry(.2, .05, .2), toon(0x2a2a26), [0, .8 + r() * (h * .7), 0], [0, r() * 3, 0], g);
  for (let i = 0; i < 5; i++) { const s = mesh(new THREE.IcosahedronGeometry(1.4 + r() * .8, 0), toon(0x6a8a3a), [(r() - .5) * 2, h * .62 + i * .7, (r() - .5) * 2], [r(), r(), r()], g); s.scale.set(1, .85, 1); } return g; };
function birches(g, n, x0, x1, z0, z1, seed, avoid) { const r = rng(seed); for (let i = 0; i < n; i++) { const x = lerp(x0, x1, r()), z = lerp(z0, z1, r()); if (avoid && avoid(x, z)) continue; const b = birch(7 + r() * 5, seed * 100 + i); at(b, x, 0, z, r() * 6); g.add(b); } }
function wheat(g, x0, x1, z0, z1, col = 0xc8b060) { const grp = new THREE.Group(); mesh(new THREE.BoxGeometry(x1 - x0, .8, z1 - z0), toon(col), [(x0 + x1) / 2, .4, (z0 + z1) / 2], [0, 0, 0], grp);
  const n = Math.min(3000, Math.round((x1 - x0) * (z1 - z0) / 4)), im = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(.5, 0), toon(new THREE.Color(col).multiplyScalar(.88).getHex()), n), r = rng(4), M4 = new THREE.Matrix4(), Q = new THREE.Quaternion();
  for (let i = 0; i < n; i++) { Q.setFromEuler(new THREE.Euler(0, r() * 6, 0)); const sc = .8 + r() * .6; M4.compose(V3(lerp(x0 + .5, x1 - .5, r()), .8, lerp(z0 + .5, z1 - .5, r())), Q, V3(sc, .3, sc)); im.setMatrixAt(i, M4); } grp.add(im); g.add(grp); return grp; }
function rubble(g, n, x0, x1, z0, z1, seed, cols = [0x7a6a5a, 0x5a5048, 0x8a7a68]) { const r = rng(seed); for (let i = 0; i < n; i++) { const s = .4 + r() * 1.4; mesh(new THREE.BoxGeometry(s, s * .5, s * .8), toon(cols[i % cols.length]), [lerp(x0, x1, r()), s * .2, lerp(z0, z1, r())], [r() * .6, r() * 3, r() * .6], g); } }
function smokeCol(g, x, y, z, o = {}) { const s = L.smoke(V3(x, y, z), { n: 30, color: o.col || 0x2e2a28, wind: o.wind || [2, .3], rise: o.rise || 22, size: o.size || 3, grow: 4, life: 6, opacity: .85 }); s.userData.local = V3(x, y, z); g.add(s); return s; }
const fire = (n, s) => { const f = L.fire(n, s); f.userData.isFire = true; return f; };
// advance a set's ambient effects (smoke columns, fires, flags, crowd sway) — call every frame of a shot
export function animate(set, t) { const g = SETS[set]; (g.userData.smokes || []).forEach(s => { s.userData.update(t, s.userData.local); });
  if (!g.userData.anim) { g.userData.anim = []; g.traverse(o => { if (o.userData.isFire || (o.isMesh && o.userData.update && o.geometry.type === 'PlaneGeometry')) g.userData.anim.push(o); }); }
  g.userData.anim.forEach(o => o.userData.update(t)); }
export const updSmoke = animate;
const regSmoke = (g, s) => { (g.userData.smokes ||= []).push(s); return s; };

// ---------------- FRONT 1941: summer border, panzers advancing past a knocked-out T-34 ----------------
// layout: Germans come from -x toward +x. Soviet trench along x=20 (z -20..20). Road along z=0.
export function front41Set() { const g = L.addSet('front41', ...POS.front41); L.ground(g, 'grass');
  g.add(L.forest(120, -400, 400, -260, -90, 51, false)); g.add(L.forest(90, -400, 400, 90, 260, 52, false)); birches(g, 26, -80, 80, -80, -30, 3); wheat(g, -70, 10, 12, 60);
  mesh(new THREE.PlaneGeometry(600, 6), toon(0x8a7a5e), [0, .02, 0], [-Math.PI / 2, 0, 0], g);
  for (const z0 of [-18, 4]) { const tr = L.sandbags(14, 3); at(tr, 20, 0, z0 + 14, Math.PI / 2); g.add(tr); } // sandbag parapet x=20, z -18..-4 and 4..18 (road gap)
  U.f41T34 = W.t34(); at(U.f41T34, 6, 0, -9, .4); g.add(U.f41T34); U.f41T34.userData.turret.rotation.y = .8; U.f41T34.rotation.z = .04;
  U.f41Pz = [0, 1, 2].map(i => { const p = W.panzer(); at(p, -40 - i * 18, 0, -6 + i * 9); g.add(p); return p; });
  U.f41Izba = W.izba({ col: 0x6a4e34 }); at(U.f41Izba, 34, 0, 22, -Math.PI / 2); g.add(U.f41Izba);
  U.f41Fire = fire(14, 3); at(U.f41Fire, 6, 1.6, -9); g.add(U.f41Fire); U.f41Fire2 = fire(18, 4); at(U.f41Fire2, 34, 3.5, 22); g.add(U.f41Fire2);
  regSmoke(g, smokeCol(g, 6, 2, -9)); regSmoke(g, smokeCol(g, 34, 4, 22, { size: 4 })); regSmoke(g, smokeCol(g, -120, 4, -60, { size: 8, rise: 40 }));
  U.f41Blasts = [0, 1, 2].map(() => { const b = L.blast({ size: 5 }); g.add(b); b.visible = false; return b; });
  U.f41Inf = L.troopBlock(4, 8, { coat: 0x606857, trou: 0x565b50, hat: 0x4e534a, sp: 2.2 }); at(U.f41Inf, -60, 0, 14); g.add(U.f41Inf);
  rubble(g, 10, 0, 12, -14, -4, 6, [0x3a3a34, 0x4a5a32]); return g; }
// ---------------- POCKET: encircled army, wrecked column, prisoners led away ----------------
// road along x; wrecks scattered z -10..10; prisoner column marching -x direction along z = 6
export function pocketSet() { const g = L.addSet('pocket', ...POS.pocket); L.ground(g, 'mud');
  mesh(new THREE.PlaneGeometry(800, 7), toon(0x6a5a46), [0, .02, 0], [-Math.PI / 2, 0, 0], g); wheat(g, -120, 120, 14, 90, 0xa89a58); wheat(g, -120, 120, -90, -14, 0xb8a860);
  g.add(L.forest(80, -500, 500, -300, -140, 61, false)); birches(g, 14, -90, 90, -130, -90, 7);
  U.pkTrucks = [0, 1, 2].map(i => { const t = W.truck({ col: 0x5a5a3a }); at(t, -24 + i * 16, 0, -4 - i * 1.5, .3 - i * .5); t.rotation.z = (i - 1) * .06; g.add(t); return t; });
  U.pkT34 = W.t34(); at(U.pkT34, 18, 0, -9, 1.9); U.pkT34.userData.turret.rotation.y = -.7; g.add(U.pkT34);
  for (let i = 0; i < 4; i++) { const f = fire(10, 2.4); at(f, -24 + i * 14, 1.2, -5 - i * 1.4); g.add(f); regSmoke(g, smokeCol(g, -24 + i * 14, 2, -5 - i, { size: 3.5 })); }
  regSmoke(g, smokeCol(g, -180, 5, -120, { size: 10, rise: 50 })); regSmoke(g, smokeCol(g, 160, 5, -160, { size: 10, rise: 50 }));
  U.pkColumn = L.troopBlock(40, 4, { coat: 0x77705a, trou: 0x5e5848, hat: 0x6e6852, rifle: false, sp: 1.15 }); at(U.pkColumn, 0, 0, 6); g.add(U.pkColumn);
  U.pkGuards = L.troopBlock(1, 10, { coat: 0x606857, trou: 0x565b50, hat: 0x4e534a, sp: 5 }); at(U.pkGuards, 0, 0, 9.5); g.add(U.pkGuards);
  rubble(g, 30, -40, 40, -14, -2, 8, [0x3a3a34, 0x5a5040, 0x4a4a3a]);
  U.pkHelmets = []; const r = rng(31); for (let i = 0; i < 26; i++) { const h = mesh(new THREE.SphereGeometry(.15, 10, 6, 0, Math.PI * 2, 0, Math.PI / 2), toon(0x4a5638), [lerp(-30, 30, r()), .0, lerp(-3, 3, r())], [r() * .4, 0, r() * .4], g); U.pkHelmets.push(h); }
  for (let i = 0; i < 12; i++) { const rf = (L.LOWRIFLE || L.lowRifle()).clone(); at(rf, lerp(-30, 30, r()), .04, lerp(-3, 3, r()), r() * 6); rf.rotation.x = Math.PI / 2; g.add(rf); }
  return g; }
// ---------------- ENCLOSURE: open-air wire cage, thousands of men on bare earth ----------------
// wire rectangle x -60..60, z -40..40; towers at corners; gate at x=60,z=0 (gap 8m). Crowd fills it.
export function enclosureSet() { const g = L.addSet('enclosure', ...POS.enclosure); L.ground(g, 'mud');
  g.add(W.wireLine([-60, -40], [60, -40])); g.add(W.wireLine([-60, 40], [60, 40])); g.add(W.wireLine([-60, -40], [-60, 40])); g.add(W.wireLine([60, -40], [60, -4])); g.add(W.wireLine([60, 4], [60, 40]));
  for (const s of [-1, 1]) mesh(new THREE.BoxGeometry(.3, 3.6, .3), toon(0x4a3a2a), [60, 1.8, s * 4.2], [0, 0, 0], g); mesh(new THREE.BoxGeometry(.2, .2, 8.6), toon(0x4a3a2a), [60, 3.5, 0], [0, 0, 0], g);
  U.encTowers = [[-63, -43], [63, -43], [-63, 43], [63, 43], [0, -43]].map(([x, z]) => { const t = W.watchtower({ beam: false }); at(t, x, 0, z, x > 0 ? Math.PI : 0); g.add(t); return t; });
  U.encCrowd = W.crowd(3200, -57, 57, -37, 37, { sit: .55, seed: 3, spread: 6.3 }); g.add(U.encCrowd);
  U.encCrowd2 = W.crowd(1800, -200, -64, -150, 150, { sit: .5, seed: 9, spread: 6.3 }); g.add(U.encCrowd2); U.encCrowd2.visible = false; // optional: overflow beyond (hidden by default)
  U.encGuards = [0, 1, 2].map(i => { const s = W.soldier('ger', { seed: 400 + i }); at(s, 64 + i * .8, 0, -8 + i * 8, Math.PI); g.add(s); return s; });
  for (let i = 0; i < 3; i++) { const b = W.hut(14, 6); at(b, 85, 0, -30 + i * 22, Math.PI / 2); g.add(b); }
  g.add(L.forest(60, -400, 400, -280, -120, 71, false)); g.add(L.forest(60, -400, 400, 120, 280, 72, false));
  const r = rng(77); for (let i = 0; i < 40; i++) mesh(new THREE.CircleGeometry(.5 + r() * 2, 10), toon(0x4a3a2a), [lerp(-55, 55, r()), .025, lerp(-35, 35, r())], [-Math.PI / 2, 0, 0], g); // puddles/mud holes
  return g; }
// ---------------- FILTRATION: NKVD filtration camp 1945 ----------------
// table at (0,0) facing +x (officer sits at x=-1.2 facing +x); queue along +x at z=0 from x=3..40; barracks behind at z=-18; red flag at (-6,0,-8)
export function filtrationSet() { const g = L.addSet('filtration', ...POS.filtration); L.ground(g, 'dirt');
  for (let i = 0; i < 4; i++) { const b = W.hut(18, 7); at(b, -30 + i * 22, 0, -20); g.add(b); }
  g.add(W.wireRect(-50, -32, 60, 30)); U.filTowers = [[-52, -34], [62, -34], [62, 32]].map(([x, z]) => { const t = W.watchtower(); at(t, x, 0, z, Math.PI / 2); g.add(t); return t; });
  U.filTable = P.longTable(2.4, 1.0); at(U.filTable, 0, 0, 0); g.add(U.filTable); const cl = mesh(new THREE.BoxGeometry(2.5, .02, 1.1), toon(0x2a4a2a), [0, .79, 0], [0, 0, 0], g);
  for (let i = 0; i < 4; i++) { const f = W.folder({ label: 'ФИЛЬТРАЦИЯ' }); at(f, -.3 + (i % 2) * .5, .8 + Math.floor(i / 2) * .02, -.6 + i * .35); g.add(f); }
  const st = W.stamp(); at(st, .7, .8, .3); g.add(st); U.filChair = P.chair(); at(U.filChair, -1.3, 0, 0, 0); g.add(U.filChair);
  U.filFlag = W.flagPole(8, W.sovDraw); at(U.filFlag, -6, 0, -8); g.add(U.filFlag);
  { L.plate(8, .9, W.TT(['ФИЛЬТРАЦИОННЫЙ ЛАГЕРЬ'], { w: 2048, h: 230, bg: '#a01c16', fg: '#f2e8d2', size: 120 }), g, [-8, 3.3, -13], [0, 0, 0]); for (const x of [-12.1, -3.9]) mesh(new THREE.BoxGeometry(.18, 3.9, .18), toon(0x5a4632), [x, 1.95, -13.1], [0, 0, 0], g); } // banner on two posts in front of the barracks
  U.filQueueMen = [0, 1, 2, 3, 4].map(i => { const m = W.soldier(i % 2 ? 'powBare' : 'pow', { seed: 700 + i, rifle: false }); at(m, 2.2 + i * 1.1, 0, (i % 2) * .15, Math.PI); g.add(m); return m; });
  U.filQueue = W.crowd(70, 8.5, 40, -1.2, 1.2, { sit: 0, seed: 15, face: Math.PI, spread: .5 }); g.add(U.filQueue);
  U.filCrowd = W.crowd(300, 10, 55, 6, 26, { sit: .4, seed: 16, spread: 6.3 }); g.add(U.filCrowd);
  g.add(L.forest(40, -400, 400, -240, -80, 81, false)); birches(g, 12, -120, 120, 40, 80, 9);
  return g; }
// ---------------- INTERROGATION ROOM ----------------
// room 6x5, door at back; desk at (0,0) — interrogator sits at x=-1.0 facing +x; prisoner chair at x=1.3 facing -x
export function interrogSet() { const g = L.addSet('interrog', ...POS.interrog); const rm = P.room(7, 6, 3.4, { wall: 0x5a6a5e, floor: 0x4a3a2e, panel: 0x3a4a3e }); g.add(rm);
  U.intDesk = W.interrogationDesk({ label: 'ДЕЛО №' }); at(U.intDesk, 0, 0, 0, 0); g.add(U.intDesk);
  U.intChairA = P.chair(); at(U.intChairA, -1.05, 0, 0, 0); g.add(U.intChairA); U.intChairB = P.chair(); at(U.intChairB, 1.35, 0, 0, Math.PI); g.add(U.intChairB);
  U.intBulb = W.bareBulb(); at(U.intBulb, .3, 3.4, 0); g.add(U.intBulb);
  const pf = W.portraitFrame(); at(pf, -3.42, 2.2, 0); g.add(pf);
  const win = mesh(new THREE.PlaneGeometry(1.0, .7), new THREE.MeshBasicMaterial({ color: 0x8a9aa8 }), [1.2, 2.5, -2.94], [0, 0, 0], g); win.userData.noToon = true;
  for (let i = 0; i < 5; i++) mesh(new THREE.BoxGeometry(.03, .75, .03), toon(0x1a1a1a), [.8 + i * .2, 2.5, -2.92], [0, 0, 0], g);
  const sf = P.bookshelf ? P.bookshelf(1.4, 2.0) : null; if (sf) { at(sf, -2.2, 0, -2.7); g.add(sf); }
  const safe = mesh(new THREE.BoxGeometry(.8, 1.3, .7), toon(0x3a3e3a), [2.8, .65, -2.4], [0, 0, 0], g);
  return g; }
// ---------------- KREMLIN-STYLE OFFICE ----------------
// long green-baize table along x (x -4..4) at z=0; head desk at x=-6 facing +x; portrait on wall x=-7.9; windows on wall z=-5
export function officeSet() { const g = L.addSet('office', ...POS.office); const rm = P.room(16, 10, 4.2, { wall: 0xc8b890, floor: 0x5a3a22, panel: 0x6a4a2a }); g.add(rm);
  U.offTable = P.longTable(8, 1.6); at(U.offTable, 0, 0, 0); g.add(U.offTable); mesh(new THREE.BoxGeometry(8.1, .02, 1.7), toon(0x2e5a36), [0, .79, 0], [0, 0, 0], g);
  for (let i = 0; i < 6; i++) for (const s of [-1, 1]) { const c = P.chair(0x4a2a16); at(c, -3.2 + i * 1.3, 0, s * 1.15, s > 0 ? -Math.PI / 2 : Math.PI / 2); g.add(c); }
  U.offDesk = P.desk(2.2, 1.1); at(U.offDesk, -6, 0, 0, 0); g.add(U.offDesk); U.offChair = P.chair(0x3a1e10); at(U.offChair, -7, 0, 0, 0); U.offChair.scale.set(1.1, 1.3, 1.1); g.add(U.offChair);
  const lp = P.deskLamp(true); at(lp, -6.6, .79, -.4); g.add(lp); const ph = mesh(new THREE.BoxGeometry(.22, .1, .18), toon(0x1a1a1a), [-6.4, .84, .4], [0, 0, 0], g);
  for (let i = 0; i < 3; i++) { const f = W.folder({ label: i ? 'СЕКРЕТНО' : 'ПРИКАЗ' }); at(f, -5.6 + i * .05, .8 + i * .02, -.1 + i * .05, i * .1); g.add(f); }
  const pf = W.portraitFrame(); pf.scale.setScalar(1.6); at(pf, -7.9, 2.6, 0); g.add(pf);
  for (const x of [-3, 1, 5]) { const w = mesh(new THREE.PlaneGeometry(1.6, 2.4), new THREE.MeshBasicMaterial({ color: 0xd8e0e8 }), [x, 2.2, -4.94], [0, 0, 0], g); w.userData.noToon = true; mesh(new THREE.BoxGeometry(1.9, 2.7, .05), toon(0x8a2a22), [x - 1.15, 2.2, -4.9], [0, 0, 0], g).scale.set(.15, 1, 1); mesh(new THREE.BoxGeometry(.3, 2.7, .05), toon(0x8a2a22), [x + 1.0, 2.2, -4.9], [0, 0, 0], g); }
  const fs = P.flagStand(['#c8201a'], { draw: W.sovDraw }); if (fs) { at(fs, -7.2, 0, 2.6); g.add(fs); }
  const bs = P.bookshelf(2.4, 3); at(bs, 4, 0, 4.7, Math.PI); g.add(bs); const bs2 = P.bookshelf(2.4, 3); at(bs2, 1.4, 0, 4.7, Math.PI); g.add(bs2);
  return g; }
// ---------------- ELBE: river meeting, April 1945 ----------------
// river along x, water between z=-12..12 (surface y=-.6); banks slope; broken bridge stub at x=0. Soviets on z<-12 bank, Americans on z>12
export function elbeSet() { const g = L.addSet('elbe', ...POS.elbe); L.ground(g, 'grass');
  // carve the river: a lowered water strip with sloped bank faces covering the ground seam
  const water = mesh(new THREE.PlaneGeometry(1200, 30), new THREE.MeshToonMaterial({ color: 0x4a6a78, gradientMap: GRAD }), [0, .05, 0], [-Math.PI / 2, 0, 0], g); water.receiveShadow = true; U.elbeWater = water;
  for (const s of [-1, 1]) { const bank = mesh(new THREE.BoxGeometry(1200, .6, 4), toon(0x6a5a40), [0, .1, s * 13.5], [s * .12, 0, 0], g); mesh(new THREE.PlaneGeometry(1200, 3), toon(0x5e6e3a), [0, .07, s * 16.4], [-Math.PI / 2, 0, 0], g); }
  const steel = toon(0x3c4038); for (const s of [-1, 1]) { const st = new THREE.Group(); mesh(new THREE.BoxGeometry(4, .5, 14), steel, [0, 1.8, s * 7], [0, 0, 0], st); for (const x of [-1.8, 1.8]) mesh(new THREE.BoxGeometry(.3, 2, .3), steel, [x, .8, s * 1.5], [0, 0, 0], st);
    mesh(new THREE.BoxGeometry(4, .5, 6), steel, [0, 1.0, s * 1], [s * .35, 0, 0], st); for (const x of [-1.9, 1.9]) mesh(new THREE.BoxGeometry(.1, 1, 14), steel, [x, 2.5, s * 7], [0, 0, 0], st); at(st, 0, 0, s * 9); g.add(st); }
  for (const s of [-1, 1]) mesh(new THREE.BoxGeometry(5, 2.2, 3), toon(0x8a8478), [0, 1.0, s * 14.2], [0, 0, 0], g);
  birches(g, 30, -150, 150, 30, 80, 13, (x, z) => Math.abs(x) < 45); birches(g, 30, -150, 150, -80, -30, 14, (x, z) => Math.abs(x) < 45);
  g.add(L.forest(70, -500, 500, 90, 300, 91, false)); g.add(L.forest(70, -500, 500, -300, -90, 92, false));
  U.elbeJeep = W.jeep(); at(U.elbeJeep, 6, 0, 22, -.4); g.add(U.elbeJeep); U.elbeTruck = W.truck({ col: 0x5a5e3a }); at(U.elbeTruck, -10, 0, -24, .2); g.add(U.elbeTruck);
  U.elbeUS = W.flagPole(5, W.usDraw, { w: 1.4, fh: .9 }); at(U.elbeUS, 10, 0, 20); g.add(U.elbeUS); U.elbeSov = W.flagPole(5, W.sovDraw, { w: 1.4, fh: .9 }); at(U.elbeSov, -10, 0, -20); g.add(U.elbeSov);
  return g; }
// ---------------- DP CAMP: displaced-persons camp in the Western zone, 1945 ----------------
// rows of tents/barracks along x; office hut with US flag at (0,0,-12); line of people at z=-6 from x=4..30 facing -x
function tent(w = 4, d = 5, col = 0x8a8460) { const g = new THREE.Group(), sh = new THREE.Shape(); sh.moveTo(-w / 2, 0); sh.lineTo(-w / 2, .5); sh.lineTo(0, 2.6); sh.lineTo(w / 2, .5); sh.lineTo(w / 2, 0); const geo = new THREE.ExtrudeGeometry(sh, { depth: d, bevelEnabled: false }); geo.translate(0, 0, -d / 2); mesh(geo, toon(col), [0, 0, 0], [0, 0, 0], g);
  mesh(new THREE.BoxGeometry(.08, .08, d + .3), toon(0x4a3a2a), [0, 2.62, 0], [0, 0, 0], g); const door = new THREE.Shape(); door.moveTo(-.6, 0); door.lineTo(0, 1.7); door.lineTo(.6, 0); mesh(new THREE.ShapeGeometry(door), toon(0x2a2618, { side: THREE.DoubleSide }), [0, 0, d / 2 + .01], [0, 0, 0], g);
  for (const s of [-1, 1]) mesh(new THREE.BoxGeometry(.03, .03, 1.6), toon(0x8a8a80), [s * (w / 2 + .5), .3, d / 2 - .5], [0, 0, s * .5], g); return g; }
export function dpcampSet() { const g = L.addSet('dpcamp', ...POS.dpcamp); L.ground(g, 'dirt');
  for (let i = 0; i < 6; i++) for (let j = 0; j < 3; j++) { const t = tent(4, 5, [0x8a8460, 0x7e7a58, 0x928a66][(i + j) % 3]); at(t, -40 + i * 8, 0, 12 + j * 9); g.add(t); }
  for (let i = 0; i < 3; i++) { const b = W.hut(16, 6); at(b, 20 + i * 20, 0, -24); g.add(b); }
  U.dpOffice = W.hut(10, 6); at(U.dpOffice, 0, 0, -14); g.add(U.dpOffice); L.plate(4, .6, W.TT(['UNRRA  ASSEMBLY CENTER'], { w: 1024, h: 160, bg: '#efe6d0', fg: '#1e2a4a', size: 70 }), g, [0, 2.2, -10.95]);
  U.dpFlag = W.flagPole(9, W.usDraw); at(U.dpFlag, -8, 0, -10); g.add(U.dpFlag);
  U.dpTable = P.longTable(2.4, 1); at(U.dpTable, 2, 0, -6); g.add(U.dpTable); U.dpJeep = W.jeep(); at(U.dpJeep, -14, 0, -4, .6); g.add(U.dpJeep);
  U.dpQueue = W.crowd(60, 5, 30, -6.8, -5.2, { sit: 0, seed: 21, face: Math.PI, spread: .5, cols: [0x4a4a52, 0x5a4a3a, 0x6a5a4a, 0x77705a, 0x3a3a3e] }); g.add(U.dpQueue);
  U.dpCrowd = W.crowd(220, -45, 10, 4, 36, { sit: .5, seed: 22, spread: 6.3, cols: [0x4a4a52, 0x5a4a3a, 0x6a5a4a, 0x77705a, 0x5a5048] }); g.add(U.dpCrowd);
  // washing line
  mesh(new THREE.BoxGeometry(12, .02, .02), toon(0x2a2a2a), [-30, 2.2, 6], [0, 0, 0], g); for (const x of [-36, -24]) mesh(new THREE.BoxGeometry(.1, 2.3, .1), toon(0x5a4a3a), [x, 1.15, 6], [0, 0, 0], g);
  for (let i = 0; i < 8; i++) mesh(new THREE.PlaneGeometry(.6, .8), toon([0xe8e4d8, 0x8a9ab8, 0xc8b8a8][i % 3], { side: THREE.DoubleSide }), [-35 + i * 1.4, 1.75, 6], [0, 0, 0], g);
  g.add(L.forest(60, -400, 400, -260, -80, 101, false)); return g; }
// ---------------- COURT: Soviet military tribunal ----------------
// tribunal platform at x=-6 facing +x; defendant dock at x=4, z=-3 (box with rail); public benches x 6..12
export function courtSet() { const g = L.addSet('court', ...POS.court); const rm = P.room(20, 14, 5, { wall: 0xb8a888, floor: 0x5a3a22, panel: 0x5a3a22 }); g.add(rm);
  U.crtTrib = W.tribunal(); at(U.crtTrib, -7, 0, 0, Math.PI / 2); g.add(U.crtTrib);
  U.crtDock = new THREE.Group(); const wd = toon(0x4a2a16); mesh(new THREE.BoxGeometry(2.4, .2, 2.0), wd, [0, .1, 0], [0, 0, 0], U.crtDock); for (const [x, z, w, d] of [[0, 1, 2.4, .1], [0, -1, 2.4, .1], [1.2, 0, .1, 2]]) mesh(new THREE.BoxGeometry(w, 1.0, d), wd, [x, .7, z], [0, 0, 0], U.crtDock);
  const bn = W.bench(2); bn.scale.set(1, .4, .5); at(bn, -.6, 0, 0, Math.PI / 2); U.crtDock.add(bn); at(U.crtDock, 3, 0, -4); g.add(U.crtDock);
  for (let i = 0; i < 4; i++) { const b = W.bench(8); b.scale.set(1, .4, .45); at(b, 7 + i * 1.6, 0, 1, Math.PI / 2); g.add(b); }
  U.crtBanner = L.flag(2.4, 1.6, ['#c8201a'], { draw: W.sovDraw }); at(U.crtBanner, -9.85, 4.6, 4.8, Math.PI / 2); U.crtBanner.userData.update = () => {}; g.add(U.crtBanner);
  for (const z of [-4, 0, 4]) { const w = mesh(new THREE.PlaneGeometry(1.4, 2.4), new THREE.MeshBasicMaterial({ color: 0xd0d8e0 }), [0 + z * 1.6, 2.8, -6.94], [0, 0, 0], g); w.userData.noToon = true; }
  return g; }
// ---------------- PRISON CELL ----------------
// cell centered at (0,0); cot on left (x -0.95), barred window high on back wall z=-2; bars at front z=+2 (camera outside z>2.2 looks in)
export function cellSet() { const g = L.addSet('cell', ...POS.cell); U.cell = W.cell({}); g.add(U.cell);
  const corr = mesh(new THREE.BoxGeometry(10, .1, 4), toon(0x4a4844), [0, -.05, 4], [0, 0, 0], g); mesh(new THREE.BoxGeometry(10, 3.4, .2), toon(0x6a665c), [0, 1.7, 6.1], [0, 0, 0], g); mesh(new THREE.BoxGeometry(10, .1, 4.4), toon(0x5a564c), [0, 3.25, 4], [0, 0, 0], g);
  for (const x of [-3.4, 3.4]) { const c2 = W.cell({}); at(c2, x, 0, 0); g.add(c2); }
  U.cellBulb = W.bareBulb(); at(U.cellBulb, 0, 3.2, 4); g.add(U.cellBulb); return g; }
// ---------------- STATION: repatriation train of cattle cars ----------------
// track along x at z=0; platform z=4..9 (top y=.9); train U.stTrain (locomotive at x≈+20 facing +x), cars to -x; doors on z=+ side face the platform
export function stationSet() { const g = L.addSet('station', ...POS.station); L.ground(g, 'cobble');
  for (const z of [0, -7]) { const tr = L.track2(900, -450); tr.position.z = z; g.add(tr); }
  mesh(new THREE.BoxGeometry(160, .9, 5), toon(0x8a8478), [-20, .45, 6.5], [0, 0, 0], g);
  U.stTrain = L.train(8, { openIdx: [0, 1, 2, 3, 4, 5] }); at(U.stTrain, 20, 0, 0); g.add(U.stTrain);
  U.stTrain2 = L.train(6, { openIdx: [] }); at(U.stTrain2, 60, 0, -7, Math.PI); g.add(U.stTrain2);
  const bld = L.house(24, 7, 10, { color: 0xc8b898, roof: 0x5a4a3a }); at(bld, -10, .9, 16); g.add(bld);
  L.plate(6, .8, W.TT(['БРЕСТ'], { w: 1024, h: 140, bg: '#efe6d0', fg: '#2a1a10', size: 96 }), g, [-10, 6.2, 10.9]);
  U.stFlag = W.flagPole(6, W.sovDraw); at(U.stFlag, 6, .9, 8.5); g.add(U.stFlag);
  U.stCrowd = W.crowd(160, -60, 5, 5, 8.6, { sit: .15, seed: 41, face: -Math.PI / 2, spread: 1.5 }); U.stCrowd.position.y = .9; g.add(U.stCrowd);
  U.stGuards = [0, 1, 2, 3].map(i => { const s = W.soldier('nkvd', { seed: 600 + i, rifle: true }); at(s, -50 + i * 16, .9, 4.6, Math.PI / 2); g.add(s); return s; });
  for (let i = 0; i < 12; i++) mesh(new THREE.BoxGeometry(.12, 4, .12), toon(0x3a3a38), [-70 + i * 12, 2, 9.2], [0, 0, 0], g);
  mesh(new THREE.BoxGeometry(140, .15, 3.2), toon(0x4a3e34), [-10, 4, 7.6], [0, 0, 0], g);
  g.add(L.forest(60, -400, 400, -240, -60, 111, false)); return g; }
// ---------------- VILLAGE: Russian village with izbas, birches, a well ----------------
// dirt street along x at z=0; izbas both sides (z=±11) facing the street; well at (6,0,4); U.vilIzbas
export function villageSet() { const g = L.addSet('village', ...POS.village); L.ground(g, 'grass');
  mesh(new THREE.PlaneGeometry(400, 6), toon(0x8a7a5e), [0, .02, 0], [-Math.PI / 2, 0, 0], g);
  U.vilIzbas = []; for (let i = 0; i < 6; i++) for (const s of [-1, 1]) { const iz = W.izba({ col: [0x7a5a3a, 0x6a4e34, 0x845e3e][i % 3], roof: [0x5a5040, 0x6a6a5a][i % 2] }); at(iz, -40 + i * 15, 0, s * 11, s > 0 ? Math.PI / 2 : -Math.PI / 2); g.add(iz); U.vilIzbas.push(iz); }
  for (let i = 0; i < 24; i++) for (const s of [-1, 1]) { const x = -46 + i * 3.8; if (i % 4 === 1) continue; mesh(new THREE.BoxGeometry(.08, 1.3, .08), toon(0x6a5a44), [x, .65, s * 6.5], [0, 0, 0], g); mesh(new THREE.BoxGeometry(3.8, .06, .04), toon(0x6a5a44), [x + 1.9, 1.0, s * 6.5], [0, 0, 0], g); }
  const well = new THREE.Group(); mesh(new THREE.BoxGeometry(1.3, .9, 1.3), toon(0x6a4e34), [0, .45, 0], [0, 0, 0], well); for (const s of [-1, 1]) mesh(new THREE.BoxGeometry(.1, 2, .1), toon(0x5a4030), [0, 1, s * .6], [0, 0, 0], well); mesh(new THREE.BoxGeometry(1.6, .3, 1.6), toon(0x5a5040), [0, 2.1, 0], [0, 0, .5], well); at(well, 6, 0, 4); g.add(well);
  birches(g, 40, -120, 120, -70, -22, 17); birches(g, 40, -120, 120, 22, 70, 18); wheat(g, -120, 120, 75, 140);
  g.add(L.forest(60, -500, 500, -320, -120, 121, false));
  regSmoke(g, smokeCol(g, -40 + 2 * 15 - 1, 5.6, -12, { col: 0xb0aca8, size: .8, rise: 6, wind: [1, 0] }));
  return g; }
// ---------------- PARADE: Red Square, Victory Parade June 1945 ----------------
// square along x; Kremlin wall at z=-30 (towers), parade blocks marching +x along z=0; tribune at (0,0,-24)
export function paradeSet() { const g = L.addSet('parade', ...POS.parade); L.ground(g, 'cobble');
  const red = toon(0x9a3a2a), dk = toon(0x7a2a1e);
  mesh(new THREE.BoxGeometry(400, 12, 4), red, [0, 6, -32], [0, 0, 0], g); for (let i = 0; i < 130; i++) { const merl = new THREE.Shape(); merl.moveTo(-.9, 0); merl.lineTo(-.9, 1.6); merl.lineTo(-.4, 1.2); merl.lineTo(0, 1.6); merl.lineTo(.4, 1.2); merl.lineTo(.9, 1.6); merl.lineTo(.9, 0); const mg = new THREE.ExtrudeGeometry(merl, { depth: .8, bevelEnabled: false }); mesh(mg, red, [-195 + i * 3, 12, -31.4], [0, 0, 0], g); }
  for (const x of [-80, 40, 150]) { const tw = new THREE.Group(); mesh(new THREE.BoxGeometry(10, 26, 10), red, [0, 13, 0], [0, 0, 0], tw); mesh(new THREE.BoxGeometry(7, 10, 7), dk, [0, 31, 0], [0, 0, 0], tw); mesh(new THREE.ConeGeometry(4.6, 14, 4), toon(0x3a5a3a), [0, 43, 0], [0, Math.PI / 4, 0], tw);
    const stt = W.star3d(1.8); at(stt, 0, 51.6, 0); tw.add(stt);
    at(tw, x, 0, -36); g.add(tw); }
  // tribune (stepped mausoleum-like block)
  for (let k = 0; k < 4; k++) mesh(new THREE.BoxGeometry(26 - k * 5, 2.2, 10 - k * 1.6), toon([0x5a2a24, 0x3a2a2a, 0x5a2a24, 0x2a2224][k]), [0, 1.1 + k * 2.2, -24], [0, 0, 0], g);
  U.parBlocks = [0, 1, 2].map(i => { const b = L.troopBlock(8, 12, { coat: 0x7e7652, trou: 0x3a3a3a, hat: 0x4a5638, sp: 1.2 }); at(b, -60 + i * 26, 0, 2); g.add(b); return b; });
  U.parFlags = [0, 1, 2].map(i => { const f = W.flagPole(4.5, W.sovDraw, { pole: 0x8a6a3a, w: 1.6, fh: 1.1 }); at(f, -50 + i * 26, 0, -4); g.add(f); return f; });
  U.parCrowd = W.crowd(500, -150, 150, 18, 30, { sit: 0, seed: 51, face: -Math.PI / 2, spread: .6, cols: [0x3a3a3e, 0x4a4a52, 0x6a5a4a, 0x7e7652, 0x5a5048] }); g.add(U.parCrowd);
  const cath = new THREE.Group(); mesh(new THREE.BoxGeometry(16, 14, 16), toon(0xb8483a), [0, 7, 0], [0, 0, 0], cath); [[0, 0, 7], [-5, -5, 4], [5, -5, 4], [-5, 5, 4], [5, 5, 4]].forEach(([x, z, r], i) => { mesh(new THREE.CylinderGeometry(r * .5, r * .5, 8, 12), toon(0xd8c8a0), [x, 18, z], [0, 0, 0], cath); const dm = mesh(new THREE.SphereGeometry(r * .62, 12, 10), toon([0x3a7a5a, 0xc8a040, 0x2a5a8a, 0xc8302a, 0x3a8a6a][i]), [x, 23 + r * .2, z], [0, 0, 0], cath); dm.scale.set(1, 1.3, 1); });
  at(cath, 190, 0, -10); g.add(cath); return g; }
// ---------------- REICHSTAG: ruined parliament, May 1945 ----------------
// facade along x at z=-20 (front faces +z), steps down to z=-12; dome skeleton on top; Soviet flag on the roof corner at (14, 22.5, -22)
export function reichstagSet() { const g = L.addSet('reichstag', ...POS.reichstag); L.ground(g, 'cobble');
  const st = toon(0x8a8274), dk = toon(0x4a4640), soot = toon(0x3a3632);
  mesh(new THREE.BoxGeometry(56, 18, 20), st, [0, 9, -30], [0, 0, 0], g);
  for (const x of [-24, 24]) mesh(new THREE.BoxGeometry(10, 22, 22), st, [x, 11, -30], [0, 0, 0], g);
  for (let i = 0; i < 6; i++) mesh(new THREE.CylinderGeometry(.9, 1, 14, 12), toon(0x9a9284), [-10 + i * 4, 8, -18.6], [0, 0, 0], g);
  mesh(new THREE.BoxGeometry(26, 3, 3), st, [0, 16.5, -18.8], [0, 0, 0], g); const ped = new THREE.Shape(); ped.moveTo(-13, 0); ped.lineTo(0, 4.5); ped.lineTo(13, 0); mesh(new THREE.ExtrudeGeometry(ped, { depth: 3, bevelEnabled: false }), st, [0, 18, -20.3], [0, 0, 0], g);
  for (let k = 0; k < 6; k++) mesh(new THREE.BoxGeometry(26, .25, 1), toon(0x7a7466), [0, .12 + k * .25, -12.6 - k * 1], [0, 0, 0], g);
  // windows: dark holes, some soot streaks
  for (let r = 0; r < 3; r++) for (const s of [-1, 1]) { for (const x of [14.5, 17]) mesh(new THREE.BoxGeometry(1.4, 2.6, .2), dk, [s * x, 3 + r * 5, -19.95], [0, 0, 0], g); for (const x of [20.8, 23.6, 26.4]) mesh(new THREE.BoxGeometry(1.4, 2.6, .2), dk, [s * x, 3 + r * 5.5, -18.95], [0, 0, 0], g); }
  for (let i = 0; i < 8; i++) mesh(new THREE.PlaneGeometry(1.6, 4), soot, [-26 + i * 7.3, 12, -18.85], [0, 0, 0], g);
  // dome skeleton
  const dome = new THREE.Group(); for (let i = 0; i < 16; i++) { const a = i / 16 * Math.PI * 2; const rib = mesh(new THREE.TorusGeometry(8, .14, 4, 16, Math.PI / 2), dk, [0, 0, 0], [0, a, 0], dome); }
  mesh(new THREE.TorusGeometry(8, .2, 4, 30), dk, [0, 0, 0], [Math.PI / 2, 0, 0], dome); mesh(new THREE.TorusGeometry(5.6, .16, 4, 30), dk, [0, 5.6, 0], [Math.PI / 2, 0, 0], dome); mesh(new THREE.CylinderGeometry(8.3, 8.3, 3, 24), st, [0, -1.5, 0], [0, 0, 0], dome);
  at(dome, 0, 21, -30); g.add(dome);
  U.rtFlag = W.flagPole(4, W.sovDraw, { pole: 0x4a3a2a, w: 2.2, fh: 1.4 }); at(U.rtFlag, 14, 18, -21.5); g.add(U.rtFlag);
  rubble(g, 80, -40, 40, -16, 30, 61); rubble(g, 40, -60, 60, 30, 70, 62);
  U.rtFires = [[-22, 14, -18.5], [20, 4, -18.5], [-30, 1, 10]].map(([x, y, z]) => { const f = fire(12, 3); at(f, x, y, z); g.add(f); regSmoke(g, smokeCol(g, x, y + 1, z, { size: 4 })); return f; });
  regSmoke(g, smokeCol(g, -60, 10, -80, { size: 12, rise: 60 })); regSmoke(g, smokeCol(g, 70, 10, -90, { size: 12, rise: 60 }));
  // ruined blocks around the square
  for (let i = 0; i < 6; i++) for (const s of [-1, 1]) { const h = 8 + (i * 7) % 9; const b = mesh(new THREE.BoxGeometry(14, h, 12), toon([0x7a7064, 0x6a6258, 0x847a6c][i % 3]), [s * (50 + i * 3), h / 2, 20 - i * 18], [0, 0, 0], g); }
  U.rtT34 = W.t34(); at(U.rtT34, -12, 0, 10, .3); U.rtT34.userData.turret.rotation.y = .4; g.add(U.rtT34);
  return g; }
// build all sets (sections may call only the ones they need)
export const BUILDERS = { front41: front41Set, pocket: pocketSet, enclosure: enclosureSet, filtration: filtrationSet, interrog: interrogSet, office: officeSet, elbe: elbeSet, dpcamp: dpcampSet, court: courtSet, cell: cellSet, station: stationSet, village: villageSet, parade: paradeSet, reichstag: reichstagSet };
export function buildAll(names = Object.keys(BUILDERS)) { skies(); names.forEach(n => BUILDERS[n]()); }
