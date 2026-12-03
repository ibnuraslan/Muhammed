// ===================== POW 4: sorting, outcomes, the Gulag, Ponedelin's case (cues 77-100) =====================
import * as L from './lib3.js';
import * as P from './props.js';
import * as X from './lao.js';
import * as W from './pow.js';
import * as Z from './powsets.js';
import * as PM from './powmaps.js';
import { snowfall } from './engine.js';
import * as M from './maps.js';
const { THREE, cam, U, V3, at, mesh, lerp, clamp, ease, overlay, OV, pose, facing, SETS, fx, S } = L;
const { ct, wp, light } = Z;
export const RANGE = { from: 77, to: 100 };
export const SHOTS = {};
const SW = 1920, SH = 1080, PI = Math.PI;
const fade = (lt, d, a = .4) => clamp(lt / a) * (1 - clamp((lt - d + a) / a));
const toon = W.toon;
const FACE = { px: 0, nx: PI, pz: -PI / 2, nz: PI / 2 };  // ry so a person/chair faces +x, -x, +z, -z
// project a set-local point to screen pixels
const scr = (set, x, y, z) => { const v = wp(set, x, y, z).project(cam); return [(v.x + 1) / 2 * SW, (1 - v.y) / 2 * SH]; };

// ---------- local caption helpers: solid dark backing plates, titles 40-46 px, subtitles >= 30 px (readable at 720p) ----------
function tagS(c, s, x, y, size = 32, col = '#f2e8d2', a = 1, align = 'center') { if (a <= 0) return; size = Math.max(30, size); c.save(); c.font = `700 ${size}px Cinzel, serif`; const w = c.measureText(s).width, x0 = align === 'left' ? x : align === 'right' ? x - w : x - w / 2;
  c.globalAlpha = Math.min(1, a) * .94; c.fillStyle = '#0e0905'; c.beginPath(); c.roundRect(x0 - size * .55, y - size * 1.08, w + size * 1.1, size * 1.52, size * .3); c.fill(); c.restore(); M.label(c, s, x, y, size, col, a, align); }
const stampS = (c, s1, s2, a) => { tagS(c, s1, 70, 100, 42, '#f2e8d2', a, 'left'); if (s2) tagS(c, s2, 72, 162, 30, '#e8d8b4', a, 'left'); };
function lowerS(c, s1, s2, a) { if (a <= 0) return; c.save(); c.font = '700 46px Cinzel, serif'; const w1 = c.measureText(s1).width; c.font = '700 32px Cinzel, serif'; const w2 = s2 ? c.measureText(s2).width : 0; const w = Math.max(w1, w2);
  c.globalAlpha = Math.min(1, a) * .94; c.fillStyle = '#0e0905'; c.beginPath(); c.roundRect(62, SH - 206, w + 64, s2 ? 150 : 92, 14); c.fill(); c.globalAlpha = Math.min(1, a) * .6; c.strokeStyle = '#8a7050'; c.lineWidth = 2; c.stroke(); c.restore();
  M.label(c, s1, 92, SH - 146, 46, '#f2e8d2', a, 'left'); if (s2) M.label(c, s2, 94, SH - 88, 32, '#e8d8b4', a, 'left'); }
// hide the crude instanced crowd figures that would come near the camera (call after the crowd's update)
function crowdCut(cr, hide) { const pts = cr.userData.pts, Z0 = new THREE.Matrix4().makeScale(0, 0, 0); cr.children.forEach(im => { if (!im.isInstancedMesh) return; pts.forEach((p, i) => { if (hide(p)) im.setMatrixAt(i, Z0); }); im.instanceMatrix.needsUpdate = true; }); }
// thin the fog a set's mood brings in (frames were turning grey)
const thinFog = k => { if (S.fog && S.fog.density !== undefined) S.fog.density *= k; };

// ---------- cast management: every figure lives in HOLD unless a shot places it ----------
const HOLD = new THREE.Group(), ALL = [];
const mk = m => { ALL.push(m); HOLD.add(m); return m; };
const clear = () => ALL.forEach(m => { if (m.parent !== HOLD) HOLD.add(m); });
const put = (m, set, x, y, z, ry = 0) => { SETS[set].add(m); at(m, x, y, z, ry); return m; };
// item held in the right hand, kept upright
function holdItem(m, obj, side = 1) { const h = new THREE.Group(); h.position.set(.005, -.33, 0); h.add(obj); m.userData.rig.arms[side].el.add(h); m.userData.held = h; return h; }
function upright(m, side = 1) { const r = m.userData.rig, a = r.arms[side]; if (m.userData.held) m.userData.held.rotation.z = -(r.spine.rotation.z + a.sh.rotation.z + a.el.rotation.z); }
// a crate of bricks carried in front of the chest
function crate() { const g = new THREE.Group(); mesh(new THREE.BoxGeometry(.34, .2, .42), toon(0x6a4a2a), [0, 0, 0], [0, 0, 0], g); for (let i = 0; i < 4; i++) mesh(new THREE.BoxGeometry(.14, .07, .2), toon(0x9a4a32), [-.08 + (i % 2) * .16, .13, -.1 + Math.floor(i / 2) * .2], [0, 0, 0], g); return g; }
const carry = (m, t, walk) => { pose(m, t, { walk, speed: 5.5 }); const r = m.userData.rig; for (const a of r.arms) { a.sh.rotation.z = .55; a.el.rotation.z = 1.25; } r.arms[0].sh.rotation.x = .25; r.arms[1].sh.rotation.x = -.25; };
const handsBack = (m, t, o = {}) => { pose(m, t, o); const r = m.userData.rig; for (const a of r.arms) { a.sh.rotation.z = -.35; a.el.rotation.z = .5; } r.arms[0].sh.rotation.x = -.25; r.arms[1].sh.rotation.x = .25; r.head.rotation.z = -.25; };
const sitAt = (m, t, o = {}) => { pose(m, t, { sit: true, ...o }); };
const writeP = (m, t) => { sitAt(m, t, { write: true }); };
// typed memo paper (2D) at x,y with scale k
function memo(c, lt, x, y, k, lines, o = {}) { const a = clamp(lt / .4), s = ease(clamp(lt / .7)); c.save(); c.globalAlpha = a; c.translate(x + (1 - s) * 120, y); c.rotate(o.tilt ?? .03); c.scale(k, k);
  const w = o.w || 560, h = o.h || 720; c.shadowColor = 'rgba(0,0,0,.7)'; c.shadowBlur = 36; c.fillStyle = o.bg || '#ece2c8'; c.fillRect(-w / 2, -h / 2, w, h); c.shadowBlur = 0;
  c.fillStyle = '#2a2018'; c.textAlign = 'left'; let yy = -h / 2 + 80;
  lines.forEach(([s0, size, bold]) => { if (s0 === '~') { c.strokeStyle = 'rgba(60,48,36,.55)'; c.lineWidth = 5; c.beginPath(); c.moveTo(-w / 2 + 50, yy - 8); c.lineTo(w / 2 - 50 - (yy * 7 % 120), yy - 8); c.stroke(); yy += 34; return; } c.font = `${bold ? '700 ' : ''}${size}px DejaVu Sans Mono, monospace`; c.fillText(s0, -w / 2 + 50, yy); yy += size * 1.55; });
  c.restore(); }

export async function build() {
  Z.buildAll(['dpcamp', 'enclosure', 'elbe', 'filtration', 'village', 'reichstag', 'court', 'station', 'cell', 'interrog', 'front41', 'pocket', 'office']);
  // ---- local fixes to the shared sets (this section only) ----
  // tribunal chairs face the room (+x), office chairs face the table
  U.crtTrib.children.forEach(c => { if (c.isGroup && Math.abs(c.scale.y - 1.25) < .01) c.rotation.y = -PI / 2; });
  SETS.office.children.forEach(c => { if (c.isGroup && Math.abs(Math.abs(c.position.z) - 1.15) < .01 && c.children.length >= 6) c.rotation.y += PI; });
  // interrogation: interrogator on the open (+z) side of the desk, prisoner opposite, clear of the modesty panel
  at(U.intChairA, 0, 0, .85, FACE.nz); at(U.intChairB, 0, 0, -1.35, FACE.pz);
  U.offClutter = SETS.office.children.filter(c => (c.isGroup && c.position.y > .79 && c.position.y < .9 && Math.abs(c.position.x + 5.55) < .12) || (c.isMesh && Math.abs(c.position.x + 6.4) < .01 && Math.abs(c.position.z - .4) < .01)); U.offClutter.forEach(c => c.visible = false);
  U.intPortrait = SETS.interrog.children.find(c => c.isGroup && Math.abs(c.position.x + 3.42) < .01);
  Z.hide(U.encGuards);
  // ---- props ----
  // 77/78 US desk in the DP camp
  U.usDesk = P.desk(1.6, .8); at(U.usDesk, -3, 0, -8, PI); SETS.dpcamp.add(U.usDesk); U.usChair = P.chair(); at(U.usChair, -3, 0, -8.8, FACE.pz); SETS.dpcamp.add(U.usChair);
  { const pp = P.papers(4, 9); pp.position.set(-3.3, 0, -8.05); SETS.dpcamp.add(pp); const f = W.folder({ label: 'SOVIET NATIONALS' }); at(f, -2.65, .79, -8.05, .2); SETS.dpcamp.add(f);
    const ty = new THREE.Group(); ty.rotation.y = PI; mesh(new THREE.BoxGeometry(.46, .16, .36), toon(0x2a2a26), [0, .08, 0], [0, 0, 0], ty); mesh(new THREE.BoxGeometry(.4, .06, .1), toon(0x1a1a1a), [0, .2, -.12], [0, 0, 0], ty); L.plate(.22, .16, W.docTex(['']), ty, [0, .27, -.14], [-.3, 0, 0]); at(ty, -3.45, .79, -8.05, PI); SETS.dpcamp.add(ty); }
  // sorting table: three trays, a pile of files
  { const g = new THREE.Group(); const tb = P.longTable(3.2, 1.5); g.add(tb); U.trays = [-1, 0, 1].map(i => { const t = new THREE.Group(); mesh(new THREE.BoxGeometry(.7, .03, .5), toon(0x5a3a1e), [0, .015, 0], [0, 0, 0], t); for (const [x, z, w, d] of [[0, .24, .7, .03], [0, -.24, .7, .03], [.34, 0, .03, .5], [-.34, 0, .03, .5]]) mesh(new THREE.BoxGeometry(w, .1, d), toon(0x6a4422), [x, .05, z], [0, 0, 0], t); at(t, i * .95, .83, .32); g.add(t); return t; });
    for (let i = 0; i < 6; i++) { const f = W.folder({ label: false, col: [0xc8b088, 0xb8a078, 0xd0bc94][i % 3] }); at(f, (i % 2) * .03, .83 + i * .021, -.38, i * .07); g.add(f); }
    U.sortF = [...Array(9)].map((_, i) => { const f = W.folder({ label: 'ДЕЛО', col: [0xc8b088, 0xb8a078, 0xd0bc94][i % 3] }); g.add(f); return f; });
    at(g, -22, 0, -2); SETS.dpcamp.add(g); U.sortTable = g; }
  // 79 liberation: US flag and jeep at the open gate
  { const f = W.flagPole(7, W.usDraw); at(f, 64, 0, -7); SETS.enclosure.add(f); U.usFlag79 = f; U.encJeep = W.jeep(); at(U.encJeep, 72, 0, 9, -.5); SETS.enclosure.add(U.encJeep);
    U.encSnow = mesh(new THREE.PlaneGeometry(600, 600), toon(0xe4e8ee), [0, .06, 0], [-PI / 2, 0, 0], SETS.enclosure); U.encSnow.receiveShadow = true; U.encSnow.visible = false; }
  U.snow = fx(snowfall(5000, [60, 22, 60]));
  // 80 handover truck on the Soviet bank
  U.hoTruck = W.truck({ col: 0x4e5a36 }); at(U.hoTruck, 22, 0, -23.5, 0); SETS.elbe.add(U.hoTruck);
  // 81 filtration stamp + mark on a fresh folder in front of the officer
  U.filF = W.folder({ label: 'ДЕЛО №' }); at(U.filF, -.68, .825, .22, PI / 2); SETS.filtration.add(U.filF);
  U.filMark = L.plate(.16, .08, L.textTex([['ПРОВЕРЕН', 74, 100]], { w: 512, h: 160, bg: '#ece2c8', fg: '#b01a10' }), U.filF, [0, .022, .06], [-PI / 2, 0, 0]);
  // 83 ruined brick walls and a brick pile in the city ruins
  { const g = new THREE.Group(), br = toon(0x8a5a44), br2 = toon(0x7a4a38); [[-19, 42, 6, 5.5], [-13, 43.5, 4, 3.2], [-8.5, 42.5, 3, 4.6], [-22.5, 37, 1, 3.8]].forEach(([x, z, w, h], i) => { for (let k = 0; k < 5; k++) { const hh = h * (1 - k * .14) * (.85 + (k * 37 % 10) / 50); mesh(new THREE.BoxGeometry(w / 5, hh, .5), k % 2 ? br : br2, [x - w / 2 + (k + .5) * w / 5, hh / 2, z], [0, 0, 0], g); }
      mesh(new THREE.BoxGeometry(.7, 1.0, .1), toon(0x1e1a18), [x, h * .55, z + .26], [0, 0, 0], g); });
    for (let i = 0; i < 26; i++) { const s0 = .18 + (i * 13 % 7) / 30; mesh(new THREE.BoxGeometry(s0 * 1.6, s0 * .6, s0), toon([0x9a4a32, 0x8a5a44, 0x6a5a4a][i % 3]), [-12.7 + Math.sin(i * 2.3) * .55, s0 * .3 + (i > 14 ? .18 : 0), 32.2 + Math.cos(i * 1.7) * .45], [0, i, 0], g); }
    SETS.reichstag.add(g); }
  // 85 black van
  U.van = W.truck({ col: 0x2a302a }); at(U.van, 31, 0, -10.5, 0); SETS.filtration.add(U.van);
  // 87 two documents on the head desk in the office
  U.docA = L.plate(.5, .68, W.docTex(['НАПРАВЛЕНИЕ', 'в рабочий', 'батальон', '', '— — — —', '— — —'], { size: 42 }), SETS.office, [-6.36, .795, .08], [-PI / 2, 0, .04]);
  U.docB = L.plate(.5, .68, W.docTex(['ПРИГОВОР', 'военного', 'трибунала', '', 'ст. 58-1б', '— — —'], { size: 42, draw: x => { x.save(); x.translate(380, 600); x.rotate(-.2); x.strokeStyle = 'rgba(176,26,16,.8)'; x.lineWidth = 6; x.beginPath(); x.arc(0, 0, 70, 0, 7); x.stroke(); x.restore(); } }), SETS.office, [-5.64, .795, .08], [-PI / 2, 0, -.05]);
  // 90 spectators' benches are fine; 96 a thick case file on the long table
  { const g = new THREE.Group(); for (let i = 0; i < 7; i++) mesh(new THREE.BoxGeometry(.25, .035, .33), toon([0xc8b088, 0xb8a078][i % 2]), [0, .0175 + i * .036, 0], [0, (i % 3 - 1) * .04, 0], g); L.plate(.2, .07, W.TT(['ДЕЛО ПОНЕДЕЛИНА'], { w: 512, h: 160, size: 60, bg: '#efe6d0', fg: '#2a1a10' }), g, [0, .255, -.06], [-PI / 2, 0, 0]); at(g, .05, .83, 0); SETS.office.add(g); U.caseFile = g;
    const op = W.folder({ label: 'ПРОТОКОЛ' }); at(op, -.5, .83, .35, .3); SETS.office.add(op); const op2 = W.folder({ label: '1956' }); at(op2, .7, .83, -.35, -.2); SETS.office.add(op2); }
  // 94/98 field HQ in front41: map table with a painted 1941 map, field telephone
  { const g = new THREE.Group(); g.add(P.longTable(1.9, 1.2)); const map = L.textTex([['', 10, 10]], { w: 1024, h: 640, bg: '#d8cba4', border: false, draw: x => {
      x.fillStyle = '#c4b48a'; x.fillRect(0, 0, 1024, 640); x.strokeStyle = '#4a6a80'; x.lineWidth = 10; x.beginPath(); x.moveTo(980, 40); x.bezierCurveTo(820, 200, 900, 380, 760, 620); x.stroke(); x.lineWidth = 6; x.beginPath(); x.moveTo(60, 300); x.bezierCurveTo(300, 380, 500, 420, 760, 600); x.stroke();
      x.strokeStyle = 'rgba(60,50,40,.35)'; x.lineWidth = 2; for (let i = 0; i < 12; i++) { x.beginPath(); x.moveTo(0, i * 56); x.lineTo(1024, i * 56 + 20); x.stroke(); }
      x.fillStyle = '#2a1a10'; x.font = 'bold 34px DejaVu Serif'; x.fillText('Умань', 470, 300); x.beginPath(); x.arc(450, 290, 9, 0, 7); x.fill(); x.fillText('Киев', 720, 70); x.fillText('Днепр', 840, 330);
      x.strokeStyle = '#b01a10'; x.lineWidth = 9; x.beginPath(); x.ellipse(440, 300, 200, 130, -.2, 0, 7); x.stroke(); x.fillStyle = '#b01a10'; x.font = 'bold 40px DejaVu Serif'; x.fillText('12 А', 400, 380); x.fillText('6 А', 330, 250);
      x.strokeStyle = '#2a3a5a'; x.lineWidth = 12; for (const [a, b, c2, d2] of [[120, 80, 330, 190], [160, 560, 360, 420], [900, 560, 640, 420]]) { x.beginPath(); x.moveTo(a, b); x.lineTo(c2, d2); x.stroke(); } } });
    L.plate(1.6, 1.0, map, g, [0, .842, 0], [-PI / 2, 0, 0]); const ph = mesh(new THREE.BoxGeometry(.24, .14, .18), toon(0x3a3a2a), [-.75, .9, -.45], [0, 0, 0], g);
    at(g, 32, 0, -16); SETS.front41.add(g); U.hq = g; }
  // 100: officers' barrack in German captivity (local set)
  { const g = L.addSet('px4bar', 15000, 9000); const rm = P.room(6, 5, 3, { wall: 0x6a5a46, floor: 0x4a3a2a, panel: 0x3a2e22 }); g.add(rm);
    for (const z of [-1.4, 1.4]) { const b = new THREE.Group(); for (const y of [.45, 1.45]) { mesh(new THREE.BoxGeometry(1.9, .1, .8), toon(0x5a4630), [0, y, 0], [0, 0, 0], b); mesh(new THREE.BoxGeometry(1.8, .09, .72), toon(0x6a6656), [0, y + .09, 0], [0, 0, 0], b); } for (const [x, zz] of [[-.92, -.37], [.92, -.37], [-.92, .37], [.92, .37]]) mesh(new THREE.BoxGeometry(.07, 1.7, .07), toon(0x4a3826), [x, .85, zz], [0, 0, 0], b); at(b, -1.9, 0, z * 1.15, PI / 2); g.add(b); }
    U.barTable = P.longTable(1.2, .75); at(U.barTable, 1.1, 0, 0); g.add(U.barTable); U.barChair = P.chair(); at(U.barChair, 1.1, 0, .72, FACE.nz); g.add(U.barChair);
    mesh(new THREE.CylinderGeometry(.025, .03, .12, 10), toon(0xe8e0c8), [.7, .885, -.15], [0, 0, 0], g); mesh(new THREE.CylinderGeometry(.06, .07, .02, 12), toon(0x6a5a3a), [.7, .835, -.15], [0, 0, 0], g);
    U.flame = L.fire(4, .16); at(U.flame, .7, .97, -.15); g.add(U.flame);
    { const f = new THREE.Mesh(new THREE.ConeGeometry(.014, .05, 10), new THREE.MeshBasicMaterial({ color: 0xffc860 })); f.userData.noToon = true; f.position.set(0, .025, 0); U.flameC = new THREE.Group(); U.flameC.add(f); at(U.flameC, .7, .945, -.15); g.add(U.flameC); }
    U.diary = new THREE.Group(); mesh(new THREE.BoxGeometry(.2, .015, .28), toon(0x3a2a1a), [0, .007, 0], [0, 0, 0], U.diary); L.plate(.18, .26, L.textTex([['', 10, 10]], { w: 256, h: 360, bg: '#e8dcc0', border: false, draw: x => { x.strokeStyle = '#3a3048'; x.lineWidth = 3; for (let i = 0; i < 12; i++) { x.beginPath(); x.moveTo(20, 30 + i * 26); for (let k = 0; k < 10; k++) x.lineTo(30 + k * 21, 30 + i * 26 + Math.sin(k * 2.1 + i) * 4); x.stroke(); } } }), U.diary, [0, .016, 0], [-PI / 2, 0, 0]);
    at(U.diary, 1.1, .83, .12, 0); g.add(U.diary);
    const win = mesh(new THREE.PlaneGeometry(.9, .7), new THREE.MeshBasicMaterial({ color: 0x1e2a44 }), [1.0, 2.0, -2.44], [0, 0, 0], g); win.userData.noToon = true; for (let i = 0; i < 3; i++) mesh(new THREE.BoxGeometry(.04, .74, .04), toon(0x2a2018), [.7 + i * .3, 2.0, -2.42], [0, 0, 0], g);
    mesh(new THREE.BoxGeometry(.6, .5, .4), toon(0x4a3a2a), [2.4, .25, -2.0], [0, 0, 0], g); }
  SETS.px4bar.visible = false;

  // ---- cast ----
  // pow.js 'gaunt' swaps the textured face for a plain material (eyes vanish); build thin bodies here instead
  W.UNI.pow.gaunt = false; W.UNI.powBare.gaunt = false;
  const thin = m => { const r = m.userData.rig; r.spine.scale.set(.88, 1, .88); r.legs.forEach(l => l.hip.scale.set(.87, 1, .87)); return m; };
  const _sold = W.soldier, soldier = (k, o = {}) => { const g = o.gaunt || k === 'pow' || k === 'powBare', u = W.UNI[k], hk = o.hat ?? u.hat; const m = _sold(k, { ...o, gaunt: false, hat: 'none' });
    // headgear sits in its own group, lifted and tipped back so the eyes stay visible under caps, helmets and ushankas
    if (hk !== 'none') { const h = m.userData.rig.head, n0 = h.children.length; W.hat(h, hk, { col: o.hatC ?? u.col }); const G = new THREE.Group(); h.add(G); h.children.slice(n0).filter(c => c !== G).forEach(c => G.add(c));
      const low = hk === 'pilotka' || hk === 'feld' || hk === 'flatcap'; G.position.y = low ? -.03 : 0; G.rotation.z = low ? .1 : .25; m.userData.hatG = G; }
    return g ? thin(m) : m; };
  U.gi1 = mk(soldier('gi', { seed: 801, rifle: false, hat: 'none' })); U.gi2 = mk(soldier('gi', { seed: 802 })); U.gi3 = mk(soldier('gi', { seed: 803 }));
  U.pw = [...Array(8)].map((_, i) => mk(soldier(i % 3 ? 'pow' : 'powBare', { seed: 820 + i, rifle: false })));
  U.nk1 = mk(soldier('nkvd', { seed: 840, rifle: false })); U.nk2 = mk(soldier('nkvd', { seed: 841, rifle: true })); U.nk3 = mk(soldier('nkvd', { seed: 842, rifle: true }));
  U.sv = [...Array(8)].map((_, i) => mk(soldier('sov', { seed: 850 + i })));
  U.lab = [...Array(4)].map((_, i) => mk(soldier('sov', { seed: 870 + i, rifle: false }))); U.labBoss = mk(soldier('sovOff', { seed: 875, rifle: false }));
  U.lab.slice(0, 3).forEach(m => { const c = crate(); c.position.set(.36, .02, 0); m.userData.rig.spine.add(c); });
  U.ret = mk(soldier('pow', { seed: 880, rifle: false })); U.wife = mk(W.woman({ seed: 881, scarf: false })); U.kid = mk(W.peasant({ seed: 882, child: true }));
  { const b = mesh(new THREE.SphereGeometry(.16, 10, 8), toon(0x8a7a5a), [0, 0, 0], [0, 0, 0], new THREE.Group()); b.scale.set(1, .8, 1.2); holdItem(U.ret, b.parent, 0); b.position.set(0, -.12, 0); }
  U.zk = [...Array(7)].map((_, i) => mk(soldier('civ', { seed: 890 + i, rifle: false, hat: 'ushanka', hatC: 0x2e2e2c })));
  U.gc = [0, 1].map(i => mk(soldier('sovGC', { seed: 900 + i, rifle: true })));
  U.jd = [0, 1, 2].map(i => mk(soldier('sovOff', { seed: 910 + i, rifle: false }))); U.def = mk(soldier('powBare', { seed: 915, rifle: false }));
  U.spec = [mk(W.woman({ seed: 916, scarf: false })), mk(W.peasant({ seed: 917 })), mk(W.woman({ seed: 918, scarf: false })), mk(W.peasant({ seed: 919, hat: 'none' }))];
  U.cellMan = mk(soldier('powBare', { seed: 920, rifle: false }));
  // seated on the cot: the coat skirt would hang through the cot, so end it at the seat (it spreads over the mattress)
  U.cellMan.userData.rig.spine.children.forEach(c => { if (c.isMesh && c.geometry.type === 'LatheGeometry') { const a = c.geometry.attributes.position; for (let i = 0; i < a.count; i++) if (a.getY(i) < -.1) a.setY(i, -.1); a.needsUpdate = true; c.geometry.computeVertexNormals(); c.geometry.computeBoundingSphere(); } });
  U.P41 = mk(soldier('general', { seed: 930, rifle: false })); U.PG = mk(soldier('general', { seed: 930, rifle: false, hat: 'none', gaunt: true }));
  U.off = [931, 932].map(s => mk(soldier('sovOff', { seed: s, rifle: false })));
  U.inv = [mk(soldier('judge', { seed: 940, rifle: false })), mk(soldier('sovOff', { seed: 941, rifle: false, hat: 'none' }))];
  U.ger = mk(soldier('gerOff', { seed: 950, rifle: false }));
  // eyes sit deep in the sockets and vanish at film distance: bring them forward a little
  ALL.forEach(m => m.traverse(o => { const ey = o.userData && o.userData.eyes; if (!ey || o.userData.eyeFix) return; o.userData.eyeFix = 1; const S0 = ey[0].geometry.parameters.radius / .14;
    ey.forEach((e, k) => { e.position.x += .09 * S0; e.scale.setScalar(1.15); const l = o.userData.lids && o.userData.lids[k]; if (l) { l.position.x += .09 * S0; l.scale.setScalar(1.15); } }); }));
  U.nkStamp = W.stamp(); { const g = new THREE.Group(); U.nkStamp.position.set(0, -.19, 0); g.add(U.nkStamp); holdItem(U.nk1, g); }
}

// ======================= 77  US desk, March 1945 =======================
SHOTS[77] = (t, lt, d) => { clear(); Z.mood('dpcamp'); Z.animate('dpcamp', t);
  const o = put(U.gi1, 'dpcamp', -3, 0, -8.8, FACE.pz); writeP(o, t); o.userData.rig.head.rotation.z = -.3 + (lt > 3 ? ease(clamp((lt - 3) / .5)) * .3 : 0);
  const c2 = put(U.gi2, 'dpcamp', -3.95, 0, -9.25, facing([1, .3])); pose(c2, t, { look: -.2 });
  ct('dpcamp', lt, d, [-.5, 1.7, -5.2, -2.8, 1.05, -8.6], [-1.9, 1.4, -6.4, -3.0, 1.15, -8.7], [40, 32]);
  overlay(c => { stampS(c, 'WESTERN GERMANY', 'MARCH 1945', fade(lt, d)); memo(c, lt - 1.2, 1500, 560, .95, [['MEMORANDUM', 46, 1], ['', 10], ['SOVIET NATIONALS', 32, 1], ['IN ALLIED CUSTODY', 32, 1], ['', 14], ['~'], ['~'], ['~'], ['~'], ['', 10], ['~'], ['~'], ['~'], ['', 10], ['~'], ['~']], { h: 680 }); }); };

// ======================= 78  categories =======================
SHOTS[78] = (t, lt, d) => { clear(); Z.mood('dpcamp'); Z.animate('dpcamp', t);
  const T = U.sortTable.position; // world-local of the table in set coords
  U.sortF.forEach((f, i) => { const k = i % 3, t0 = .3 + i * .42, p = ease(clamp((lt - t0) / .55)); const a = V3(0, .83 + (8 - i) * .002, -.38), b = V3((k - 1) * .95 + ((i / 3 | 0) - 1) * .05, .86 + (i / 3 | 0) * .022, .32);
    f.position.set(lerp(a.x, b.x, p), lerp(a.y, b.y, p) + Math.sin(p * PI) * .25, lerp(a.z, b.z, p)); f.rotation.set(0, lerp(0, (k - 1) * .15, p), Math.sin(p * PI) * .3); f.visible = lt > t0 - .05; });
  ct('dpcamp', lt, d, [T.x, 3.3, T.z + .55, T.x, .8, T.z - .02], [T.x + .15, 2.85, T.z + .45, T.x + .05, .8, T.z - .02], [42, 42]);
  overlay(c => { const labs = ['CIVILIANS', 'FORMER POWs', 'GERMAN SERVICE'];
    U.trays.forEach((tr, i) => { const [x, y] = scr('dpcamp', T.x + (i - 1) * .95, .9, T.z + .32 + .2); tagS(c, labs[i], x, y + 10, 40, '#f2e8d2', clamp((lt - .2 - i * .25) / .4)); });
    tagS(c, 'SORTED BY CATEGORY', SW / 2, 110, 44, '#f2c050', fade(lt, d)); }); };

// ======================= 79  liberated POW camp: men designated for return =======================
SHOTS[79] = (t, lt, d) => { clear(); Z.mood('enclosure', { sky: 'spring', sun: 2.0 }); Z.animate('enclosure', t); thinFog(.35); U.encCrowd.visible = true; U.encCrowd.userData.update && U.encCrowd.userData.update(t); crowdCut(U.encCrowd, p => p.x > 12); U.encSnow.visible = false; U.usFlag79.visible = true; U.encJeep.visible = true;
  U.encTowers.forEach(x => { if (x.userData.beam) x.userData.beam.visible = false; });
  U.pw.slice(0, 6).forEach((m, i) => { const x = 57.5 + lt * 1.05 + i * 1.8 - (i % 2) * .5, z = [-.8, .9, -1.4, .3, 1.5, -.4][i]; put(m, 'enclosure', x, 0, z, facing([1, -z * .02])); pose(m, t + i, { walk: true, speed: 5.2, nod: -.15 }); });
  put(U.gi2, 'enclosure', 62.5, 0, -5.2, facing([0, 1])); pose(U.gi2, t, { look: -.3 }); put(U.gi3, 'enclosure', 62.5, 0, 5.4, facing([0, -1])); pose(U.gi3, t, { look: .3 });
  ct('enclosure', lt, d, [96, 16, 22, 58, 1, 0], [80, 3.2, 7.5, 60, 1.6, -.5], [38, 34]);
  overlay(c => { stampS(c, 'GERMANY · SPRING 1945', 'CAMP LIBERATED BY US TROOPS', fade(lt, d)); }); };

// ======================= 80  the handover =======================
SHOTS[80] = (t, lt, d) => { clear(); Z.mood('elbe', { sky: 'grey', sun: 1.4 }); Z.animate('elbe', t);
  const wk = lt < 4.2; [27.2, 28.5, 29.7, 31.1, 32.4].forEach((x, i) => { const m = put(U.pw[i], 'elbe', x, 0, -21.4 - (i % 2) * .5 - Math.min(lt, 4.2) * .55, FACE.nz); pose(m, t + i * .4, { walk: wk, speed: 4.6, look: (i - 2) * .05, nod: -.08 }); });
  const so = put(U.off[0], 'elbe', 30.4, 0, -27.6, FACE.pz); pose(so, t, { armR: .9, elR: .8 });
  put(U.nk2, 'elbe', 29.0, 0, -27.9, FACE.pz); pose(U.nk2, t, { port: true }); put(U.nk3, 'elbe', 32.0, 0, -28.2, FACE.pz); pose(U.nk3, t, { port: true });
  const us = put(U.gi1, 'elbe', 27.0, 0, -26.4, facing([1, -.4])); pose(us, t, { armR: .7 + Math.sin(lt * 1.5) * .05, elR: .7 });
  ct('elbe', lt, d, [34.4, 1.75, -32.0, 29.4, 1.35, -23.0], [33.5, 1.62, -30.9, 29.6, 1.35, -23.2], [38, 32]);
  overlay(c => stampS(c, 'THE HANDOVER', 'MAY 1945', fade(lt, d))); };

// ======================= 81  after screening: the stamp =======================
SHOTS[81] = (t, lt, d) => { clear(); Z.mood('filtration'); U.filCrowd.visible = U.filQueue.visible = true; Z.animate('filtration', t);
  const o = put(U.nk1, 'filtration', -1.3, 0, 0, FACE.px); sitAt(o, t); const r = o.userData.rig, k = lt < .9 ? 0 : lt < 1.15 ? ease((lt - .9) / .25) : lt < 1.6 ? 1 : 1 - ease(clamp((lt - 1.6) / .4));
  r.arms[1].sh.rotation.z = lerp(1.72, 1.47, k); r.arms[1].el.rotation.z = .28; r.arms[1].sh.rotation.x = -.05; r.head.rotation.z = -.35; r.arms[0].sh.rotation.z = .9; r.arms[0].el.rotation.z = 1.1; upright(o);
  U.filMark.visible = lt > 1.15;
  const m = put(U.pw[6], 'filtration', 1.7, 0, .1, FACE.nx); pose(m, t, { nod: -.1 });
  ct('filtration', lt, d, [-.2, 1.45, 2.4, -.7, .9, .05], [.1, 1.3, 2.0, -.7, .9, .05], [34, 30]);
  overlay(c => tagS(c, 'AFTER SCREENING', SW / 2, 120, 46, '#f2c050', fade(lt, d))); };

// ======================= 82  back in uniform =======================
SHOTS[82] = (t, lt, d) => { clear(); Z.mood('village'); Z.animate('village', t);
  U.sv.forEach((m, i) => { const x = -14 + lt * 1.3 + (i >> 1) * 1.5, z = (i % 2) ? 1.0 : -.2; put(m, 'village', x, 0, z, FACE.px); pose(m, t * 1.0, { walk: true, speed: 6.5 }); });
  const cx = -11 + lt * 1.3; ct('village', lt, d, [cx - 4, 1.7, 5.6, cx - 1, 1.3, 0], [cx - 1.5, 1.6, 5.4, cx + .6, 1.3, 0], [38, 36]);
  overlay(c => tagS(c, 'BACK INTO MILITARY SERVICE', SW / 2, SH - 80, 36, '#f2e8d2', fade(lt, d))); };

// ======================= 83  labour formations =======================
SHOTS[83] = (t, lt, d) => { clear(); Z.mood('reichstag', { sky: 'grey', fog: [0x9a9088, .002] }); Z.animate('reichstag', t);
  U.lab.slice(0, 3).forEach((m, i) => { const z = 37 + i * 1.8 - lt * .9 * (i % 2 ? 1 : 1.1), x = -15.8 + i * 1.2; put(m, 'reichstag', x, 0, z, FACE.nz); carry(m, t + i, true); });
  const st = put(U.lab[3], 'reichstag', -13.9, 0, 31.0, facing([1, 1])); X.act(st, t, 'crouch'); pose(U.labBoss, t, {}); put(U.labBoss, 'reichstag', -10.5, 0, 33.6, facing([-1, .4]));
  ct('reichstag', lt, d, [-9.2, 1.7, 29.0, -14.5, 1.3, 36], [-10.0, 1.6, 29.6, -14.8, 1.3, 36.5], [42, 40]);
  overlay(c => tagS(c, 'LABOUR FORMATIONS', SW / 2, SH - 80, 36, '#f2e8d2', fade(lt, d))); };

// ======================= 84  home =======================
SHOTS[84] = (t, lt, d) => { clear(); Z.mood('village', { sky: 'dusk', sun: 1.6 }); Z.animate('village', t);
  const pm = ease(clamp(lt / 1.9)), pw = ease(clamp((lt - .2) / 1.7));
  const m = put(U.ret, 'village', lerp(-5.4, -8.2, pm), 0, -4.3, FACE.nx); pose(m, t, { walk: pm < 1, speed: 5 }); if (pm >= 1) { const r = m.userData.rig; for (const a of r.arms) { a.sh.rotation.z = 1.05; a.el.rotation.z = .7; } r.arms[0].sh.rotation.x = .35; r.arms[1].sh.rotation.x = -.35; }
  const w = put(U.wife, 'village', lerp(-11.4, -8.85, pw), 0, -4.3, FACE.px); pose(w, t, { walk: pw < 1, speed: 6.5 }); if (pw >= 1) { const r = w.userData.rig; for (const a of r.arms) { a.sh.rotation.z = 1.0; a.el.rotation.z = .8; } r.arms[0].sh.rotation.x = .35; r.arms[1].sh.rotation.x = -.35; }
  put(U.kid, 'village', lerp(-12.2, -9.6, ease(clamp((lt - .5) / 1.8))), 0, -5.0, FACE.px); pose(U.kid, t, { walk: lt < 2.3, speed: 7 });
  ct('village', lt, d, [-8.0, 1.45, .4, -8.6, 1.3, -4.4], [-8.4, 1.4, -.6, -8.6, 1.35, -4.4], [40, 34]);
  overlay(c => tagS(c, 'RETURN TO CIVILIAN LIFE', SW / 2, SH - 80, 36, '#f2e8d2', fade(lt, d))); };

// ======================= 85  arrest =======================
SHOTS[85] = (t, lt, d) => { clear(); Z.mood('filtration', { sky: 'night', hemi: .8, sun: .5 }); U.filCrowd.visible = U.filQueue.visible = true; Z.animate('filtration', t);
  light(0, 'filtration', 27, 3.2, -14, 6, 0xffd890, 18); light(1, 'filtration', 18, 4, -6, 3, 0xc8d8ff, 20);
  const x = 20 + lt * 1.0; const pr = put(U.pw[7], 'filtration', x, 0, -9.9, FACE.px); handsBack(pr, t, { walk: true, speed: 5 });
  put(U.nk2, 'filtration', x - 1.3, 0, -9.7, FACE.px); pose(U.nk2, t, { walk: true, speed: 5, port: true }); put(U.nk3, 'filtration', x + 1.0, 0, -11.2, FACE.px); pose(U.nk3, t, { walk: true, speed: 5, port: true });
  light(2, 'filtration', x + 1, 2.5, -7.5, 2.5, 0xffe0b0, 9);
  ct('filtration', lt, d, [21.5, 1.45, -5.2, 21, 1.3, -10], [24.5, 1.4, -5.6, 25.5, 1.35, -10.4], [36, 36]);
  overlay(c => tagS(c, 'ARREST · PROSECUTION · PRISON · EXECUTION', SW / 2, SH - 80, 32, '#f2e8d2', fade(lt, d))); };

// ======================= 86  outcome chart =======================
SHOTS[86] = (t, lt, d) => { clear(); Z.mood('filtration'); thinFog(.3); Z.animate('filtration', t); U.filCrowd.visible = U.filQueue.visible = false; ct('filtration', lt, d, [24, 6, 22, 0, 1, -6], [20, 5, 20, 0, 1, -6], [40, 40]);
  overlay(c => { PM.outcomeChart(c, lt, d, {}); const a = clamp((lt - 2.9) / .4); if (a > 0) { c.save(); c.globalAlpha = a; c.fillStyle = 'rgba(120,24,16,.9)'; c.beginPath(); c.roundRect(SW / 2 - 470, SH - 150, 940, 82, 14); c.fill(); c.restore(); tagS(c, 'SCREENING WAS NOT A CONVICTION', SW / 2, SH - 92, 40, '#f2e8d2', a); } }); };

// ======================= 87  labour assignment ≠ Gulag sentence =======================
SHOTS[87] = (t, lt, d) => { clear(); Z.mood('office'); light(0, 'office', -6.6, 1.4, -.4, 3, 0xffd890, 10); light(1, 'office', -6, 3.4, .8, 4, 0xfff0d8, 12);
  ct('office', lt, d, [-6.0, 1.75, 1.05, -6.0, .79, .02], [-6.0, 1.55, .85, -6.0, .79, .05], [42, 42]);
  overlay(c => { const [ax, ay] = scr('office', -6.36, .8, .5), [bx, by] = scr('office', -5.64, .8, .5);
    tagS(c, 'LABOUR ASSIGNMENT', ax, Math.min(SH - 60, ay + 70), 34, '#f2e8d2', clamp((lt - .4) / .4)); tagS(c, 'GULAG SENTENCE', bx, Math.min(SH - 60, by + 70), 34, '#f2e8d2', clamp((lt - 1.4) / .4));
    const a = clamp((lt - 2.2) / .3); if (a > 0) { c.save(); c.globalAlpha = a; c.fillStyle = 'rgba(16,10,6,.7)'; c.beginPath(); c.arc(SW / 2, SH / 2, 70, 0, 7); c.fill(); c.font = '700 110px Cinzel, serif'; c.fillStyle = '#f2c050'; c.textAlign = 'center'; c.fillText('≠', SW / 2, SH / 2 + 38); c.restore(); }
    tagS(c, 'NOT THE SAME', SW / 2, 110, 44, '#f2c050', clamp((lt - 2.4) / .4) * fade(lt, d)); }); };

// ======================= 88  the myth =======================
SHOTS[88] = (t, lt, d) => { clear(); OV.noGL = true;
  overlay(c => { const z = 1 + lt * .035; c.save(); c.translate(SW / 2 + (lt - d / 2) * 14, SH / 2); c.scale(z, z); c.translate(-SW / 2, -SH / 2);
    const g = c.createRadialGradient(SW / 2, SH / 2, 100, SW / 2, SH / 2, 1100); g.addColorStop(0, '#3a2c20'); g.addColorStop(1, '#0e0a08'); c.fillStyle = g; c.fillRect(0, 0, SW, SH);
    const a = clamp(lt / .4); tagS(c, 'THE MYTH', SW / 2, 230, 40, '#d8c8a8', a);
    c.globalAlpha = a; c.font = '700 74px Cinzel, serif'; c.textAlign = 'center'; c.fillStyle = '#f2e8d2'; c.fillText('“STALIN SENT EVERY', SW / 2, 400); c.fillText('RETURNING PRISONER', SW / 2, 500); c.fillText('TO THE GULAG”', SW / 2, 600); c.globalAlpha = 1;
    const k = clamp((lt - 2.3) / .18); if (k > 0) { const sc = lerp(2.4, 1, k); c.save(); c.translate(SW / 2, 820); c.rotate(-.1); c.scale(sc, sc); c.globalAlpha = k * .92; c.strokeStyle = '#c81e12'; c.lineWidth = 14; c.strokeRect(-300, -95, 600, 190); c.fillStyle = 'rgba(200,30,18,.18)'; c.fillRect(-300, -95, 600, 190); c.fillStyle = '#d8241a'; c.font = '900 150px Cinzel, serif'; c.textAlign = 'center'; c.fillText('FALSE', 0, 55); c.restore(); }
    c.restore(); }); };

// ======================= 89  the Gulag was real =======================
SHOTS[89] = (t, lt, d) => { clear(); Z.mood('enclosure', { sky: 'winter', fog: [0xc8ccd2, .006], sun: 1.0 }); Z.animate('enclosure', t); U.encCrowd.visible = false; U.encSnow.visible = true; U.usFlag79.visible = false; U.encJeep.visible = false;
  U.snow.visible = true; U.snow.userData.update(t); U.snow.position.copy(wp('enclosure', 68 - t * .6, 0, 0));
  U.zk.forEach((m, i) => { const z = -9 + lt * 1.0 + i * 1.5; put(m, 'enclosure', 69 + (i % 2) * .6, 0, z, FACE.pz); handsBack(m, t + i, { walk: true, speed: 5.2 }); });
  put(U.gc[0], 'enclosure', 71.3, 0, -11 + lt * 1.0 + 4, FACE.pz); pose(U.gc[0], t, { walk: true, speed: 5.2, port: true }); put(U.gc[1], 'enclosure', 67.2, 0, -11 + lt * 1.0 + 9.5, FACE.pz); pose(U.gc[1], t + 3, { walk: true, speed: 5.2, port: true });
  ct('enclosure', lt, d, [65, 1.3, 9.5, 69.5, 1.5, -2], [65.5, 1.5, 10.5, 69.5, 1.6, 0], [40, 36]);
  overlay(c => stampS(c, 'THE GULAG', '', fade(lt, d))); };

// ======================= 90  interrogation and trial =======================
SHOTS[90] = (t, lt, d) => { clear(); Z.mood('court'); light(0, 'court', -6, 4, 0, 10, 0xfff0d8, 22); light(1, 'court', 4, 4, -2, 7, 0xfff0d8, 18); light(2, 'court', 8, 3.5, 3, 4, 0xffe8c8, 12);
  U.crtBanner.visible = false; U.jd.forEach((m, i) => { put(m, 'court', -7.55, .4, (i - 1) * 1.8, FACE.px); pose(m, t + i, { look: (1 - i) * .08 }); }); U.jd[1].userData.rig.arms[1].sh.rotation.z = .6;
  const df = put(U.def, 'court', 3.25, .2, -4, FACE.nx); pose(df, t, { nod: -.2 });
  put(U.nk2, 'court', 1.4, 0, -2.6, facing([-1, -.3])); pose(U.nk2, t, { port: true });
  [[7.05, -1.2], [7.05, 1.6], [8.65, -.4], [8.65, 2.4]].forEach(([x, z], i) => { const m = put(U.spec[i], 'court', x, 0, z, FACE.nx); sitAt(m, t + i); if (U.spec[i].userData.sk) X.act(m, t, 'lap'); });
  ct('court', lt, d, [6.4, 2.6, -2.5, -7.4, 1.6, -2.3], [5.5, 2.4, -3.3, -7.4, 1.7, -2.7], [38, 28]);
  overlay(c => stampS(c, 'MILITARY TRIBUNAL', '', fade(lt, d))); };

// ======================= 91  thousands convicted =======================
SHOTS[91] = (t, lt, d) => { clear(); Z.mood('station', { sky: 'dusk', sun: 1.3 }); Z.animate('station', t); U.stCrowd.visible = false;
  U.zk.forEach((m, i) => { const x = -8 - lt * 1.0 - i * 1.4; put(m, 'station', x, .9, 5.6 + (i % 2) * .5, FACE.nx); handsBack(m, t + i, { walk: true, speed: 5 }); });
  put(U.nk2, 'station', -6.5 - lt * 1.0, .9, 7.0, FACE.nx); pose(U.nk2, t, { walk: true, speed: 5, port: true });
  ct('station', lt, d, [-21.5, 2.55, 8.6, -10, 1.75, 4.6], [-24, 2.4, 8.4, -13, 1.75, 4.6], [42, 40]);
  overlay(c => { tagS(c, 'THOUSANDS CONVICTED', SW / 2, 120, 52, '#f2c050', fade(lt, d)); tagS(c, 'COLLABORATION · TREASON', SW / 2, 190, 32, '#f2e8d2', fade(lt, d)); }); };

// ======================= 92  the machinery =======================
SHOTS[92] = (t, lt, d) => { clear(); Z.mood('cell'); light(0, 'cell', .3, 2.4, -1.4, 4.5, 0xc8d8f0, 6); light(1, 'cell', 0, 2.9, 4, 3, 0xffe0a0, 8); light(2, 'cell', 0, 1.6, 1.4, 2.5, 0xffe0b0, 4);
  const m = put(U.cellMan, 'cell', -.78, .08, -.2, FACE.px); sitAt(m, t, { lean: -.4 }); const r = m.userData.rig; for (const a of r.arms) { a.sh.rotation.z = .35; a.el.rotation.z = 1.5; } r.arms[0].sh.rotation.x = .15; r.arms[1].sh.rotation.x = -.15; r.head.rotation.z = -.45;
  ct('cell', lt, d, [.85, 1.45, 2.75, -.6, .9, -.2], [1.4, 1.6, 4.4, -.5, .95, -.3], [36, 36]); };

// ======================= 93  Ponedelin: the case =======================
SHOTS[93] = (t, lt, d) => { clear(); Z.mood('interrog'); light(0, 'interrog', -.55, 1.3, -.25, 3, 0xffd890, 8); light(1, 'interrog', .3, 2.1, 0, 2, 0xfff0c8, 10); if (U.intPortrait) U.intPortrait.visible = true;
  const p = put(U.PG, 'interrog', 0, 0, -1.35, FACE.pz); sitAt(p, t); p.userData.rig.head.rotation.z = -.08;
  const i = put(U.nk1, 'interrog', 0, 0, .85, FACE.nz); writeP(i, t); if (U.nk1.userData.held) U.nk1.userData.held.visible = false;
  light(2, 'interrog', .2, 1.6, -.4, 2.5, 0xffe0b0, 4);
  ct('interrog', lt, d, [1.45, 1.6, 1.7, -.05, 1.3, -1.3], [1.05, 1.5, 1.05, -.05, 1.38, -1.35], [30, 22]);
  overlay(c => lowerS(c, 'PAVEL PONEDELIN', 'MAJOR GENERAL · RETURNED FROM CAPTIVITY 1945', fade(lt, d))); };

// ======================= 94  Ponedelin, 1941 =======================
SHOTS[94] = (t, lt, d) => { clear(); Z.mood('front41'); Z.animate('front41', t);
  const g = put(U.P41, 'front41', 32, 0, -16.95, FACE.pz); pose(g, t, { armR: 1.05, elR: .35, nod: -.3 });
  put(U.off[0], 'front41', 33.3, 0, -16.2, facing([-1, 0])); pose(U.off[0], t, { nod: -.25 }); put(U.off[1], 'front41', 31.0, 0, -15.0, facing([.5, -1])); pose(U.off[1], t + 2, { nod: -.2 });
  ct('front41', lt, d, [35.5, 1.7, -12.5, 32, 1.3, -16.3], [34.2, 1.6, -11.9, 31.9, 1.35, -16.4], [36, 32]);
  overlay(c => { stampS(c, 'UKRAINE · SUMMER 1941', '', fade(lt, d)); lowerS(c, 'PAVEL PONEDELIN', 'COMMANDER, SOVIET 12TH ARMY', fade(lt, d)); }); };

// ======================= 95  Uman and Order 270 =======================
SHOTS[95] = (t, lt, d) => { clear(); OV.noGL = true;
  overlay(c => { PM.pocketZoom(c, lt, 3.4, 'uman'); if (lt > 3.2) PM.orderDoc(c, lt - 3.2, { quote: ['«…генерал-майор Понеделин…', '…сдался в плен…»', '“…surrendered to the enemy…”'] }); }); };

// ======================= 96  1956 review =======================
SHOTS[96] = (t, lt, d) => { clear(); Z.mood('office'); light(0, 'office', -6.6, 1.4, -.4, 3, 0xffd890, 10); light(1, 'office', 0, 3.6, 0, 6, 0xfff0d8, 20);
  const a = put(U.inv[0], 'office', -.6, 0, 1.15, FACE.nz); sitAt(a, t, { write: true }); const b = put(U.inv[1], 'office', .7, 0, -1.15, FACE.pz); sitAt(b, t); b.userData.rig.head.rotation.z = -.45; const rb = b.userData.rig; rb.arms[0].sh.rotation.z = .7; rb.arms[0].el.rotation.z = 1.2; rb.arms[1].sh.rotation.z = .7; rb.arms[1].el.rotation.z = 1.2;
  ct('office', lt, d, [4.3, 2.1, 3.3, .2, 1.0, 0], [2.3, 1.6, 2.0, -.1, 1.05, 0], [36, 32]);
  overlay(c => stampS(c, 'MOSCOW · 1956', 'THE CASE REVIEWED', fade(lt, d))); };

// question card helper
const qcard = (c, lt, d, n, q) => { const a = fade(lt, d, .3); tagS(c, 'QUESTION ' + n, SW / 2, 110, 30, '#d8c8a8', a); tagS(c, q, SW / 2, 185, 54, '#f2c050', a); };
// ======================= 97  deliberate surrender? =======================
SHOTS[97] = (t, lt, d) => { clear(); Z.mood('pocket'); Z.animate('pocket', t);
  const g = put(U.P41, 'pocket', -8, 0, 2.6, facing([.3, 1])); pose(g, t, { nod: -.15, look: .1 });
  ct('pocket', lt, d, [-5.5, 1.5, 7.6, -8, 1.5, 2.6], [-6.2, 1.55, 6.4, -8, 1.55, 2.6], [36, 32]);
  overlay(c => qcard(c, lt, d, 1, 'DID HE SURRENDER DELIBERATELY?')); };
// ======================= 98  treacherous decisions? =======================
SHOTS[98] = (t, lt, d) => { clear(); Z.mood('front41'); Z.animate('front41', t);
  const g = put(U.P41, 'front41', 32, 0, -16.95, FACE.pz); pose(g, t, { armR: 1.15 + Math.sin(lt * 1.2) * .06, elR: .3, nod: -.4 });
  ct('front41', lt, d, [33.3, 2.05, -13.3, 32, 1.2, -16.5], [31.5, 1.95, -13.5, 32, 1.25, -16.5], [44, 40]);
  overlay(c => qcard(c, lt, d, 2, 'WERE HIS DECISIONS TREACHEROUS?')); };
// ======================= 99  information to the Germans? =======================
SHOTS[99] = (t, lt, d) => { clear(); Z.mood('interrog'); light(0, 'interrog', -.55, 1.3, -.25, 2, 0xc8d8ff, 8); light(1, 'interrog', 1.4, 2.4, -1.0, 2.2, 0xd8e0ff, 10); if (U.intPortrait) U.intPortrait.visible = false;
  const p = put(U.P41, 'interrog', 0, 0, -1.35, FACE.pz); sitAt(p, t); p.userData.rig.head.rotation.z = -.15;
  const gr = put(U.ger, 'interrog', 1.25, 0, .3, facing([-1, -1])); pose(gr, t, { armL: .3 });
  ct('interrog', lt, d, [-2.2, 1.05, .2, .2, 1.3, -.8], [-2.0, 1.1, -.2, .3, 1.35, -.8], [38, 34]);
  overlay(c => qcard(c, lt, d, 3, 'DID HE GIVE THE GERMANS INFORMATION?')); };

// ======================= 100  the diary =======================
SHOTS[100] = (t, lt, d) => { clear(); L.show('px4bar'); L.look('night', null, .32, 0, 0xffffff, [-40, 60, 30], [15000, 0, 9000]); S.background = new THREE.Color(0x0a0806); S.fog = null;
  light(0, 'px4bar', .7, 1.2, -.15, 3.2 + Math.sin(t * 9) * .25, 0xffb060, 7); light(1, 'px4bar', -1, 2.6, 1.5, .8, 0x8090b0, 8); U.flame.visible = false; U.flameC.scale.set(1 + Math.sin(t * 11) * .08, 1 + Math.sin(t * 7.3) * .12, 1);
  const p = put(U.PG, 'px4bar', 1.1, 0, .72, FACE.nz); writeP(p, t);
  ct('px4bar', lt, d, [2.7, 1.75, -1.75, .95, 1.0, .4], [1.65, 1.38, -.72, 1.15, 1.12, .55], [40, 30]);
  overlay(c => { const a = clamp((lt - 3.6) / .5); if (a > 0) { memo(c, lt - 3.6, 400, 480, .78, [['ДНЕВНИК', 34, 1], ['', 10], ['~'], ['~'], ['~'], ['~'], ['~'], ['', 10], ['~'], ['~'], ['~'], ['~'], ['', 10], ['~'], ['~'], ['~']], { h: 660, bg: '#e6d8b8', tilt: -.04 }); }
    tagS(c, 'DIARY KEPT IN CAPTIVITY', SW / 2, SH - 150, 36, '#f2e8d2', clamp((lt - 1) / .4) * fade(lt, d)); tagS(c, 'CITED AGAINST HIM: CRITICISM OF SOVIET POLICY AND LEADERSHIP', SW / 2, SH - 85, 28, '#e0cfa8', clamp((lt - 4.5) / .4) * fade(lt, d)); }); };
