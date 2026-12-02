// ===================== nap.js: Napoleonic characters, horses and props =====================
import * as L from './lib3.js';
import { buildFace } from './face.js';
const { THREE, mesh, mat, rng, lerp, clamp, GRAD } = L;
const V3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
export const toon = (c, o = {}) => new THREE.MeshToonMaterial({ color: c, gradientMap: GRAD, ...o });
export const TT = (lines, o = {}) => { const sz = o.size || 64, h = o.h || 256; return L.textTex(lines.map((s, i) => [s, sz, h / 2 + (i - (lines.length - 1) / 2) * sz * 1.15 + sz * .35, o.font]), o); };
// ---------- flags ----------
export const TRI = ['#1e3a8a', '#f2f0ea', '#c8241c'];
export function fleur(x, cx, cy, s, col = '#c8a040') { x.save(); x.translate(cx, cy); x.scale(s, s); x.fillStyle = col; x.beginPath(); x.moveTo(0, -10); x.bezierCurveTo(4, -6, 4, -1, 0, 3); x.bezierCurveTo(-4, -1, -4, -6, 0, -10); x.fill();
  for (const sd of [-1, 1]) { x.beginPath(); x.moveTo(sd * 1, 2); x.bezierCurveTo(sd * 8, -6, sd * 12, 2, sd * 6, 6); x.bezierCurveTo(sd * 6, 3, sd * 4, 3, sd * 1, 4); x.fill(); } x.fillRect(-6, 3, 12, 2.4); x.beginPath(); x.moveTo(-2, 5); x.lineTo(2, 5); x.lineTo(0, 10); x.fill(); x.restore(); }
export const bourbonDraw = x => { x.fillStyle = '#f4f2ea'; x.fillRect(0, 0, 128, 80); [[34, 24], [64, 40], [94, 24], [34, 58], [94, 58]].forEach(([a, b]) => fleur(x, a, b, 1.2)); };
export const unionDraw = x => { x.fillStyle = '#1e2f6a'; x.fillRect(0, 0, 128, 80); x.strokeStyle = '#f2f0ea'; x.lineWidth = 16; x.beginPath(); x.moveTo(0, 0); x.lineTo(128, 80); x.moveTo(128, 0); x.lineTo(0, 80); x.stroke(); x.strokeStyle = '#c8241c'; x.lineWidth = 5; x.stroke();
  x.fillStyle = '#f2f0ea'; x.fillRect(52, 0, 24, 80); x.fillRect(0, 28, 128, 24); x.fillStyle = '#c8241c'; x.fillRect(56, 0, 16, 80); x.fillRect(0, 32, 128, 16); };
export const prussiaDraw = x => { x.fillStyle = '#f2f0ea'; x.fillRect(0, 0, 128, 80); x.fillStyle = '#141414'; x.fillRect(0, 0, 128, 14); x.fillRect(0, 66, 128, 14); x.beginPath(); x.arc(64, 40, 14, 0, 7); x.fill(); };
export const spainDraw = x => { x.fillStyle = '#f4f2ea'; x.fillRect(0, 0, 128, 80); x.strokeStyle = '#b01a14'; x.lineWidth = 9; x.beginPath(); x.moveTo(30, 12); x.lineTo(98, 68); x.moveTo(98, 12); x.lineTo(30, 68); x.stroke(); };
export function triFlag(w = 1.5, h = 1.0) { return L.flag(w, h, TRI, { vertical: true }); }
export function bourbonFlag(w = 1.5, h = 1.0) { return L.flag(w, h, ['#f4f2ea'], { draw: bourbonDraw }); }
// pole with flag whose top edge sits at the pole top; ornament on the finial
export function pole(h, f, o = {}) { const g = new THREE.Group(); mesh(new THREE.CylinderGeometry(.035, .045, h, 10), mat(o.col ?? 0x3a2a1e, .8), [0, h / 2, 0], [0, 0, 0], g);
  if (o.eagle) g.add(eagleTop(.32, h)); else mesh(new THREE.SphereGeometry(.07, 10, 8), mat(0xc9a24d, .3, .9), [0, h + .04, 0], [0, 0, 0], g);
  if (f) { g.add(f); f.position.set(.035, h - .02, 0); g.userData.flag = f; } return g; }
export function eagleTop(s = .3, y = 0) { const g = new THREE.Group(), gold = mat(0xd8b04a, .3, .9); mesh(new THREE.BoxGeometry(s * .5, s * .12, s * .5), gold, [0, s * .06, 0], [0, 0, 0], g);
  const b = mesh(new THREE.SphereGeometry(s * .22, 10, 8), gold, [0, s * .4, 0], [0, 0, 0], g); b.scale.set(1, 1.3, .8); mesh(new THREE.SphereGeometry(s * .12, 8, 6), gold, [s * .1, s * .72, 0], [0, 0, 0], g);
  for (const sd of [-1, 1]) { const w = mesh(new THREE.BoxGeometry(s * .1, s * .55, s * .45), gold, [0, s * .6, sd * s * .3], [sd * .5, 0, 0], g); } g.position.y = y; return g; }
// ---------- uniforms ----------
export const KIT = {
  line: { coat: 0x22386e, lapel: 0xeeeae0, collar: 0xb8241c, cuff: 0xb8241c, legs: 0xe6e2d6, gaiter: 0x141210, hat: 'shako', pom: 0xc8241c, belts: 0xf0ece4, epa: 0xc8241c, pack: true, tails: true },
  fusilier: { coat: 0x22386e, lapel: 0xeeeae0, collar: 0xb8241c, cuff: 0xb8241c, legs: 0xe6e2d6, gaiter: 0x141210, hat: 'shako', pom: 0x2a6a3a, belts: 0xf0ece4, pack: true, tails: true },
  capote: { coat: 0x7c7462, collar: 0x5c5648, legs: 0x2a3a6a, gaiter: 0x141210, hat: 'shako', pom: 0xc8241c, belts: 0xe8e4dc, pack: true, long: true },
  guard: { coat: 0x1c2e60, lapel: 0xeeeae0, collar: 0x1c2e60, cuff: 0xb8241c, legs: 0xe6e2d6, gaiter: 0x141210, hat: 'bearskin', belts: 0xf0ece4, epa: 0xc8241c, pack: true, tails: true },
  officer: { coat: 0x22386e, lapel: 0xeeeae0, collar: 0xb8241c, cuff: 0xb8241c, legs: 0xe6e2d6, boots: true, hat: 'bicorne', epa: 0xd8b04a, sash: 0xd8b04a, sword: true, tails: true },
  marshal: { coat: 0x1c2a58, lapel: 0x1c2a58, collar: 0x1c2a58, cuff: 0x1c2a58, legs: 0xe6e2d6, boots: true, hat: 'bicorne', epa: 0xd8b04a, sash: 0xe8e4dc, gold: true, sword: true, tails: true },
  napoleon: { coat: 0x8a8a84, collar: 0x8a8a84, legs: 0xe6e2d6, boots: true, hat: 'bicorneX', long: true, vest: 0xe6e2d6 },
  british: { coat: 0xb4231c, lapel: 0xb4231c, collar: 0x1e2a5a, cuff: 0x1e2a5a, legs: 0x5e6066, gaiter: 0x141210, hat: 'belgic', belts: 0xf0ece4, pack: true, tails: true, lace: true },
  prussian: { coat: 0x1a2238, collar: 0xb8241c, cuff: 0xb8241c, legs: 0x5a5c60, gaiter: 0x141210, hat: 'cap', capBand: 0xb8241c, belts: 0xe8e4dc, pack: true },
  royal: { coat: 0x22386e, lapel: 0xeeeae0, collar: 0xe8c860, cuff: 0xe8c860, legs: 0xe6e2d6, gaiter: 0x141210, hat: 'shako', pom: 0xf2f0ea, belts: 0xf0ece4, white: true, tails: true },
  civil: { coat: 0x3a2e26, legs: 0x5a5044, hat: 'top', long: true, frock: true, vest: 0xb8a070, cravat: 0xf0ece4 },
  civil2: { coat: 0x22262e, legs: 0x3a3a3e, hat: 'top', long: true, frock: true, vest: 0x5a3020, cravat: 0xf0ece4 },
  worker: { coat: 0x5a6a7a, legs: 0x6a5a44, hat: 'round', short: true, vest: 0x6a4a2a },
  demi: { coat: 0x2a3456, collar: 0x2a3456, legs: 0x4a4a4c, hat: 'bicorneOld', long: true, frock: true, worn: true, cravat: 0x1a1a1a },
  invalide: { coat: 0x1e2850, collar: 0x8a1a14, cuff: 0x8a1a14, legs: 0x1e2850, hat: 'bicorne', long: true, frock: true, cravat: 0xf0ece4 },
  veteran: { coat: 0x1a1a1e, legs: 0x2a2a2e, hat: 'none', long: true, frock: true, vest: 0x2a2a2e, cravat: 0xf0ece4 },
  official: { coat: 0x141418, legs: 0x1e1e22, hat: 'none', long: true, frock: true, vest: 0x2a2a2e, cravat: 0xf0ece4 },
  peer: { coat: 0x1a2048, legs: 0xe6e2d6, hat: 'none', long: true, frock: true, gold: true, cravat: 0xf0ece4 },
  ney: { coat: 0x1a1c24, legs: 0x22242a, hat: 'none', long: true, frock: true, vest: 0x1a1c24, cravat: 0xf0ece4 },
  spanish: { coat: 0x2a3a6a, collar: 0xb8241c, cuff: 0xb8241c, legs: 0x6a5a40, hat: 'wide', short: true, belts: 0xe8dcc0 },
  settler: { coat: 0xd8ceb8, legs: 0x2a3a6a, hat: 'round', short: true, shirt: true, vest: 0x5a4030 },
  woman: { coat: 0x6a3a3a, dress: 0x6a3a3a, hat: 'bonnet', woman: true, shawl: 0xd8c8a8 },
  woman2: { coat: 0x3a4a5a, dress: 0x3a4a5a, hat: 'none', woman: true, shawl: 0x8a5a3a },
  child: { coat: 0x7a6a50, legs: 0x4a4038, hat: 'none', short: true, shirt: true },
  louis: { coat: 0x22386e, lapel: 0x22386e, collar: 0x22386e, legs: 0xe6e2d6, boots: true, hat: 'none', epa: 0xd8b04a, sash: 0x3a6ac8, gold: true, fat: true, tails: true },
};
const SKIN = [0xe0b090, 0xd8a27a, 0xe8bc9a, 0xc8906c, 0xd0a080];
// person builder (same rig as person2 so L.pose works). Faces +x.
export function soldier(o = {}) {
  const k = { ...KIT[o.u || 'line'], ...(o.kit || {}) }, r = rng((o.seed || 1) * 19 + 5), g = new THREE.Group();
  const skinC = o.skin ?? SKIN[Math.floor(r() * SKIN.length)], skin = mat(skinC, .62);
  const hairC = o.hairC ?? (o.old ? [0xe8e4dc, 0xc8c4bc, 0xd8d4cc][Math.floor(r() * 3)] : [0x2a1a12, 0x4a2e1c, 0x6a4a2a, 0x3a2a20, 0x1a1410][Math.floor(r() * 5)]);
  const worn = k.worn || o.worn, coatC = new THREE.Color(k.coat); if (worn) coatC.lerp(new THREE.Color(0x5a5a50), .25);
  const coat = mat(coatC, .92), coatDk = mat(coatC.clone().multiplyScalar(.72), .95), legsM = mat(k.legs ?? 0x444444, .92), boot = mat(0x141110, .4, .1), black = mat(0x121212, .6);
  const lapel = k.lapel !== undefined ? mat(k.lapel, .85) : null, collar = mat(k.collar ?? coatC.getHex(), .85), cuff = mat(k.cuff ?? coatC.getHex(), .85), brass = mat(k.white ? 0xe8e8e0 : 0xd8b04a, .3, .9), beltM = mat(k.belts ?? 0xf0ece4, .8);
  // --- legs ---
  const pelvis = new THREE.Group(); pelvis.position.y = .95; g.add(pelvis);
  const legs = [-1, 1].map(s => { const hip = new THREE.Group(); hip.position.set(0, 0, s * .1); pelvis.add(hip);
    if (!k.woman) mesh(new THREE.CylinderGeometry(.088, .07, .46, 14), legsM, [0, -.23, 0], [0, 0, 0], hip);
    const knee = new THREE.Group(); knee.position.y = -.46; hip.add(knee);
    if (k.woman) { mesh(new THREE.CylinderGeometry(.05, .045, .42, 10), mat(0xe8e0d0, .8), [0, -.21, 0], [0, 0, 0], knee); mesh(new THREE.BoxGeometry(.22, .07, .09), boot, [.05, -.44, 0], [0, 0, 0], knee); }
    else if (k.boots) { mesh(new THREE.CylinderGeometry(.078, .064, .44, 14), boot, [0, -.2, 0], [0, 0, 0], knee); mesh(new THREE.CylinderGeometry(.085, .08, .08, 14), boot, [0, .0, 0], [0, 0, 0], knee); mesh(new THREE.BoxGeometry(.27, .085, .11), boot, [.06, -.45, 0], [0, 0, 0], knee); }
    else { mesh(new THREE.CylinderGeometry(.068, .062, .42, 14), k.gaiter !== undefined ? mat(k.gaiter, .7) : legsM, [0, -.21, 0], [0, 0, 0], knee); if (k.gaiter !== undefined) for (let b = 0; b < 4; b++) mesh(new THREE.SphereGeometry(.009, 6, 4), black, [.0, -.05 - b * .09, -s * .066], [0, 0, 0], knee); mesh(new THREE.BoxGeometry(.26, .08, .105), boot, [.055, -.45, 0], [0, 0, 0], knee); }
    return { hip, knee }; });
  // --- torso ---
  const spine = new THREE.Group(); spine.position.y = .95; g.add(spine);
  const fat = k.fat ? 1.35 : 1;
  const prof = (k.long || k.woman) ? [[0, -.62], [.27, -.62], [.25, -.3], [.22, -.02], [.2, .05], [.21, .28], [.225, .44], [.19, .5], [.1, .53], [0, .54]] : [[0, -.12], [.2, -.12], [.205, -.02], [.2, .06], [.21, .28], [.225, .44], [.19, .5], [.1, .53], [0, .54]];
  if (k.woman) { prof.splice(0, 4, [0, -.05], [.16, -.05], [.17, .06]); }
  const torso = mesh(new THREE.LatheGeometry(prof.map(p => new THREE.Vector2(p[0] * (p[1] > -.1 && p[1] < .4 ? fat : 1), p[1])), 28), k.shirt ? mat(k.coat, .9) : coat, [0, 0, 0], [0, 0, 0], spine); torso.scale.set(.8, 1, 1);
  if (k.woman) { const sk = mesh(new THREE.CylinderGeometry(.17, .34, .98, 22, 1, true), mat(k.dress, .9), [0, -.48, 0], [0, 0, 0], spine); sk.material.side = THREE.DoubleSide; sk.scale.set(.9, 1, 1); g.userData.skirt = sk;
    mesh(new THREE.CircleGeometry(.34, 22), mat(new THREE.Color(k.dress).multiplyScalar(.6), .9), [0, -.97, 0], [Math.PI / 2, 0, 0], spine).scale.set(.9, 1, 1);
    const sh = mesh(new THREE.ConeGeometry(.26, .3, 20, 1, true), mat(k.shawl, .95), [0, .38, 0], [0, 0, 0], spine); sh.material.side = THREE.DoubleSide; sh.scale.set(.85, 1, 1); }
  if (k.tails) for (const s of [-1, 1]) { const tl = mesh(new THREE.BoxGeometry(.05, .5, .11), coat, [-.15, -.3, s * .065], [0, 0, s * 0 - .12], spine); if (lapel) mesh(new THREE.BoxGeometry(.052, .3, .05), mat(k.lapel === 0xb4231c ? 0xf0ece4 : 0xe8e4dc, .8), [-.155, -.38, s * .1], [0, 0, -.12], spine); }
  if (k.short && !k.woman) { mesh(new THREE.CylinderGeometry(.17, .18, .14, 16), legsM, [0, -.02, 0], [0, 0, 0], pelvis).scale.set(.85, 1, 1.12); }
  else if (!k.long && !k.woman) mesh(new THREE.CylinderGeometry(.165, .18, .2, 16), legsM, [0, -.06, 0], [0, 0, 0], pelvis).scale.set(.85, 1, 1.12);
  if (lapel) { mesh(new THREE.BoxGeometry(.03, .34, .21 * fat), lapel, [.172 * (fat > 1 ? 1.25 : 1), .29, 0], [0, 0, 0], spine); for (let i = 0; i < 6; i++) for (const z of [-.085, .085]) mesh(new THREE.SphereGeometry(.011, 6, 5), brass, [.19 * (fat > 1 ? 1.25 : 1), .42 - i * .055, z * fat], [0, 0, 0], spine); }
  else if (k.frock || k.long) { for (let i = 0; i < (k.long ? 6 : 4); i++) mesh(new THREE.SphereGeometry(.011, 6, 5), k.frock ? black : brass, [.178, .4 - i * .09, .04], [0, 0, 0], spine); }
  if (k.vest) mesh(new THREE.BoxGeometry(.02, .22, .1), mat(k.vest, .85), [.175, .36, 0], [0, 0, 0], spine);
  if (k.cravat) { mesh(new THREE.CylinderGeometry(.065, .07, .07, 14), mat(k.cravat, .8), [0, .565, 0], [0, 0, 0], spine); mesh(new THREE.BoxGeometry(.04, .06, .06), mat(k.cravat, .8), [.07, .52, 0], [0, 0, 0], spine); }
  if (k.lace) for (let i = 0; i < 5; i++) for (const z of [-.06, .06]) mesh(new THREE.BoxGeometry(.012, .018, .05), mat(0xf0ece4, .8), [.178, .42 - i * .07, z], [0, 0, 0], spine);
  if (!k.woman && !k.shirt) { const cl = mesh(new THREE.CylinderGeometry(.1, .14, .09, 18, 1, true), collar, [0, .53, 0], [0, 0, 0], spine); cl.material = collar.clone(); cl.material.side = THREE.DoubleSide; }
  if (k.belts && !k.long) for (const s of [-1, 1]) mesh(new THREE.BoxGeometry(.012, .78, .05), beltM, [.185, .2, 0], [s * .52, 0, 0], spine);
  else if (k.belts) for (const s of [-1, 1]) mesh(new THREE.BoxGeometry(.012, .76, .05), beltM, [.21, .18, 0], [s * .5, 0, 0], spine);
  if (k.belts) for (const s of [-1, 1]) mesh(new THREE.BoxGeometry(.3, .012, .05), beltM, [0, .2, s * .19], [0, 0, s * .0], spine).visible = false;
  if (k.pack) { mesh(new THREE.BoxGeometry(.13, .3, .3), mat(0x7a5a3a, .9), [-.22, .28, 0], [0, 0, 0], spine); const roll = mesh(new THREE.CylinderGeometry(.06, .06, .38, 10), mat(k.u === 'british' ? 0x5a5a6a : 0x6a6458, .95), [-.22, .48, 0], [Math.PI / 2, 0, 0], spine); mesh(new THREE.BoxGeometry(.09, .1, .2), black, [-.2, -.08, 0], [0, 0, 0], spine); }
  if (k.sash) { const sa = mesh(new THREE.TorusGeometry(.2, .03, 8, 24), mat(k.sash, .5, .4), [0, .02, 0], [Math.PI / 2, 0, 0], spine); sa.scale.set(.84 * fat, 1.02 * fat, 1); }
  if (k.gold) { mesh(new THREE.BoxGeometry(.03, .3, .05), mat(0xd8b04a, .3, .9), [.175 * (fat > 1 ? 1.25 : 1), .3, .07], [0, 0, 0], spine); mesh(new THREE.BoxGeometry(.03, .3, .05), mat(0xd8b04a, .3, .9), [.175 * (fat > 1 ? 1.25 : 1), .3, -.07], [0, 0, 0], spine); }
  if (k.sword) { const sw = new THREE.Group(); mesh(new THREE.CylinderGeometry(.018, .014, .85, 8), black, [0, -.42, 0], [0, 0, 0], sw); mesh(new THREE.BoxGeometry(.04, .1, .08), brass, [0, .02, 0], [0, 0, 0], sw); sw.position.set(-.04, -.05, -.21); sw.rotation.z = -.35; spine.add(sw); }
  if (o.medal) { const md = new THREE.Group(); mesh(new THREE.BoxGeometry(.012, .045, .028), mat(0x2a7a3a, .8), [0, .03, 0], [0, 0, 0], md); mesh(new THREE.CylinderGeometry(.018, .018, .008, 14), mat(0xa8743a, .35, .8), [.006, -.01, 0], [0, 0, Math.PI / 2], md); md.position.set(.178, .36, -.1); spine.add(md); g.userData.medal = md; }
  // --- arms ---
  const arms = [-1, 1].map(s => { const sh = new THREE.Group(); sh.position.set(0, .46, s * .23 * (fat > 1 ? 1.15 : 1)); spine.add(sh);
    mesh(new THREE.SphereGeometry(.075, 12, 10), coat, [0, 0, 0], [0, 0, 0], sh); mesh(new THREE.CylinderGeometry(.068, .06, .3, 12), coat, [0, -.16, 0], [0, 0, 0], sh);
    if (k.epa) { const e = mesh(new THREE.CylinderGeometry(.075, .085, .04, 14), mat(k.epa, .6, k.epa === 0xd8b04a ? .8 : 0), [0, .06, s * .01], [s * .25, 0, 0], sh); for (let f = 0; f < 7; f++) { const a = f / 7 * Math.PI * 2; mesh(new THREE.CylinderGeometry(.008, .008, .06, 4), mat(k.epa, .6), [Math.cos(a) * .07, .02, s * .02 + Math.sin(a) * .07], [0, 0, 0], sh); } }
    const el = new THREE.Group(); el.position.y = -.31; sh.add(el);
    mesh(new THREE.CylinderGeometry(.06, .064, .27, 12), coat, [0, -.13, 0], [0, 0, 0], el); mesh(new THREE.CylinderGeometry(.068, .068, .06, 12), cuff, [0, -.24, 0], [0, 0, 0], el);
    const hand = mesh(new THREE.CapsuleGeometry(.032, .05, 4, 10), k.woman ? skin : skin, [.005, -.31, 0], [0, 0, 0], el); hand.scale.set(1.1, 1, .7); mesh(new THREE.CapsuleGeometry(.013, .03, 4, 8), skin, [.03, -.29, s * .02], [0, 0, -.6], el);
    return { sh, el, hand }; });
  // --- head ---
  const neck = new THREE.Group(); neck.position.y = .56; spine.add(neck);
  mesh(new THREE.CylinderGeometry(.055, .06, .1, 12), skin, [0, .02, 0], [0, 0, 0], neck);
  const head = new THREE.Group(); head.position.y = .115; neck.add(head);
  buildFace(head, { seed: o.seed || 1, skin: skinC, hair: hairC, eye: ['#4a3a22', '#4a6a7a', '#3a4a2a'][Math.floor(r() * 3)], beard: o.beard ?? 0, noMustache: o.noMustache ?? (k.woman || r() < .45), y0: .02 });
  const hairM = mat(hairC, .85);
  if (k.hat === 'none' || k.hat === 'bonnet' || k.hat === 'bicorneX' || k.hat === 'bicorne' || k.hat === 'bicorneOld' || o.bald === false) { const cap = mesh(new THREE.SphereGeometry(.112, 16, 10, 0, Math.PI * 2, 0, Math.PI * .5), hairM, [-.014, .05, 0], [0, 0, -.14], head); cap.scale.set(1.04, o.old ? .7 : .82, 1.02); }
  if (k.woman) { mesh(new THREE.SphereGeometry(.05, 10, 8), hairM, [-.1, .08, 0], [0, 0, 0], head); }
  if (o.side) for (const s of [-1, 1]) mesh(new THREE.BoxGeometry(.05, .09, .03), hairM, [.0, .0, s * .1], [0, 0, 0], head);
  const n0 = head.children.length, hm = mat(0x121212, .6);
  if (k.hat === 'shako' || k.hat === 'cap') { const tall = k.hat === 'cap' ? .12 : .19; mesh(new THREE.CylinderGeometry(k.hat === 'cap' ? .118 : .128, .114, tall, 24), hm, [-.008, .1 + tall / 2, 0], [0, 0, .03], head);
    mesh(new THREE.CylinderGeometry(.115, .115, .012, 20, 1, false, 0, Math.PI), mat(0x060606, .3, .2), [.045, .102, 0], [0, 0, -.2], head);
    if (k.hat === 'shako') { mesh(new THREE.BoxGeometry(.01, .08, .07), brass, [.126, .16, 0], [0, 0, .03], head); if (k.white) { mesh(new THREE.CylinderGeometry(.025, .025, .01, 14), mat(0xf6f6f0, .6), [.128, .225, 0], [0, 0, Math.PI / 2 + .03], head); } else { const ck = [[.026, 0xc8241c], [.018, 0xf2f0ea], [.01, 0x1e3a8a]]; ck.forEach(([rr, c], i) => mesh(new THREE.CylinderGeometry(rr, rr, .006, 14), mat(c, .6), [.127 + i * .003, .225, 0], [0, 0, Math.PI / 2 + .03], head)); }
      mesh(new THREE.SphereGeometry(.03, 10, 8), mat(k.pom ?? 0xc8241c, .8), [.11, .31, 0], [0, 0, 0], head); mesh(new THREE.CylinderGeometry(.129, .129, .015, 24), mat(0x1a1a1a, .5), [-.008, .278, 0], [0, 0, .03], head); }
    else mesh(new THREE.CylinderGeometry(.12, .12, .025, 22), mat(k.capBand ?? 0xb8241c, .8), [-.005, .13, 0], [0, 0, .03], head); }
  if (k.hat === 'bearskin') { const fm = mat(0x0e0c0c, 1); mesh(new THREE.CylinderGeometry(.16, .125, .34, 20), fm, [-.01, .25, 0], [0, 0, 0], head); mesh(new THREE.SphereGeometry(.16, 18, 8, 0, Math.PI * 2, 0, Math.PI / 2), fm, [-.01, .42, 0], [0, 0, 0], head).scale.set(1, .4, 1); mesh(new THREE.CylinderGeometry(.03, .02, .16, 8), mat(0xc8241c, .8), [.02, .48, -.13], [0, 0, 0], head);
    mesh(new THREE.CylinderGeometry(.115, .115, .01, 20, 1, false, 0, Math.PI), mat(0x060606, .3), [.045, .1, 0], [0, 0, -.2], head); }
  if (k.hat === 'belgic') { mesh(new THREE.CylinderGeometry(.118, .114, .15, 24), hm, [-.01, .17, 0], [0, 0, 0], head); mesh(new THREE.BoxGeometry(.02, .17, .2), hm, [.105, .275, 0], [0, 0, 0], head); mesh(new THREE.BoxGeometry(.01, .06, .06), brass, [.117, .24, 0], [0, 0, 0], head);
    mesh(new THREE.CylinderGeometry(.115, .115, .012, 20, 1, false, 0, Math.PI), mat(0x060606, .3), [.045, .102, 0], [0, 0, -.2], head); mesh(new THREE.CylinderGeometry(.018, .012, .1, 8), mat(0xf0ece4, .8), [.08, .38, -.09], [0, 0, 0], head); }
  if (k.hat === 'bicorne' || k.hat === 'bicorneX' || k.hat === 'bicorneOld') { const sh = new THREE.Shape(); sh.moveTo(-.27, 0); sh.quadraticCurveTo(-.2, .02, 0, .18); sh.quadraticCurveTo(.2, .02, .27, 0); sh.lineTo(-.27, 0);
    const bg = new THREE.ExtrudeGeometry(sh, { depth: .07, bevelEnabled: true, bevelThickness: .015, bevelSize: .012, bevelSegments: 2 }); bg.translate(0, 0, -.035); const bc = new THREE.Group(); mesh(bg, mat(k.hat === 'bicorneOld' ? 0x26241f : 0x101010, .7), [0, 0, 0], [0, 0, 0], bc);
    mesh(new THREE.CylinderGeometry(.105, .11, .06, 18), mat(0x101010, .7), [0, .02, 0], [0, 0, 0], bc);
    const ckc = k.white || o.whiteCockade ? [[.035, 0xf6f6f0]] : [[.036, 0xc8241c], [.025, 0xf2f0ea], [.013, 0x1e3a8a]]; ckc.forEach(([rr, c], i) => mesh(new THREE.CylinderGeometry(rr, rr, .006, 14), mat(c, .6), [.13, .07, .052 + i * .003], [Math.PI / 2, 0, 0], bc));
    if (k.hat === 'bicorneX') { bc.rotation.y = Math.PI / 2; bc.scale.set(1.05, 1, 1); bc.position.set(-.02, .1, 0); } else { bc.position.set(-.02, .115, 0); bc.rotation.z = .08; bc.scale.set(.68, .9, 1.1); }
    head.add(bc); }
  if (k.hat === 'top') { mesh(new THREE.CylinderGeometry(.11, .105, .2, 22), mat(0x121212, .5), [-.005, .2, 0], [0, 0, 0], head); mesh(new THREE.CylinderGeometry(.16, .16, .012, 24), mat(0x121212, .5), [-.005, .105, 0], [0, 0, 0], head).scale.set(1.15, 1, 1); }
  if (k.hat === 'round') { mesh(new THREE.CylinderGeometry(.11, .113, .11, 20), mat(0x3a2e22, .9), [-.005, .16, 0], [0, 0, 0], head); mesh(new THREE.CylinderGeometry(.17, .17, .012, 22), mat(0x3a2e22, .9), [-.005, .105, 0], [0, 0, 0], head); }
  if (k.hat === 'wide') { mesh(new THREE.CylinderGeometry(.1, .113, .1, 20), mat(0x1a1a1a, .8), [-.005, .155, 0], [0, 0, 0], head); mesh(new THREE.CylinderGeometry(.22, .22, .012, 24), mat(0x1a1a1a, .8), [-.005, .105, 0], [0, 0, -.06], head); }
  if (k.hat === 'bonnet') { const bn = mesh(new THREE.SphereGeometry(.125, 16, 10, 0, Math.PI * 2, 0, Math.PI * .55), mat(0xe8dcc0, .9), [-.03, .1, 0], [0, 0, -.35], head); bn.scale.set(1.05, .95, 1.08); mesh(new THREE.TorusGeometry(.12, .012, 6, 20), mat(0xb8a080, .8), [-.0, .07, 0], [0, Math.PI / 2, -.35 + Math.PI / 2], head).visible = false; }
  head.children.slice(n0).forEach(c => { c.position.y -= .045; });
  // --- musket (frame: butt -0.75, muzzle +0.78 along x) ---
  if (o.musket) { const m = musket(o.bayonet !== false); const holder = new THREE.Group(); holder.add(m); spine.add(holder); g.userData.rifle = holder; g.userData.musket = m;
    holder.quaternion.setFromUnitVectors(V3(1, 0, 0), V3(-.12, .86, .5).normalize()); holder.rotateX(Math.PI); holder.position.set(-.27, .1, 0); holder.userData.sling = holder.quaternion.clone(); }
  g.userData.rig = { legs, arms, spine, head, neck, pelvis }; g.userData.kit = k;
  g.userData.pose = (t, p = {}) => {
    const sp = p.speed ?? 6.5, ph = t * sp + (o.seed || 0), w = p.walk ? Math.sin(ph) : 0, w2 = p.walk ? Math.sin(ph + Math.PI) : 0, amp = (p.run ? .8 : .5) * (p.stride ?? 1);
    legs[0].hip.rotation.set(0, 0, w * amp); legs[1].hip.rotation.set(0, 0, w2 * amp);
    legs[0].knee.rotation.z = p.walk ? -Math.max(0, -Math.cos(ph)) * (p.run ? 1.3 : .8) : 0; legs[1].knee.rotation.z = p.walk ? -Math.max(0, Math.cos(ph)) * (p.run ? 1.3 : .8) : 0;
    const swing = p.walk ? (p.run ? .7 : .35) : 0;
    arms[0].sh.rotation.set(p.armLx ?? .08, 0, (p.armL ?? 0) - w * swing); arms[1].sh.rotation.set(-(p.armRx ?? .08), 0, (p.armR ?? 0) + w * swing);
    arms[0].el.rotation.set(0, 0, (p.elL ?? 0) + (p.walk ? (p.run ? 1.0 : .25) : .1)); arms[1].el.rotation.set(0, 0, (p.elR ?? 0) + (p.walk ? (p.run ? 1.0 : .25) : .1));
    const bob = p.walk ? Math.abs(Math.cos(ph)) * (p.run ? .06 : .03) : Math.sin(t * 1.7 + (o.seed || 0)) * .004;
    pelvis.position.y = .95 + bob; spine.position.y = .95 + bob; pelvis.rotation.set(0, 0, 0); spine.rotation.set(0, 0, (p.lean ?? 0) + (p.walk ? (p.run ? .16 : .04) : 0)); neck.rotation.set(0, 0, 0);
    head.rotation.set(0, (p.look ?? 0) + (p.still ? 0 : Math.sin(t * .45 + (o.seed || 0) * 3) * .06), p.nod ?? 0);
    if (g.userData.skirt) { g.userData.skirt.rotation.set(0, 0, 0); }
    const hd = g.userData.rifle; if (hd && hd.userData.sling) { hd.quaternion.copy(hd.userData.sling); hd.position.set(-.27, .1, 0); }
  };
  g.userData.pose(0);
  const sc = o.height || ((k.woman ? .93 : .98) + r() * .06); g.scale.setScalar(sc); if (o.child) { g.scale.setScalar(.62); head.scale.setScalar(1.25); }
  g.traverse(m => { if (m.isMesh) { m.castShadow = true; m.receiveShadow = true; } });
  g.traverse(o2 => { const ey = o2.userData && o2.userData.eyes; if (!ey || o2.userData.eyeFix) return; o2.userData.eyeFix = 1; const S0 = ey[0].geometry.parameters.radius / .14; ey.forEach((e, k) => { e.position.x += .09 * S0; e.scale.setScalar(1.15); const l = o2.userData.lids && o2.userData.lids[k]; if (l) { l.position.x += .09 * S0; l.scale.setScalar(1.15); } }); });
  return g;
}
export function musket(bayonet = true) { const g = new THREE.Group(), wood = mat(0x6a4024, .7), steel = mat(0x5a5a5e, .35, .8), br = mat(0xc9a24d, .3, .9);
  const sh = new THREE.Shape(); sh.moveTo(-.75, -.11); sh.lineTo(-.72, .03); sh.lineTo(-.42, .035); sh.lineTo(-.3, .012); sh.lineTo(.62, .02); sh.lineTo(.62, -.012); sh.lineTo(-.3, -.03); sh.lineTo(-.46, -.045); sh.lineTo(-.75, -.11);
  const sg = new THREE.ExtrudeGeometry(sh, { depth: .042, bevelEnabled: false }); sg.translate(0, 0, -.021); mesh(sg, wood, [0, 0, 0], [0, 0, 0], g);
  mesh(new THREE.CylinderGeometry(.011, .012, 1.12, 8), steel, [.22, .035, 0], [0, 0, Math.PI / 2], g); for (const x of [.12, .4, .6]) mesh(new THREE.CylinderGeometry(.022, .022, .03, 8), br, [x, .015, 0], [0, 0, Math.PI / 2], g);
  mesh(new THREE.BoxGeometry(.12, .03, .03), steel, [-.26, .03, .025], [0, 0, 0], g); mesh(new THREE.BoxGeometry(.03, .045, .012), steel, [-.22, .06, .028], [0, 0, .3], g);
  if (bayonet) { mesh(new THREE.CylinderGeometry(.016, .016, .07, 8), steel, [.77, .035, 0], [0, 0, Math.PI / 2], g); mesh(new THREE.ConeGeometry(.013, .42, 3), mat(0xc8ccd2, .2, .9), [1.0, .055, 0], [0, 0, -Math.PI / 2], g); }
  return g; }
// extra poses (musket handling, riding, etc) on top of L.pose
export function act(m, t, kind, p = {}) { const r = m.userData.rig, u = m.userData, hd = u.rifle;
  if (kind === 'shoulder' && hd) { // musket upright on the left shoulder, butt in left hand
    r.arms[0].sh.rotation.set(.12, 0, .12); r.arms[0].el.rotation.z = .55; hd.quaternion.setFromAxisAngle(V3(0, 0, 1), Math.PI / 2 + .12); hd.position.set(.12, -.05, -.31); }
  if (kind === 'order' && hd) { // order arms: butt on the ground by the right foot
    r.arms[1].sh.rotation.set(-.15, 0, .05); r.arms[1].el.rotation.z = .35; hd.quaternion.setFromAxisAngle(V3(0, 0, 1), Math.PI / 2); hd.position.set(.12, -.2, .3); }
  if (kind === 'trail' && hd) { r.arms[1].sh.rotation.set(-.1, 0, .25); r.arms[1].el.rotation.z = .2; hd.quaternion.setFromAxisAngle(V3(0, 0, 1), -.15); hd.position.set(.06, -.08, .3); }
  if (kind === 'charge' && hd) { r.arms[1].sh.rotation.set(-.2, 0, .5); r.arms[1].el.rotation.z = .9; r.arms[0].sh.rotation.set(.3, 0, 1.0); r.arms[0].el.rotation.z = .4; hd.quaternion.setFromAxisAngle(V3(0, 0, 1), -.08); hd.position.set(.3, .12, 0); r.spine.rotation.z = (r.spine.rotation.z || 0) - .12; }
  if (kind === 'aim' && hd) { r.arms[1].sh.rotation.set(-.5, 0, 1.25); r.arms[1].el.rotation.z = .9; r.arms[0].sh.rotation.set(.25, 0, 1.45); r.arms[0].el.rotation.z = .25; r.head.rotation.z = -.12; r.head.rotation.y = -.15; hd.quaternion.identity(); hd.position.set(.62, .4, .1); }
  if (kind === 'down' && hd) { hd.quaternion.setFromAxisAngle(V3(0, 0, 1), -Math.PI / 2 + .1); hd.position.set(.0, -9, 0); }
  if (kind === 'nogun' && hd) hd.position.y = -60;
  if (kind === 'limp') { r.spine.rotation.z -= .12; r.arms[0].sh.rotation.z = .5; r.arms[0].el.rotation.z = .9; r.head.rotation.z = -.25; }
  if (kind === 'sling') { r.arms[1].sh.rotation.set(-.1, 0, .55); r.arms[1].el.rotation.z = 1.9; r.arms[1].sh.rotation.x = -.35; }
  if (kind === 'slumpSit') { for (const l of r.legs) { l.hip.rotation.z = 1.35; l.knee.rotation.z = -1.0; } r.pelvis.position.y = .18; r.spine.position.y = .18; r.spine.rotation.z = -.28; r.head.rotation.z = -.35; r.arms[0].sh.rotation.z = .6; r.arms[1].sh.rotation.z = .6; r.arms[0].el.rotation.z = .9; r.arms[1].el.rotation.z = .9; }
  if (kind === 'groundSit') { for (const l of r.legs) { l.hip.rotation.z = 1.5; l.knee.rotation.z = -.15; } r.legs[0].hip.rotation.x = .12; r.legs[1].hip.rotation.x = -.12; r.pelvis.position.y = .14; r.spine.position.y = .14; r.spine.rotation.z = .3; r.arms[0].sh.rotation.z = -.7; r.arms[1].sh.rotation.z = -.7; r.arms[0].el.rotation.z = .1; r.arms[1].el.rotation.z = .1; }
  if (kind === 'lieBack') { /* caller lays body */ }
  if (kind === 'ride') { r.legs[0].hip.rotation.set(-.42, 0, 1.25); r.legs[1].hip.rotation.set(.42, 0, 1.25); r.legs[0].knee.rotation.z = -1.25; r.legs[1].knee.rotation.z = -1.25; r.arms[0].sh.rotation.z = .5; r.arms[1].sh.rotation.z = .5; r.arms[0].el.rotation.z = .9; r.arms[1].el.rotation.z = .9; }
  if (kind === 'cheer') { r.arms[1].sh.rotation.set(-.3, 0, -2.6 + Math.sin(t * 6) * .25); r.arms[1].el.rotation.z = .2; }
  if (kind === 'wave') { r.arms[1].sh.rotation.set(-.4, 0, -2.4); r.arms[1].el.rotation.z = .6 + Math.sin(t * 7) * .5; }
  if (kind === 'heart') { r.arms[1].sh.rotation.set(-.6, 0, .55); r.arms[1].el.rotation.z = 2.05; }
  if (kind === 'armsCross') { r.arms[0].sh.rotation.set(.75, 0, .5); r.arms[1].sh.rotation.set(-.75, 0, .5); r.arms[0].el.rotation.z = 1.9; r.arms[1].el.rotation.z = 1.9; }
  if (kind === 'behind') { r.arms[0].sh.rotation.set(.3, 0, -.35); r.arms[1].sh.rotation.set(-.3, 0, -.35); r.arms[0].el.rotation.z = .9; r.arms[1].el.rotation.z = .9; }
  if (kind === 'read') { r.arms[0].sh.rotation.set(.35, 0, .9); r.arms[1].sh.rotation.set(-.35, 0, .9); r.arms[0].el.rotation.z = 1.3; r.arms[1].el.rotation.z = 1.3; r.head.rotation.z = -.3; }
  if (kind === 'lookDown') { r.head.rotation.z = -.45; r.spine.rotation.z -= .1; }
  if (kind === 'lookUp') { r.head.rotation.z = .4; }
  if (kind === 'torch') { r.arms[1].sh.rotation.set(-.2, 0, -2.0); r.arms[1].el.rotation.z = .4; }
  if (kind === 'point') { r.arms[1].sh.rotation.set(-.2, 0, 1.45 + (p.up ?? 0)); r.arms[1].el.rotation.z = .1; }
  if (kind === 'fist') { r.arms[1].sh.rotation.set(-.2, 0, -2.4 + Math.sin(t * 5) * .3); r.arms[1].el.rotation.z = .5; }
  if (kind === 'stoop') { r.spine.rotation.z -= .22; r.head.rotation.z = .1; }
  if (kind === 'cane') { r.arms[1].sh.rotation.set(-.15, 0, .3); r.arms[1].el.rotation.z = .4; }
  if (kind === 'dig') { const s = Math.sin(t * (p.rate || 3)); r.spine.rotation.z = -.45 - s * .12; r.arms[0].sh.rotation.z = 1.0 + s * .5; r.arms[1].sh.rotation.z = 1.1 + s * .5; r.arms[0].el.rotation.z = .4; r.arms[1].el.rotation.z = .4; r.head.rotation.z = -.4; }
  if (kind === 'hammer') { const s = Math.sin(t * 5); r.arms[1].sh.rotation.set(-.1, 0, 1.2 + s * .6); r.arms[1].el.rotation.z = .9 + s * .3; r.spine.rotation.z = -.2; }
  if (kind === 'carry') { r.arms[0].sh.rotation.set(.2, 0, .6); r.arms[0].el.rotation.z = 1.3; r.arms[1].sh.rotation.set(-.2, 0, .6); r.arms[1].el.rotation.z = 1.3; }
  if (kind === 'hug') { r.arms[0].sh.rotation.set(.55, 0, 1.1); r.arms[1].sh.rotation.set(-.55, 0, 1.1); r.arms[0].el.rotation.z = 1.2; r.arms[1].el.rotation.z = 1.2; }
  if (kind === 'eat') { r.arms[1].sh.rotation.set(-.3, 0, .9 + Math.sin(t * 2) * .1); r.arms[1].el.rotation.z = 1.7; }
}
// ---------- horse (faces +x), legs animate with walk/gallop ----------
export function horse(o = {}) { const g = new THREE.Group(), c = mat(o.col ?? 0x5a3a24, .7), dk = mat(new THREE.Color(o.col ?? 0x5a3a24).multiplyScalar(.45), .8), hoof = mat(0x1a1410, .5);
  const body = mesh(new THREE.CapsuleGeometry(.36, 1.05, 6, 16), c, [0, 1.32, 0], [0, 0, Math.PI / 2], g); body.scale.set(1, 1, .82);
  const neckG = new THREE.Group(); neckG.position.set(.72, 1.48, 0); g.add(neckG); const nk = mesh(new THREE.CylinderGeometry(.17, .27, .8, 12), c, [.14, .3, 0], [0, 0, -.55], neckG); nk.scale.set(1, 1, .75);
  const headG = new THREE.Group(); headG.position.set(.36, .66, 0); neckG.add(headG); mesh(new THREE.BoxGeometry(.5, .2, .2), c, [.2, -.08, 0], [0, 0, -.85], headG); mesh(new THREE.BoxGeometry(.22, .18, .17), dk, [.38, -.32, 0], [0, 0, -.85], headG);
  for (const s of [-1, 1]) { mesh(new THREE.ConeGeometry(.04, .14, 6), c, [-.02, .1, s * .07], [0, 0, 0], headG); mesh(new THREE.SphereGeometry(.025, 8, 6), mat(0x0a0806, .2), [.13, -.04, s * .1], [0, 0, 0], headG); }
  mesh(new THREE.BoxGeometry(.6, .12, .06), dk, [.08, .38, 0], [0, 0, -.55], neckG);
  const tail = new THREE.Group(); tail.position.set(-.85, 1.5, 0); g.add(tail); mesh(new THREE.CylinderGeometry(.06, .02, .75, 8), dk, [-.06, -.36, 0], [0, 0, -.25], tail);
  if (o.saddle !== false) { mesh(new THREE.BoxGeometry(.6, .08, .66), mat(o.cloth ?? 0x1e2a5a, .8), [-.02, 1.66, 0], [0, 0, 0], g); mesh(new THREE.BoxGeometry(.44, .1, .44), mat(0x3a2414, .6), [-.02, 1.72, 0], [0, 0, 0], g); }
  if (o.harness) { mesh(new THREE.TorusGeometry(.3, .05, 8, 18), mat(0x2a1a10, .6), [.62, 1.5, 0], [0, Math.PI / 2, 0], g).scale.set(1, 1.2, 1); if (o.plume) mesh(new THREE.ConeGeometry(.06, .3, 8), mat(o.plume, .8), [.02, .3, 0], [0, 0, 0], headG); }
  const legs = []; for (const [x, z] of [[.55, .17], [.55, -.17], [-.55, .17], [-.55, -.17]]) { const hip = new THREE.Group(); hip.position.set(x, 1.22, z); g.add(hip); mesh(new THREE.CylinderGeometry(.09, .065, .55, 10), c, [0, -.27, 0], [0, 0, 0], hip); const kn = new THREE.Group(); kn.position.y = -.55; hip.add(kn); mesh(new THREE.CylinderGeometry(.05, .045, .55, 8), c, [0, -.27, 0], [0, 0, 0], kn); mesh(new THREE.CylinderGeometry(.06, .07, .1, 10), hoof, [0, -.57, 0], [0, 0, 0], kn); legs.push({ hip, kn, front: x > 0 }); }
  g.userData.legs = legs; g.userData.head = headG; g.userData.neck = neckG;
  g.userData.update = (t, gait = 0, sp = 1) => { // gait 0 stand, 1 walk, 2 gallop
    legs.forEach((l, i) => { const ph = t * (gait === 2 ? 11 : 6) * sp + [0, Math.PI, Math.PI * .5, Math.PI * 1.5][i] * (gait === 2 ? .35 : 1); const a = gait ? Math.sin(ph) * (gait === 2 ? .55 : .3) : 0; l.hip.rotation.z = a; l.kn.rotation.z = gait ? (l.front ? Math.max(0, -Math.cos(ph)) * .6 : -Math.max(0, -Math.cos(ph)) * .5) : 0; });
    headG.rotation.z = Math.sin(t * (gait ? 6 : 1)) * (gait ? .06 : .03); tail.rotation.x = Math.sin(t * 2) * .1; body.position.y = 1.32 + (gait === 2 ? Math.abs(Math.sin(t * 11 * sp)) * .06 : 0); };
  g.userData.update(0); g.userData.saddleY = 1.72; g.scale.setScalar(o.scale || 1);
  g.traverse(m => { if (m.isMesh) { m.castShadow = true; m.receiveShadow = true; } }); return g; }
export function mount(h, rider) { rider.position.set(-.06, h.userData.saddleY - .52, 0); rider.rotation.y = 0; h.add(rider); h.userData.rider = rider; return h; }
// ---------- vehicles & guns ----------
export function wheel(r = .6, col = 0x5a3a20) { const w = new THREE.Group(), m = mat(col, .8); mesh(new THREE.TorusGeometry(r * .93, r * .07, 8, 28), m, [0, 0, 0], [0, 0, 0], w); mesh(new THREE.TorusGeometry(r, r * .04, 6, 28), mat(0x2a2a2a, .5, .6), [0, 0, 0], [0, 0, 0], w);
  for (let k = 0; k < 6; k++) mesh(new THREE.BoxGeometry(.035, r * 1.8, .04), m, [0, 0, 0], [0, 0, k * Math.PI / 6], w); mesh(new THREE.CylinderGeometry(r * .16, r * .16, .14, 12), m, [0, 0, 0], [Math.PI / 2, 0, 0], w); return w; }
export function cannon(o = {}) { const g = new THREE.Group(), wood = mat(o.wood ?? 0x5a6a48, .8), bronze = mat(0x8a6a3a, .35, .8);
  for (const z of [-.25, .25]) mesh(new THREE.BoxGeometry(1.9, .25, .08), wood, [-.6, .58, z], [0, 0, .32], g); mesh(new THREE.BoxGeometry(.4, .25, .5), wood, [.15, .78, 0], [0, 0, 0], g);
  mesh(new THREE.CylinderGeometry(.075, .065, .9, 6), mat(0x3a3a3a, .6), [0, .65, 0], [Math.PI / 2, 0, 0], g);
  const ws = []; for (const z of [-.48, .48]) { const w = wheel(.65, o.wood ?? 0x5a6a48); w.position.set(0, .65, z); g.add(w); ws.push(w); }
  const br = new THREE.Group(); br.position.set(.15, .95, 0); g.add(br); const bg = new THREE.LatheGeometry([[0, -.3], [.16, -.3], [.15, 0], [.12, 1.2], [.13, 1.32], [.09, 1.35], [0, 1.35]].map(p => new THREE.Vector2(...p)), 18); bg.rotateZ(-Math.PI / 2); mesh(bg, bronze, [0, 0, 0], [0, 0, 0], br); mesh(new THREE.SphereGeometry(.14, 12, 8), bronze, [-.32, 0, 0], [0, 0, 0], br);
  g.userData.barrel = br; g.userData.wheels = ws; g.userData.muzzle = V3(1.52, .95, 0); g.traverse(m => { if (m.isMesh) m.castShadow = m.receiveShadow = true; }); return g; }
export function wagon(o = {}) { const g = new THREE.Group(), wood = mat(o.col ?? 0x6a4a2a, .85);
  mesh(new THREE.BoxGeometry(3.0, .12, 1.4), wood, [0, 1.0, 0], [0, 0, 0], g); for (const z of [-.7, .7]) mesh(new THREE.BoxGeometry(3.0, .5, .06), wood, [0, 1.3, z], [0, 0, 0], g); for (const x of [-1.5, 1.5]) mesh(new THREE.BoxGeometry(.06, .5, 1.4), wood, [x, 1.3, 0], [0, 0, 0], g);
  if (o.cover) { const cv = mesh(new THREE.CylinderGeometry(.85, .85, 2.9, 18, 1, true, -Math.PI / 2, Math.PI), mat(0xe0d6bc, .95), [0, 1.55, 0], [0, 0, Math.PI / 2], g); cv.material.side = THREE.DoubleSide; cv.rotation.set(Math.PI / 2, 0, Math.PI / 2); cv.rotation.set(0, 0, Math.PI / 2); cv.rotation.x = 0; }
  const ws = []; for (const [x, r] of [[-1.05, .62], [1.05, .5]]) for (const z of [-.82, .82]) { const w = wheel(r, o.col ?? 0x6a4a2a); w.position.set(x, r, z); g.add(w); ws.push([w, r]); }
  for (const z of [-.4, .4]) mesh(new THREE.BoxGeometry(2.4, .07, .07), wood, [2.6, .95, z], [0, 0, .06], g);
  if (o.load) { const r = rng(4); for (let i = 0; i < 8; i++) mesh(new THREE.BoxGeometry(.4 + r() * .3, .3 + r() * .2, .4), mat([0x7a5a3a, 0xc8b890, 0x5a4a3a][i % 3], .9), [-1.1 + (i % 4) * .7, 1.25 + Math.floor(i / 4) * .35, (r() - .5) * .5], [0, r(), 0], g); }
  g.userData.update = d => ws.forEach(([w, r]) => w.rotation.z = -d / r); g.traverse(m => { if (m.isMesh) m.castShadow = m.receiveShadow = true; }); return g; }
export function carriage(o = {}) { const g = new THREE.Group(), body = mat(o.col ?? 0x1e2a3a, .5, .3), gold = mat(0xc9a24d, .3, .9);
  const b = mesh(new THREE.BoxGeometry(1.8, 1.25, 1.35), body, [0, 1.75, 0], [0, 0, 0], g); mesh(new THREE.BoxGeometry(1.9, .08, 1.45), gold, [0, 2.4, 0], [0, 0, 0], g);
  for (const z of [-.68, .68]) { mesh(new THREE.BoxGeometry(.6, .5, .02), mat(0x2a3440, .1, .5), [.3, 1.95, z], [0, 0, 0], g); if (o.arms) mesh(new THREE.CircleGeometry(.14, 16), gold, [-.4, 1.7, z * 1.01], [0, z > 0 ? 0 : Math.PI, 0], g); }
  mesh(new THREE.BoxGeometry(.6, .1, 1.3), body, [1.35, 1.6, 0], [0, 0, 0], g); mesh(new THREE.BoxGeometry(.3, .5, 1.1), body, [1.55, 1.9, 0], [0, 0, 0], g);
  const ws = []; for (const [x, r] of [[-.75, .7], [.95, .55]]) for (const z of [-.8, .8]) { const w = wheel(r, 0x2a1e14); w.position.set(x, r, z); g.add(w); ws.push([w, r]); }
  for (const z of [-.35, .35]) mesh(new THREE.BoxGeometry(2.6, .06, .06), mat(0x2a1e14, .8), [2.5, 1.0, z], [0, 0, .05], g);
  g.userData.update = d => ws.forEach(([w, r]) => w.rotation.z = -d / r); g.traverse(m => { if (m.isMesh) m.castShadow = m.receiveShadow = true; }); return g; }
// funeral chariot of 1840 (simplified): gilded platform, draped coffin, figures of victory
export function chariot() { const g = new THREE.Group(), gold = mat(0xd8b04a, .3, .85), purple = mat(0x4a1a5a, .8), blackM = mat(0x16121a, .8);
  mesh(new THREE.BoxGeometry(6.4, .5, 2.4), gold, [0, 1.7, 0], [0, 0, 0], g); mesh(new THREE.BoxGeometry(6.0, .9, 2.1), purple, [0, 2.3, 0], [0, 0, 0], g); mesh(new THREE.BoxGeometry(5.0, .5, 1.8), gold, [0, 3.0, 0], [0, 0, 0], g);
  for (let i = 0; i < 6; i++) { const x = -2.1 + i * .84; mesh(new THREE.SphereGeometry(.07, 8, 6), gold, [x, 2.3, 1.06], [0, 0, 0], g); mesh(new THREE.SphereGeometry(.07, 8, 6), gold, [x, 2.3, -1.06], [0, 0, 0], g); }
  const cof = mesh(new THREE.BoxGeometry(2.6, .7, 1.0), purple, [0, 3.6, 0], [0, 0, 0], g); mesh(new THREE.BoxGeometry(2.7, .06, 1.1), gold, [0, 3.98, 0], [0, 0, 0], g);
  const shroud = mesh(new THREE.BoxGeometry(2.9, .5, 1.5), mat(0x5a1a6a, .9), [0, 3.4, 0], [0, 0, 0], g); for (const s of [-1, 1]) for (let k = 0; k < 3; k++) mesh(new THREE.BoxGeometry(.3, .25, .02), gold, [-.9 + k * .9, 3.4, s * .76], [0, 0, 0], g);
  const crown = new THREE.Group(); crown.position.set(0, 4.05, 0); g.add(crown); mesh(new THREE.CylinderGeometry(.18, .2, .14, 14), gold, [0, .07, 0], [0, 0, 0], crown); mesh(new THREE.SphereGeometry(.08, 8, 6), gold, [0, .2, 0], [0, 0, 0], crown);
  for (const x of [-2.6, 2.6]) for (const z of [-.85, .85]) { mesh(new THREE.CylinderGeometry(.12, .14, 1.0, 10), gold, [x, 3.7, z], [0, 0, 0], g); mesh(new THREE.SphereGeometry(.16, 10, 8), gold, [x, 4.3, z], [0, 0, 0], g); }
  const ws = []; for (const x of [-2.4, 2.4]) for (const z of [-1.3, 1.3]) { const w = wheel(.75, 0x8a6a2a); w.position.set(x, .75, z); g.add(w); ws.push(w); } mesh(new THREE.BoxGeometry(5.4, .3, .3), blackM, [0, 1.2, 0], [0, 0, 0], g);
  g.userData.update = d => ws.forEach(w => w.rotation.z = -d / .75); g.traverse(m => { if (m.isMesh) m.castShadow = m.receiveShadow = true; }); return g; }
// sailing brig (faces +x)
export function brig(o = {}) { const g = new THREE.Group(), hull = mat(o.hull ?? 0x2a2018, .8), stripe = mat(o.stripe ?? 0xc8a050, .7), sailM = mat(0xece4cc, .95, 0, { side: THREE.DoubleSide });
  const sh = new THREE.Shape(); sh.moveTo(-9, 2.6); sh.lineTo(-9.4, 1.0); sh.quadraticCurveTo(-8, -1.2, -4, -1.4); sh.lineTo(5, -1.4); sh.quadraticCurveTo(9, -1.0, 10.5, 2.8); sh.lineTo(-9, 2.6);
  const hg = new THREE.ExtrudeGeometry(sh, { depth: 4.4, bevelEnabled: true, bevelThickness: .4, bevelSize: .3, bevelSegments: 3 }); hg.translate(0, 0, -2.2); const hm = mesh(hg, hull, [0, 0, 0], [0, 0, 0], g);
  mesh(new THREE.BoxGeometry(19.4, .25, 5.25), stripe, [.4, 1.9, 0], [0, 0, 0], g); mesh(new THREE.BoxGeometry(18, .2, 4.6), mat(0x8a7454, .9), [.4, 2.55, 0], [0, 0, 0], g);
  for (let i = 0; i < 7; i++) for (const s of [-1, 1]) mesh(new THREE.BoxGeometry(.4, .3, .05), mat(0x0e0c0a, .8), [-6 + i * 2, 1.9, s * 2.72], [0, 0, 0], g);
  mesh(new THREE.BoxGeometry(3, 1.2, 4.6), hull, [-7.6, 3.2, 0], [0, 0, 0], g); mesh(new THREE.CylinderGeometry(.12, .12, 6, 8), mat(0x5a4028, .8), [12.5, 3.6, 0], [0, 0, -1.2], g);
  const sails = []; for (const [mx, mh] of [[-2.5, 15], [4.5, 16]]) { mesh(new THREE.CylinderGeometry(.18, .24, mh, 10), mat(0x5a4028, .8), [mx, mh / 2 + 2.4, 0], [0, 0, 0], g);
    for (const [y, w, h] of [[6.5, 9, 3.6], [10.4, 7.4, 3.2], [13.8, 5.6, 2.6]]) { mesh(new THREE.CylinderGeometry(.09, .09, w + .6, 6), mat(0x5a4028, .8), [mx + .2, y + h / 2 + 2.4, 0], [Math.PI / 2, 0, 0], g); const sg = new THREE.PlaneGeometry(w, h, 8, 4); const p = sg.attributes.position; for (let i = 0; i < p.count; i++) { const zz = p.getX(i) / (w / 2); p.setZ(i, (1 - zz * zz) * .7 * (1 - Math.abs(p.getY(i)) / h)); } sg.computeVertexNormals(); const s = mesh(sg, sailM, [mx + .3, y + 2.4, 0], [0, Math.PI / 2, 0], g); sails.push(s); } }
  for (const [a, b] of [[[12.5, 6, 0], [4.5, 18, 0]], [[4.5, 18, 0], [-2.5, 17, 0]], [[-2.5, 17, 0], [-9, 4, 0]]]) { const A = V3(...a), B = V3(...b), d = B.clone().sub(A), len = d.length(); const ln = mesh(new THREE.CylinderGeometry(.03, .03, len, 4), mat(0x2a2018, .9), A.clone().add(B).multiplyScalar(.5).toArray(), [0, 0, 0], g); ln.quaternion.setFromUnitVectors(V3(0, 1, 0), d.normalize()); }
  if (o.flag) { const f = o.flag; f.position.set(-9.6, 7.2, 0); mesh(new THREE.CylinderGeometry(.05, .05, 4, 6), mat(0x3a2a1e, .8), [-9.6, 5.2, 0], [0, 0, 0], g); f.rotation.y = Math.PI; g.add(f); g.userData.flag = f; }
  g.userData.sails = sails; g.traverse(m => { if (m.isMesh) m.castShadow = m.receiveShadow = true; }); return g; }
// ---------- small props ----------
export function tent(o = {}) { const g = new THREE.Group(), cl = mat(o.col ?? 0xe0d6bc, .95, 0, { side: THREE.DoubleSide }); const sh = new THREE.Shape(); sh.moveTo(-1.3, 0); sh.lineTo(0, 1.8); sh.lineTo(1.3, 0); sh.lineTo(-1.3, 0);
  const geo = new THREE.ExtrudeGeometry(sh, { depth: 3, bevelEnabled: false }); geo.translate(0, 0, -1.5); mesh(geo, cl, [0, 0, 0], [0, Math.PI / 2, 0], g); mesh(new THREE.BoxGeometry(.04, .02, .8), mat(0x1a140e, 1), [1.505, .5, 0], [0, 0, 0], g).visible = false;
  const door = new THREE.Shape(); door.moveTo(-.5, 0); door.lineTo(0, 1.1); door.lineTo(.5, 0); door.lineTo(-.5, 0); mesh(new THREE.ShapeGeometry(door), mat(0x1a140e, 1), [1.51, 0.01, 0], [0, Math.PI / 2, 0], g); return g; }
export function campfire(o = {}) { const g = new THREE.Group(); for (let i = 0; i < 5; i++) mesh(new THREE.CylinderGeometry(.05, .05, .7, 6), mat(0x3a2414, .9), [0, .07, 0], [Math.PI / 2, i * .6, .15], g); for (let i = 0; i < 9; i++) { const a = i / 9 * Math.PI * 2; mesh(new THREE.DodecahedronGeometry(.1, 0), mat(0x6a6460, .9), [Math.cos(a) * .45, .05, Math.sin(a) * .45], [i, i, 0], g); }
  const f = L.fire(10, .8); f.position.y = .05; g.add(f); g.userData.fire = f; return g; }
export function pot() { const g = new THREE.Group(); mesh(new THREE.CylinderGeometry(.22, .18, .3, 14), mat(0x2a2a2a, .5, .5), [0, .55, 0], [0, 0, 0], g); for (const x of [-.5, .5]) mesh(new THREE.CylinderGeometry(.025, .025, 1.0, 6), mat(0x3a2414, .9), [x, .5, 0], [0, 0, 0], g); mesh(new THREE.CylinderGeometry(.02, .02, 1.05, 6), mat(0x3a2414, .9), [0, 1.0, 0], [0, 0, Math.PI / 2], g); return g; }
export function musketStack(n = 4) { const g = new THREE.Group(); for (let i = 0; i < n; i++) { const m = musket(false); const a = i / n * Math.PI * 2; const h = new THREE.Group(); h.add(m); m.rotation.z = Math.PI / 2 - .26; m.position.set(-.18, .78, 0); h.rotation.y = a; g.add(h); } return g; }
export function table(w = 1.8, d = .9, col = 0x5a3218) { const g = new THREE.Group(), m = mat(col, .7); mesh(new THREE.BoxGeometry(w, .06, d), m, [0, .76, 0], [0, 0, 0], g); for (const x of [-w / 2 + .08, w / 2 - .08]) for (const z of [-d / 2 + .08, d / 2 - .08]) mesh(new THREE.BoxGeometry(.06, .73, .06), m, [x, .365, z], [0, 0, 0], g); return g; }
export function stool() { const g = new THREE.Group(), m = mat(0x5a3a20, .8); mesh(new THREE.CylinderGeometry(.18, .18, .05, 12), m, [0, .45, 0], [0, 0, 0], g); for (let i = 0; i < 3; i++) { const a = i / 3 * Math.PI * 2; mesh(new THREE.CylinderGeometry(.02, .02, .45, 6), m, [Math.cos(a) * .12, .22, Math.sin(a) * .12], [0, 0, 0], g); } return g; }
export function ledger(lines = 18, o = {}) { const cv = document.createElement('canvas'); cv.width = 1024; cv.height = 700; const x = cv.getContext('2d'); x.fillStyle = '#efe4c8'; x.fillRect(0, 0, 1024, 700); x.fillStyle = '#c8b898'; x.fillRect(506, 0, 12, 700);
  x.strokeStyle = 'rgba(120,90,60,.5)'; for (let i = 0; i < lines; i++) for (const s of [0, 1]) { x.beginPath(); x.moveTo(40 + s * 512, 80 + i * 34); x.lineTo(470 + s * 512, 80 + i * 34); x.stroke(); }
  x.fillStyle = '#2a1a10'; x.font = 'italic 22px DejaVu Serif, serif'; const r = rng(o.seed || 3); for (let i = 0; i < (o.filled ?? 12); i++) { const s = i % 2, row = Math.floor(i / 2); x.fillText(['Dubois, Jean', 'Martin, Pierre', 'Lefèvre, Louis', 'Moreau, Jacques', 'Girard, Antoine', 'Roux, François', 'Bernard, Michel', 'Petit, Étienne', 'Durand, Joseph', 'Leroy, Charles', 'Fournier, Henri', 'Garnier, Claude'][i % 12] + '  —  ' + ['45e Ligne', '2e Grenad.', '8e Hussards', '13e Léger', '1er Art.', '61e Ligne'][Math.floor(r() * 6)], 50 + s * 512, 72 + row * 68 + 34 * s); }
  if (o.title) { x.font = 'bold 28px DejaVu Serif, serif'; x.fillText(o.title, 60, 48); }
  const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; const g = new THREE.Group(); const p = L.plate(.62, .42, t, g, [0, .003, 0], [-Math.PI / 2, 0, 0]); mesh(new THREE.BoxGeometry(.64, .02, .44), mat(0x4a1a12, .7), [0, -.008, 0], [0, 0, 0], g); return g; }
export function inkwell() { const g = new THREE.Group(); mesh(new THREE.CylinderGeometry(.03, .035, .05, 12), mat(0x14141a, .2, .3), [0, .025, 0], [0, 0, 0], g); const q = mesh(new THREE.ConeGeometry(.012, .3, 5), mat(0xf0ece0, .9), [.02, .16, 0], [0, 0, -.35], g); g.userData.quill = q; return g; }
export function quill() { const g = new THREE.Group(); mesh(new THREE.CylinderGeometry(.002, .005, .1, 5), mat(0xe8e2d0, .8), [0, .05, 0], [0, 0, 0], g); const v = mesh(new THREE.PlaneGeometry(.035, .2), mat(0xf4f0e6, .9, 0, { side: THREE.DoubleSide }), [.01, .18, 0], [0, 0, .08], g); return g; }
export function chairN(col = 0x4a2a16) { const g = new THREE.Group(), m = mat(col, .7); mesh(new THREE.BoxGeometry(.46, .05, .46), m, [0, .46, 0], [0, 0, 0], g); for (const [x, z] of [[-.2, -.2], [.2, -.2], [-.2, .2], [.2, .2]]) mesh(new THREE.BoxGeometry(.04, .46, .04), m, [x, .23, z], [0, 0, 0], g); mesh(new THREE.BoxGeometry(.04, .55, .44), m, [-.21, .76, 0], [0, 0, 0], g); return g; }
export function lantern(lit = true) { const g = new THREE.Group(); mesh(new THREE.BoxGeometry(.14, .2, .14), mat(0x2a2a2a, .5, .5), [0, .1, 0], [0, 0, 0], g); const gl = mesh(new THREE.BoxGeometry(.11, .14, .11), new THREE.MeshBasicMaterial({ color: lit ? 0xffd080 : 0x444444 }), [0, .1, 0], [0, 0, 0], g); gl.userData.noToon = true; return g; }
export function torch() { const g = new THREE.Group(); mesh(new THREE.CylinderGeometry(.02, .025, .7, 6), mat(0x4a2e18, .9), [0, 0, 0], [0, 0, 0], g); const f = L.fire(8, .35); f.position.y = .33; g.add(f); g.userData.fire = f; return g; }
export function cane() { const g = new THREE.Group(); mesh(new THREE.CylinderGeometry(.012, .012, .92, 6), mat(0x3a2414, .6), [0, -.46, 0], [0, 0, 0], g); mesh(new THREE.SphereGeometry(.022, 8, 6), mat(0xc9a24d, .3, .9), [0, 0, 0], [0, 0, 0], g); return g; }
export function crutch() { const g = new THREE.Group(), m = mat(0x7a5a3a, .8); mesh(new THREE.CylinderGeometry(.015, .015, 1.25, 6), m, [0, -.6, 0], [0, 0, 0], g); mesh(new THREE.BoxGeometry(.22, .04, .05), m, [0, .02, 0], [0, 0, 0], g); return g; }
// medal (Saint Helena medal): bronze disc with portrait relief texture + crown + ribbon
export function medalTex(side = 'obv') { const cv = document.createElement('canvas'); cv.width = cv.height = 512; const x = cv.getContext('2d'); const g = x.createRadialGradient(220, 200, 20, 256, 256, 260); g.addColorStop(0, '#d8a060'); g.addColorStop(.6, '#a8743a'); g.addColorStop(1, '#6a4420'); x.fillStyle = g; x.fillRect(0, 0, 512, 512);
  x.strokeStyle = '#5a3a1a'; x.lineWidth = 14; x.beginPath(); x.arc(256, 256, 236, 0, 7); x.stroke(); x.strokeStyle = '#e8b878'; x.lineWidth = 4; x.beginPath(); x.arc(256, 256, 226, 0, 7); x.stroke();
  x.fillStyle = '#4a2e14'; x.font = 'bold 34px DejaVu Serif, serif'; x.textAlign = 'center';
  if (side === 'obv') { const txt = 'NAPOLEON  I  EMPEREUR'; for (let i = 0; i < txt.length; i++) { const a = -Math.PI * .92 + i / (txt.length - 1) * Math.PI * .84; x.save(); x.translate(256 + Math.cos(a) * 190, 256 + Math.sin(a) * 190); x.rotate(a + Math.PI / 2); x.fillText(txt[i], 0, 0); x.restore(); }
    x.save(); x.translate(256, 268); const hg = x.createLinearGradient(-90, -120, 100, 130); hg.addColorStop(0, '#f0c080'); hg.addColorStop(.55, '#c08848'); hg.addColorStop(1, '#7a4a20'); x.fillStyle = hg; x.beginPath();
    x.moveTo(-58, 132); x.bezierCurveTo(-62, 95, -78, 60, -80, 20); x.bezierCurveTo(-86, -60, -40, -112, 18, -108); x.bezierCurveTo(58, -104, 74, -70, 72, -40); x.lineTo(80, -18); x.bezierCurveTo(92, 0, 100, 6, 92, 12); x.lineTo(80, 14); x.bezierCurveTo(84, 22, 80, 28, 76, 30); x.bezierCurveTo(82, 36, 80, 42, 74, 46); x.bezierCurveTo(80, 60, 74, 76, 50, 80); x.bezierCurveTo(40, 92, 40, 110, 44, 132); x.closePath(); x.fill();
    x.strokeStyle = 'rgba(80,45,15,.9)'; x.lineWidth = 4; x.stroke(); x.strokeStyle = 'rgba(255,230,180,.6)'; x.lineWidth = 3; x.beginPath(); x.moveTo(62, -40); x.bezierCurveTo(70, -20, 84, -6, 90, 6); x.stroke();
    x.fillStyle = 'rgba(90,50,20,.75)'; x.beginPath(); x.ellipse(-10, 8, 12, 18, .2, 0, 7); x.fill(); x.beginPath(); x.ellipse(50, -28, 9, 4, 0, 0, 7); x.fill(); x.fillRect(58, 36, 14, 3);
    for (let i = 0; i < 11; i++) { const a2 = -2.6 + i * .22, rx = Math.cos(a2) * 82, ry = Math.sin(a2) * 78 - 20; x.save(); x.translate(rx, ry); x.rotate(a2 + 1.2); const lg = x.createLinearGradient(-14, 0, 14, 0); lg.addColorStop(0, '#e8b070'); lg.addColorStop(1, '#8a5a28'); x.fillStyle = lg; x.beginPath(); x.ellipse(0, 0, 16, 7, 0, 0, 7); x.fill(); x.strokeStyle = 'rgba(80,45,15,.8)'; x.lineWidth = 2; x.stroke(); x.restore(); }
    x.strokeStyle = 'rgba(80,45,15,.8)'; x.lineWidth = 3; x.beginPath(); x.moveTo(-84, 30); x.quadraticCurveTo(-100, 50, -92, 78); x.moveTo(-80, 34); x.quadraticCurveTo(-70, 60, -80, 84); x.stroke(); x.restore(); }
  else { x.font = 'bold 30px DejaVu Serif, serif'; ['CAMPAGNES', 'DE 1792', 'À 1815'].forEach((s, i) => x.fillText(s, 256, 180 + i * 44)); x.font = 'italic 22px DejaVu Serif, serif'; ['À SES COMPAGNONS DE GLOIRE', 'SA DERNIÈRE PENSÉE', 'STE HÉLÈNE 5 MAI 1821'].forEach((s, i) => x.fillText(s, 256, 340 + i * 32)); }
  const t = new THREE.CanvasTexture(x.canvas); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; t.center.set(.5, .5); t.rotation = Math.PI / 2; return t; }
export function medal(o = {}) { const g = new THREE.Group(), br = new THREE.MeshToonMaterial({ color: 0xc8904a, gradientMap: GRAD });
  const disc = new THREE.Mesh(new THREE.CylinderGeometry(.5, .5, .06, 48), [new THREE.MeshToonMaterial({ color: 0x8a5a2a, gradientMap: GRAD }), new THREE.MeshBasicMaterial({ map: medalTex('obv') }), new THREE.MeshBasicMaterial({ map: medalTex('rev') })]); disc.rotation.x = Math.PI / 2; disc.userData.noToon = true; g.add(disc);
  const ring = mesh(new THREE.TorusGeometry(.5, .035, 10, 48), br, [0, 0, 0], [0, 0, 0], g); ring.userData.noToon = true;
  const crown = new THREE.Group(); crown.position.y = .62; g.add(crown); mesh(new THREE.CylinderGeometry(.2, .16, .16, 16), br, [0, 0, 0], [0, 0, 0], crown).userData.noToon = true; for (let i = 0; i < 5; i++) { const a = (i - 2) * .45; mesh(new THREE.SphereGeometry(.045, 8, 6), br, [Math.sin(a) * .16, .14, Math.cos(a) * .05], [0, 0, 0], crown).userData.noToon = true; } mesh(new THREE.SphereGeometry(.06, 10, 8), br, [0, .24, 0], [0, 0, 0], crown).userData.noToon = true;
  mesh(new THREE.TorusGeometry(.06, .015, 8, 16), br, [0, .36, 0], [0, 0, 0], crown).userData.noToon = true;
  const rcv = document.createElement('canvas'); rcv.width = 64; rcv.height = 128; const rx = rcv.getContext('2d'); rx.fillStyle = '#2a7a44'; rx.fillRect(0, 0, 64, 128); rx.fillStyle = '#b8241c'; for (const xx of [10, 20, 31, 42, 52]) rx.fillRect(xx, 0, 3, 128); const rt = new THREE.CanvasTexture(rcv); rt.colorSpace = THREE.SRGBColorSpace;
  const rib = mesh(new THREE.BoxGeometry(.7, 1.1, .02), new THREE.MeshToonMaterial({ map: rt, gradientMap: GRAD }), [0, 1.6, -.02], [0, 0, 0], g); rib.userData.noToon = true; g.userData.ribbon = rib; g.userData.disc = disc; return g; }
