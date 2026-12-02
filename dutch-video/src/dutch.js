// ===================== dutch.js: people, props and buildings for the 1672 water-line film =====================
import * as L from './lib3.js';
import { buildFace } from './face.js';
const { THREE, mesh, mat, rng, lerp, clamp, GRAD } = L;
const V3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
// standard material: toonify() converts it to cel shading and adds outlines; ptoon = true toon material (no outline)
export const toon = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: .9, ...o });
export const ptoon = (c, o = {}) => new THREE.MeshToonMaterial({ color: c, gradientMap: GRAD, ...o });
export const TT = (lines, o = {}) => { const sz = o.size || 64, h = o.h || 256; return L.textTex(lines.map((s, i) => [s, sz, h / 2 + (i - (lines.length - 1) / 2) * sz * 1.15 + sz * .35, o.font]), o); };
const ds = m => { m.side = THREE.DoubleSide; return m; };

// ---------------- people ----------------
const SKIN = [0xe0b090, 0xd8a27a, 0xe8bc9a, 0xc8906c, 0xdcae8a];
export const KIT = {
  farmer: { coat: [0x6a5a44, 0x4a4a50, 0x5a4a3a, 0x3e4a5a, 0x7a6a50], low: [0x4a3e30, 0x3a3a3a, 0x5a5040], hat: ['felt', 'cap', 'felt', 'none'], shoe: 0x8a6a40, short: true },
  woman: { coat: [0x3a2a2a, 0x2a3040, 0x4a3a2e, 0x5a2a2a], low: [0x3a3040, 0x5a3a2a, 0x2a2a3a, 0x6a4a3a], hat: ['bonnet'], skirt: true, apron: true },
  french: { coat: [0xd8d4c6], low: [0xb8b4a6], cuff: 0x2a3a7a, hat: ['felt', 'felt', 'tricorn'], hatC: 0x1e1a18, musket: true, bandolier: true },
  dutch: { coat: [0x7a7a72, 0x3a4a6a, 0x8a3a2e, 0x6a6a62], low: [0x4a4a46, 0x3a3a40], cuff: 0xd87a1e, hat: ['felt', 'felt', 'tricorn'], hatC: 0x1e1a18, sash: 0xe8761a, musket: true, bandolier: true },
  official: { coat: [0x1a1a1e, 0x222228], low: [0x1a1a1e], hat: ['tall'], hatC: 0x141414, collar: true },
  william: { coat: [0xc8a870], low: [0x6a4a30], cuff: 0x8a2a1e, hat: ['none'], sash: 0xf07a12, armor: true, longHair: 0x3a2618 },
  marshal: { coat: [0xe8e4d8], low: [0x8a2a24], cuff: 0x1e2a6a, hat: ['plume'], hatC: 0x1a1a1a, sash: 0xf2f0ea, longHair: 0x6a5a48, armor: true },
  spanish: { coat: [0x8a2a24, 0xb8902a], low: [0x4a3a2a], hat: ['morion'], armor: true },
  beggar: { coat: [0x4a4a3a, 0x5a4a34], low: [0x3a3a30], hat: ['felt'], hatC: 0x2a2620 },
  modern: { coat: [0x3a6a9a, 0xc83a2a, 0x4a8a4a, 0xe8e4d8], low: [0x2a3a5a, 0x3a3a3a], hat: ['none'], short: true },
};
export function figure(o = {}) {
  const k = { ...KIT[o.u || 'farmer'], ...(o.kit || {}) }, r = rng((o.seed || 1) * 17 + 5), g = new THREE.Group(), pick = a => a[Math.floor(r() * a.length)];
  const skinC = o.skin ?? pick(SKIN), skin = mat(skinC, .62), hairC = o.hairC ?? pick([0x2a1a12, 0x4a2e1c, 0x6a4a2a, 0x8a6a3a, 0x3a2a20, 0xb89a6a]);
  const coatC = o.coat ?? pick(k.coat), lowC = o.low ?? pick(k.low), coat = mat(coatC, .9), coatDk = mat(new THREE.Color(coatC).multiplyScalar(.75), .9), low = mat(lowC, .9);
  const stock = mat(o.stock ?? (k.skirt ? 0x2a2a2a : (o.u === 'french' ? 0xd0ccc0 : 0x7a7468)), .9), shoe = mat(k.shoe ?? 0x1a1410, .6), cuffM = mat(k.cuff ?? new THREE.Color(coatC).multiplyScalar(.82).getHex(), .85);
  // legs: breeches to the knee, stockings, shoes / clogs
  const pelvis = new THREE.Group(); pelvis.position.y = .95; g.add(pelvis);
  const legs = [-1, 1].map(s => { const hip = new THREE.Group(); hip.rotation.order = 'ZXY'; hip.position.set(0, 0, s * .095); pelvis.add(hip);
    mesh(new THREE.CylinderGeometry(.085, .07, .46, 12), k.skirt ? stock : low, [0, -.23, 0], [0, 0, 0], hip);
    const knee = new THREE.Group(); knee.position.y = -.46; hip.add(knee);
    mesh(new THREE.CylinderGeometry(.06, .048, .42, 12), stock, [0, -.21, 0], [0, 0, 0], knee);
    const clog = k.shoe !== undefined; const ft = mesh(new THREE.BoxGeometry(clog ? .29 : .25, clog ? .09 : .065, clog ? .12 : .1), shoe, [.055, clog ? -.43 : -.44, 0], [0, 0, 0], knee);
    if (!k.skirt) mesh(new THREE.CylinderGeometry(.072, .072, .05, 12), low, [0, -.02, 0], [0, 0, 0], knee);   // breeches band at knee
    if (o.boots) { mesh(new THREE.CylinderGeometry(.075, .065, .36, 12), mat(0x2a1a10, .5), [0, -.24, 0], [0, 0, 0], knee); mesh(new THREE.CylinderGeometry(.1, .08, .12, 12), mat(0x2a1a10, .5), [0, -.03, 0], [0, 0, 0], knee); }
    return { hip, knee }; });
  // torso: fitted coat / bodice
  const spine = new THREE.Group(); spine.position.y = .95; g.add(spine);
  const prof = [[0, -.08], [.2, -.08], [.205, .05], [.2, .25], [.215, .42], [.19, .5], [.1, .535], [0, .54]];
  const tor = mesh(new THREE.LatheGeometry(prof.map(p => new THREE.Vector2(p[0], p[1])), 20), coat, [0, 0, 0], [0, 0, 0], spine); tor.scale.set(.78, 1, 1);
  // coat skirt (long coat to the knee) or long skirt for women; hangs from the pelvis
  let skirt = null, lap = null;
  if (k.skirt) { skirt = mesh(new THREE.CylinderGeometry(.19, .3, .9, 18, 1, true), ds(low), [0, -.45, 0], [0, 0, 0], pelvis); skirt.scale.set(.85, 1, 1);
    if (k.apron) { const ap = mesh(new THREE.CylinderGeometry(.195, .305, .78, 12, 1, true, Math.PI / 2 - .7, 1.4), ds(mat(0xece8de, .9)), [0, -.42, 0], [0, 0, 0], pelvis); ap.scale.set(.88, 1, 1.02); skirt.userData.ap = ap; } }
  else if (!k.short) { skirt = mesh(new THREE.CylinderGeometry(.2, .29, .5, 18, 1, true), ds(coat), [0, -.24, 0], [0, 0, 0], pelvis); skirt.scale.set(.82, 1, 1.05); }
  else mesh(new THREE.CylinderGeometry(.17, .19, .18, 16), low, [0, -.05, 0], [0, 0, 0], pelvis).scale.set(.8, 1, 1.1);
  if (skirt) { lap = mesh(new THREE.BoxGeometry(.5, .14, .4), k.skirt ? low : coat, [.22, -.02, 0], [0, 0, 0], pelvis); lap.visible = false; }
  // buttons, belt, collar, bandolier, sash, breastplate
  if (!k.skirt) for (let i = 0; i < 5; i++) mesh(new THREE.SphereGeometry(.012, 6, 5), mat(0xc9a24d, .3, .8), [.165, .45 - i * .1, 0], [0, 0, 0], spine);
  mesh(new THREE.TorusGeometry(.2, .022, 6, 24), mat(k.skirt ? 0x2a1a12 : 0x3e2a1a, .6), [0, -.02, 0], [Math.PI / 2, 0, 0], spine).scale.set(.82, 1, 1);
  if (k.collar) mesh(new THREE.BoxGeometry(.03, .1, .16), mat(0xf4f2ec, .8), [.15, .5, 0], [0, 0, -.25], spine);
  if (k.skirt) { mesh(new THREE.BoxGeometry(.05, .14, .26), mat(0xece8de, .9), [.13, .47, 0], [0, 0, -.35], spine); }
  if (k.bandolier) { const b = mesh(new THREE.BoxGeometry(.03, .72, .05), mat(0x4a3018, .7), [.165, .25, 0], [-.62, 0, 0], spine); for (let i = 0; i < 5; i++) mesh(new THREE.CylinderGeometry(.018, .018, .07, 6), mat(0x6a4a2a, .7), [.19, .43 - i * .085, -.2 + i * .07 + .1], [0, 0, 0], spine); }
  if (k.sash) { mesh(new THREE.TorusGeometry(.205, .04, 6, 24), mat(k.sash, .7), [0, .04, 0], [Math.PI / 2, 0, 0], spine).scale.set(.84, 1, 1); mesh(new THREE.BoxGeometry(.04, .22, .07), mat(k.sash, .7), [.12, -.08, .13], [0, 0, .15], spine);
    if (o.officer || o.u === 'william' || o.u === 'marshal') mesh(new THREE.BoxGeometry(.035, .78, .07), mat(k.sash, .7), [.17, .25, 0], [.62, 0, 0], spine); }
  if (k.armor) { const bp = mesh(new THREE.SphereGeometry(.2, 16, 10, 0, Math.PI * 2, Math.PI * .3, Math.PI * .45), mat(0x9aa0a8, .3, .85), [0, .28, 0], [0, 0, 0], spine); bp.scale.set(.86, 1.05, 1.04); }
  // arms with turned-back cuffs
  const arms = [-1, 1].map(s => { const sh = new THREE.Group(); sh.position.set(0, .46, s * .2); spine.add(sh);
    mesh(new THREE.SphereGeometry(.068, 10, 8), coat, [0, 0, 0], [0, 0, 0], sh); mesh(new THREE.CylinderGeometry(.062, .056, .3, 10), coat, [0, -.16, 0], [0, 0, 0], sh);
    const el = new THREE.Group(); el.position.y = -.31; sh.add(el);
    mesh(new THREE.CylinderGeometry(.054, .048, .27, 10), k.skirt && !o.longSleeve ? skin : coat, [0, -.13, 0], [0, 0, 0], el);
    if (!k.skirt && !k.short) mesh(new THREE.CylinderGeometry(.07, .066, .1, 10), cuffM, [0, -.21, 0], [0, 0, 0], el);
    const hand = mesh(new THREE.CapsuleGeometry(.03, .05, 4, 8), skin, [.005, -.3, 0], [0, 0, 0], el); hand.scale.set(1.1, 1, .7);
    return { sh, el, hand }; });
  // head
  const neck = new THREE.Group(); neck.position.y = .56; spine.add(neck);
  mesh(new THREE.CylinderGeometry(.05, .055, .1, 10), skin, [0, .02, 0], [0, 0, 0], neck);
  const head = new THREE.Group(); head.position.y = .115; neck.add(head);
  const fem = !!k.skirt; buildFace(head, { seed: o.seed || 1, skin: skinC, hair: hairC, eye: pick(['#4a3a22', '#4a6a7a', '#3a4a2a', '#5a7a9a']), beard: o.beard ?? (fem ? 0 : r() < .25 ? .3 + r() * .5 : 0), noMustache: o.noMustache ?? (fem || r() < .45), y0: .02 });
  const hairM = mat(k.longHair ?? hairC, .85);
  const cap = mesh(new THREE.SphereGeometry(.112, 16, 10, 0, Math.PI * 2, 0, Math.PI * .5), hairM, [-.012, .055, 0], [0, 0, -.12], head); cap.scale.set(1.04, .8, 1);
  if (k.longHair || o.longHair) { for (const s of [-1, 1]) { const lh = mesh(new THREE.CapsuleGeometry(.05, .16, 4, 8), hairM, [-.035, -.05, s * .095], [0, 0, .1], head); lh.scale.set(1, 1, .8); } mesh(new THREE.CapsuleGeometry(.07, .12, 4, 8), hairM, [-.09, -.05, 0], [0, 0, 0], head).scale.set(.8, 1, 1.3); }
  const hat = o.hat ?? pick(k.hat), hatC = mat(o.hatC ?? k.hatC ?? pick([0x2a2620, 0x3a3228, 0x1e1c1a, 0x4a3e2e]), .9);
  if (hat === 'felt' || hat === 'plume') { mesh(new THREE.CylinderGeometry(.1, .115, .12, 18), hatC, [-.005, .155, 0], [0, 0, 0], head); const br = mesh(new THREE.CylinderGeometry(.205, .205, .012, 22), hatC, [0, .098, 0], [0, 0, 0], head); br.rotation.x = (r() - .5) * .25; br.rotation.z = .08 + (o.u === 'french' ? .12 : 0);
    mesh(new THREE.CylinderGeometry(.117, .117, .025, 18), mat(0x0c0a08, .7), [-.005, .11, 0], [0, 0, 0], head);
    if (hat === 'plume') { const pl = mesh(new THREE.SphereGeometry(.09, 10, 8), mat(0xf4f2ec, .9), [-.02, .19, .09], [0, 0, 0], head); pl.scale.set(1.8, .5, .7); pl.rotation.y = .4; } }
  if (hat === 'tricorn') { mesh(new THREE.CylinderGeometry(.1, .112, .1, 18), hatC, [-.005, .15, 0], [0, 0, 0], head); const tb = mesh(new THREE.CylinderGeometry(.21, .15, .075, 3, 1, true), ds(hatC.clone()), [0, .125, 0], [0, Math.PI / 2, 0], head); tb.userData.noOutline = true;
    const tbo = mesh(new THREE.CylinderGeometry(.212, .212, .012, 3), mat(0xc9a24d, .4, .5), [0, .163, 0], [0, Math.PI / 2, 0], head); tbo.scale.setScalar(1); tbo.visible = o.u === 'dutch' && (o.officer || false); }
  if (hat === 'tall') { mesh(new THREE.CylinderGeometry(.095, .11, .2, 18), hatC, [-.005, .2, 0], [0, 0, 0], head); mesh(new THREE.CylinderGeometry(.18, .18, .012, 22), hatC, [0, .1, 0], [0, 0, 0], head); }
  if (hat === 'cap') { mesh(new THREE.CylinderGeometry(.115, .12, .07, 16), hatC, [-.01, .12, 0], [0, 0, -.12], head); mesh(new THREE.CylinderGeometry(.08, .08, .01, 14, 1, false, 0, Math.PI), hatC, [.08, .093, 0], [0, 0, -.06], head); }
  if (hat === 'bonnet') { const bn = mesh(new THREE.SphereGeometry(.128, 16, 10, -Math.PI * .62, Math.PI * 1.24, 0, Math.PI * .62), ds(mat(0xf4f2ec, .8)), [-.01, .045, 0], [0, 0, 0], head); bn.scale.set(1.05, 1, 1.05); }
  if (hat === 'morion') { const mh = mesh(new THREE.SphereGeometry(.13, 16, 10, 0, Math.PI * 2, 0, Math.PI * .5), mat(0xb8bcc4, .3, .85), [0, .08, 0], [0, 0, 0], head); mh.scale.set(1.1, 1.15, 1); mesh(new THREE.BoxGeometry(.24, .07, .015), mat(0xb8bcc4, .3, .85), [0, .2, 0], [0, 0, 0], head); const brm = mesh(new THREE.TorusGeometry(.16, .015, 6, 24), mat(0xb8bcc4, .3, .85), [0, .085, 0], [Math.PI / 2, 0, 0], head); brm.scale.set(1.25, 1, 1); }
  // carried props
  const U = g.userData;
  if (o.musket ?? (k.musket && !o.pike)) { const gun = L.lowRifle(false); gun.scale.set(1.18, 1.1, 1.1); const hd = new THREE.Group(); hd.add(gun); hd.quaternion.setFromUnitVectors(V3(1, 0, 0), V3(-.12, .86, .5).normalize()); hd.position.set(-.24, .08, 0); spine.add(hd); U.rifle = hd; }
  const handTool = (obj) => { const hg = new THREE.Group(); hg.position.set(.005, -.3, 0); arms[1].el.add(hg); hg.add(obj); return hg; };
  if (o.pike) { const p = new THREE.Group(); mesh(new THREE.CylinderGeometry(.018, .022, 4.5, 6), mat(0x8a6a44, .8), [0, 1.3, 0], [0, 0, 0], p); mesh(new THREE.ConeGeometry(.03, .22, 4), mat(0xc8ccd2, .25, .9), [0, 3.66, 0], [0, 0, 0], p); U.pike = handTool(p); }
  if (o.torch) { const p = new THREE.Group(); mesh(new THREE.CylinderGeometry(.025, .02, .8, 6), mat(0x5a3a1e, .9), [0, .1, 0], [0, 0, 0], p); mesh(new THREE.CylinderGeometry(.045, .03, .14, 8), mat(0x2a1a10, 1), [0, .52, 0], [0, 0, 0], p); const f = L.fire(7, .5); f.position.y = .55; p.add(f); U.flame = f; U.torch = handTool(p); }
  if (o.fork) { const p = new THREE.Group(); mesh(new THREE.CylinderGeometry(.016, .018, 1.8, 6), mat(0x9a7a4a, .8), [0, .35, 0], [0, 0, 0], p); for (const z of [-.05, 0, .05]) mesh(new THREE.CylinderGeometry(.006, .004, .3, 4), mat(0x5a5a5e, .4, .7), [0, 1.38, z], [0, 0, 0], p); mesh(new THREE.BoxGeometry(.02, .02, .12), mat(0x5a5a5e, .4, .7), [0, 1.24, 0], [0, 0, 0], p); U.fork = handTool(p); }
  if (o.spade) { const p = new THREE.Group(); mesh(new THREE.CylinderGeometry(.016, .018, 1.2, 6), mat(0x9a7a4a, .8), [0, -.3, 0], [0, 0, 0], p); mesh(new THREE.BoxGeometry(.2, .28, .02), mat(0x5a5a5e, .4, .7), [0, -1.0, 0], [0, 0, 0], p); U.spade = handTool(p); }
  if (o.axe) { const p = new THREE.Group(); mesh(new THREE.CylinderGeometry(.016, .018, .85, 6), mat(0x9a7a4a, .8), [0, -.2, 0], [0, 0, 0], p); mesh(new THREE.BoxGeometry(.04, .16, .2), mat(0x5a5a5e, .4, .7), [0, -.58, .08], [0, 0, 0], p); U.axe = handTool(p); }
  if (o.sword) { mesh(new THREE.CylinderGeometry(.012, .012, .9, 6), mat(0x8a8a90, .3, .8), [-.05, -.4, -.2], [0, 0, -.35], spine); mesh(new THREE.BoxGeometry(.04, .02, .12), mat(0xc9a24d, .3, .8), [.08, .02, -.2], [0, 0, -.35], spine); }
  if (o.lantern) { const p = new THREE.Group(); mesh(new THREE.BoxGeometry(.12, .16, .12), mat(0xf0d090, .4, 0, { emissive: 0xffb050, emissiveIntensity: 1.6 }), [0, -.1, 0], [0, 0, 0], p); mesh(new THREE.ConeGeometry(.09, .06, 4), mat(0x2a2a26, .5), [0, .01, 0], [0, Math.PI / 4, 0], p); const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: L.FIRE_T, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, opacity: .5 })); sp.scale.setScalar(.7); sp.position.y = -.1; p.add(sp); U.lantern = handTool(p); }
  if (o.bundle) { const b = mesh(new THREE.SphereGeometry(.2, 10, 8), mat(0xb8a888, 1), [-.24, .28, 0], [0, 0, 0], spine); b.scale.set(.8, 1, 1); }
  U.rig = { legs, arms, spine, head, neck, pelvis }; U.skirt = skirt; U.lap = lap; U.fem = fem;
  U.pose = (t, p = {}) => {
    if (skirt) { skirt.visible = true; if (skirt.userData.ap) skirt.userData.ap.visible = true; lap.visible = false; }
    const sp = p.speed ?? 6.5, ph = t * sp + (o.seed || 0), w = p.walk ? Math.sin(ph) : 0, w2 = p.walk ? Math.sin(ph + Math.PI) : 0, amp = (p.run ? .85 : .5) * (fem ? .65 : 1) * (p.amp ?? 1);
    for (const l of legs) { l.hip.rotation.x = 0; }
    legs[0].hip.rotation.z = w * amp; legs[1].hip.rotation.z = w2 * amp;
    legs[0].knee.rotation.z = p.walk ? -Math.max(0, -Math.cos(ph)) * (p.run ? 1.3 : .8) : 0; legs[1].knee.rotation.z = p.walk ? -Math.max(0, Math.cos(ph)) * (p.run ? 1.3 : .8) : 0;
    const swing = p.walk ? (p.run ? .8 : .38) : 0;
    arms[0].sh.rotation.z = (p.armL ?? 0) - w * swing; arms[1].sh.rotation.z = (p.armR ?? 0) + w * swing;
    arms[0].sh.rotation.x = p.armLx ?? .1; arms[1].sh.rotation.x = -(p.armRx ?? .1);
    arms[0].el.rotation.z = (p.elL ?? 0) + (p.walk ? (p.run ? 1.1 : .25) : .1); arms[1].el.rotation.z = (p.elR ?? 0) + (p.walk ? (p.run ? 1.1 : .25) : .1);
    const bob = p.walk ? Math.abs(Math.cos(ph)) * (p.run ? .07 : .03) : Math.sin(t * 1.7 + (o.seed || 0)) * .004;
    pelvis.position.y = .95 + bob; spine.position.y = .95 + bob; spine.rotation.z = (p.lean ?? 0) + (p.walk ? (p.run ? .18 : .04) : 0); spine.rotation.x = 0; neck.rotation.z = 0;
    head.rotation.y = (p.look ?? 0) + Math.sin(t * .45 + (o.seed || 0) * 3) * .06; head.rotation.z = p.nod ?? 0;
  };
  U.pose(0);
  g.scale.setScalar(o.height || ((fem ? .93 : .97) + r() * .06)); if (o.child) { g.scale.setScalar(o.height || .6); head.scale.setScalar(1.25); }
  g.traverse(m => { if (m.isMesh) { m.castShadow = true; m.receiveShadow = true; } });
  g.traverse(o => { const ey = o.userData && o.userData.eyes; if (!ey || o.userData.eyeFix) return; o.userData.eyeFix = 1; const S0 = ey[0].geometry.parameters.radius / .14; ey.forEach((e, k) => { e.position.x += .09 * S0; e.scale.setScalar(1.15); const l = o.userData.lids && o.userData.lids[k]; if (l) { l.position.x += .09 * S0; l.scale.setScalar(1.15); } }); });
  return g;
}
// keep hand-held tools upright in world space (counter the arm/spine rotation)
const upright = (U, hg, tilt = 0) => { if (!hg) return; const r = U.rig; hg.rotation.set(0, 0, -(r.arms[1].sh.rotation.z + r.arms[1].el.rotation.z + r.spine.rotation.z) + tilt); };
// extra poses on top of L.pose / figure pose
export function act(m, t, k, p = {}) { const r = m.userData.rig, u = m.userData;
  if (k === 'sitSkirt' && u.skirt) { u.skirt.visible = false; if (u.skirt.userData.ap) u.skirt.userData.ap.visible = false; u.lap.visible = true; }
  if (k === 'dig') { const s = Math.sin(t * (p.rate || 3)); r.spine.rotation.z = -.45 - s * .12; r.arms[0].sh.rotation.z = 1.0 + s * .5; r.arms[1].sh.rotation.z = 1.1 + s * .5; r.arms[0].el.rotation.z = .4; r.arms[1].el.rotation.z = .4; r.head.rotation.z = -.4;
    if (u.spade) u.spade.rotation.set(0, 0, -(r.arms[1].sh.rotation.z + .4 + r.spine.rotation.z) + .45 + s * .2); }
  if (k === 'chop') { const s = Math.sin(t * (p.rate || 4.2)), up = Math.max(0, s); r.spine.rotation.z = -.35 - s * .15; r.arms[0].sh.rotation.z = .8 + s * 1.2; r.arms[1].sh.rotation.z = .9 + s * 1.2; r.arms[0].el.rotation.z = .3; r.arms[1].el.rotation.z = .3; r.head.rotation.z = -.4;
    r.legs[0].hip.rotation.z = .3; r.legs[1].hip.rotation.z = -.2; if (u.axe) u.axe.rotation.set(0, 0, Math.PI * .5 + up * .3); }
  if (k === 'raise') { r.arms[1].sh.rotation.z = 2.5 + Math.sin(t * (p.rate || 5)) * .25; r.arms[1].el.rotation.z = .3; r.arms[1].sh.rotation.x = -.2; upright(u, u.torch || u.fork || u.pike); }
  if (k === 'hold') { r.arms[1].sh.rotation.z = .35; r.arms[1].el.rotation.z = 1.0; upright(u, u.torch || u.fork || u.pike || u.lantern); }
  if (k === 'shake') { r.arms[1].sh.rotation.z = 1.9 + Math.sin(t * 9) * .35; r.arms[1].el.rotation.z = .9 + Math.sin(t * 9) * .3; r.arms[1].sh.rotation.x = -.25; upright(u, u.torch || u.fork || u.pike, .3 * Math.sin(t * 9)); }
  if (k === 'pikeUp') { r.arms[1].sh.rotation.z = .3; r.arms[1].el.rotation.z = .9; r.arms[0].sh.rotation.z = .5; r.arms[0].el.rotation.z = 1.1; upright(u, u.pike); }
  if (k === 'pikeLevel') { r.arms[1].sh.rotation.z = .6; r.arms[1].el.rotation.z = .6; r.arms[0].sh.rotation.z = 1.1; r.arms[0].el.rotation.z = .3; if (u.pike) u.pike.rotation.set(0, 0, -(1.2 + r.spine.rotation.z) - Math.PI / 2 + .1 + 1.2); }
  if (k === 'shoulder') { if (u.rifle) { u.rifle.quaternion.setFromUnitVectors(V3(1, 0, 0), V3(-.2, .97, 0).normalize()); u.rifle.position.set(-.03, .83, -.27); } r.arms[0].sh.rotation.z = .15; r.arms[0].sh.rotation.x = .05; r.arms[0].el.rotation.z = .55; }
  if (k === 'present') { if (u.rifle) { u.rifle.quaternion.setFromUnitVectors(V3(1, 0, 0), V3(.1, .97, .2).normalize()); u.rifle.position.set(.25, .25, .02); } r.arms[1].sh.rotation.z = .35; r.arms[1].el.rotation.z = 1.2; r.arms[0].sh.rotation.z = .5; r.arms[0].el.rotation.z = 1.4; r.arms[0].sh.rotation.x = .3; }
  if (k === 'crouch') { r.legs[0].hip.rotation.z = 1.9; r.legs[1].hip.rotation.z = 1.7; r.legs[0].knee.rotation.z = -2.3; r.legs[1].knee.rotation.z = -2.3; r.pelvis.position.y = .4; r.spine.position.y = .4; r.spine.rotation.z = -.35; r.head.rotation.z = -.35;
    r.arms[1].sh.rotation.z = 1.2; r.arms[1].el.rotation.z = .3; r.arms[0].sh.rotation.z = .9; r.arms[0].el.rotation.z = .6; if (u.skirt) { u.skirt.visible = false; if (u.skirt.userData.ap) u.skirt.userData.ap.visible = false; u.lap.visible = true; } }
  if (k === 'carry') { r.arms[0].sh.rotation.z = .5; r.arms[0].el.rotation.z = 1.2; r.arms[1].sh.rotation.z = .5; r.arms[1].el.rotation.z = 1.2; }
  if (k === 'carryHigh') { r.arms[0].sh.rotation.z = -2.6; r.arms[1].sh.rotation.z = -2.6; r.arms[0].el.rotation.z = -.4; r.arms[1].el.rotation.z = -.4; }
  if (k === 'cheer') { r.arms[0].sh.rotation.z = -2.6 + Math.sin(t * 6) * .3; r.arms[1].sh.rotation.z = -2.6 - Math.sin(t * 6) * .3; r.arms[0].sh.rotation.x = .4; r.arms[1].sh.rotation.x = -.4; }
  if (k === 'fist') { r.arms[1].sh.rotation.z = 2.3 + Math.sin(t * 7) * .3; r.arms[1].el.rotation.z = 1.2; r.arms[1].sh.rotation.x = -.3; }
  if (k === 'point') { r.arms[1].sh.rotation.z = 1.5 + (p.up ?? 0); r.arms[1].el.rotation.z = .1; r.arms[1].sh.rotation.x = -.2; }
  if (k === 'pound') { const s = Math.abs(Math.sin(t * 4)); r.arms[1].sh.rotation.z = .9 + s * .5; r.arms[1].el.rotation.z = .9 - s * .4; r.spine.rotation.z = -.15; }
  if (k === 'lookUp') { r.head.rotation.z = .45; }
  if (k === 'lookDown') { r.head.rotation.z = -.5; r.spine.rotation.z = -.12; }
  if (k === 'spyglass') { r.arms[1].sh.rotation.z = 1.5; r.arms[1].el.rotation.z = 1.4; r.arms[1].sh.rotation.x = .35; r.arms[0].sh.rotation.z = 1.4; r.arms[0].el.rotation.z = 1.3; r.arms[0].sh.rotation.x = -.35; }
  if (k === 'handsHips') { r.arms[0].sh.rotation.x = .5; r.arms[1].sh.rotation.x = -.5; r.arms[0].el.rotation.z = 1.6; r.arms[1].el.rotation.z = 1.6; r.arms[0].sh.rotation.z = -.2; r.arms[1].sh.rotation.z = -.2; }
  if (k === 'hatHands') { r.arms[0].sh.rotation.z = .45; r.arms[0].el.rotation.z = 1.2; r.arms[1].sh.rotation.z = .45; r.arms[1].el.rotation.z = 1.2; r.head.rotation.z = -.25; }
  if (k === 'pole') { const s = Math.sin(t * 1.6); r.arms[0].sh.rotation.z = 1.6 + s * .4; r.arms[1].sh.rotation.z = 1.2 + s * .4; r.arms[0].el.rotation.z = .5; r.arms[1].el.rotation.z = .6; r.spine.rotation.z = -.3 - s * .15; }
  if (k === 'row') { const s = Math.sin(t * 2.4); r.arms[0].sh.rotation.z = 1.2 + s * .5; r.arms[1].sh.rotation.z = 1.2 + s * .5; r.arms[0].el.rotation.z = .4 - s * .3; r.arms[1].el.rotation.z = .4 - s * .3; r.spine.rotation.z = -.1 - s * .25; }
  if (k === 'push') { r.arms[0].sh.rotation.z = 1.5; r.arms[1].sh.rotation.z = 1.5; r.arms[0].el.rotation.z = .2; r.arms[1].el.rotation.z = .2; r.spine.rotation.z = -.5; r.legs[0].hip.rotation.z = .5 + Math.sin(t * 3) * .15; r.legs[1].hip.rotation.z = -.4; r.legs[1].knee.rotation.z = -.2; }
  if (k === 'ride') { for (const [i, l] of r.legs.entries()) { l.hip.rotation.z = 1.25; l.hip.rotation.x = (i ? -1 : 1) * .62; l.knee.rotation.z = -1.25; } r.pelvis.position.y = .95; r.spine.position.y = .95; r.arms[0].sh.rotation.z = .45; r.arms[1].sh.rotation.z = .45; r.arms[0].el.rotation.z = .9; r.arms[1].el.rotation.z = .9;
    if (u.skirt) u.skirt.visible = false; }
  if (k === 'aimMusket') { L.pose(m, t, { aim: true }); }
  if (k === 'wade') { r.arms[0].sh.rotation.z = -.5; r.arms[1].sh.rotation.z = -.4; r.arms[0].sh.rotation.x = .7; r.arms[1].sh.rotation.x = -.7; }
  if (k === 'flail') { r.arms[0].sh.rotation.z = -2.2 + Math.sin(t * 9) * .5; r.arms[1].sh.rotation.z = -1.6 - Math.sin(t * 9) * .5; r.arms[0].sh.rotation.x = .6; r.arms[1].sh.rotation.x = -.6; r.head.rotation.z = .3; }
  if (k === 'skate') { const s = Math.sin(t * 2.2); r.spine.rotation.z = -.35; r.legs[0].hip.rotation.z = .2 + s * .1; r.legs[1].hip.rotation.z = .1 - s * .1; r.legs[0].hip.rotation.x = -.25 - Math.max(0, s) * .3; r.legs[1].hip.rotation.x = .25 + Math.max(0, -s) * .3; r.legs[0].knee.rotation.z = -.4; r.legs[1].knee.rotation.z = -.4; r.pelvis.position.y = .88; r.spine.position.y = .88; r.arms[0].sh.rotation.z = -.4; r.arms[1].sh.rotation.z = -.4; r.arms[0].sh.rotation.x = .3; r.arms[1].sh.rotation.x = -.3; }
  if (k === 'mourn') { r.head.rotation.z = -.6; r.spine.rotation.z = -.2; r.arms[0].sh.rotation.z = .9; r.arms[0].el.rotation.z = 1.9; r.arms[1].sh.rotation.z = .9; r.arms[1].el.rotation.z = 1.9; }
}
// a person on a horse: returns group, update(t, walk)
export function horse(o = {}) { const g = new THREE.Group(), col = o.col ?? 0x5a3a22, m = mat(col, .7), dk = mat(new THREE.Color(col).multiplyScalar(.5), .8), hoof = mat(0x1a1410, .6);
  const body = mesh(new THREE.CapsuleGeometry(.34, 1.1, 6, 14), m, [0, 1.28, 0], [0, 0, Math.PI / 2], g); body.scale.set(1, 1, .82);
  const neck = new THREE.Group(); neck.position.set(.66, 1.42, 0); g.add(neck); mesh(new THREE.CapsuleGeometry(.17, .42, 4, 10), m, [.2, .3, 0], [0, 0, -.62], neck).scale.set(1, 1, .8);
  const head = new THREE.Group(); head.position.set(.44, .66, 0); neck.add(head); const hd = mesh(new THREE.CapsuleGeometry(.11, .34, 4, 10), m, [.16, -.17, 0], [0, 0, -2.4], head); hd.scale.set(1, 1, .85);
  mesh(new THREE.SphereGeometry(.085, 10, 8), m, [.3, -.34, 0], [0, 0, 0], head);
  for (const s of [-1, 1]) { mesh(new THREE.ConeGeometry(.035, .13, 6), m, [-.04, .12, s * .055], [s * .15, 0, .2], head); mesh(new THREE.SphereGeometry(.024, 8, 6), mat(0x0a0806, .3), [.07, -.02, s * .088], [0, 0, 0], head); }
  const mane = mesh(new THREE.BoxGeometry(.07, .62, .05), dk, [.02, .38, 0], [0, 0, -.62], neck);
  const tail = mesh(new THREE.CapsuleGeometry(.06, .55, 4, 8), dk, [-.95, 1.0, 0], [0, 0, -.35], g);
  const legs = [[.5, .17], [.5, -.17], [-.52, .17], [-.52, -.17]].map(([x, z], i) => { const hip = new THREE.Group(); hip.position.set(x, 1.12, z); g.add(hip); mesh(new THREE.CylinderGeometry(.1, .065, .56, 8), m, [0, -.26, 0], [0, 0, 0], hip); const kn = new THREE.Group(); kn.position.y = -.55; hip.add(kn); mesh(new THREE.CylinderGeometry(.05, .045, .5, 8), m, [0, -.25, 0], [0, 0, 0], kn); mesh(new THREE.CylinderGeometry(.06, .068, .08, 8), hoof, [0, -.53, 0], [0, 0, 0], kn); return { hip, kn, ph: [0, Math.PI, Math.PI * .5, Math.PI * 1.5][i] }; });
  if (o.saddle !== false) { mesh(new THREE.BoxGeometry(.55, .08, .62), mat(o.cloth ?? 0x8a2a1e, .8), [.05, 1.6, 0], [0, 0, 0], g); mesh(new THREE.BoxGeometry(.4, .1, .4), mat(0x3a2418, .6), [.05, 1.66, 0], [0, 0, 0], g); }
  g.userData.seat = V3(-.02, 1.7, 0);
  g.userData.update = (t, walk = 0, rate = 5) => { legs.forEach(l => { const s = Math.sin(t * rate + l.ph) * walk; l.hip.rotation.z = s * .4; l.kn.rotation.z = Math.min(0, Math.cos(t * rate + l.ph)) * .6 * walk; }); neck.rotation.z = Math.sin(t * rate * .5) * .04 * walk + (o.graze ? -1.0 : 0); tail.rotation.x = Math.sin(t * 1.3) * .15; body.position.y = 1.28 + Math.abs(Math.sin(t * rate)) * .03 * walk; };
  g.userData.update(0); g.traverse(c => { if (c.isMesh) { c.castShadow = c.receiveShadow = true; } }); return g; }
export function mount(h, rider, t) { const s = h.userData.seat; rider.position.set(s.x + .02, s.y - .95 * rider.scale.y + .02, s.z); rider.rotation.set(0, 0, 0); h.add(rider); }
export function cow(seed = 1) { const g = new THREE.Group(), r = rng(seed), w = mat(0xf2f0ea, .8), b = mat(0x1e1a18, .8);
  const body = mesh(new THREE.BoxGeometry(1.6, .75, .62), w, [0, 1.05, 0], [0, 0, 0], g); for (let i = 0; i < 3; i++) { const p = mesh(new THREE.BoxGeometry(.4 + r() * .4, .5, .64), b, [-.5 + i * .5 + r() * .2, 1.12, 0], [0, 0, 0], g); }
  const hd = mesh(new THREE.BoxGeometry(.45, .32, .3), b, [.95, 1.2, 0], [0, 0, -.35], g); mesh(new THREE.BoxGeometry(.16, .18, .26), mat(0xd8a8a0, .8), [1.15, 1.08, 0], [0, 0, -.35], g); for (const s of [-1, 1]) { mesh(new THREE.ConeGeometry(.03, .14, 6), mat(0xe8e0c8, .6), [.95, 1.42, s * .12], [s * .7, 0, 0], g); mesh(new THREE.SphereGeometry(.025, 6, 5), mat(0x0a0806, .3), [1.08, 1.27, s * .13], [0, 0, 0], g); }
  for (const [x, z] of [[.6, .22], [.6, -.22], [-.6, .22], [-.6, -.22]]) mesh(new THREE.CylinderGeometry(.07, .06, .7, 8), w, [x, .35, z], [0, 0, 0], g);
  mesh(new THREE.CylinderGeometry(.02, .02, .7, 4), b, [-.82, .85, 0], [0, 0, -.2], g); g.userData.head = hd; g.traverse(c => { if (c.isMesh) { c.castShadow = c.receiveShadow = true; } }); return g; }
export function sheep(seed = 1) { const g = new THREE.Group(); const body = mesh(new THREE.SphereGeometry(.42, 12, 8), mat(0xe8e2d0, 1), [0, .62, 0], [0, 0, 0], g); body.scale.set(1.4, .9, .9); mesh(new THREE.BoxGeometry(.24, .2, .18), mat(0x2a2420, .8), [.6, .72, 0], [0, 0, -.3], g); for (const [x, z] of [[.3, .14], [.3, -.14], [-.3, .14], [-.3, -.14]]) mesh(new THREE.CylinderGeometry(.04, .035, .4, 6), mat(0x2a2420, .8), [x, .2, z], [0, 0, 0], g); return g; }

// ---------------- vehicles & weapons ----------------
function wheel(r = .7, col = 0x5a3a1e) { const w = new THREE.Group(), m = mat(col, .8); mesh(new THREE.TorusGeometry(r * .92, r * .08, 6, 22), m, [0, 0, 0], [0, 0, 0], w); mesh(new THREE.TorusGeometry(r * .98, r * .03, 4, 22), mat(0x3a3a3c, .4, .7), [0, 0, 0], [0, 0, 0], w); for (let k = 0; k < 6; k++) mesh(new THREE.BoxGeometry(.04, r * 1.7, .04), m, [0, 0, 0], [0, 0, k * Math.PI / 6], w); mesh(new THREE.CylinderGeometry(r * .16, r * .16, .2, 10), m, [0, 0, 0], [Math.PI / 2, 0, 0], w); return w; }
export function cart(o = {}) { const g = new THREE.Group(), m = mat(o.col ?? 0x7a5a3a, .8), wr = .65;
  mesh(new THREE.BoxGeometry(2.2, .08, 1.2), m, [0, wr + .15, 0], [0, 0, 0], g); for (const s of [-1, 1]) mesh(new THREE.BoxGeometry(2.2, .35, .05), m, [0, wr + .35, s * .6], [0, 0, 0], g); mesh(new THREE.BoxGeometry(.05, .35, 1.2), m, [-1.1, wr + .35, 0], [0, 0, 0], g);
  for (const s of [-1, 1]) mesh(new THREE.BoxGeometry(2.4, .06, .06), m, [2.1, wr + .1, s * .45], [0, 0, -.06], g);
  const wheels = [-1, 1].map(s => { const w = wheel(wr); w.position.set(-.1, wr, s * .72); g.add(w); return w; }); mesh(new THREE.CylinderGeometry(.04, .04, 1.5, 6), mat(0x3a3a3c, .5, .5), [-.1, wr, 0], [Math.PI / 2, 0, 0], g);
  if (o.load !== false) { const lc = [0xb8a070, 0x8a6a4a, 0xd8c8a0]; const r = rng(o.seed || 2); for (let i = 0; i < 6; i++) { const b = i % 2 ? mesh(new THREE.CylinderGeometry(.2, .2, .45, 10), mat(0x6a4a2a, .8), [-.7 + (i % 3) * .55, wr + .42, -.25 + Math.floor(i / 3) * .5], [0, 0, 0], g) : mesh(new THREE.BoxGeometry(.45, .35, .4), mat(lc[i % 3], .9), [-.7 + (i % 3) * .55, wr + .37, -.25 + Math.floor(i / 3) * .5], [0, r() * .4, 0], g); } }
  g.userData.update = d => wheels.forEach(w => w.rotation.z = -d / wr); g.traverse(c => { if (c.isMesh) { c.castShadow = c.receiveShadow = true; } }); return g; }
export function cannon(o = {}) { const g = new THREE.Group(), wood = mat(0x5a4028, .8), br = mat(o.iron ? 0x2a2a2c : 0xa8843a, .35, .8), wr = .62;
  const prof = [[0, -1.4], [.2, -1.4], [.22, -1.2], [.17, -1.15], [.15, .8], [.17, .85], [.16, 1.1], [0, 1.1]]; const b = mesh(new THREE.LatheGeometry(prof.map(p => new THREE.Vector2(p[0], p[1])), 14), br, [0, 0, 0], [0, 0, -Math.PI / 2], new THREE.Group()); const bar = b.parent; bar.position.set(.1, wr + .3, 0); g.add(bar); mesh(new THREE.SphereGeometry(.1, 8, 6), br, [-1.5, 0, 0], [0, 0, 0], bar); mesh(new THREE.CylinderGeometry(.05, .05, .5, 8), br, [0, 0, 0], [Math.PI / 2, 0, 0], bar);
  for (const s of [-1, 1]) mesh(new THREE.BoxGeometry(2.6, .32, .09), wood, [-.8, wr + .02, s * .22], [0, 0, .2], g); mesh(new THREE.BoxGeometry(.5, .14, .5), wood, [-2.0, .1, 0], [0, 0, 0], g);
  for (const s of [-1, 1]) { const w = wheel(wr); w.position.set(0, wr, s * .45); g.add(w); } mesh(new THREE.CylinderGeometry(.05, .05, 1.0, 6), mat(0x3a3a3c, .5, .5), [0, wr, 0], [Math.PI / 2, 0, 0], g);
  g.userData.muzzle = V3(1.3, wr + .3, 0); g.userData.barrel = bar; g.traverse(c => { if (c.isMesh) { c.castShadow = c.receiveShadow = true; } }); return g; }
// flat-bottomed Dutch boat (praam / schouw); o.gun adds a bow gun, o.mast a mast and furled sail
export function boat(o = {}) { const g = new THREE.Group(), L2 = o.len || 8, B = o.beam || 2.4, h = o.h || .9, m = mat(o.col ?? 0x5a4028, .8), dk = mat(0x2a1e14, .8);
  const sh = new THREE.Shape(); sh.moveTo(-L2 / 2, B / 2 * .6); sh.quadraticCurveTo(-L2 / 2 + .4, B / 2, -L2 / 2 + L2 * .25, B / 2); sh.lineTo(L2 / 2 - L2 * .2, B / 2); sh.quadraticCurveTo(L2 / 2, B / 2 * .9, L2 / 2 + .2, 0); sh.quadraticCurveTo(L2 / 2, -B / 2 * .9, L2 / 2 - L2 * .2, -B / 2); sh.lineTo(-L2 / 2 + L2 * .25, -B / 2); sh.quadraticCurveTo(-L2 / 2 + .4, -B / 2, -L2 / 2, -B / 2 * .6); sh.closePath();
  const hg = new THREE.ExtrudeGeometry(sh, { depth: h, bevelEnabled: false }); hg.rotateX(-Math.PI / 2); const hull = mesh(hg, m, [0, -.35, 0], [0, 0, 0], g);
  mesh(new THREE.BoxGeometry(L2 * .9, .04, B * .85), mat(0x8a6a44, .9), [0, h - .55, 0], [0, 0, 0], g);   // floor boards inside the hull
  mesh(new THREE.BoxGeometry(L2 * .98, .08, B * 1.0), dk, [0, h - .35, 0], [0, 0, 0], g).scale.set(1, 1, 1.0);
  const gwale = mesh(new THREE.BoxGeometry(L2 * .8, .1, .1), dk, [0, h - .3, B / 2 + .02], [0, 0, 0], g); mesh(new THREE.BoxGeometry(L2 * .8, .1, .1), dk, [0, h - .3, -B / 2 - .02], [0, 0, 0], g);
  g.userData.deck = h - .5; g.userData.waterline = 0;
  if (o.mast) { mesh(new THREE.CylinderGeometry(.08, .1, 7, 8), mat(0x6a5038, .8), [L2 * .15, h + 3.0, 0], [0, 0, 0], g); const sail = mesh(new THREE.CylinderGeometry(.18, .18, 3.2, 8), mat(0xc8b890, 1), [L2 * .15 - .9, h + 1.2, 0], [0, 0, 1.25], g); for (const s of [-1, 1]) mesh(new THREE.BoxGeometry(.06, 1.6, .5), m, [0, h - .1, s * (B / 2 + .05)], [0, 0, 0], g).scale.set(1, 1, .4); }
  if (o.gun) { const c = cannon({ iron: true }); c.scale.setScalar(.7); c.position.set(L2 / 2 - 1.2, h - .53, 0); g.add(c); g.userData.gun = c; }
  if (o.flag) { const pole = new THREE.Group(); mesh(new THREE.CylinderGeometry(.03, .04, 2.6, 6), mat(0x6a5038, .8), [0, 1.3, 0], [0, 0, 0], pole); const f = L.flag(1.1, .7, o.flag); f.position.set(.02, 2.55, 0); pole.add(f); g.userData.flag = f; pole.position.set(-L2 / 2 + .5, h - .53, 0); g.add(pole); }
  if (o.cargo) { for (let i = 0; i < o.cargo; i++) mesh(i % 2 ? new THREE.CylinderGeometry(.28, .28, .6, 10) : new THREE.BoxGeometry(.6, .5, .55), mat(i % 2 ? 0x6a4a2a : 0xb8a070, .9), [-L2 / 2 + 1.2 + (i % 5) * .9, h - .53 + .3 + Math.floor(i / 5) * .55, ((i * 7) % 3 - 1) * .55], [0, 0, 0], g); }
  g.traverse(c => { if (c.isMesh) { c.castShadow = c.receiveShadow = true; } }); return g; }
// 17th-century warship
export function warship(o = {}) { const g = new THREE.Group(), hull = mat(o.hull ?? 0x5a3a22, .7), band = mat(o.band ?? 0xc8a040, .6), dk = mat(0x1e1610, .8), sailM = ds(mat(0xece4cc, .95));
  const sh = new THREE.Shape(); sh.moveTo(-18, 6); sh.lineTo(-17, 0); sh.quadraticCurveTo(-10, -4, 6, -4); sh.quadraticCurveTo(16, -3.5, 20, 2); sh.lineTo(22, 4.5); sh.lineTo(17, 4.5); sh.lineTo(-10, 4.5); sh.lineTo(-11, 7); sh.lineTo(-18, 9.5); sh.closePath();
  const hg = new THREE.ExtrudeGeometry(sh, { depth: 9, bevelEnabled: false }); hg.translate(0, 0, -4.5); const hm = mesh(hg, hull, [0, 0, 0], [0, 0, 0], g);
  for (const z of [-4.55, 4.55]) { mesh(new THREE.BoxGeometry(33, .4, .05), band, [0, 2.2, z], [0, 0, 0], g); for (let i = 0; i < 11; i++) { mesh(new THREE.BoxGeometry(.55, .5, .06), dk, [-12 + i * 2.6, 1.4, z * 1.002], [0, 0, 0], g); mesh(new THREE.CylinderGeometry(.11, .11, .8, 6), dk, [-12 + i * 2.6, 1.4, z * 1.06], [Math.PI / 2, 0, 0], g); } }
  mesh(new THREE.BoxGeometry(.5, 5, 7.6), mat(o.stern ?? 0x8a2a1e, .7), [-18.0, 6.2, 0], [0, 0, .08], g); for (let i = 0; i < 3; i++) mesh(new THREE.BoxGeometry(.1, .8, .9), mat(0x1e1610, .6), [-18.3, 6 + (i % 2) * 1.5, -2.4 + i * 2.4], [0, 0, .08], g); mesh(new THREE.BoxGeometry(.6, .3, 8), band, [-18.1, 8.6, 0], [0, 0, .08], g);
  mesh(new THREE.CylinderGeometry(.18, .12, 9, 6), hull, [24, 6, 0], [0, 0, -1.1], g);
  const masts = [[-8, 22], [3, 27], [13, 20]], sails = [];
  masts.forEach(([x, h], mi) => { mesh(new THREE.CylinderGeometry(.22, .32, h, 8), mat(0x6a5038, .8), [x, 4.5 + h / 2, 0], [0, 0, 0], g);
    for (let k = 0; k < 2; k++) { const w = 12 - k * 3 - (mi === 0 ? 2 : 0), hh = h * .28, y = 4.5 + h * (.3 + k * .38); mesh(new THREE.CylinderGeometry(.12, .12, w + 1, 6), mat(0x6a5038, .8), [x + .3, y + hh / 2, 0], [Math.PI / 2, 0, 0], g);
      const sg = new THREE.PlaneGeometry(w, hh, 8, 4); const p = sg.attributes.position; for (let i = 0; i < p.count; i++) { const u = p.getX(i) / w, v = p.getY(i) / hh; p.setZ(i, (1 - (2 * u) ** 2) * (1 - (2 * v) ** 2) * 1.2 * (o.full ?? 1)); } sg.computeVertexNormals(); const s = mesh(sg, sailM, [x + .6, y, 0], [0, Math.PI / 2, 0], g); s.userData.noOutline = true; sails.push(s); }
    const f = L.flag(3.2, 2, o.flag || ['#c8241c', '#f2f0ea', '#1e3a8a']); f.position.set(x, 4.5 + h + .3, 0); g.add(f); (g.userData.flags = g.userData.flags || []).push(f); mesh(new THREE.CylinderGeometry(.05, .05, 2, 6), mat(0x6a5038, .8), [x, 4.5 + h + .1, 0], [0, 0, 0], g); });
  for (const s of [-1, 1]) for (const [x, h] of masts) mesh(new THREE.CylinderGeometry(.03, .03, h * 1.05, 4), mat(0x2a2018, 1), [x, 4.5 + h / 2, s * 2.4], [s * .22, 0, 0], g);
  g.userData.guns = [...Array(11)].map((_, i) => V3(-12 + i * 2.6, 1.4, 5.4)); g.traverse(c => { if (c.isMesh) { c.castShadow = c.receiveShadow = true; } }); return g; }

// ---------------- buildings & structures ----------------
function brickTex(base = '#9a4a32', mortar = '#c8b8a0', o = {}) { const cv = document.createElement('canvas'); cv.width = cv.height = 256; const x = cv.getContext('2d'), r = rng(o.seed || 3); x.fillStyle = mortar; x.fillRect(0, 0, 256, 256);
  for (let row = 0; row < 32; row++) for (let c = -1; c < 9; c++) { const bx = c * 32 + (row % 2) * 16, by = row * 8; const v = (r() - .5) * 26; const col = new THREE.Color(base); col.offsetHSL(0, 0, v / 255); x.fillStyle = '#' + col.getHexString(); x.fillRect(bx + 1, by + 1, 30, 6); }
  const t = new THREE.CanvasTexture(cv); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; }
const BRICK = {}; export const brickMat = (base = '#9a4a32', rep = [1, 1]) => { const k = base + rep; if (!BRICK[k]) { const t = brickTex(base); t.repeat.set(...rep); BRICK[k] = toon(0xffffff, { map: t }); } return BRICK[k]; };
function tileTex(base = '#8a3a2a') { const cv = document.createElement('canvas'); cv.width = cv.height = 128; const x = cv.getContext('2d'), r = rng(5); x.fillStyle = base; x.fillRect(0, 0, 128, 128); for (let row = 0; row < 16; row++) { x.fillStyle = 'rgba(0,0,0,.25)'; x.fillRect(0, row * 8 + 6, 128, 2); for (let c = 0; c < 8; c++) { x.fillStyle = `rgba(${r() < .5 ? '0,0,0' : '255,220,200'},${r() * .12})`; x.fillRect(c * 16 + (row % 2) * 8, row * 8, 15, 6); } } const t = new THREE.CanvasTexture(cv); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; return t; }
const TILE = {}; export const tileMat = (base = '#8a3a2a', rep = [2, 2]) => { const k = base + rep; if (!TILE[k]) { const t = tileTex(base); t.repeat.set(...rep); TILE[k] = toon(0xffffff, { map: t, side: THREE.DoubleSide }); } return TILE[k]; };
function thatchTex() { const cv = document.createElement('canvas'); cv.width = cv.height = 128; const x = cv.getContext('2d'), r = rng(8); x.fillStyle = '#8a7448'; x.fillRect(0, 0, 128, 128); for (let i = 0; i < 700; i++) { x.strokeStyle = `rgba(${r() < .5 ? '60,45,20' : '200,180,120'},${r() * .35})`; x.lineWidth = 1; const px = r() * 128, py = r() * 128; x.beginPath(); x.moveTo(px, py); x.lineTo(px + (r() - .5) * 3, py + 6 + r() * 8); x.stroke(); } const t = new THREE.CanvasTexture(cv); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; t.repeat.set(4, 4); return t; }
let THATCH; export const thatchMat = () => THATCH || (THATCH = toon(0xffffff, { map: thatchTex(), side: THREE.DoubleSide }));
const WIN = toon(0x1e2a30), WINLIT = toon(0xffc870, { emissive: 0xffa040, emissiveIntensity: 1.1 }), FRAME = toon(0xf2efe6);
function windowAt(g, x, y, z, w = .9, h = 1.3, o = {}) { mesh(new THREE.BoxGeometry(w + .14, h + .14, .08), FRAME, [x, y, z], [0, 0, 0], g); mesh(new THREE.BoxGeometry(w, h, .1), o.lit ? WINLIT : WIN, [x, y, z + .01], [0, 0, 0], g); mesh(new THREE.BoxGeometry(.05, h, .12), FRAME, [x, y, z + .02], [0, 0, 0], g); mesh(new THREE.BoxGeometry(w, .05, .12), FRAME, [x, y + h * .12, z + .02], [0, 0, 0], g);
  if (o.shutter) for (const s of [-1, 1]) { const sh = mesh(new THREE.BoxGeometry(w / 2, h * .55, .06), toon(o.shutter), [x + s * (w * .75), y - h * .2, z + .03], [0, 0, 0], g); const st = mesh(new THREE.BoxGeometry(w / 2 - .06, .06, .07), toon(0xf2efe6), [x + s * (w * .75), y - h * .2, z + .04], [0, 0, 0], g); } }
// Dutch town house with a stepped or bell gable facing +z. Origin at the front-centre of the ground floor.
export function gableHouse(o = {}) { const g = new THREE.Group(), w = o.w || 6, d = o.d || 10, h = o.h || 7, gh = o.gh || w * .9, r = rng(o.seed || 1);
  const bc = o.brick || ['#9a4a32', '#8a3e2a', '#a85a3a', '#7a3a2a', '#b06a48'][Math.floor(r() * 5)], bm = brickMat(bc, [w / 3, h / 3]);
  mesh(new THREE.BoxGeometry(w, h, d), bm, [0, h / 2, -d / 2], [0, 0, 0], g);
  // stepped gable (front and back)
  const steps = o.bell ? 0 : 4, gs = new THREE.Shape(); if (steps) { gs.moveTo(-w / 2, 0); for (let i = 0; i < steps; i++) { const x0 = -w / 2 + i * (w / 2) / (steps + .5), y1 = (i + 1) * gh / (steps + 1); gs.lineTo(x0, y1); gs.lineTo(x0 + (w / 2) / (steps + .5), y1); } gs.lineTo(-w / 2 + steps * (w / 2) / (steps + .5), gh); gs.lineTo(w / 2 - steps * (w / 2) / (steps + .5), gh); for (let i = steps - 1; i >= 0; i--) { const x0 = w / 2 - i * (w / 2) / (steps + .5), y1 = (i + 1) * gh / (steps + 1); gs.lineTo(x0 - (w / 2) / (steps + .5), y1); gs.lineTo(x0, y1); } gs.lineTo(w / 2, 0); }
  else { gs.moveTo(-w / 2, 0); gs.quadraticCurveTo(-w / 2 + .2, gh * .45, -w * .22, gh * .6); gs.quadraticCurveTo(-w * .2, gh * .95, 0, gh); gs.quadraticCurveTo(w * .2, gh * .95, w * .22, gh * .6); gs.quadraticCurveTo(w / 2 - .2, gh * .45, w / 2, 0); }
  gs.closePath(); const gg = new THREE.ExtrudeGeometry(gs, { depth: .35, bevelEnabled: false }); mesh(gg, bm, [0, h, -.3], [0, 0, 0], g); mesh(gg, bm, [0, h, -d - .05], [0, 0, 0], g);
  if (o.bell) mesh(new THREE.BoxGeometry(w * .5, .12, .45), FRAME, [0, h + gh + .02, -.12], [0, 0, 0], g);
  // roof between the gables (steep)
  const rp = new THREE.Shape(); rp.moveTo(-w / 2 + .15, 0); rp.lineTo(0, gh * .92); rp.lineTo(w / 2 - .15, 0); rp.closePath(); const rg = new THREE.ExtrudeGeometry(rp, { depth: d - .4, bevelEnabled: false }); mesh(rg, tileMat(o.roof || (r() < .5 ? '#8a3a2a' : '#3a3e44'), [w / 2, d / 2]), [0, h, -d + .05], [0, 0, 0], g);
  // facade: windows per floor, door, cornice bands
  const floors = Math.max(1, Math.round(h / 2.6)), cols = Math.max(2, Math.floor(w / 1.8)), fz = .03;
  for (let f = 0; f < floors; f++) for (let c = 0; c < cols; c++) { const x = -w / 2 + (c + .5) * w / cols, y = 1.5 + f * (h - .8) / floors; if (f === 0 && c === Math.floor(cols / 2) && o.door !== false) { mesh(new THREE.BoxGeometry(1.1, 2.2, .1), toon(o.doorC ?? [0x2a4a2a, 0x5a2a1e, 0x2a2a3a][Math.floor(r() * 3)]), [x, 1.1, fz], [0, 0, 0], g); mesh(new THREE.BoxGeometry(1.3, .14, .16), FRAME, [x, 2.27, fz], [0, 0, 0], g); continue; } windowAt(g, x, y, fz, .8, 1.3, { lit: o.lit && r() < .7, shutter: o.shutter }); }
  for (let i = 1; i < 3; i++) windowAt(g, 0, h + gh * (i === 1 ? .28 : .58), -.02 + .1, .6 * (i === 1 ? 1 : .7), .8 * (i === 1 ? 1 : .7), { lit: o.lit && r() < .5 });
  mesh(new THREE.BoxGeometry(w + .1, .16, .12), toon(0xe8e0d0), [0, h + .02, .02], [0, 0, 0], g);
  g.userData.top = h + gh; return g; }
// long Dutch farmhouse with a large thatched roof; front (+x end) has the house, barn doors at the back (-x)
export function farmhouse(o = {}) { const g = new THREE.Group(), w = o.w || 9, d = o.d || 18, h = 3.2, bm = brickMat(o.brick || '#8a4a34', [d / 3, 1.2]);
  mesh(new THREE.BoxGeometry(d, h, w), bm, [0, h / 2, 0], [0, 0, 0], g);
  const sh = new THREE.Shape(); sh.moveTo(-w / 2 - .6, 0); sh.lineTo(0, 5.4); sh.lineTo(w / 2 + .6, 0); sh.closePath(); const rg = new THREE.ExtrudeGeometry(sh, { depth: d + .6, bevelEnabled: false }); rg.translate(0, 0, -(d + .6) / 2); mesh(rg, thatchMat(), [0, h - .1, 0], [0, Math.PI / 2, 0], g);
  // front gable end (+x) brick with windows; barn doors at -x
  const fg = new THREE.Shape(); fg.moveTo(-w / 2, 0); fg.lineTo(0, 3.4); fg.lineTo(w / 2, 0); fg.closePath(); const fgg = new THREE.ExtrudeGeometry(fg, { depth: .3, bevelEnabled: false }); mesh(fgg, bm, [d / 2 - .3, h - .1, 0], [0, Math.PI / 2, 0], g); mesh(fgg, bm, [-d / 2, h - .1, 0], [0, Math.PI / 2, 0], g);
  const fr = new THREE.Group(); fr.position.set(d / 2 + .01, 0, 0); fr.rotation.y = Math.PI / 2; g.add(fr); windowAt(fr, -2.4, 1.6, 0, .9, 1.2, { shutter: 0x2a5a3a, lit: o.lit }); windowAt(fr, 2.4, 1.6, 0, .9, 1.2, { shutter: 0x2a5a3a, lit: o.lit }); mesh(new THREE.BoxGeometry(1.0, 2.1, .1), toon(0x2a4a2a), [0, 1.05, .02], [0, 0, 0], fr); windowAt(fr, 0, 4.2, -.5, .7, .9, {});
  mesh(new THREE.BoxGeometry(.1, 2.8, 3.2), toon(0x3a3020), [-d / 2 - .02, 1.4, 0], [0, 0, 0], g);
  for (let i = 0; i < 4; i++) windowAt(g, -d / 2 + 2.5 + i * 3.6, 1.7, w / 2 + .01, .7, .8, { lit: o.lit && i > 1 });
  if (o.chimney !== false) mesh(new THREE.BoxGeometry(.6, 2.2, .6), bm, [d / 2 - 2, h + 3.6, 0], [0, 0, 0], g);
  g.userData.chimney = V3(d / 2 - 2, h + 4.8, 0); return g; }
// hay barrack: hay under a square roof on four poles
export function hayBarrack(o = {}) { const g = new THREE.Group(), pm = mat(0x5a4430, .9), hy = o.hy ?? 2.4; for (const [x, z] of [[-1.6, -1.6], [1.6, -1.6], [-1.6, 1.6], [1.6, 1.6]]) mesh(new THREE.CylinderGeometry(.08, .1, 6.5, 6), pm, [x, 3.25, z], [0, 0, 0], g);
  const hay = mesh(new THREE.CylinderGeometry(1.75, 1.85, hy, 12), mat(0xc8a858, 1), [0, hy / 2, 0], [0, Math.PI / 12, 0], g); hay.scale.set(1, 1, 1); const top = mesh(new THREE.SphereGeometry(1.75, 12, 6, 0, Math.PI * 2, 0, Math.PI / 2), mat(0xc8a858, 1), [0, hy, 0], [0, 0, 0], g); top.scale.y = .35;
  const roof = mesh(new THREE.ConeGeometry(2.8, 1.5, 4), thatchMat(), [0, hy + 1.4, 0], [0, Math.PI / 4, 0], g); return g; }
// polder drainage windmill (octagonal smock mill) — sails turn with update(t)
export function windmill(o = {}) { const g = new THREE.Group(), H = o.h || 14;
  const body = mesh(new THREE.CylinderGeometry(2.4, 4.0, H, 8), thatchMat(), [0, H / 2 + 1.2, 0], [0, Math.PI / 8, 0], g); mesh(new THREE.CylinderGeometry(4.2, 4.4, 1.2, 8), brickMat('#8a4a34', [6, .4]), [0, .6, 0], [0, Math.PI / 8, 0], g);
  mesh(new THREE.BoxGeometry(.1, 2, 1.1), toon(0x2a4a2a), [3.75, 2.2, 0], [0, 0, .15], g); windowAt(g, 0, H * .55, 0, .5, .6, {});
  const cap = new THREE.Group(); cap.position.y = H + 1.2; g.add(cap); const cg = mesh(new THREE.CylinderGeometry(1.6, 2.6, 2.2, 12, 1, false, 0, Math.PI), thatchMat(), [0, .9, 0], [Math.PI / 2, 0, Math.PI / 2], cap); cg.rotation.set(0, 0, 0); cg.geometry = new THREE.SphereGeometry(2.6, 14, 8, 0, Math.PI * 2, 0, Math.PI / 2); cg.scale.set(1.15, .8, 1); cg.material = toon(0x4a3a2a);
  mesh(new THREE.CylinderGeometry(.25, .3, 2, 10), toon(0x3a2a1e), [2.4, .8, 0], [0, 0, Math.PI / 2 - .15], cap);
  const sails = new THREE.Group(); sails.position.set(3.4, .95, 0); cap.add(sails); sails.rotation.y = 0;
  const lat = (() => { const cv = document.createElement('canvas'); cv.width = 64; cv.height = 256; const x = cv.getContext('2d'); x.strokeStyle = '#3a2a1e'; x.lineWidth = 5; for (let i = 0; i <= 16; i++) { x.beginPath(); x.moveTo(0, i * 16); x.lineTo(64, i * 16); x.stroke(); } for (const xx of [2, 32, 62]) { x.beginPath(); x.moveTo(xx, 0); x.lineTo(xx, 256); x.stroke(); } const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; return t; })();
  const latM = new THREE.MeshToonMaterial({ map: lat, transparent: true, alphaTest: .5, side: THREE.DoubleSide, gradientMap: GRAD }); const latA = (() => { const cv = document.createElement('canvas'); cv.width = 64; cv.height = 256; const x = cv.getContext('2d'); x.fillStyle = '#000'; x.fillRect(0, 0, 64, 256); x.strokeStyle = '#fff'; x.lineWidth = 5; for (let i = 0; i <= 16; i++) { x.beginPath(); x.moveTo(0, i * 16); x.lineTo(64, i * 16); x.stroke(); } for (const xx of [2, 32, 62]) { x.beginPath(); x.moveTo(xx, 0); x.lineTo(xx, 256); x.stroke(); } return new THREE.CanvasTexture(cv); })(); latM.alphaMap = latA;
  const R2 = o.sail || 10.5; for (let i = 0; i < 4; i++) { const arm = new THREE.Group(); arm.rotation.x = i * Math.PI / 2; sails.add(arm); mesh(new THREE.BoxGeometry(.22, R2 + .5, .22), toon(0x5a4030), [0, R2 / 2, 0], [0, 0, 0], arm);
    const p = mesh(new THREE.PlaneGeometry(1.8, R2 * .78), latM, [0, R2 * .55, .95], [0, Math.PI / 2, 0], arm); p.userData.noToon = true; p.userData.noOutline = true;
    if (o.cloth) { const cl = mesh(new THREE.PlaneGeometry(1.75, R2 * .76), ds(ptoon(0xe8e0c8)), [0.02, R2 * .55, .95], [0, Math.PI / 2, 0], arm); cl.userData.noToon = true; cl.userData.noOutline = true; } }
  if (o.snow) { const sn = mesh(new THREE.SphereGeometry(2.65, 14, 8, 0, Math.PI * 2, 0, Math.PI * .3), toon(0xf4f6fa), [0, .05, 0], [0, 0, 0], cap); sn.scale.set(1.16, .82, 1.01); }
  g.userData.cap = cap; g.userData.sails = sails; g.userData.update = (t, speed = 1) => { sails.rotation.x = -t * .9 * speed; }; return g; }
// church with tall tower and spire
export function church(o = {}) { const g = new THREE.Group(), bm = brickMat(o.brick || '#8a4a34', [4, 2]);
  mesh(new THREE.BoxGeometry(22, 9, 11), bm, [0, 4.5, 0], [0, 0, 0], g); const sh = new THREE.Shape(); sh.moveTo(-5.9, 0); sh.lineTo(0, 7); sh.lineTo(5.9, 0); sh.closePath(); const rg = new THREE.ExtrudeGeometry(sh, { depth: 22.4, bevelEnabled: false }); rg.translate(0, 0, -11.2); mesh(rg, tileMat('#3a3e44', [8, 3]), [0, 9, 0], [0, Math.PI / 2, 0], g);
  for (let i = 0; i < 5; i++) for (const s of [-1, 1]) { const wg = new THREE.Group(); wg.position.set(-8 + i * 4, 4.5, s * 5.52); wg.rotation.y = s > 0 ? 0 : Math.PI; g.add(wg); mesh(new THREE.BoxGeometry(1.4, 4.4, .1), toon(0x2a3440), [0, 0, 0], [0, 0, 0], wg); mesh(new THREE.ConeGeometry(.7, .8, 4, 1), toon(0x2a3440), [0, 2.5, 0], [0, Math.PI / 4, 0], wg).scale.set(1, 1, .14); }
  const tx = 14, th = o.th || 30; mesh(new THREE.BoxGeometry(7, th, 7), bm, [tx, th / 2, 0], [0, 0, 0], g); for (const y of [th * .35, th * .7]) mesh(new THREE.BoxGeometry(7.4, .4, 7.4), toon(0xd8d0c0), [tx, y, 0], [0, 0, 0], g);
  for (const s of [-1, 1]) { mesh(new THREE.BoxGeometry(1.2, 3, .1), toon(0x1a1a20), [tx, th - 4, s * 3.52], [0, 0, 0], g); mesh(new THREE.BoxGeometry(.1, 3, 1.2), toon(0x1a1a20), [tx + s * 3.52, th - 4, 0], [0, 0, 0], g); }
  mesh(new THREE.ConeGeometry(4.6, o.spire || 16, 8), tileMat('#2a3a3e', [4, 4]), [tx, th + (o.spire || 16) / 2, 0], [0, Math.PI / 8, 0], g); mesh(new THREE.SphereGeometry(.35, 8, 6), mat(0xc9a24d, .3, .9), [tx, th + (o.spire || 16) + .3, 0], [0, 0, 0], g);
  g.userData.top = th + (o.spire || 16); return g; }
// Utrecht's Dom tower (stylised)
export function domTower() { const g = new THREE.Group(), st = toon(0xa89a84), dk = toon(0x2a2a30);
  mesh(new THREE.BoxGeometry(12, 40, 12), st, [0, 20, 0], [0, 0, 0], g); mesh(new THREE.BoxGeometry(10.5, 22, 10.5), st, [0, 51, 0], [0, 0, 0], g); const oc = mesh(new THREE.CylinderGeometry(4.2, 4.8, 22, 8), st, [0, 73, 0], [0, Math.PI / 8, 0], g); mesh(new THREE.ConeGeometry(4.2, 9, 8), st, [0, 88.5, 0], [0, Math.PI / 8, 0], g);
  for (let lv = 0; lv < 3; lv++) for (const s of [-1, 1]) { const y = [14, 32, 50][lv], w = lv === 2 ? 5.3 : 6.05; mesh(new THREE.BoxGeometry(1.6, 7, .1), dk, [-2.2, y, s * w], [0, 0, 0], g); mesh(new THREE.BoxGeometry(1.6, 7, .1), dk, [2.2, y, s * w], [0, 0, 0], g); mesh(new THREE.BoxGeometry(.1, 7, 1.6), dk, [s * w, y, -2.2], [0, 0, 0], g); mesh(new THREE.BoxGeometry(.1, 7, 1.6), dk, [s * w, y, 2.2], [0, 0, 0], g); }
  for (const [x, z] of [[-6, -6], [6, -6], [-6, 6], [6, 6]]) mesh(new THREE.ConeGeometry(.8, 4, 4), st, [x, 42, z], [0, Math.PI / 4, 0], g);
  return g; }
// Gouda town hall (stylised Gothic): freestanding, stone, stepped tracery gable with turrets, red/white shutters, stair
export function townHall() { const g = new THREE.Group(), st = toon(0xd8d2c2), st2 = toon(0xc8c0ae), w = 12, d = 22, h = 12;
  mesh(new THREE.BoxGeometry(w, h, d), st, [0, h / 2 + 1, -d / 2], [0, 0, 0], g); mesh(new THREE.BoxGeometry(w + 1, 1, d + 1), toon(0x9a9284), [0, .5, -d / 2], [0, 0, 0], g);
  const rp = new THREE.Shape(); rp.moveTo(-w / 2, 0); rp.lineTo(0, 12); rp.lineTo(w / 2, 0); rp.closePath(); mesh(new THREE.ExtrudeGeometry(rp, { depth: d - 1, bevelEnabled: false }), tileMat('#4a5058', [6, 6]), [0, h + 1, -d + .5], [0, 0, 0], g);
  const gs = new THREE.Shape(); gs.moveTo(-w / 2, 0); gs.lineTo(-w / 2, 3); gs.lineTo(-w / 3, 5); gs.lineTo(-w / 3, 8); gs.lineTo(-w / 6, 10); gs.lineTo(-w / 6, 13); gs.lineTo(0, 15); gs.lineTo(w / 6, 13); gs.lineTo(w / 6, 10); gs.lineTo(w / 3, 8); gs.lineTo(w / 3, 5); gs.lineTo(w / 2, 3); gs.lineTo(w / 2, 0); gs.closePath(); mesh(new THREE.ExtrudeGeometry(gs, { depth: .6, bevelEnabled: false }), st2, [0, h + 1, -.3], [0, 0, 0], g);
  for (const [x, y, hh] of [[-w / 2, h + 1, 8], [w / 2, h + 1, 8], [-w / 3, h + 6, 6], [w / 3, h + 6, 6], [0, h + 14, 6]]) { mesh(new THREE.CylinderGeometry(.45, .5, hh * .5, 8), st2, [x, y + hh * .25, .1], [0, 0, 0], g); mesh(new THREE.ConeGeometry(.6, hh * .5, 8), toon(0x3a4048), [x, y + hh * .75, .1], [0, 0, 0], g); }
  for (let f = 0; f < 2; f++) for (let c = 0; c < 4; c++) windowAt(g, -w / 2 + (c + .5) * w / 4, 4.6 + f * 4.4, .05, 1.1, 2.4, { shutter: 0xb81e1e });
  for (let f = 0; f < 2; f++) for (let c = 0; c < 6; c++) { const wg = new THREE.Group(); wg.position.set(w / 2 + .05, 4.6 + f * 4.4, -2 - c * 3.4); wg.rotation.y = Math.PI / 2; g.add(wg); windowAt(wg, 0, 0, 0, 1.1, 2.4, { shutter: 0xb81e1e }); const wg2 = wg.clone(); wg2.position.x = -w / 2 - .05; wg2.rotation.y = -Math.PI / 2; g.add(wg2); }
  windowAt(g, 0, h + 5, .35, 1.2, 2, {}); windowAt(g, 0, h + 9.5, .35, .8, 1.4, {});
  // front stair (perron) with door on the first floor
  const sg = new THREE.Group(); g.add(sg); const stM = toon(0xa8a090); for (let i = 0; i < 12; i++) mesh(new THREE.BoxGeometry(5, (i + 1) * .3, .46), stM, [0, (i + 1) * .15, 6.0 - i * .45], [0, 0, 0], sg); mesh(new THREE.BoxGeometry(5, 3.6, 1.7), stM, [0, 1.8, 1.35], [0, 0, 0], sg);
  for (const s of [-1, 1]) { mesh(new THREE.BoxGeometry(.25, .9, 6), toon(0x8a8274), [s * 2.55, 2.3, 3.6], [.6, 0, 0], sg); mesh(new THREE.BoxGeometry(.25, .9, 1.7), toon(0x8a8274), [s * 2.55, 4.05, 1.35], [0, 0, 0], sg); }
  mesh(new THREE.BoxGeometry(1.6, 2.6, .12), toon(0x5a2a1e), [0, 4.3 + .6, .04], [0, 0, 0], g);
  g.userData.landing = V3(0, 3.6, 1.3); g.userData.stairs = (i) => V3(0, (i + 1) * .3, 6.0 - i * .45); return g; }
// sluice gate in a dike: two brick piers, a beam and a lift gate; update(open 0..1)
export function sluice(o = {}) { const g = new THREE.Group(), bm = brickMat('#8a4a34', [2, 1.5]), w = o.w || 4, h = o.h || 4.2, d = o.d || 14;
  for (const s of [-1, 1]) mesh(new THREE.BoxGeometry(1.6, h, d), bm, [s * (w / 2 + .8), h / 2, 0], [0, 0, 0], g);
  mesh(new THREE.BoxGeometry(w + 3.2, .6, 1.4), toon(0xd8d0c0), [0, h + .3, -d / 2 + 1.5], [0, 0, 0], g);
  for (const s of [-1, 1]) mesh(new THREE.BoxGeometry(.4, 3, .4), toon(0x5a4030), [s * (w / 2 - .1), h + 1.8, -d / 2 + 1.5], [0, 0, 0], g); mesh(new THREE.BoxGeometry(w + .4, .4, .5), toon(0x5a4030), [0, h + 3.3, -d / 2 + 1.5], [0, 0, 0], g);
  const wl = mesh(new THREE.CylinderGeometry(.25, .25, w, 10), toon(0x6a5040), [0, h + 2.4, -d / 2 + 1.1], [0, 0, Math.PI / 2], g); const spokes = new THREE.Group(); spokes.position.set(w / 2 + .3, h + 2.4, -d / 2 + 1.1); g.add(spokes); for (let i = 0; i < 4; i++) mesh(new THREE.BoxGeometry(.08, 1.6, .08), toon(0x6a5040), [0, 0, 0], [i * Math.PI / 4, 0, 0], spokes);
  const gate = new THREE.Group(); g.add(gate); mesh(new THREE.BoxGeometry(w + .1, h - .6, .3), toon(0x5a4030), [0, (h - .6) / 2, 0], [0, 0, 0], gate); for (let i = 0; i < 4; i++) mesh(new THREE.BoxGeometry(w + .15, .14, .35), toon(0x3a2a1e), [0, .5 + i * .9, 0], [0, 0, 0], gate); gate.position.z = -d / 2 + 1.5;
  const chain = mesh(new THREE.CylinderGeometry(.03, .03, 1, 4), toon(0x2a2a2a), [0, 0, 0], [0, 0, 0], g);
  mesh(new THREE.BoxGeometry(w + 3.2, .25, 2.4), toon(0x6a5040), [0, h + .05, 1.5], [0, 0, 0], g);   // footbridge deck
  g.userData.update = (open, t = 0) => { gate.position.y = open * (h - .9); spokes.rotation.x = -open * 9; const top = h + 2.4, y = gate.position.y + h - .6; chain.position.set(0, (top + y) / 2, -d / 2 + 1.5); chain.scale.y = Math.max(.05, top - y); };
  g.userData.update(0); g.userData.w = w; g.userData.d = d; return g; }
// earthen bastion rampart segment (trapezoid) along x
export function rampart(len, o = {}) { const g = new THREE.Group(), h = o.h || 3.5, b = o.b || 10, tw = o.top || 4; const sh = new THREE.Shape(); sh.moveTo(-b / 2, 0); sh.lineTo(-tw / 2, h); sh.lineTo(tw / 2, h); sh.lineTo(b / 2, 0); sh.closePath();
  const geo = new THREE.ExtrudeGeometry(sh, { depth: len, bevelEnabled: false }); geo.translate(0, 0, -len / 2); geo.rotateY(Math.PI / 2); const m = mesh(geo, toon(o.col ?? 0x6a8a44), [0, 0, 0], [0, 0, 0], g); if (o.parapet !== false) mesh(new THREE.BoxGeometry(len, .8, 1), toon(o.col ?? 0x6a8a44), [0, h + .4, tw / 2 - .5], [0, 0, 0], g); return g; }
export function tent(o = {}) { const g = new THREE.Group(), c = ds(toon(o.col ?? 0xe8e0cc)); const t = mesh(new THREE.ConeGeometry(o.r || 2.2, o.h || 3, o.seg || 4, 1, true), c, [0, (o.h || 3) / 2, 0], [0, Math.PI / 4, 0], g); mesh(new THREE.CylinderGeometry(.04, .04, (o.h || 3) + .5, 5), toon(0x5a4030), [0, ((o.h || 3) + .5) / 2, 0], [0, 0, 0], g); return g; }
// trees: pollard willow and Lombardy poplar (instanced helpers return groups)
export function willow(seed = 1, o = {}) { const g = new THREE.Group(), r = rng(seed), h = 2.2 + r() * .8; mesh(new THREE.CylinderGeometry(.28, .38, h, 7), toon(0x4a3a2a), [0, h / 2, 0], [0, 0, (r() - .5) * .15], g);
  if (o.bare) { for (let i = 0; i < 14; i++) { const a = r() * 6.28, l = 1.4 + r() * 1.6; mesh(new THREE.CylinderGeometry(.025, .05, l, 4), toon(0x3a2e22), [Math.cos(a) * .2 + Math.cos(a) * l * .2, h + l / 2 * .9, Math.sin(a) * .2 + Math.sin(a) * l * .2], [Math.sin(a) * .4, 0, -Math.cos(a) * .4], g); } }
  else { const b = mesh(new THREE.IcosahedronGeometry(1.7, 1), toon(o.leaf ?? 0x7a9a5a), [0, h + 1.2, 0], [r(), r(), r()], g); b.scale.set(1, .85, 1); }
  return g; }
export function poplar(seed = 1, o = {}) { const g = new THREE.Group(), r = rng(seed), h = 12 + r() * 6; mesh(new THREE.CylinderGeometry(.18, .3, h * .4, 6), toon(0x4a3a2a), [0, h * .2, 0], [0, 0, 0], g);
  if (o.bare) { for (let i = 0; i < 10; i++) mesh(new THREE.CylinderGeometry(.03, .08, h * .7, 4), toon(0x3a2e22), [(r() - .5) * .6, h * .5, (r() - .5) * .6], [(r() - .5) * .2, 0, (r() - .5) * .2], g); }
  else { const c = mesh(new THREE.SphereGeometry(1, 10, 10), toon(o.leaf ?? 0x5a7a3a), [0, h * .58, 0], [0, 0, 0], g); c.scale.set(1.5 + r() * .4, h * .42, 1.5 + r() * .4); }
  return g; }
export function fencePosts(len, o = {}) { const g = new THREE.Group(), n = Math.floor(len / 3); for (let i = 0; i <= n; i++) mesh(new THREE.BoxGeometry(.12, o.h || 1.3, .12), toon(0x6a5a44), [i * 3 - len / 2, (o.h || 1.3) / 2, 0], [0, 0, (i % 3 - 1) * .05], g); if (o.rail !== false) mesh(new THREE.BoxGeometry(len, .06, .06), toon(0x6a5a44), [0, (o.h || 1.3) * .8, 0], [0, 0, 0], g); return g; }
export function stakes(n, o = {}) { const g = new THREE.Group(), r = rng(o.seed || 4); for (let i = 0; i < n; i++) { const h = 1.6 + r() * .8; mesh(new THREE.CylinderGeometry(.08, .12, h, 6), toon(0x4a3a2a), [(i - n / 2) * .7 + (r() - .5) * .2, h / 2 - .2, (r() - .5) * .6], [(r() - .5) * .5, 0, (r() - .5) * .5], g); } return g; }
export function barrel() { const g = new THREE.Group(); mesh(new THREE.CylinderGeometry(.3, .3, .8, 12), toon(0x6a4a2a), [0, .4, 0], [0, 0, 0], g); for (const y of [.15, .65]) mesh(new THREE.CylinderGeometry(.31, .31, .05, 12), toon(0x2a2a2a), [0, y, 0], [0, 0, 0], g); return g; }
export function crate() { const g = new THREE.Group(); mesh(new THREE.BoxGeometry(.7, .55, .55), toon(0xa8885a), [0, .275, 0], [0, 0, 0], g); return g; }
export function sack() { const g = new THREE.Group(); const s = mesh(new THREE.SphereGeometry(.3, 10, 8), toon(0xc8b890), [0, .28, 0], [0, 0, 0], g); s.scale.set(1, 1, .8); return g; }
// 19th-century water-line fort: low brick bomb-proof tower inside a moat with grassy ramparts
export function fort19(o = {}) { const g = new THREE.Group(); const bm = brickMat('#8a4a34', [8, 1.5]);
  const tw = mesh(new THREE.CylinderGeometry(9, 9.5, 7, 24), bm, [0, 3.5, 0], [0, 0, 0], g); for (let i = 0; i < 16; i++) { const a = i / 16 * Math.PI * 2; const wg = new THREE.Group(); wg.position.set(Math.cos(a) * 9.55, 4, Math.sin(a) * 9.55); wg.rotation.y = -a + Math.PI / 2; g.add(wg); mesh(new THREE.BoxGeometry(.6, 1, .1), toon(0x1a1a20), [0, 0, 0], [0, 0, 0], wg); }
  const cap = mesh(new THREE.SphereGeometry(9.6, 24, 8, 0, Math.PI * 2, 0, Math.PI / 2), toon(0x6a8a44), [0, 7, 0], [0, 0, 0], g); cap.scale.y = .25;
  const ring = mesh(new THREE.TorusGeometry(30, 5, 6, 48), toon(0x6a8a44), [0, -1.5, 0], [Math.PI / 2, 0, 0], g); ring.scale.z = .9; return g; }
// warm flicker light helper object
export function candle() { const g = new THREE.Group(); mesh(new THREE.CylinderGeometry(.025, .025, .18, 8), toon(0xf2ead8), [0, .09, 0], [0, 0, 0], g); const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: L.FIRE_T, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, opacity: .9 })); s.scale.set(.12, .2, 1); s.position.y = .23; g.add(s); return g; }
export function hourglass() { const g = new THREE.Group(), w = toon(0x5a3a1e), gl = new THREE.MeshToonMaterial({ color: 0xd8e8f0, transparent: true, opacity: .35, gradientMap: GRAD }); for (const y of [0, .42]) mesh(new THREE.CylinderGeometry(.13, .13, .03, 12), w, [0, y, 0], [0, 0, 0], g); for (const a of [0, 1, 2]) mesh(new THREE.CylinderGeometry(.012, .012, .42, 5), w, [Math.cos(a * 2.1) * .11, .21, Math.sin(a * 2.1) * .11], [0, 0, 0], g);
  for (const s of [1, -1]) { const c = mesh(new THREE.ConeGeometry(.09, .19, 14, 1, true), gl, [0, .21 + s * .1, 0], [s > 0 ? 0 : Math.PI, 0, 0], g); c.userData.noToon = true; c.userData.noOutline = true; c.rotation.x = s > 0 ? Math.PI : 0; }
  const top = mesh(new THREE.ConeGeometry(.075, .14, 12), toon(0xd8b870), [0, .26, 0], [Math.PI, 0, 0], g), bot = mesh(new THREE.ConeGeometry(.08, .1, 12), toon(0xd8b870), [0, .07, 0], [0, 0, 0], g), stream = mesh(new THREE.CylinderGeometry(.006, .006, .16, 4), toon(0xd8b870), [0, .17, 0], [0, 0, 0], g);
  g.userData.update = p => { top.scale.setScalar(Math.max(.05, 1 - p)); top.position.y = .2 + .06 * (1 - p); bot.scale.set(.4 + p * .6, .3 + p * .9, .4 + p * .6); bot.position.y = .03 + .05 * p * .9; stream.visible = p < .98; }; g.userData.update(0); return g; }
export const flagsDraw = {
  states: ['#c8241c', '#f2f0ea', '#1e3a8a'], prince: ['#f07a12', '#f2f0ea', '#1e3a8a'],
  french: x => { x.fillStyle = '#f4f2ea'; x.fillRect(0, 0, 128, 80); x.fillStyle = '#c9a24d'; for (let i = 0; i < 4; i++) for (let j = 0; j < 3; j++) { const cx = 14 + i * 32 + (j % 2) * 16, cy = 14 + j * 26; x.beginPath(); x.moveTo(cx, cy - 8); x.quadraticCurveTo(cx + 6, cy - 2, cx, cy + 6); x.quadraticCurveTo(cx - 6, cy - 2, cx, cy - 8); x.fill(); x.fillRect(cx - 6, cy + 1, 12, 2); } },
  frenchReg: x => { x.fillStyle = '#1e3a8a'; x.fillRect(0, 0, 64, 40); x.fillStyle = '#b81e1e'; x.fillRect(64, 0, 64, 40); x.fillStyle = '#b81e1e'; x.fillRect(0, 40, 64, 40); x.fillStyle = '#1e3a8a'; x.fillRect(64, 40, 64, 40); x.fillStyle = '#f4f2ea'; x.fillRect(56, 0, 16, 80); x.fillRect(0, 34, 128, 12); },
  spain: x => { x.fillStyle = '#f4f2ea'; x.fillRect(0, 0, 128, 80); x.strokeStyle = '#b81e1e'; x.lineWidth = 9; x.beginPath(); x.moveTo(10, 8); x.lineTo(118, 72); x.moveTo(118, 8); x.lineTo(10, 72); x.stroke(); },
  english: x => { x.fillStyle = '#f4f2ea'; x.fillRect(0, 0, 128, 80); x.fillStyle = '#c8241c'; x.fillRect(56, 0, 16, 80); x.fillRect(0, 32, 128, 16); },
};
