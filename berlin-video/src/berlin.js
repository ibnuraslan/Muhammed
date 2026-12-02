// ===================== berlin.js: characters and props for "A City Divided Overnight" =====================
import * as L from './lib3.js';
import { buildFace } from './face.js';
import { mergeGeometries } from './jsm/utils/BufferGeometryUtils.js';
const { THREE, mesh, mat, rng, lerp, clamp, GRAD } = L;
export const V3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
export const toon = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: .85, ...o });
export const TT = (lines, o = {}) => { const cv = document.createElement('canvas'); cv.width = o.w || 1024; cv.height = o.h || 256; const x = cv.getContext('2d'); x.fillStyle = o.bg || '#efe6d0'; x.fillRect(0, 0, cv.width, cv.height);
  if (o.border !== false) { x.strokeStyle = o.fg || '#2a1a12'; x.lineWidth = Math.max(4, cv.height * .03); x.strokeRect(cv.height * .04, cv.height * .04, cv.width - cv.height * .08, cv.height * .08 * -1 + cv.height); }
  const n = lines.length, maxW = cv.width * .88; let sz = o.size || 64; sz = Math.min(sz, cv.height * .8 / (n * 1.15)); x.font = `bold ${sz}px ${o.font || 'DejaVu Serif, serif'}`; const widest = Math.max(...lines.map(s => x.measureText(s).width)); if (widest > maxW) sz *= maxW / widest;
  x.fillStyle = o.fg || '#2a1a12'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.font = `bold ${sz}px ${o.font || 'DejaVu Serif, serif'}`; lines.forEach((s, i) => x.fillText(s, cv.width / 2, cv.height / 2 + (i - (n - 1) / 2) * sz * 1.15)); if (o.draw) o.draw(x, cv);
  const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; };
const canvasTex = (w, h, draw, rep = [1, 1]) => { const cv = document.createElement('canvas'); cv.width = w; cv.height = h; const x = cv.getContext('2d'); draw(x, w, h); const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep); t.anisotropy = 8; return t; };

// ---------- merge static children into one mesh per material (keeps draw calls low) ----------
export function bake(g) { g.updateMatrixWorld(true); const inv = new THREE.Matrix4().copy(g.matrixWorld).invert(), by = new Map(), kill = [];
  g.traverse(m => { if (!m.isMesh || m.isInstancedMesh || m.userData.keep || m === g) return; let p = m.parent, ok = true; while (p && p !== g) { if (p.userData.keep) ok = false; p = p.parent; } if (!ok) return;
    const k = m.material; if (!by.has(k)) by.set(k, []); const geo = (m.geometry.index ? m.geometry.toNonIndexed() : m.geometry.clone()); for (const a of Object.keys(geo.attributes)) if (!['position', 'normal', 'uv'].includes(a)) geo.deleteAttribute(a); if (!geo.attributes.uv) geo.setAttribute('uv', new THREE.Float32BufferAttribute(new Float32Array(geo.attributes.position.count * 2), 2)); geo.morphAttributes = {}; geo.clearGroups();
    geo.applyMatrix4(new THREE.Matrix4().multiplyMatrices(inv, m.matrixWorld)); by.get(k).push(geo); kill.push(m); });
  kill.forEach(m => m.parent.remove(m));
  for (const [mt, geos] of by) { const mg = mergeGeometries(geos, false); if (!mg) continue; const mm = new THREE.Mesh(mg, mt); mm.castShadow = mm.receiveShadow = true; g.add(mm); }
  return g; }

// ---------- people ----------
const SKIN = [0xe2b08e, 0xd8a27a, 0xe8bc9a, 0xc8906c, 0xdcaa86];
export function person(o = {}) {
  const r = rng((o.seed || 1) * 17 + 3), g = new THREE.Group();
  const skinC = o.skin ?? SKIN[Math.floor(r() * SKIN.length)], skin = mat(skinC, .62), hairC = o.hairC ?? [0x2a1e16, 0x4a3422, 0x6a4a2a, 0x8a6a4a, 0x9a9490, 0x3a2a20][Math.floor(r() * 6)];
  const G = o.guard;
  const shirtC = o.shirt ?? (G ? (G === 89 ? 0x7a7c6a : 0x6b7056) : [0xe8e2d4, 0x3a4a6a, 0x7a4a3a, 0x5a6a4a, 0xb89a6a, 0x4a4a52, 0x8a3a3a][Math.floor(r() * 7)]);
  const lowC = o.lower ?? (G ? shirtC : (o.skirt ? [0x3a3a5a, 0x5a3a3a, 0x2a4a5a, 0x4a4a3a, 0x6a5a48][Math.floor(r() * 5)] : [0x2a2a30, 0x3a3428, 0x1e2a3a, 0x4a4030, 0x5a5650][Math.floor(r() * 5)]));
  const shirt = mat(shirtC, .9), shirtDk = mat(new THREE.Color(shirtC).multiplyScalar(.78), .9), low = mat(lowC, .9), shoe = mat(0x1e1610, .6);
  const pelvis = new THREE.Group(); pelvis.position.y = .95; g.add(pelvis);
  const legs = [-1, 1].map(s => { const hip = new THREE.Group(); hip.position.set(0, 0, s * .095); pelvis.add(hip);
    mesh(new THREE.CylinderGeometry(.08, .066, .46, 12), o.skirt ? mat(o.stock ?? 0xc8a088, .6) : low, [0, -.23, 0], [0, 0, 0], hip);
    const knee = new THREE.Group(); knee.position.y = -.46; hip.add(knee);
    mesh(new THREE.CylinderGeometry(.062, .05, .42, 12), (G ? mat(0x16120e, .5) : o.skirt ? mat(o.stock ?? 0xc8a088, .6) : low), [0, -.21, 0], [0, 0, 0], knee);
    mesh(new THREE.BoxGeometry(.25, .065, .1), G ? mat(0x16120e, .5) : shoe, [.05, -.44, 0], [0, 0, 0], knee);
    return { hip, knee }; });
  const spine = new THREE.Group(); spine.position.y = .95; g.add(spine);
  const prof = [[0, -.08], [.2, -.08], [.205, .05], [.2, .25], [.215, .42], [.19, .5], [.1, .535], [0, .54]];
  const tor = mesh(new THREE.LatheGeometry(prof.map(p => new THREE.Vector2(p[0], p[1])), 20), shirt, [0, 0, 0], [0, 0, 0], spine); tor.scale.set(.8, 1, 1);
  if (o.coat) { const cm = mat(o.coat, .95); const cp = [[0, -.06], [.21, -.06], [.215, .05], [.21, .25], [.225, .42], [.2, .5], [.11, .54], [0, .545]]; const ct = mesh(new THREE.LatheGeometry(cp.map(p => new THREE.Vector2(p[0], p[1])), 20), cm, [0, 0, 0], [0, 0, 0], spine); ct.scale.set(.82, 1, 1);
    const sk = mesh(new THREE.CylinderGeometry(.2, .25, .55, 18, 1, true), cm, [0, -.3, 0], [0, 0, 0], pelvis); sk.material.side = THREE.DoubleSide; sk.scale.set(.85, 1, 1); g.userData.coatSkirt = sk;
    for (let i = 0; i < 3; i++) mesh(new THREE.SphereGeometry(.012, 6, 4), mat(0x1a1410, .5), [.18, .36 - i * .12, 0], [0, 0, 0], spine); }
  if (G) { mesh(new THREE.TorusGeometry(.2, .022, 6, 24), mat(0x2a1e14, .5), [0, .02, 0], [Math.PI / 2, 0, 0], spine).scale.set(.84, 1, 1); for (const s of [-1, 1]) mesh(new THREE.BoxGeometry(.07, .02, .14), shirtDk, [0, .51, s * .19], [0, 0, 0], spine);
    mesh(new THREE.BoxGeometry(.03, .05, .06), mat(0x2a1e14, .5), [.15, .02, .1], [0, 0, 0], spine); }
  if (o.skirt) { const sk = mesh(new THREE.CylinderGeometry(.19, .26, .6, 18, 1, true), low, [0, -.26, 0], [0, 0, 0], pelvis); sk.material.side = THREE.DoubleSide; sk.scale.set(.85, 1, 1); g.userData.sk = sk; }
  else mesh(new THREE.CylinderGeometry(.17, .18, .14, 16), low, [0, -.02, 0], [0, 0, 0], pelvis).scale.set(.8, 1, 1.1);
  const sleeve = o.coat ? mat(o.coat, .95) : shirt;
  const arms = [-1, 1].map(s => { const sh = new THREE.Group(); sh.position.set(0, .46, s * .2); spine.add(sh);
    mesh(new THREE.SphereGeometry(.07, 10, 8), sleeve, [0, 0, 0], [0, 0, 0], sh);
    mesh(new THREE.CylinderGeometry(.064, .056, .3, 10), sleeve, [0, -.16, 0], [0, 0, 0], sh);
    const el = new THREE.Group(); el.position.y = -.31; sh.add(el);
    mesh(new THREE.CylinderGeometry(.053, .046, .27, 10), o.shortSleeve ? skin : (o.coat ? mat(o.coat, .95) : shirtDk), [0, -.13, 0], [0, 0, 0], el);
    const hand = mesh(new THREE.CapsuleGeometry(.03, .05, 4, 8), G ? mat(0x2a2018, .7) : skin, [.005, -.3, 0], [0, 0, 0], el); if (!G || G !== 61) hand.material = skin; hand.scale.set(1.1, 1, .7);
    return { sh, el, hand }; });
  const neck = new THREE.Group(); neck.position.y = .56; spine.add(neck);
  mesh(new THREE.CylinderGeometry(.05, .055, .1, 10), skin, [0, .02, 0], [0, 0, 0], neck);
  const head = new THREE.Group(); head.position.y = .115; neck.add(head);
  const fem = !!(o.skirt || o.fem);
  buildFace(head, { seed: o.seed || 1, skin: skinC, hair: hairC, eye: ['#4a3a22', '#4a6a7a', '#3a4a2a', '#5a6a8a'][Math.floor(r() * 4)], beard: 0, noMustache: !(o.mustache), y0: .02 });
  const hairM = mat(hairC, .85);
  const cap = mesh(new THREE.SphereGeometry(.112, 16, 10, 0, Math.PI * 2, 0, Math.PI * .5), hairM, [-.012, .055, 0], [0, 0, -.12], head); cap.scale.set(1.04, .8, 1);
  if (fem && !o.hat) { mesh(new THREE.SphereGeometry(.06, 12, 8), hairM, [-.1, .07, 0], [0, 0, 0], head); for (const s of [-1, 1]) mesh(new THREE.BoxGeometry(.08, .16, .04), hairM, [-.03, -.02, s * .1], [0, 0, 0], head); }
  const hat = o.hat || 'none', hc = o.hatC;
  if (hat === 'fedora') { mesh(new THREE.CylinderGeometry(.095, .108, .085, 18), mat(hc ?? 0x3a3630, .9), [-.008, .15, 0], [0, 0, 0], head); mesh(new THREE.CylinderGeometry(.17, .17, .01, 22), mat(hc ?? 0x3a3630, .9), [-.005, .108, 0], [0, 0, .05], head); mesh(new THREE.CylinderGeometry(.109, .109, .022, 18), mat(0x1a1612, .8), [-.008, .12, 0], [0, 0, 0], head); }
  if (hat === 'flatcap') { mesh(new THREE.SphereGeometry(.12, 16, 8, 0, Math.PI * 2, 0, Math.PI * .5), mat(hc ?? 0x5a5448, .95), [-.005, .085, 0], [0, 0, 0], head).scale.set(1.08, .55, 1.02); mesh(new THREE.CylinderGeometry(.09, .09, .012, 16, 1, false, 0, Math.PI), mat(hc ?? 0x5a5448, .95), [.08, .09, 0], [0, 0, -.12], head); }
  if (hat === 'scarf') { const sm = mat(hc ?? 0x8a3a3a, .9); const s1 = mesh(new THREE.SphereGeometry(.125, 18, 10, 0, Math.PI * 2, 0, Math.PI * .56), sm, [-.01, .045, 0], [0, 0, -.25], head); s1.scale.set(1.05, .95, 1.05); mesh(new THREE.ConeGeometry(.05, .1, 8), sm, [-.04, -.07, 0], [0, 0, Math.PI], head); }
  if (hat === 'm56') { const hm = mat(hc ?? 0x5e6450, .6); mesh(new THREE.SphereGeometry(.135, 18, 10, 0, Math.PI * 2, 0, Math.PI * .5), hm, [-.01, .072, 0], [0, 0, 0], head).scale.set(1.08, .9, 1.04);
    const sk = mesh(new THREE.CylinderGeometry(.142, .17, .075, 24, 1, true, Math.PI / 2 + .95, Math.PI * 2 - 1.9), hm, [-.012, .045, 0], [0, 0, 0], head); sk.material = hm.clone(); sk.material.side = THREE.DoubleSide; sk.scale.set(1.08, 1, 1.04);
    mesh(new THREE.CylinderGeometry(.14, .14, .02, 24, 1, true, Math.PI / 2 - .95, 1.9), hm, [-.012, .08, 0], [0, 0, 0], head).scale.set(1.1, 1, 1.05); }
  if (hat === 'peaked') { mesh(new THREE.CylinderGeometry(.14, .112, .07, 22), mat(hc ?? 0x5e6450, .9), [-.005, .15, 0], [0, 0, .06], head); mesh(new THREE.CylinderGeometry(.114, .114, .025, 22), mat(0x2a2a22, .7), [-.005, .117, 0], [0, 0, 0], head);
    mesh(new THREE.CylinderGeometry(.1, .1, .01, 16, 1, false, 0, Math.PI), mat(0x0c0c0c, .3), [.06, .108, 0], [0, 0, -.15], head); mesh(new THREE.SphereGeometry(.014, 8, 6), mat(0xc9a24d, .4, .7), [.125, .15, 0], [0, 0, 0], head); }
  if (hat === 'beret') mesh(new THREE.CylinderGeometry(.12, .115, .04, 18), mat(hc ?? 0x2a2a3a, .9), [-.01, .14, 0], [0, 0, .15], head);
  if (hat === 'fireman') { const hm = mat(0x1a1a1a, .4, .3); mesh(new THREE.SphereGeometry(.135, 18, 10, 0, Math.PI * 2, 0, Math.PI * .5), hm, [-.01, .075, 0], [0, 0, 0], head).scale.set(1.1, 1, 1.04); mesh(new THREE.CylinderGeometry(.17, .17, .012, 22, 1, false, Math.PI / 2 + .9, Math.PI * 2 - 1.8), hm, [-.02, .07, 0], [0, 0, 0], head); mesh(new THREE.BoxGeometry(.2, .03, .02), mat(0xc9a24d, .4, .7), [0, .16, 0], [0, 0, 0], head); }
  if (o.gun) { const gun = L.lowRifle(false); gun.scale.setScalar(.85); const hd = new THREE.Group(); hd.add(gun); hd.quaternion.setFromUnitVectors(V3(1, 0, 0), V3(-.12, .86, .5).normalize()); hd.position.set(-.24, .08, 0); spine.add(hd); g.userData.rifle = hd; }
  if (o.case) { const cs = new THREE.Group(); mesh(new THREE.BoxGeometry(.5, .36, .14), mat(o.case === true ? 0x6a4a2a : o.case, .7), [0, -.2, 0], [0, 0, 0], cs); mesh(new THREE.BoxGeometry(.12, .03, .03), mat(0x1a1410, .6), [0, .0, 0], [0, 0, 0], cs); cs.position.set(0, -.33, 0); arms[0].el.add(cs); g.userData.case = cs; }
  if (o.bag) { const bg = mesh(new THREE.BoxGeometry(.26, .2, .1), mat(0x3a2a1e, .7), [0, -.42, 0], [0, 0, 0], arms[1].el); g.userData.bag = bg; }
  g.userData.rig = { legs, arms, spine, head, neck, pelvis };
  g.userData.pose = (t, p = {}) => {
    const sp = p.speed ?? 6.5, ph = t * sp + (o.seed || 0), w = p.walk ? Math.sin(ph) : 0, w2 = p.walk ? Math.sin(ph + Math.PI) : 0, amp = p.run ? .85 : .45;
    legs[0].hip.rotation.z = w * amp; legs[1].hip.rotation.z = w2 * amp; legs[0].hip.rotation.x = legs[1].hip.rotation.x = 0;
    legs[0].knee.rotation.z = p.walk ? -Math.max(0, -Math.cos(ph)) * (p.run ? 1.3 : .7) : 0; legs[1].knee.rotation.z = p.walk ? -Math.max(0, Math.cos(ph)) * (p.run ? 1.3 : .7) : 0;
    const swing = p.walk ? (p.run ? .8 : .35) : 0;
    arms[0].sh.rotation.z = (p.armL ?? 0) - w * swing; arms[1].sh.rotation.z = (p.armR ?? 0) + w * swing;
    arms[0].sh.rotation.x = p.armLx ?? .1; arms[1].sh.rotation.x = -(p.armRx ?? .1);
    arms[0].el.rotation.z = (p.elL ?? 0) + (p.walk ? (p.run ? 1.1 : .25) : .1); arms[1].el.rotation.z = (p.elR ?? 0) + (p.walk ? (p.run ? 1.1 : .25) : .1);
    const bob = p.walk ? Math.abs(Math.cos(ph)) * (p.run ? .07 : .025) : Math.sin(t * 1.7 + (o.seed || 0)) * .004;
    pelvis.position.y = .95 + bob; spine.position.y = .95 + bob; spine.rotation.z = (p.lean ?? 0) + (p.walk ? (p.run ? .18 : .04) : 0); spine.rotation.x = 0; pelvis.rotation.z = 0;
    head.rotation.y = (p.look ?? 0) + Math.sin(t * .45 + (o.seed || 0) * 3) * .06; head.rotation.z = p.nod ?? 0; neck.rotation.z = 0;
    if (g.userData.sk) { g.userData.sk.scale.set(.85, 1, 1); g.userData.sk.position.y = -.26; }
    if (g.userData.coatSkirt) { g.userData.coatSkirt.scale.set(.85, 1, 1); g.userData.coatSkirt.position.y = -.3; g.userData.coatSkirt.rotation.z = 0; }
  };
  g.userData.pose(0);
  const sc = o.child ? (o.height || (.6 + r() * .1)) : (o.height || ((fem ? .93 : .98) + r() * .05));
  g.scale.setScalar(sc); if (o.child) head.scale.setScalar(1.25);
  g.traverse(m => { if (m.isMesh) { m.castShadow = true; m.receiveShadow = true; } });
  g.traverse(o2 => { const ey = o2.userData && o2.userData.eyes; if (!ey || o2.userData.eyeFix) return; o2.userData.eyeFix = 1; const S0 = ey[0].geometry.parameters.radius / .14; ey.forEach((e, k) => { e.position.x += .09 * S0; e.scale.setScalar(1.15); const l = o2.userData.lids && o2.userData.lids[k]; if (l) { l.position.x += .09 * S0; l.scale.setScalar(1.15); } }); });
  return g;
}
// presets
export const guard61 = (seed, o = {}) => person({ seed, guard: 61, hat: 'm56', gun: o.gun !== false, ...o });
export const guard89 = (seed, o = {}) => person({ seed, guard: 89, hat: 'peaked', hatC: 0x6a6c5c, ...o });
export const civ = (seed, o = {}) => { const r = rng(seed * 7 + 1), fem = o.skirt ?? (r() < .45); const coats = [0x5a5048, 0x3a3a40, 0x6a5a44, 0x4a3a30, 0x7a6a5a, 0x2e3440, 0x5a4a5a];
  return person({ seed, skirt: fem, coat: o.coat === false ? undefined : (o.coat ?? (r() < .55 ? coats[Math.floor(r() * coats.length)] : undefined)), hat: o.hat ?? (fem ? (r() < .35 ? 'scarf' : 'none') : ['fedora', 'flatcap', 'none', 'fedora'][Math.floor(r() * 4)]), hatC: o.hatC, ...o }); };
// extra actions on top of L.pose
export function act(m, t, k, p = {}) { const r = m.userData.rig, u = m.userData;
  if (k === 'sitLedge') { for (const l of r.legs) { l.hip.rotation.z = 1.5; l.knee.rotation.z = -1.4; } r.pelvis.position.y = .02; r.spine.position.y = .02; r.spine.rotation.z = .05; if (u.sk) { u.sk.scale.set(.95, .5, 1.2); u.sk.position.y = -.1; } if (u.coatSkirt) { u.coatSkirt.scale.set(.95, .5, 1.2); u.coatSkirt.position.y = -.12; } }
  if (k === 'sit') { for (const l of r.legs) { l.hip.rotation.z = 1.5; l.knee.rotation.z = -1.5; } r.pelvis.position.y = .5; r.spine.position.y = .5; if (u.sk) { u.sk.scale.set(.95, .5, 1.2); u.sk.position.y = -.1; } if (u.coatSkirt) { u.coatSkirt.scale.set(.95, .5, 1.2); u.coatSkirt.position.y = -.12; } }
  if (k === 'wave') { r.arms[1].sh.rotation.z = -2.6; r.arms[1].sh.rotation.x = -.3 + Math.sin(t * 7) * .25; r.arms[1].el.rotation.z = -.4; }
  if (k === 'wave2') { r.arms[0].sh.rotation.z = -2.5; r.arms[0].sh.rotation.x = .3 - Math.sin(t * 6) * .25; r.arms[0].el.rotation.z = -.4; act(m, t, 'wave'); }
  if (k === 'cheer') { r.arms[0].sh.rotation.z = -2.7 + Math.sin(t * 6) * .25; r.arms[1].sh.rotation.z = -2.7 - Math.sin(t * 6) * .25; r.arms[0].sh.rotation.x = .35; r.arms[1].sh.rotation.x = -.35; r.arms[0].el.rotation.z = -.2; r.arms[1].el.rotation.z = -.2; }
  if (k === 'lookUp') { r.head.rotation.z = .5; r.neck.rotation.z = .12; }
  if (k === 'lookDown') { r.head.rotation.z = -.5; r.spine.rotation.z = -.12; }
  if (k === 'hug') { r.arms[0].sh.rotation.z = 1.3; r.arms[1].sh.rotation.z = 1.3; r.arms[0].sh.rotation.x = .7; r.arms[1].sh.rotation.x = -.7; r.arms[0].el.rotation.z = .9; r.arms[1].el.rotation.z = .9; }
  if (k === 'handsFace') { r.arms[0].sh.rotation.z = 1.2; r.arms[1].sh.rotation.z = 1.2; r.arms[0].sh.rotation.x = .45; r.arms[1].sh.rotation.x = -.45; r.arms[0].el.rotation.z = 2.2; r.arms[1].el.rotation.z = 2.2; r.head.rotation.z = -.3; }
  if (k === 'throw') { const s = p.s ?? 0; r.arms[1].sh.rotation.z = lerp(-.2, 1.9, s); r.arms[0].sh.rotation.z = lerp(-.1, 1.7, s); r.arms[1].el.rotation.z = lerp(1.4, .2, s); r.arms[0].el.rotation.z = lerp(1.4, .2, s); r.spine.rotation.z = lerp(-.05, .25, s); }
  if (k === 'drill') { const s = Math.sin(t * 40) * .02; r.spine.rotation.z = -.35; r.arms[0].sh.rotation.z = .9; r.arms[1].sh.rotation.z = .9; r.arms[0].el.rotation.z = .5; r.arms[1].el.rotation.z = .5; r.arms[0].sh.rotation.x = .25; r.arms[1].sh.rotation.x = -.25; r.pelvis.position.y += s; r.spine.position.y += s; r.head.rotation.z = -.3; }
  if (k === 'pick') { const s = (Math.sin(t * 4) + 1) / 2; r.spine.rotation.z = -.2 - s * .3; r.arms[0].sh.rotation.z = -1.8 + s * 3.2; r.arms[1].sh.rotation.z = -1.8 + s * 3.2; r.arms[0].sh.rotation.x = .2; r.arms[1].sh.rotation.x = -.2; r.arms[0].el.rotation.z = .3; r.arms[1].el.rotation.z = .3; }
  if (k === 'lay') { const s = (Math.sin(t * 2) + 1) / 2; r.spine.rotation.z = -.5 - s * .2; r.arms[0].sh.rotation.z = 1.1; r.arms[1].sh.rotation.z = 1.1; r.arms[0].el.rotation.z = .3 + s * .3; r.arms[1].el.rotation.z = .3 + s * .3; r.arms[0].sh.rotation.x = .3; r.arms[1].sh.rotation.x = -.3; r.head.rotation.z = -.4; }
  if (k === 'carryBox') { r.arms[0].sh.rotation.z = .55; r.arms[0].el.rotation.z = 1.25; r.arms[1].sh.rotation.z = .55; r.arms[1].el.rotation.z = 1.25; r.arms[0].sh.rotation.x = .3; r.arms[1].sh.rotation.x = -.3; }
  if (k === 'net') { r.arms[0].sh.rotation.z = .8; r.arms[1].sh.rotation.z = .8; r.arms[0].el.rotation.z = .6; r.arms[1].el.rotation.z = .6; r.arms[0].sh.rotation.x = .25; r.arms[1].sh.rotation.x = -.25; r.spine.rotation.z = -.12; }
  if (k === 'climb') { const s = Math.sin(t * 3); r.arms[0].sh.rotation.z = -2.5 + s * .2; r.arms[1].sh.rotation.z = -2.5 - s * .2; r.legs[0].hip.rotation.z = .5 + s * .3; r.legs[1].hip.rotation.z = .2 - s * .3; r.legs[0].knee.rotation.z = -.8; r.legs[1].knee.rotation.z = -.5; }
  if (k === 'hang') { r.arms[0].sh.rotation.z = -2.9; r.arms[1].sh.rotation.z = -2.9; r.arms[0].el.rotation.z = 0; r.arms[1].el.rotation.z = 0; r.legs[0].hip.rotation.z = .1 + Math.sin(t * 2) * .1; r.legs[1].hip.rotation.z = -.05; }
  if (k === 'binoc') { r.arms[0].sh.rotation.z = 1.4; r.arms[1].sh.rotation.z = 1.4; r.arms[0].sh.rotation.x = .55; r.arms[1].sh.rotation.x = -.55; r.arms[0].el.rotation.z = 1.9; r.arms[1].el.rotation.z = 1.9; }
  if (k === 'hammer') { const s = (Math.sin(t * 7) + 1) / 2; r.arms[1].sh.rotation.z = -1.2 + s * 2.4; r.arms[1].el.rotation.z = .4; r.spine.rotation.z = -.05; }
  if (k === 'pocket') { r.arms[0].sh.rotation.x = .3; r.arms[1].sh.rotation.x = -.3; r.arms[0].el.rotation.z = .5; r.arms[1].el.rotation.z = .5; r.arms[0].sh.rotation.z = -.1; r.arms[1].sh.rotation.z = -.1; }
  if (k === 'readDoc') { r.arms[0].sh.rotation.z = .9; r.arms[1].sh.rotation.z = .9; r.arms[0].sh.rotation.x = .35; r.arms[1].sh.rotation.x = -.35; r.arms[0].el.rotation.z = 1.2; r.arms[1].el.rotation.z = 1.2; r.head.rotation.z = -.35; }
}

// ---------- textures ----------
export const brickTex = (col = '#9a5a40', rep = [1, 1], o = {}) => canvasTex(256, 256, (x, w, h) => { x.fillStyle = o.mortar || '#b8ada0'; x.fillRect(0, 0, w, h); const r = rng(o.seed || 3), bw = 64, bh = 21.33;
  for (let j = 0; j < 12; j++) for (let i = -1; i < 5; i++) { const c = new THREE.Color(col).multiplyScalar(.82 + r() * .3); x.fillStyle = '#' + c.getHexString(); x.fillRect(i * bw + (j % 2) * 32 + 2, j * bh + 2, bw - 4, bh - 4); } }, rep);
export const blockTex = (rep = [1, 1]) => canvasTex(256, 256, (x, w, h) => { x.fillStyle = '#7c7a74'; x.fillRect(0, 0, w, h); const r = rng(8);
  for (let j = 0; j < 4; j++) for (let i = -1; i < 3; i++) { const v = 150 + r() * 30 | 0; x.fillStyle = `rgb(${v},${v - 2},${v - 8})`; x.fillRect(i * 128 + (j % 2) * 64 + 3, j * 64 + 3, 122, 58); for (let k = 0; k < 40; k++) { x.fillStyle = `rgba(60,60,55,${r() * .25})`; x.fillRect(i * 128 + (j % 2) * 64 + r() * 120, j * 64 + r() * 58, 3, 3); } } }, rep);
export const plasterTex = (col, seed = 1) => canvasTex(512, 512, (x, w, h) => { const c = new THREE.Color(col); x.fillStyle = '#' + c.getHexString(); x.fillRect(0, 0, w, h); const r = rng(seed);
  for (let i = 0; i < 900; i++) { const k = .85 + r() * .25; x.fillStyle = '#' + c.clone().multiplyScalar(k).getHexString(); x.globalAlpha = .25; x.fillRect(r() * w, r() * h, 4 + r() * 22, 3 + r() * 10); }
  x.globalAlpha = .12; for (let i = 0; i < 14; i++) { x.fillStyle = '#3a3026'; x.fillRect(r() * w, r() * h * .4, 3 + r() * 6, 80 + r() * 260); } x.globalAlpha = 1; });
export const slabTex = () => canvasTex(512, 512, (x, w, h) => { x.fillStyle = '#8a8680'; x.fillRect(0, 0, w, h); const r = rng(4);
  // Berlin pavement: granite slabs down the middle, small mosaic stones either side
  for (let i = 0; i < 6; i++) for (let j = 0; j < 2; j++) { const v = 170 + r() * 20 | 0; x.fillStyle = `rgb(${v},${v - 4},${v - 10})`; x.fillRect(j * 256 + 4, i * 85 + 3, 248, 80); }
  for (let k = 0; k < 2400; k++) { const v = 110 + r() * 60 | 0; x.fillStyle = `rgb(${v},${v - 3},${v - 8})`; x.fillRect(r() * w, r() * h, 6, 6); } }, [1, 1]);
export const mosaicTex = () => canvasTex(256, 256, (x, w, h) => { x.fillStyle = '#6a6660'; x.fillRect(0, 0, w, h); const r = rng(6); for (let j = 0; j < 32; j++) for (let i = 0; i < 32; i++) { const v = 120 + r() * 60 | 0; x.fillStyle = `rgb(${v},${v - 2},${v - 6})`; x.fillRect(i * 8 + 1, j * 8 + 1, 6, 6); } });
export const cobbleTex = () => canvasTex(512, 512, (x, w, h) => { x.fillStyle = '#4a4844'; x.fillRect(0, 0, w, h); const r = rng(11);
  for (let j = 0; j < 24; j++) for (let i = -1; i < 25; i++) { const v = 95 + r() * 45 | 0; x.fillStyle = `rgb(${v},${v - 2},${v - 6})`; const ox = (j % 2) * 10; x.beginPath(); x.roundRect ? x.roundRect(i * 21 + ox + 1, j * 21.3 + 1, 19, 19, 5) : x.rect(i * 21 + ox + 1, j * 21.3 + 1, 19, 19); x.fill(); } });
export const asphaltTex = () => canvasTex(256, 256, (x, w, h) => { x.fillStyle = '#4e4c4a'; x.fillRect(0, 0, w, h); const r = rng(13); for (let i = 0; i < 3000; i++) { const v = 60 + r() * 40 | 0; x.fillStyle = `rgb(${v},${v},${v - 2})`; x.fillRect(r() * w, r() * h, 2, 2); } });
export const sandTex = () => canvasTex(256, 256, (x, w, h) => { x.fillStyle = '#c8b894'; x.fillRect(0, 0, w, h); const r = rng(17); for (let i = 0; i < 60; i++) { x.strokeStyle = `rgba(120,100,70,${.15 + r() * .15})`; x.lineWidth = 2; x.beginPath(); x.moveTo(0, i * 4.3); x.lineTo(w, i * 4.3 + (r() - .5) * 3); x.stroke(); } });
export const tileTex = (band = '#3a7a6a', base = '#d8d4c4') => canvasTex(512, 512, (x, w, h) => { x.fillStyle = base; x.fillRect(0, 0, w, h); const r = rng(19); for (let j = 0; j < 32; j++) for (let i = 0; i < 16; i++) { const k = .92 + r() * .1; x.fillStyle = '#' + new THREE.Color(base).multiplyScalar(k).getHexString(); x.fillRect(i * 32 + 1, j * 16 + 1, 30, 14); }
  x.fillStyle = band; x.fillRect(0, 300, w, 60); x.fillStyle = 'rgba(0,0,0,.25)'; x.fillRect(0, 356, w, 4); });
export function graffitiTex(seed = 1) { return canvasTex(1024, 256, (x, w, h) => { x.fillStyle = '#d8d6cc'; x.fillRect(0, 0, w, h); const r = rng(seed); const cols = ['#c8241c', '#2a5aa8', '#e8b820', '#2a8a4a', '#d8509a', '#1e1e1e', '#e86a20'];
  for (let i = 0; i < 26; i++) { x.strokeStyle = cols[Math.floor(r() * cols.length)]; x.lineWidth = 6 + r() * 16; x.lineCap = 'round'; x.beginPath(); let px = r() * w, py = 40 + r() * (h - 60); x.moveTo(px, py); for (let k = 0; k < 6; k++) { px += (r() - .3) * 90; py += (r() - .5) * 70; x.quadraticCurveTo(px + (r() - .5) * 60, py - 40, px, Math.min(h - 20, Math.max(20, py))); } x.stroke(); }
  for (let i = 0; i < 5; i++) { x.fillStyle = cols[Math.floor(r() * cols.length)]; x.font = `900 ${50 + r() * 50 | 0}px DejaVu Sans, sans-serif`; x.fillText(['FREI', 'LOVE', 'WHY?', 'HOPE', '★', 'BERLIN', 'TOR', 'OPEN'][Math.floor(r() * 8)], r() * (w - 200), 80 + r() * (h - 100)); }
  for (let i = 0; i < 4; i++) { x.fillStyle = 'rgba(0,0,0,.25)'; x.fillRect(i * 256 - 2, 0, 4, h); } }); }

// ---------- buildings ----------
const BPM = {};
export function brickPanel(w, h, rows, col) { const g = new THREE.Group(); g.userData.keep = true; const key = w + '|' + h + '|' + rows + col; if (!BPM[key]) BPM[key] = toon(0xffffff, { map: brickTex(col, [w / 1.0, (h / rows) / .9], { seed: rows }) });
  for (let i = 0; i < rows; i++) mesh(new THREE.BoxGeometry(w, h / rows, .12), BPM[key], [0, -h / 2 + (i + .5) * h / rows, 0], [0, 0, 0], g);
  g.visible = false; g.userData.rows = rows; return g; }
export function brickSet(p, f) { p.visible = f > 0; const n = Math.ceil(clamp(f) * p.userData.rows - 1e-6); p.children.forEach((c, i) => c.visible = i < n); }
const winGlass = toon(0x1a222c), winGlassLit = toon(0xffc870, { emissive: 0xffa040, emissiveIntensity: 1.0 }), frameM = toon(0xe8e2d4), darkM = toon(0x0a0806);
// Berlin tenement (Mietshaus): front faces +z. o: w, floors, col, number, door, wincols
export function tenement(o = {}) { const g = new THREE.Group(), w = o.w || 15, n = o.floors || 5, fh = 3.3, d = o.d || 12, H = n * fh + 1.2, cols = o.cols || Math.max(3, Math.round(w / 2.9));
  const wallM = toon(0xffffff, { map: plasterTex(o.col || 0xc8b89a, o.seed || 1) }); wallM.map.repeat.set(w / 8, H / 8);
  const baseM = toon(new THREE.Color(o.col || 0xc8b89a).multiplyScalar(.72).getHex()), trimM = toon(new THREE.Color(o.col || 0xc8b89a).multiplyScalar(1.12).getHex());
  const holes = (o.holes || []).map(([f, c]) => { const x = -w / 2 + (c + .5) * w / cols, y = f === 0 ? 2.1 : f * fh + 1.95; return { f, c, x, y, x0: x - .575, x1: x + .575, y0: y - .875, y1: y + .875 }; });
  if (!holes.length) mesh(new THREE.BoxGeometry(w, H, d), wallM, [0, H / 2, 0], [0, 0, 0], g);
  else { const T = .45, RD = 3; mesh(new THREE.BoxGeometry(w, H, d - T - RD), wallM, [0, H / 2, -(T + RD) / 2], [0, 0, 0], g); const zf = d / 2 - T / 2;
    for (const s of [-1, 1]) mesh(new THREE.BoxGeometry(.3, H, RD + T), wallM, [s * (w / 2 - .15), H / 2, d / 2 - (RD + T) / 2], [0, 0, 0], g);
    mesh(new THREE.BoxGeometry(w, .3, RD + T), wallM, [0, H - .15, d / 2 - (RD + T) / 2], [0, 0, 0], g);
    const cuts = [...new Set(holes.flatMap(h => [h.y0, h.y1]))].sort((a, b) => a - b); const ys = [0, ...cuts, H];
    for (let i = 0; i < ys.length - 1; i++) { const a = ys[i], b = ys[i + 1]; if (b - a < .001) continue; const mid = (a + b) / 2, hs = holes.filter(h => h.y0 <= mid && h.y1 >= mid).sort((p, q) => p.x0 - q.x0);
      let xc = -w / 2; for (const h of hs) { if (h.x0 > xc) mesh(new THREE.BoxGeometry(h.x0 - xc, b - a, T), wallM, [(xc + h.x0) / 2, mid, zf], [0, 0, 0], g); xc = h.x1; } if (xc < w / 2) mesh(new THREE.BoxGeometry(w / 2 - xc, b - a, T), wallM, [(xc + w / 2) / 2, mid, zf], [0, 0, 0], g); }
    const inM = toon(o.roomCol ?? 0xb8a080, { side: THREE.BackSide, emissive: 0x2a1a0a, emissiveIntensity: .5 });
    holes.forEach(h => { const fl = h.y0 - .9, rw = 3.4, rh = 3.0, z0 = d / 2 - T; const rm = mesh(new THREE.BoxGeometry(rw, rh, RD), inM, [h.x, fl + rh / 2, z0 - RD / 2], [0, 0, 0], g); rm.userData.noOutline = true; h.floorY = fl; h.zIn = z0 - .8; }); }
  g.userData.holes = holes;
  mesh(new THREE.BoxGeometry(w + .04, 1.0, d + .04), baseM, [0, .5, 0], [0, 0, 0], g);
  mesh(new THREE.BoxGeometry(w + .5, .5, d + .5), trimM, [0, H - .1, 0], [0, 0, 0], g); // cornice
  for (let f = 1; f < n; f++) mesh(new THREE.BoxGeometry(w + .02, .16, .12), trimM, [0, f * fh + .25, d / 2 + .06], [0, 0, 0], g);
  // roof
  const rs = new THREE.Shape(); rs.moveTo(-d / 2 - .2, 0); rs.lineTo(-d / 2 + 2.6, 2.2); rs.lineTo(d / 2 - 2.6, 2.2); rs.lineTo(d / 2 + .2, 0); const rg = new THREE.ExtrudeGeometry(rs, { depth: w + .3, bevelEnabled: false }); rg.translate(0, 0, -w / 2 - .15); mesh(rg, toon(0x5a4a44), [0, H + .15, 0], [0, Math.PI / 2, 0], g);
  for (const x of [-w / 3, w / 4]) mesh(new THREE.BoxGeometry(.7, 1.6, .9), toon(0x8a5a44), [x, H + 1.6, -1], [0, 0, 0], g);
  const wins = [], doorCol = o.doorCol ?? Math.floor(cols / 2);
  for (let f = 0; f < n; f++) { wins.push([]); for (let c = 0; c < cols; c++) { const x = -w / 2 + (c + .5) * w / cols, y = f === 0 ? 1.15 + .95 : f * fh + 1.0 + .95;
    if (f === 0 && c === doorCol && o.door !== false) { wins[f].push(null); continue; }
    const W0 = 1.15, H0 = 1.75, Z = d / 2; const isHole = holes.some(h => h.f === f && h.c === c);
    const glass = isHole ? null : mesh(new THREE.PlaneGeometry(W0, H0), (o.lit && rng(f * 13 + c + (o.seed || 0))() < (o.lit || 0)) ? winGlassLit : winGlass, [x, y, Z + .015], [0, 0, 0], g);
    mesh(new THREE.BoxGeometry(W0 + .2, .1, .06), frameM, [x, y + H0 / 2 + .03, Z + .03], [0, 0, 0], g); mesh(new THREE.BoxGeometry(W0 + .2, .08, .06), frameM, [x, y - H0 / 2 - .02, Z + .03], [0, 0, 0], g);
    for (const s of [-1, 1]) mesh(new THREE.BoxGeometry(.09, H0, .06), frameM, [x + s * (W0 / 2 + .04), y, Z + .03], [0, 0, 0], g);
    if (!isHole) { mesh(new THREE.BoxGeometry(.05, H0, .04), frameM, [x, y, Z + .03], [0, 0, 0], g); mesh(new THREE.BoxGeometry(W0, .05, .04), frameM, [x, y + .35, Z + .03], [0, 0, 0], g); }
    mesh(new THREE.BoxGeometry(W0 + .34, .07, .26), trimM, [x, y - H0 / 2 - .09, Z + .13], [0, 0, 0], g); // sill
    mesh(new THREE.BoxGeometry(W0 + .4, .16, .14), trimM, [x, y + H0 / 2 + .17, Z + .07], [0, 0, 0], g); // lintel
    wins[f].push({ x, y, glass, f, c }); } }
  g.userData.wins = wins; g.userData.d = d; g.userData.w = w; g.userData.H = H; g.userData.fh = fh;
  if (o.door !== false) { const x = -w / 2 + (doorCol + .5) * w / cols, Z = d / 2; const dg = new THREE.Group(); dg.userData.keep = true; g.add(dg);
    mesh(new THREE.BoxGeometry(1.7, 2.95, .1), toon(0x3a2418), [0, 1.475, 0], [0, 0, 0], dg); mesh(new THREE.BoxGeometry(.04, 2.9, .12), toon(0x24160e), [0, 1.45, .01], [0, 0, 0], dg);
    for (const s of [-1, 1]) for (const yy of [.8, 2.0]) mesh(new THREE.BoxGeometry(.6, .8, .04), toon(0x4a2e1e), [s * .4, yy, .06], [0, 0, 0], dg); mesh(new THREE.BoxGeometry(1.7, .5, .05), toon(0x2a3a44), [0, 3.15, 0], [0, 0, 0], dg);
    at(dg, x, 0, Z + .02); g.userData.door = dg;
    const fr = new THREE.Group(); for (const s of [-1, 1]) mesh(new THREE.BoxGeometry(.22, 3.6, .2), trimM, [x + s * .96, 1.8, Z + .08], [0, 0, 0], fr); mesh(new THREE.BoxGeometry(2.14, .26, .22), trimM, [x, 3.55, Z + .08], [0, 0, 0], fr); g.add(fr);
    if (o.number) { const nt = TT([String(o.number)], { w: 128, h: 96, bg: '#1e3a6a', fg: '#f2ece0', size: 70 }); const p = L.plate(.36, .27, nt, g, [x + 1.3, 2.3, Z + .03]); p.userData.keep = true; g.userData.numPlate = p; }
    // bricked-up door panel (hidden by default)
    const bd = brickPanel(1.76, 3.44, 13, '#8a5a44'); bd.position.set(x, 1.72, Z + .08); g.add(bd); g.userData.doorBricks = bd; }
  // bricked-window panels for ground and first floor (hidden by default)
  g.userData.bricks = [];
  for (let f = 0; f < Math.min(n, o.brickFloors ?? 2); f++) wins[f].forEach(wn => { if (!wn) return; const b = brickPanel(1.22, 1.82, 7, '#9a6248'); b.position.set(wn.x, wn.y, d / 2 + .06); g.add(b); g.userData.bricks.push(b); wn.brick = b; });
  if (o.bake !== false) bake(g);
  return g; }
const at = (o, x, y, z, ry = 0) => { o.position.set(x, y, z); o.rotation.y = ry; return o; };
// an open window (dark interior + open casements) replacing a pane
export function openWindow(tn, f, c, lit = false) { const wn = tn.userData.wins[f][c]; const g = new THREE.Group(), Z = tn.userData.d / 2; const real = (tn.userData.holes || []).some(h => h.f === f && h.c === c);
  const hole = real ? null : mesh(new THREE.PlaneGeometry(1.13, 1.73), lit ? toon(0x6a4a30, { emissive: 0x3a2410, emissiveIntensity: .8 }) : toon(0x161210), [0, 0, .03], [0, 0, 0], g); if (hole) hole.userData.noOutline = true;
  for (const s of [-1, 1]) { const cs = new THREE.Group(); cs.position.set(s * .57, 0, .05); g.add(cs); mesh(new THREE.BoxGeometry(.56, 1.7, .04), frameM, [-s * .28, 0, 0], [0, 0, 0], cs); mesh(new THREE.PlaneGeometry(.46, 1.55), winGlass, [-s * .28, 0, .025], [0, 0, 0], cs); cs.rotation.y = s * 1.7; }
  at(g, wn.x, wn.y, Z); tn.add(g); return g; }
// whole row of tenements along x (front +z), returns {group, blocks}
export function streetRow(xs, o = {}) { const g = new THREE.Group(), blocks = []; const cols = [0xc8b89a, 0xb8a88a, 0xd0c0a0, 0xa89a88, 0xc8a88a, 0xb0a090, 0xd8c8a8, 0x9a948a];
  xs.forEach(([x, w, n, num], i) => { const b = tenement({ w, floors: n, col: cols[(i + (o.seed || 0)) % cols.length], seed: i + (o.seed || 0) * 10, number: num, lit: o.lit, brickFloors: o.brickFloors, door: o.door }); b.position.x = x; g.add(b); blocks.push(b); });
  return { g, blocks }; }

// ---------- street furniture ----------
export function gasLamp() { const g = new THREE.Group(), m = toon(0x2a3a34); mesh(new THREE.CylinderGeometry(.07, .12, 4.2, 8), m, [0, 2.1, 0], [0, 0, 0], g); mesh(new THREE.CylinderGeometry(.2, .1, .5, 6), m, [0, 4.35, 0], [0, 0, 0], g);
  const glow = mesh(new THREE.CylinderGeometry(.17, .11, .38, 6), toon(0xfff0c0, { emissive: 0xffd080, emissiveIntensity: .4 }), [0, 4.3, 0], [0, 0, 0], g); g.userData.glow = glow; mesh(new THREE.ConeGeometry(.26, .25, 6), m, [0, 4.72, 0], [0, 0, 0], g); return g; }
export function borderLamp() { const g = new THREE.Group(), m = toon(0x7a7a74); mesh(new THREE.CylinderGeometry(.08, .12, 6, 8), m, [0, 3, 0], [0, 0, 0], g); mesh(new THREE.BoxGeometry(1.2, .08, .08), m, [.55, 5.95, 0], [0, 0, 0], g);
  const head = mesh(new THREE.BoxGeometry(.5, .14, .3), m, [1.1, 5.85, 0], [0, 0, 0], g); const gl = mesh(new THREE.PlaneGeometry(.42, .24), toon(0xfff4d0, { emissive: 0xfff0c0, emissiveIntensity: .6 }), [1.1, 5.77, 0], [Math.PI / 2, 0, 0], g); g.userData.glow = gl; return g; }
export function xPost() { const g = new THREE.Group(), m = toon(0x5a4a3a); for (const s of [-1, 1]) mesh(new THREE.BoxGeometry(.09, 1.9, .09), m, [0, .85, 0], [s * .5, 0, 0], g); mesh(new THREE.BoxGeometry(.08, .08, 1.3), m, [0, .25, 0], [0, 0, 0], g); return g; }
// barbed-wire fence on X-posts along x from x0 to x1 (z=0)
export function wireLine(x0, x1, o = {}) { const g = new THREE.Group(), wm = toon(0x4a4844), n = Math.max(1, Math.round((x1 - x0) / 3)), h = o.h || 1.7;
  for (let i = 0; i <= n; i++) { const p = o.x ? xPost() : (() => { const q = new THREE.Group(); mesh(new THREE.CylinderGeometry(.06, .07, h + .3, 6), toon(0x5a4632), [0, (h + .3) / 2 - .15, 0], [0, 0, 0], q); return q; })(); p.position.x = lerp(x0, x1, i / n); p.rotation.z = (rng(i + 2)() - .5) * .06; g.add(p); }
  for (let k = 0; k < (o.strands || 5); k++) { const y = .25 + k * (h - .35) / ((o.strands || 5) - 1); mesh(new THREE.BoxGeometry(x1 - x0, .016, .016), wm, [(x0 + x1) / 2, y, 0], [0, 0, 0], g); }
  // barbs as tiny crosses
  const bg = new THREE.BoxGeometry(.05, .012, .012), im = new THREE.InstancedMesh(bg, wm, Math.ceil((x1 - x0) / .35) * (o.strands || 5)), dd = new THREE.Object3D(); let k2 = 0;
  for (let k = 0; k < (o.strands || 5); k++) { const y = .25 + k * (h - .35) / ((o.strands || 5) - 1); for (let x = x0; x < x1; x += .35) { dd.position.set(x, y, 0); dd.rotation.set(.8, 0, .8); dd.updateMatrix(); im.setMatrixAt(k2++, dd.matrix); } } im.count = k2; im.castShadow = true; g.add(im);
  return g; }
// concertina coil along x (radius r)
export function coil(len, r = .45, o = {}) { const pts = [], turns = len / .28; for (let i = 0; i <= turns * 16; i++) { const a = i / 16 * Math.PI * 2, x = i / 16 * .28 - len / 2; pts.push(V3(x, r + Math.sin(a) * r, Math.cos(a) * r)); }
  const geo = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), Math.floor(turns * 16), .012, 4, false); const m = new THREE.Mesh(geo, toon(o.col ?? 0x5a5852)); m.castShadow = true; m.userData.noOutline = true; return m; }
// hollow-block wall (early 1961/62): len along x, height h, with Y-brackets of wire on top
export function blockWall(len, h = 2.0, o = {}) { const g = new THREE.Group(); const m = toon(0xffffff, { map: blockTex([len / 2.6, h / 1.3]) }); mesh(new THREE.BoxGeometry(len, h, .3), m, [0, h / 2, 0], [0, 0, 0], g);
  if (o.top !== false) { const pm = toon(0x3a3a38); const n = Math.round(len / 2.5); for (let i = 0; i <= n; i++) { const x = -len / 2 + i * len / n; for (const s of [-1, 1]) mesh(new THREE.BoxGeometry(.04, .7, .04), pm, [x, h + .3, s * .16], [s * .45, 0, 0], g); }
    for (const s of [-1, 1]) for (let k = 0; k < 3; k++) mesh(new THREE.BoxGeometry(len, .015, .015), pm, [0, h + .12 + k * .2, s * (.08 + k * .09)], [0, 0, 0], g); }
  g.userData.mat = m; return g; }
// Wall 75 style L-segments (outer wall, 3.6 m with pipe on top), west face +z
export function wall75(len, o = {}) { const g = new THREE.Group(); const n = Math.round(len / 1.2), wm = toon(0xd2d0c6), gm = o.graffiti ? toon(0xffffff, { map: graffitiTex(o.seed || 3) }) : null;
  const slab = new THREE.BoxGeometry(1.18, 3.4, .16); for (let i = 0; i < n; i++) { const x = -len / 2 + (i + .5) * len / n; mesh(slab, wm, [x, 1.7, 0], [0, 0, 0], g); mesh(new THREE.BoxGeometry(1.18, .12, 1.4), wm, [x, .06, -.6], [0, 0, 0], g); }
  mesh(new THREE.CylinderGeometry(.21, .21, len, 12), wm, [0, 3.6, 0], [0, 0, Math.PI / 2], g);
  if (gm) { const p = mesh(new THREE.PlaneGeometry(len, 3.3), gm, [0, 1.7, .085], [0, 0, 0], g); gm.map.repeat.set(len / 12, 1); p.userData.noOutline = true; }
  return g; }
export function hinterWall(len) { const g = new THREE.Group(); mesh(new THREE.BoxGeometry(len, 2.6, .3), toon(0xe8e6dc), [0, 1.3, 0], [0, 0, 0], g); return g; }
export function signalFence(len) { const g = new THREE.Group(), m = toon(0x6a6a64); const n = Math.round(len / 3); for (let i = 0; i <= n; i++) mesh(new THREE.BoxGeometry(.08, 2.2, .08), m, [-len / 2 + i * len / n, 1.1, 0], [0, 0, 0], g);
  const mt = canvasTex(64, 64, (x, w, h) => { x.clearRect(0, 0, w, h); x.strokeStyle = '#8a8a84'; x.lineWidth = 3; for (let i = -64; i < 128; i += 16) { x.beginPath(); x.moveTo(i, 0); x.lineTo(i + 64, 64); x.stroke(); x.beginPath(); x.moveTo(i + 64, 0); x.lineTo(i, 64); x.stroke(); } }, [len / 1, 2]);
  const p = mesh(new THREE.PlaneGeometry(len, 2), new THREE.MeshToonMaterial({ color: 0xffffff, gradientMap: GRAD, map: mt, transparent: true, alphaTest: .4, side: THREE.DoubleSide }), [0, 1.1, 0], [0, 0, 0], g); p.userData.noOutline = true; return g; }
export function hedgehog() { const g = new THREE.Group(), m = toon(0x5a4a3e); for (const [rx, rz] of [[0, 0], [Math.PI / 2, 0], [0, Math.PI / 2]]) mesh(new THREE.BoxGeometry(.12, 1.6, .12), m, [0, .55, 0], [rx + .6, 0, rz + .6], g); return g; }
export function watchtower(o = {}) { const g = new THREE.Group(), c = toon(0xd8d6cc), dk = toon(0x2a2e30); const h = o.h || 8;
  mesh(new THREE.CylinderGeometry(.9, 1.0, h, 16), c, [0, h / 2, 0], [0, 0, 0], g); mesh(new THREE.CylinderGeometry(1.9, 1.5, .4, 8), c, [0, h + .2, 0], [0, Math.PI / 8, 0], g);
  mesh(new THREE.CylinderGeometry(1.85, 1.85, 1.6, 8, 1, true), c, [0, h + 1.2, 0], [0, Math.PI / 8, 0], g).material.side = THREE.DoubleSide;
  for (let i = 0; i < 8; i++) { const a = i / 8 * Math.PI * 2; mesh(new THREE.BoxGeometry(1.2, .9, .05), toon(0x1c2632, { emissive: o.lit ? 0x3a3018 : 0, emissiveIntensity: .6 }), [Math.cos(a) * 1.78, h + 1.3, Math.sin(a) * 1.78], [0, -a + Math.PI / 2, 0], g); }
  mesh(new THREE.CylinderGeometry(2.0, 2.0, .25, 8), c, [0, h + 2.1, 0], [0, Math.PI / 8, 0], g); mesh(new THREE.CylinderGeometry(.08, .08, .8, 6), dk, [0, h + 2.6, 0], [0, 0, 0], g);
  const sl = new THREE.Group(); sl.position.set(0, h + 3.0, 0); g.add(sl); mesh(new THREE.CylinderGeometry(.25, .3, .5, 12), dk, [.0, 0, 0], [0, 0, Math.PI / 2], sl); const lens = mesh(new THREE.CircleGeometry(.22, 14), toon(0xfff8d8, { emissive: 0xfff4c0, emissiveIntensity: o.lit ? 1 : .2 }), [.26, 0, 0], [0, Math.PI / 2, 0], sl); g.userData.light = sl; g.userData.lens = lens;
  return g; }
// small sentry booth / checkpoint hut
export function booth(o = {}) { const g = new THREE.Group(), c = toon(o.col ?? 0xd8d4c4), dk = toon(0x3a3a38); mesh(new THREE.BoxGeometry(2.2, 2.5, 2.2), c, [0, 1.25, 0], [0, 0, 0], g); mesh(new THREE.BoxGeometry(2.6, .2, 2.6), dk, [0, 2.6, 0], [0, 0, 0], g);
  for (const [x, z, ry] of [[1.11, 0, Math.PI / 2], [-1.11, 0, -Math.PI / 2], [0, 1.11, 0]]) mesh(new THREE.PlaneGeometry(1.4, .9), toon(o.lit ? 0xffd890 : 0x2a3440, { emissive: o.lit ? 0xffb050 : 0, emissiveIntensity: .8 }), [x, 1.6, z], [0, ry, 0], g); return g; }
export function boom(len = 6) { const g = new THREE.Group(); mesh(new THREE.BoxGeometry(.4, 1.0, .4), toon(0x3a3a38), [0, .5, 0], [0, 0, 0], g); const arm = new THREE.Group(); arm.position.set(0, 1.0, 0); g.add(arm);
  const tex = canvasTex(256, 16, (x, w, h) => { for (let i = 0; i < 8; i++) { x.fillStyle = i % 2 ? '#f2f0ea' : '#c8241c'; x.fillRect(i * 32, 0, 32, h); } }); mesh(new THREE.BoxGeometry(len, .14, .14), toon(0xffffff, { map: tex }), [len / 2, 0, 0], [0, 0, 0], arm); mesh(new THREE.BoxGeometry(.12, 1.0, .12), toon(0x3a3a38), [len - .1, -.5, 0], [0, 0, 0], arm); g.userData.arm = arm; return g; }
// ---------- vehicles ----------
export function truckW50(o = {}) { const g = new THREE.Group(), m = toon(o.col ?? 0x4a5440), dk = toon(0x1a1a18), can = toon(o.canvas ?? 0x5a5e48);
  mesh(new THREE.BoxGeometry(2.0, 1.8, 2.3), m, [2.3, 1.6, 0], [0, 0, 0], g); mesh(new THREE.BoxGeometry(.05, .7, 1.9), toon(0x2a3440), [3.31, 2.0, 0], [0, 0, 0], g); mesh(new THREE.BoxGeometry(1.0, .9, 2.2), m, [3.0, 1.0, 0], [0, 0, 0], g);
  mesh(new THREE.BoxGeometry(4.6, .3, 2.4), dk, [-.9, .85, 0], [0, 0, 0], g); mesh(new THREE.BoxGeometry(4.4, .9, 2.4), m, [-.9, 1.45, 0], [0, 0, 0], g);
  if (o.canvas !== false) { const cg = new THREE.CylinderGeometry(1.2, 1.2, 4.4, 14, 1, false, 0, Math.PI); const cc = mesh(cg, can, [-.9, 1.9, 0], [0, 0, Math.PI / 2], g); cc.rotation.set(Math.PI / 2, 0, Math.PI / 2); cc.scale.set(1, 1, .75); mesh(new THREE.BoxGeometry(4.4, .9, 2.4), can, [-.9, 2.35, 0], [0, 0, 0], g); }
  for (const x of [2.5, -1.9, -.7]) for (const s of [-1, 1]) mesh(new THREE.CylinderGeometry(.5, .5, .32, 16), dk, [x, .5, s * 1.05], [Math.PI / 2, 0, 0], g);
  const hl = []; for (const s of [-1, 1]) hl.push(mesh(new THREE.CircleGeometry(.14, 12), toon(0xfff4d0, { emissive: 0xfff0c0, emissiveIntensity: o.lights ? 1.2 : 0 }), [3.52, 1.0, s * .8], [0, Math.PI / 2, 0], g)); g.userData.hl = hl; return g; }
export function trabant(col = 0x8aa0a8) { const g = new THREE.Group(), m = toon(col), dk = toon(0x1a1a18), gl = toon(0x2a3440), ch = toon(0xd8d8d0);
  mesh(new THREE.BoxGeometry(3.4, .6, 1.5), m, [0, .55, 0], [0, 0, 0], g); mesh(new THREE.BoxGeometry(1.9, .55, 1.4), m, [-.25, 1.1, 0], [0, 0, 0], g); mesh(new THREE.BoxGeometry(1.92, .4, 1.3), gl, [-.25, 1.1, 0], [0, 0, 0], g); mesh(new THREE.BoxGeometry(1.95, .06, 1.42), toon(0xf0eee6), [-.25, 1.4, 0], [0, 0, 0], g);
  for (const x of [1.1, -1.1]) for (const s of [-1, 1]) mesh(new THREE.CylinderGeometry(.27, .27, .2, 14), dk, [x, .27, s * .7], [Math.PI / 2, 0, 0], g);
  for (const s of [-1, 1]) { mesh(new THREE.CircleGeometry(.1, 10), toon(0xfff4d0, { emissive: 0xfff0c0, emissiveIntensity: .8 }), [1.71, .62, s * .52], [0, Math.PI / 2, 0], g); } mesh(new THREE.BoxGeometry(.06, .12, 1.4), ch, [1.72, .35, 0], [0, 0, 0], g); return g; }
export function beetle(col = 0x2a4a6a) { const g = new THREE.Group(), m = toon(col), dk = toon(0x1a1a18), gl = toon(0x2a3440);
  const b = mesh(new THREE.SphereGeometry(1, 20, 12), m, [0, .72, 0], [0, 0, 0], g); b.scale.set(2.0, .75, .82); mesh(new THREE.SphereGeometry(1, 16, 10), gl, [-.15, 1.0, 0], [0, 0, 0], g).scale.set(1.05, .52, .74);
  for (const x of [1.15, -1.15]) for (const s of [-1, 1]) mesh(new THREE.CylinderGeometry(.3, .3, .2, 14), dk, [x, .3, s * .72], [Math.PI / 2, 0, 0], g); return g; }
// S-Bahn / U-Bahn car (length 16, along x), lit interior with seated passengers silhouettes
export function railcar(o = {}) { const g = new THREE.Group(), lo = toon(o.lo ?? 0x8a2a1e), up = toon(o.up ?? 0xd8b060), dk = toon(0x1a1a18), L0 = o.len || 15;
  mesh(new THREE.BoxGeometry(L0, 1.3, 2.8), lo, [0, 1.25, 0], [0, 0, 0], g); mesh(new THREE.BoxGeometry(L0, 1.3, 2.8), up, [0, 2.55, 0], [0, 0, 0], g);
  mesh(new THREE.BoxGeometry(L0 - .2, .25, 2.6), toon(0x6a6460), [0, 3.32, 0], [0, 0, 0], g); mesh(new THREE.BoxGeometry(L0 - 1.2, .12, 2.0), toon(0x5a5450), [0, 3.5, 0], [0, 0, 0], g);
  const wl = toon(o.lit === false ? 0x1c2630 : 0xffe0a0, { emissive: o.lit === false ? 0 : 0xffc060, emissiveIntensity: .9 });
  for (const s of [-1, 1]) { for (let i = 0; i < 6; i++) { const x = -L0 / 2 + 1.4 + i * (L0 - 2.8) / 5; mesh(new THREE.PlaneGeometry(1.5, .85), wl, [x, 2.55, s * 1.41], [0, s > 0 ? 0 : Math.PI, 0], g); }
    for (const x of [-L0 / 4, L0 / 4]) mesh(new THREE.PlaneGeometry(1.1, 2.1), toon(0x5a2018), [x, 1.75, s * 1.415], [0, s > 0 ? 0 : Math.PI, 0], g); }
  for (const s of [-1, 1]) { mesh(new THREE.PlaneGeometry(2.0, .8), wl, [s * (L0 / 2 + .01), 2.6, 0], [0, s * Math.PI / 2, 0], g); for (const z of [-.9, .9]) mesh(new THREE.CircleGeometry(.12, 10), toon(0xfff4d0, { emissive: s > 0 ? 0xfff0c0 : 0xc81a10, emissiveIntensity: 1 }), [s * (L0 / 2 + .02), 1.0, z], [0, s * Math.PI / 2, 0], g); }
  for (const x of [-L0 / 2 + 2, L0 / 2 - 2]) mesh(new THREE.BoxGeometry(2.4, .5, 2.2), dk, [x, .35, 0], [0, 0, 0], g);
  // passengers' heads/shoulders visible in windows
  const pm = toon(0x3a3028), sk = toon(0xd8a27a); const r = rng(o.seed || 4);
  for (const s of [-1, 1]) for (let i = 0; i < 6; i++) if (r() < .7) { const x = -L0 / 2 + 1.4 + i * (L0 - 2.8) / 5 + (r() - .5) * .6; mesh(new THREE.BoxGeometry(.4, .5, .3), pm, [x, 2.3, s * 1.05], [0, 0, 0], g); mesh(new THREE.SphereGeometry(.13, 10, 8), sk, [x, 2.72, s * 1.05], [0, 0, 0], g); }
  return bake(g); }
// a station platform tunnel set piece is assembled in the set file
// ---------- small props ----------
export function bundle(col = 0xd8d0c0) { const g = new THREE.Group(); const b = mesh(new THREE.SphereGeometry(.32, 12, 8), toon(col), [0, .26, 0], [0, 0, 0], g); b.scale.set(1.2, .8, .9); mesh(new THREE.TorusGeometry(.2, .03, 6, 12), toon(0x6a4a2a), [0, .45, 0], [0, 0, 0], g); return g; }
export function suitcase(col = 0x6a4a2a) { const g = new THREE.Group(); mesh(new THREE.BoxGeometry(.6, .42, .18), toon(col), [0, .21, 0], [0, 0, 0], g); mesh(new THREE.BoxGeometry(.14, .04, .04), toon(0x1a1410), [0, .44, 0], [0, 0, 0], g); return g; }
export function brickStack() { const g = new THREE.Group(); const m = toon(0xffffff, { map: blockTex([1, 1]) }); mesh(new THREE.BoxGeometry(1.2, .9, 1.0), m, [0, .45, 0], [0, 0, 0], g); mesh(new THREE.BoxGeometry(1.3, .1, 1.1), toon(0x6a5a40), [0, .05, 0], [0, 0, 0], g); return g; }
export function block() { return mesh(new THREE.BoxGeometry(.5, .25, .3), toon(0xb8b6ae)); }
export function jackhammer() { const g = new THREE.Group(), m = toon(0x3a3a38); mesh(new THREE.CylinderGeometry(.06, .06, .7, 8), m, [0, .45, 0], [0, 0, 0], g); mesh(new THREE.CylinderGeometry(.02, .02, .3, 6), toon(0x8a8a88), [0, .0, 0], [0, 0, 0], g); mesh(new THREE.BoxGeometry(.5, .05, .05), m, [0, .82, 0], [0, 0, 0], g); return g; }
export function jumpNet() { const g = new THREE.Group(); const c = mesh(new THREE.CylinderGeometry(1.6, 1.6, .06, 28), toon(0xe8e4d8), [0, 0, 0], [0, 0, 0], g); mesh(new THREE.TorusGeometry(1.6, .05, 6, 28), toon(0xc8241c), [0, 0, 0], [Math.PI / 2, 0, 0], g); mesh(new THREE.CircleGeometry(.4, 20), toon(0xc8241c), [0, .035, 0], [-Math.PI / 2, 0, 0], g); return g; }
export function xmasTree() { const g = new THREE.Group(); mesh(new THREE.CylinderGeometry(.06, .08, .4, 8), toon(0x5a3a22), [0, .2, 0], [0, 0, 0], g); const gm = toon(0x2a5a32); for (let i = 0; i < 4; i++) mesh(new THREE.ConeGeometry(.65 - i * .13, .7, 12), gm, [0, .55 + i * .38, 0], [0, 0, 0], g);
  const r = rng(3); for (let i = 0; i < 18; i++) { const y = .5 + r() * 1.3, rad = (.62 - (y - .5) * .42) * .95, a = r() * 7; mesh(new THREE.SphereGeometry(.045, 8, 6), toon([0xc8241c, 0xe8c040, 0xe8e8f0][i % 3], { emissive: i % 3 === 1 ? 0xffc040 : 0, emissiveIntensity: .8 }), [Math.cos(a) * rad, y, Math.sin(a) * rad], [0, 0, 0], g); }
  mesh(new THREE.OctahedronGeometry(.1), toon(0xf2d060, { emissive: 0xffc040, emissiveIntensity: 1 }), [0, 2.08, 0], [0, 0, 0], g); return g; }
export function candle() { const g = new THREE.Group(); mesh(new THREE.CylinderGeometry(.05, .05, .18, 10), toon(0xc8241c), [0, .09, 0], [0, 0, 0], g); const f = new THREE.Sprite(new THREE.SpriteMaterial({ map: L.FIRE_T, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true })); f.scale.set(.12, .2, 1); f.position.y = .25; g.add(f); g.userData.flame = f; return g; }
export function wreath() { const g = new THREE.Group(); mesh(new THREE.TorusGeometry(.35, .1, 8, 20), toon(0x2a5a32), [0, .1, 0], [Math.PI / 2, 0, 0], g); for (let i = 0; i < 6; i++) { const a = i / 6 * 7; mesh(new THREE.SphereGeometry(.06, 8, 6), toon(0xd8e0e8), [Math.cos(a) * .35, .18, Math.sin(a) * .35], [0, 0, 0], g); } return g; }
export function flowers() { const g = new THREE.Group(); const r = rng(9); for (let i = 0; i < 9; i++) { const x = (r() - .5) * .4, z = (r() - .5) * .3; mesh(new THREE.CylinderGeometry(.008, .008, .35, 4), toon(0x3a6a2a), [x, .02, z], [Math.PI / 2 - .2, 0, (r() - .5) * .3], g); mesh(new THREE.SphereGeometry(.04, 8, 6), toon([0xe8e8f0, 0xc8241c, 0xe8c040][i % 3]), [x + .16, .05, z], [0, 0, 0], g); } return g; }
export function sign(lines, o = {}) { const g = new THREE.Group(); const w = o.w || 2.4, h = o.h || 1.0; const tx = TT(lines, { w: 1024, h: Math.round(1024 * h / w), bg: o.bg || '#f2f0ea', fg: o.fg || '#1a1a1a', size: o.size || 80 });
  if (o.post !== false) for (const s of [-1, 1]) mesh(new THREE.CylinderGeometry(.04, .04, (o.y || 1.6) + h / 2, 6), toon(0x4a4a48), [s * w * .4, ((o.y || 1.6) + h / 2) / 2, -.1], [0, 0, 0], g);
  mesh(new THREE.BoxGeometry(w + .06, h + .06, .04), toon(0x2a2a28), [0, o.y || 1.6, -.03], [0, 0, 0], g); const p = L.plate(w, h, tx, g, [0, o.y || 1.6, 0]); p.position.z = .001; g.userData.plate = p; return g; }
export function table(w = 1.6, d = .9, col = 0x6a4a2a) { const g = new THREE.Group(), m = toon(col); mesh(new THREE.BoxGeometry(w, .06, d), m, [0, .76, 0], [0, 0, 0], g); for (const [x, z] of [[1, 1], [1, -1], [-1, 1], [-1, -1]]) mesh(new THREE.BoxGeometry(.06, .74, .06), m, [x * (w / 2 - .06), .37, z * (d / 2 - .06)], [0, 0, 0], g); return g; }
export function chair(col = 0x5a3a22) { const g = new THREE.Group(), m = toon(col); mesh(new THREE.BoxGeometry(.45, .05, .45), m, [0, .46, 0], [0, 0, 0], g); for (const [x, z] of [[1, 1], [1, -1], [-1, 1], [-1, -1]]) mesh(new THREE.BoxGeometry(.04, .46, .04), m, [x * .2, .23, z * .2], [0, 0, 0], g); mesh(new THREE.BoxGeometry(.04, .55, .45), m, [-.21, .75, 0], [0, 0, 0], g); return g; }
export function bed() { const g = new THREE.Group(); mesh(new THREE.BoxGeometry(2.0, .45, 1.0), toon(0x6a4a2a), [0, .225, 0], [0, 0, 0], g); mesh(new THREE.BoxGeometry(1.9, .18, .95), toon(0xe8e2d4), [0, .54, 0], [0, 0, 0], g); mesh(new THREE.BoxGeometry(.1, 1.0, 1.0), toon(0x5a3a22), [-1.0, .5, 0], [0, 0, 0], g); mesh(new THREE.BoxGeometry(.5, .14, .7), toon(0xf2f0ea), [-.7, .7, 0], [0, 0, 0], g); return g; }
export function wardrobe() { const g = new THREE.Group(); mesh(new THREE.BoxGeometry(.6, 2.1, 1.4), toon(0x5a3a22), [0, 1.05, 0], [0, 0, 0], g); mesh(new THREE.BoxGeometry(.02, 1.9, .02), toon(0x2a1a10), [.31, 1.05, 0], [0, 0, 0], g); return g; }
export function sofa(col = 0x6a3a3a) { const g = new THREE.Group(), m = toon(col); mesh(new THREE.BoxGeometry(.9, .42, 2.0), m, [0, .21, 0], [0, 0, 0], g); mesh(new THREE.BoxGeometry(.25, .5, 2.0), m, [-.33, .62, 0], [0, 0, 0], g); for (const s of [-1, 1]) mesh(new THREE.BoxGeometry(.9, .3, .2), m, [0, .55, s * .95], [0, 0, 0], g); return g; }
export function brandenburgGate() { const g = new THREE.Group(), m = toon(0xd8cca8), dk = toon(0xb8ac88);
  mesh(new THREE.BoxGeometry(65, 1.2, 12), dk, [0, .6, 0], [0, 0, 0], g);
  for (let i = 0; i < 6; i++) { const x = -15 + i * 6; for (const z of [-4.5, 4.5]) mesh(new THREE.CylinderGeometry(.85, .95, 14, 16), m, [x, 8.2, z], [0, 0, 0], g); mesh(new THREE.BoxGeometry(i === 0 || i === 5 ? 2.2 : 1.4, 14, 7.5), m, [x, 8.2, 0], [0, 0, 0], g); }
  mesh(new THREE.BoxGeometry(34, 2.2, 12), m, [0, 16.3, 0], [0, 0, 0], g); mesh(new THREE.BoxGeometry(26, 3.2, 10), m, [0, 19.0, 0], [0, 0, 0], g); mesh(new THREE.BoxGeometry(14, 2.0, 6), m, [0, 21.6, 0], [0, 0, 0], g);
  for (const s of [-1, 1]) mesh(new THREE.BoxGeometry(10, 9, 10), m, [s * 22, 5.7, 0], [0, 0, 0], g);
  // quadriga (simplified): chariot + four horse blocks, verdigris
  const q = toon(0x5a8a78); mesh(new THREE.BoxGeometry(1.6, 1.6, 2.4), q, [-1.2, 23.4, 0], [0, 0, 0], g); for (let i = 0; i < 4; i++) { const z = -1.8 + i * 1.2; mesh(new THREE.BoxGeometry(2.6, 1.2, .5), q, [1.2, 23.6, z], [0, 0, .2], g); mesh(new THREE.BoxGeometry(.6, 1.2, .4), q, [2.6, 24.4, z], [0, 0, -.4], g); }
  mesh(new THREE.CylinderGeometry(.06, .06, 3, 6), q, [-1.4, 25.2, 0], [0, 0, 0], g);
  return bake(g); }
export function fireTruck() { const g = truckW50({ col: 0xb81a14, canvas: false }); const lad = new THREE.Group(); for (const s of [-1, 1]) mesh(new THREE.BoxGeometry(5, .08, .08), toon(0xd8d8d0), [0, 0, s * .3], [0, 0, 0], lad); for (let i = 0; i < 12; i++) mesh(new THREE.BoxGeometry(.06, .06, .6), toon(0xd8d8d0), [-2.4 + i * .43, 0, 0], [0, 0, 0], lad); lad.position.set(-.6, 2.15, 0); g.add(lad); return g; }
