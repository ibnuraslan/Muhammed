// ===================== nw.js: characters, aircraft and props for the Night Witches film =====================
import * as L from './lib3.js';
import { buildFace } from './face.js';
const { THREE, mesh, mat, rng, lerp, clamp, GRAD } = L;
const V3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
export const TT = (lines, o = {}) => { const sz = o.size || 64, h = o.h || 256; return L.textTex(lines.map((s, i) => [s, sz, h / 2 + (i - (lines.length - 1) / 2) * sz * 1.15 + sz * .35, o.font]), o); };
const toon = (c, o = {}) => new THREE.MeshToonMaterial({ color: c, gradientMap: GRAD, ...o });
const add = (o, p) => { p.add(o); return o; };

// ---------- textures ----------
function starTex(o = {}) { const cv = document.createElement('canvas'); cv.width = cv.height = 256; const x = cv.getContext('2d'); x.translate(128, 128);
  const pts = []; for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + i * Math.PI / 5, r = i % 2 ? 46 : 118; pts.push([Math.cos(a) * r, Math.sin(a) * r]); }
  if (o.border !== false) { x.fillStyle = '#f2f0ea'; x.beginPath(); pts.forEach(([px, py], i) => { const k = 1.14; i ? x.lineTo(px * k, py * k + 4) : x.moveTo(px * k, py * k + 4); }); x.closePath(); x.fill(); }
  x.fillStyle = o.col || '#c8241c'; x.beginPath(); pts.forEach(([px, py], i) => i ? x.lineTo(px, py + 4) : x.moveTo(px, py + 4)); x.closePath(); x.fill();
  const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; return t; }
let STAR_T = null; const starT = () => STAR_T || (STAR_T = starTex());
export function decal(w, h, tex, o = {}) { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshToonMaterial({ map: tex, gradientMap: GRAD, transparent: true, alphaTest: .4, side: o.side ?? THREE.FrontSide, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 })); m.userData.noToon = true; m.castShadow = false; m.receiveShadow = true; return m; }
function holeTex(seed) { const cv = document.createElement('canvas'); cv.width = cv.height = 64; const x = cv.getContext('2d'), r = rng(seed); x.translate(32, 32);
  x.fillStyle = 'rgba(60,40,24,.85)'; x.beginPath(); for (let i = 0; i < 9; i++) { const a = i / 9 * 7, rr = 16 + r() * 12; i ? x.lineTo(Math.cos(a) * rr, Math.sin(a) * rr) : x.moveTo(Math.cos(a) * rr, Math.sin(a) * rr); } x.closePath(); x.fill();
  x.fillStyle = '#0a0604'; x.beginPath(); for (let i = 0; i < 9; i++) { const a = i / 9 * 7, rr = 8 + r() * 7; i ? x.lineTo(Math.cos(a) * rr, Math.sin(a) * rr) : x.moveTo(Math.cos(a) * rr, Math.sin(a) * rr); } x.closePath(); x.fill();
  const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; return t; }

// ---------- lofted fuselage ----------
function loft(sections, n = 16) { // sections: [x, halfW, yBottom, yTop, roundTop]
  const pos = [], idx = [];
  sections.forEach(([x, w, yb, yt, rt]) => { for (let i = 0; i < n; i++) { const a = i / n * Math.PI * 2, c = Math.cos(a), s = Math.sin(a); // a=0 -> +z side
      const yc = (yb + yt) / 2, hh = (yt - yb) / 2; let y = yc + hh * Math.sign(s) * Math.pow(Math.abs(s), s > 0 ? (rt ?? .55) : .25), z = w * Math.sign(c) * Math.pow(Math.abs(c), .3);
      pos.push(x, y, z); } });
  for (let k = 0; k < sections.length - 1; k++) for (let i = 0; i < n; i++) { const a = k * n + i, b = k * n + (i + 1) % n, c = (k + 1) * n + i, d = (k + 1) * n + (i + 1) % n; idx.push(a, b, c, b, d, c); }
  const cap = (k, flip) => { const base = pos.length / 3; const [x, , yb, yt] = sections[k]; pos.push(x, (yb + yt) / 2, 0); for (let i = 0; i < n; i++) { const a = k * n + i, b = k * n + (i + 1) % n; flip ? idx.push(base, a, b) : idx.push(base, b, a); } };
  cap(0, false); cap(sections.length - 1, true);
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals(); return g; }
// wing panel with rounded tips (span along z)
function wingGeo(span, chord, thick, tipR = .45) { const sh = new THREE.Shape(), hs = span / 2, hc = chord / 2, r = Math.min(tipR, hc);
  sh.moveTo(-hs + r, -hc); sh.lineTo(hs - r, -hc); sh.quadraticCurveTo(hs, -hc, hs, -hc + r); sh.lineTo(hs, hc - r); sh.quadraticCurveTo(hs, hc, hs - r, hc); sh.lineTo(-hs + r, hc); sh.quadraticCurveTo(-hs, hc, -hs, hc - r); sh.lineTo(-hs, -hc + r); sh.quadraticCurveTo(-hs, -hc, -hs + r, -hc);
  const g = new THREE.ExtrudeGeometry(sh, { depth: thick, bevelEnabled: true, bevelThickness: thick * .35, bevelSize: thick * .3, bevelSegments: 2, curveSegments: 6 }); g.translate(0, 0, -thick / 2); g.rotateX(Math.PI / 2); g.rotateY(Math.PI / 2); // span->z, chord->x
  return g; }
const strut = (a, b, r, m, parent) => { const A = V3(...a), B = V3(...b), d = B.clone().sub(A), len = d.length(); const s = mesh(new THREE.CylinderGeometry(r, r, len, 6), m, [0, 0, 0], [0, 0, 0], parent); s.position.copy(A).addScaledVector(d, .5); s.quaternion.setFromUnitVectors(V3(0, 1, 0), d.normalize()); return s; };

// ---------- Polikarpov Po-2 (U-2) two-seat open-cockpit biplane ----------
// body coords: nose +x, up +y, right wing +z; origin near the centre of gravity. Real size (span 11.4 m, length 8.2 m).
export function po2(o = {}) {
  const root = new THREE.Group(), body = new THREE.Group(); root.add(body);
  const green = mat(o.col ?? 0x46603a, .75), under = mat(o.under ?? 0x8aa4b4, .8), dk = mat(0x1e2018, .6, .3), metal = mat(0x6a6c66, .45, .6), wood = mat(0x7a4a26, .5), tyre = mat(0x141210, .9), black = mat(0x0a0806, 1);
  const fus = loft([[3.05, .4, -.42, .42, .8], [2.6, .44, -.48, .5, .7], [1.2, .44, -.52, .5, .6], [-.6, .4, -.5, .46, .6], [-1.9, .32, -.4, .42, .6], [-3.4, .16, -.12, .32, .6], [-4.45, .045, .1, .24, .6]], 18);
  mesh(fus, green, [0, 0, 0], [0, 0, 0], body);
  // belly in light blue
  const belly = loft([[3.0, .41, -.43, -.2, .2], [1.2, .45, -.53, -.25, .2], [-1.9, .33, -.41, -.2, .2], [-3.4, .165, -.13, 0, .2], [-4.4, .05, .1, .14, .2]], 18); mesh(belly, under, [0, 0, 0], [0, 0, 0], body);
  // engine: M-11 five-cylinder radial with exposed cylinders
  const eng = new THREE.Group(); eng.position.set(3.15, .02, 0); body.add(eng);
  mesh(new THREE.CylinderGeometry(.26, .3, .28, 20), dk, [0, 0, 0], [0, 0, Math.PI / 2], eng);
  for (let i = 0; i < 5; i++) { const a = i / 5 * Math.PI * 2 + Math.PI / 2, c = new THREE.Group(); c.rotation.x = a; eng.add(c);
    mesh(new THREE.CylinderGeometry(.085, .085, .36, 12), metal, [0, .42, 0], [0, 0, 0], c); for (let k = 0; k < 4; k++) mesh(new THREE.CylinderGeometry(.11, .11, .018, 12), dk, [0, .3 + k * .07, 0], [0, 0, 0], c); mesh(new THREE.CylinderGeometry(.07, .07, .08, 10), dk, [0, .63, 0], [0, 0, 0], c);
    strut([-.02, .55, 0], [-.35, .5, 0], .022, metal, c); }
  mesh(new THREE.TorusGeometry(.5, .035, 8, 30), mat(0x3a3430, .5, .5), [-.18, 0, 0], [0, Math.PI / 2, 0], eng); // exhaust collector ring
  const hub = new THREE.Group(); hub.position.set(.3, 0, 0); eng.add(hub); mesh(new THREE.ConeGeometry(.11, .22, 14), dk, [.11, 0, 0], [0, 0, -Math.PI / 2], hub);
  const prop = new THREE.Group(); hub.add(prop); for (const s of [-1, 1]) { const b = mesh(new THREE.BoxGeometry(.05, 1.12, .17), wood, [0, s * .6, 0], [0, s * .25, 0], prop); b.scale.set(1, 1, 1); mesh(new THREE.BoxGeometry(.052, .14, .16), mat(0xd8c890, .6), [0, s * 1.1, 0], [0, s * .25, 0], prop); }
  const disc = new THREE.Mesh(new THREE.CircleGeometry(1.18, 40), new THREE.MeshBasicMaterial({ color: 0x8a7a60, transparent: true, opacity: .16, depthWrite: false, side: THREE.DoubleSide })); disc.rotation.y = Math.PI / 2; disc.position.x = .02; disc.userData.noToon = true; hub.add(disc);
  // exhaust stub + glow (night)
  mesh(new THREE.CylinderGeometry(.05, .05, .7, 8), mat(0x3a3430, .5, .5), [2.75, -.5, .32], [0, 0, Math.PI / 2], body);
  const glow = new THREE.Sprite(new THREE.SpriteMaterial({ map: L.FIRE_T, color: 0xff9040, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, opacity: .0 })); glow.position.set(2.4, -.5, .32); glow.scale.setScalar(.5); body.add(glow);
  // wings: upper (with centre-section cut-out) and lower, red stars
  const UPY = 1.22, LOY = -.5, UPX = .95, LOX = .62, CH = 1.62;
  for (const s of [-1, 1]) { const uw = mesh(wingGeo(5.42, CH, .11), green, [UPX, UPY, s * (2.98)], [0, 0, 0], body); const uu = mesh(new THREE.PlaneGeometry(CH * .96, 5.2), under, [UPX, UPY - .085, s * 2.98], [Math.PI / 2, 0, 0], body); uu.userData.noOutline = true;
    const lw = mesh(wingGeo(4.9, CH, .11), green, [LOX, LOY, s * (2.9)], [s * -.035, 0, 0], body); const lu = mesh(new THREE.PlaneGeometry(CH * .96, 4.7), under, [LOX, LOY - .085, s * 2.9], [Math.PI / 2 + s * -.035, 0, 0], body); lu.userData.noOutline = true;
    // aileron lines
    mesh(new THREE.BoxGeometry(.03, .125, 2.2), dk, [UPX - CH / 2 + .35, UPY, s * 4.1], [0, 0, 0], body);
    // stars on top of upper wing and under the lower wing
    const st = decal(1.25, 1.25, starT()); st.rotation.x = -Math.PI / 2; st.position.set(UPX, UPY + .087, s * 4.2); body.add(st);
    const su = decal(1.15, 1.15, starT()); su.rotation.x = Math.PI / 2; su.position.set(LOX, LOY - .09, s * 3.9); body.add(su);
    // interplane N-struts
    const zs = s * 3.45; strut([LOX + .45, LOY + .05, zs], [UPX + .45, UPY - .05, zs], .035, wood, body); strut([LOX - .45, LOY + .05, zs], [UPX - .45, UPY - .05, zs], .035, wood, body); strut([LOX + .45, LOY + .05, zs], [UPX - .45, UPY - .05, zs], .022, metal, body);
    // flying wires
    strut([LOX + .2, LOY + .02, s * .5], [UPX + .2, UPY - .04, zs], .007, metal, body); strut([LOX - .1, LOY + .02, zs], [UPX - .1, UPY - .04, s * .45], .007, metal, body);
    // cabane struts
    strut([1.25, .45, s * .32], [UPX + .4, UPY - .05, s * .5], .03, metal, body); strut([.4, .45, s * .32], [UPX - .4, UPY - .05, s * .5], .03, metal, body); }
  mesh(new THREE.BoxGeometry(CH, .11, .56), green, [UPX, UPY, 0], [0, 0, 0], body); // centre section
  const lc = mesh(new THREE.BoxGeometry(CH, .11, 1.0), green, [LOX, LOY, 0], [0, 0, 0], body);
  // tail: stabiliser, fin and rudder with star
  const stab = mesh(wingGeo(3.1, .95, .06, .35), green, [-3.95, .22, 0], [0, 0, 0], body); mesh(new THREE.PlaneGeometry(.9, 3.0), under, [-3.95, .18, 0], [Math.PI / 2, 0, 0], body).userData.noOutline = true;
  const fs = new THREE.Shape(); fs.moveTo(-.1, 0); fs.lineTo(.55, 0); fs.lineTo(.2, .55); fs.quadraticCurveTo(.05, 1.15, -.45, 1.15); fs.quadraticCurveTo(-.85, 1.1, -.85, .6); fs.lineTo(-.8, 0); fs.closePath();
  const fg = new THREE.ExtrudeGeometry(fs, { depth: .06, bevelEnabled: false }); fg.translate(0, 0, -.03); mesh(fg, green, [-3.75, .27, 0], [0, 0, 0], body);
  for (const s of [-1, 1]) { const rs = decal(.62, .62, starT()); rs.position.set(-4.12, .78, s * .036); rs.rotation.y = s > 0 ? 0 : Math.PI; body.add(rs);
    const fstar = decal(.78, .78, starT()); fstar.position.set(-2.25, .05, s * (.36)); fstar.rotation.y = s > 0 ? -.08 : Math.PI + .08; body.add(fstar); }
  // cockpits: dark openings, padded coaming, small windscreens
  const cps = [-.35, -1.45], screens = [];
  cps.forEach((x, i) => { const w = i ? .3 : .32; const hole = mesh(new THREE.CircleGeometry(1, 24), black, [x, .47 - i * .02, 0], [-Math.PI / 2, 0, 0], body); hole.scale.set(.38, w, 1); hole.userData.noOutline = true;
    const rim = mesh(new THREE.TorusGeometry(1, .06, 6, 24), mat(0x3a2414, .5), [x, .48 - i * .02, 0], [Math.PI / 2, 0, 0], body); rim.scale.set(.38, w, 1);
    const ws = mesh(new THREE.PlaneGeometry(.34, .22), new THREE.MeshStandardMaterial({ color: 0xc8dce8, transparent: true, opacity: .35, roughness: .1, side: THREE.DoubleSide }), [x + .46, .57 - i * .02, 0], [0, Math.PI / 2, -.5], body); ws.userData.noToon = true; ws.userData.noOutline = true; screens.push(ws); });
  // main landing gear: V struts, axle, spoked wheels; tail skid
  const WX = 1.62, WY = -1.2, WR = .37, WZ = .86; const wheels = [];
  for (const s of [-1, 1]) { strut([2.05, -.45, s * .3], [WX, WY, s * (WZ - .13)], .035, metal, body); strut([1.05, -.45, s * .3], [WX, WY, s * (WZ - .13)], .035, metal, body); strut([WX, -.5, s * .02], [WX, WY, s * (WZ - .13)], .025, metal, body);
    const wh = new THREE.Group(); wh.position.set(WX, WY, s * WZ); body.add(wh); mesh(new THREE.TorusGeometry(WR - .07, .075, 10, 24), tyre, [0, 0, 0], [0, 0, 0], wh); mesh(new THREE.CylinderGeometry(WR - .1, WR - .1, .06, 20), mat(0x8a8c84, .5, .4), [0, 0, 0], [Math.PI / 2, 0, 0], wh); mesh(new THREE.CylinderGeometry(.07, .07, .16, 10), dk, [0, 0, 0], [Math.PI / 2, 0, 0], wh); wheels.push(wh); }
  mesh(new THREE.CylinderGeometry(.03, .03, 2 * WZ - .2, 8), metal, [WX, WY, 0], [Math.PI / 2, 0, 0], body);
  strut([-3.95, .1, 0], [-4.25, -.22, 0], .03, metal, body); mesh(new THREE.BoxGeometry(.2, .05, .06), metal, [-4.27, -.24, 0], [0, 0, .3], body);
  // bombs under the lower wing (FAB-50/100 style) on racks
  const bombs = []; for (const s of [-1, 1]) for (const z of [1.25, 1.95]) { const b = new THREE.Group(); b.position.set(LOX - .05, LOY - .32, s * z); body.add(b); const bm = mat(0x3a4232, .5, .3);
    mesh(new THREE.CylinderGeometry(.11, .11, .62, 14), bm, [0, 0, 0], [0, 0, Math.PI / 2], b); mesh(new THREE.SphereGeometry(.11, 14, 10), bm, [.31, 0, 0], [0, 0, 0], b).scale.set(1.6, 1, 1); mesh(new THREE.ConeGeometry(.11, .3, 12), bm, [-.46, 0, 0], [0, 0, Math.PI / 2], b); for (const r of [0, Math.PI / 2]) mesh(new THREE.BoxGeometry(.28, .26, .012), bm, [-.55, 0, 0], [r, 0, 0], b);
    mesh(new THREE.BoxGeometry(.3, .2, .04), dk, [0, .2, 0], [0, 0, 0], b); bombs.push(b); }
  // bullet holes (toggled for Popova's aircraft)
  const holes = new THREE.Group(); body.add(holes); holes.visible = !!o.holes; { const r = rng(42);
    for (let i = 0; i < 42; i++) { const k = r(); let p, n; const hs = .09 + r() * .06;
      if (k < .4) { const x = lerp(-3.2, 1.8, r()), s = r() < .5 ? -1 : 1; const hh = decal(hs, hs, holeTex(i)); hh.position.set(x, lerp(-.3, .35, r()), s * (x > -1.9 ? .43 - (x < -.6 ? (-.6 - x) * .08 : 0) : .32 - (-1.9 - x) * .11)); hh.rotation.y = s > 0 ? 0 : Math.PI; holes.add(hh); }
      else if (k < .75) { const s = r() < .5 ? -1 : 1, z = s * lerp(.8, 5.4, r()); const hh = decal(hs, hs, holeTex(i)); hh.rotation.x = -Math.PI / 2; hh.position.set(UPX + lerp(-.7, .7, r()), UPY + .09, z); holes.add(hh); }
      else { const s = r() < .5 ? -1 : 1, z = s * lerp(.7, 5.0, r()); const hh = decal(hs, hs, holeTex(i)); hh.rotation.x = -Math.PI / 2; hh.position.set(LOX + lerp(-.7, .7, r()), LOY + .09, z); holes.add(hh); } } }
  const lever = new THREE.Group(); lever.position.set(-1.12, .46, .2); body.add(lever); mesh(new THREE.CylinderGeometry(.012, .012, .18, 6), dk, [0, .09, 0], [0, 0, 0], lever); mesh(new THREE.SphereGeometry(.026, 8, 6), mat(0xc8241c, .5), [0, .18, 0], [0, 0, 0], lever); lever.rotation.z = .5;
  root.userData = { body, prop, disc, hub, glow, bombs, wheels, holes, cps, screens, lever, WX, WY, WR, groundA: 0, groundY: 0 };
  // ground attitude: main wheels and tail skid both touch y=0
  const yw = WY - WR, xt = -4.27, yt = -.27; const a = Math.atan2(yt - yw, WX - xt); root.userData.groundA = a; root.userData.groundY = -(WX * Math.sin(a) + yw * Math.cos(a));
  root.userData.flyY = 0;
  root.userData.set = (t, p = {}) => { // p: ground(bool) | pitch, roll, run(engine 0..1), bombs(bool)
    const u = root.userData; if (p.ground) { body.rotation.set(0, 0, u.groundA); body.position.set(0, u.groundY, 0); } else { body.rotation.set(p.roll ?? 0, 0, p.pitch ?? 0, 'YZX'); body.rotation.order = 'YXZ'; body.position.set(0, 0, 0); }
    const run = p.run ?? 0; prop.rotation.x = run > 0 ? t * (8 + run * 48) : (p.propA ?? .4); disc.visible = run > .3; disc.material.opacity = .1 + run * .1;
    glow.material.opacity = (p.glow ?? 0) * (.75 + Math.sin(t * 37) * .25); bombs.forEach((b, i) => b.visible = p.bombs ?? true);
    if (p.rollWheels !== undefined) wheels.forEach(w => w.rotation.z = -p.rollWheels / WR); };
  root.userData.set(0, { ground: true });
  root.traverse(m => { if (m.isMesh) { if (m.castShadow === undefined) m.castShadow = true; } }); return root; }
// local cockpit seat positions (in body coords) for the crew
export const SEAT = [V3(-.35, -.42, 0), V3(-1.45, -.44, 0)];

// ---------- people (women aircrew, mechanics, German soldiers, officials) ----------
const SKIN = [0xe2b496, 0xd8a684, 0xe8bea0, 0xcc9a78, 0xdcac8c];
export const OUTFIT = {
  flight: { top: 0x4e3424, low: 0x3a2e26, boots: true, hat: 'leather', leather: true },   // leather flight jacket, helmet, goggles
  suit: { top: 0x6a5a40, low: 0x5a4c36, boots: true, hat: 'leather', overall: true },      // canvas flight overall
  tunic: { top: 0x8a8456, low: 0x3a3e4a, boots: true, hat: 'pilotka', skirt: true },        // gymnastyorka, skirt, side cap
  tunicT: { top: 0x8a8456, low: 0x6e6a48, boots: true, hat: 'pilotka' },                    // with trousers
  mech: { top: 0x46505a, low: 0x40484f, boots: true, hat: 'kerchief', overall: true },       // mechanic overalls, headscarf
  armourer: { top: 0x5e5c40, low: 0x4e4c36, boots: true, hat: 'pilotka', overall: true },
  raskova: { top: 0x2c3448, low: 0x262c3c, boots: true, hat: 'peaked', hatC: 0x2c3448, band: 0x3a6ab0, skirt: true },
  dress: { top: 0x7a3a3a, low: 0x7a3a3a, hat: 'beret', skirt: true, dress: true },
  dress2: { top: 0x3a5a7a, low: 0x3a5a7a, hat: 'none', skirt: true, dress: true },
  dress3: { top: 0xd8d0b8, low: 0x4a4a5a, hat: 'kerchiefW', skirt: true },
  oldw: { top: 0x5a4a5a, low: 0x3a3440, hat: 'none', skirt: true, grey: true },
  instructor: { top: 0x2c3448, low: 0x262c3c, boots: true, hat: 'none', skirt: false },
  german: { top: 0x5e6656, low: 0x545a4c, boots: true, hat: 'stahlhelm', male: true },
  germanCap: { top: 0x5e6656, low: 0x545a4c, boots: true, hat: 'feldmutze', male: true },
  officer: { top: 0x7a7652, low: 0x2c3448, boots: true, hat: 'peaked', hatC: 0x6e6a48, band: 0xa8241c, male: true },
  civilM: { top: 0x3a3a42, low: 0x2e2e34, hat: 'cap', male: true },
  pilotM: { top: 0x4e3424, low: 0x3a2e26, boots: true, hat: 'none', male: true, leather: true },
};
export function person(o = {}) {
  const k = { ...OUTFIT[o.kit || 'flight'], ...(o.over || {}) }, r = rng((o.seed || 1) * 17 + 3), g = new THREE.Group(), male = !!k.male;
  const skinC = o.skin ?? SKIN[Math.floor(r() * SKIN.length)], skin = mat(skinC, .62);
  const hairC = k.grey ? 0xb8b4ac : (o.hairC ?? [0x2a1a12, 0x4a2e1c, 0x6a4a2a, 0x3a2a20, 0x8a6a3a][Math.floor(r() * 5)]);
  const top = mat(k.top, k.leather ? .45 : .9, k.leather ? .12 : 0), topDk = mat(new THREE.Color(k.top).multiplyScalar(.72), .9), low = mat(k.low, .9), boot = mat(0x16110d, .45, .1), belt = mat(0x3e2a1a, .55), brass = mat(0xc9a24d, .3, .9);
  // legs
  const pelvis = new THREE.Group(); pelvis.position.y = .95; g.add(pelvis);
  const legs = [-1, 1].map(s => { const hip = new THREE.Group(); hip.position.set(0, 0, s * (male ? .1 : .09)); pelvis.add(hip);
    mesh(new THREE.CylinderGeometry(male ? .085 : .078, .066, .46, 12), k.skirt && !k.boots ? skin : low, [0, -.23, 0], [0, 0, 0], hip);
    const knee = new THREE.Group(); knee.position.y = -.46; hip.add(knee);
    mesh(new THREE.CylinderGeometry(.064, .055, .42, 12), k.boots ? boot : (k.skirt ? skin : low), [0, -.21, 0], [0, 0, 0], knee);
    if (k.boots) mesh(new THREE.CylinderGeometry(.072, .068, .28, 12), boot, [0, -.27, 0], [0, 0, 0], knee);
    mesh(new THREE.BoxGeometry(.25, .075, .1), boot, [.055, -.445, 0], [0, 0, 0], knee);
    return { hip, knee }; });
  // torso
  const spine = new THREE.Group(); spine.position.y = .95; g.add(spine);
  const prof = male ? [[0, -.1], [.21, -.1], [.215, .05], [.21, .25], [.235, .44], [.2, .5], [.1, .535], [0, .54]] : [[0, -.1], [.2, -.1], [.19, .05], [.175, .16], [.2, .32], [.205, .42], [.18, .5], [.09, .53], [0, .535]];
  const tor = mesh(new THREE.LatheGeometry(prof.map(p => new THREE.Vector2(p[0], p[1])), 20), top, [0, 0, 0], [0, 0, 0], spine); tor.scale.set(.78, 1, 1);
  mesh(new THREE.TorusGeometry(.17, .022, 6, 22), belt, [0, .04, 0], [Math.PI / 2, 0, 0], spine).scale.set(.8, 1, 1);
  mesh(new THREE.BoxGeometry(.04, .05, .03), brass, [.142, .04, 0], [0, 0, 0], spine);
  if (k.leather) { mesh(new THREE.CylinderGeometry(.13, .16, .08, 16, 1, true), mat(0x6a5038, .9), [0, .5, 0], [0, 0, 0], spine).material.side = THREE.DoubleSide; // fur collar
    mesh(new THREE.BoxGeometry(.012, .42, .02), topDk, [.165, .27, .03], [0, 0, 0], spine); }
  if (!k.leather && !k.dress && !k.overall) { mesh(new THREE.BoxGeometry(.02, .2, .03), topDk, [.165, .4, 0], [0, 0, 0], spine); for (let i = 0; i < 3; i++) mesh(new THREE.SphereGeometry(.011, 6, 4), brass, [.17, .45 - i * .06, 0], [0, 0, 0], spine);
    for (const s of [-1, 1]) mesh(new THREE.BoxGeometry(.07, .015, .05), mat(o.collar ?? 0x3a6ab0, .7), [.08, .51, s * .08], [0, s * .5, 0], spine); }
  if (o.medals) for (let i = 0; i < o.medals; i++) { mesh(new THREE.CylinderGeometry(.018, .018, .006, 10), mat(i === 0 ? 0xd8b040 : 0xb8b8b0, .3, .9), [.155, .34 - (i > 2 ? .05 : 0), -.04 - (i % 3) * .042], [0, 0, Math.PI / 2], spine); mesh(new THREE.BoxGeometry(.006, .028, .03), mat(i === 0 ? 0xc8241c : 0x3a6ab0, .7), [.153, .375 - (i > 2 ? .05 : 0), -.04 - (i % 3) * .042], [0, 0, 0], spine); }
  if (o.goldStar) { mesh(new THREE.ConeGeometry(.026, .006, 5), mat(0xe8c040, .25, .9), [.16, .44, -.06], [0, 0, Math.PI / 2], spine); }
  // lower garment
  if (k.skirt) { const sk = mesh(new THREE.CylinderGeometry(.18, k.dress ? .27 : .23, k.dress ? .62 : .55, 18, 1, true), low, [0, k.dress ? -.27 : -.24, 0], [0, 0, 0], pelvis); sk.material.side = THREE.DoubleSide; sk.scale.set(.88, 1, 1); g.userData.sk = sk;
    const lap = mesh(new THREE.BoxGeometry(.46, .1, .36), low, [.2, -.02, 0], [0, 0, 0], pelvis); lap.visible = false; g.userData.lap = lap; }
  else mesh(new THREE.CylinderGeometry(.17, .18, .14, 16), low, [0, -.02, 0], [0, 0, 0], pelvis).scale.set(.82, 1, 1.1);
  // arms
  const arms = [-1, 1].map(s => { const sh = new THREE.Group(); sh.position.set(0, .46, s * (male ? .22 : .2)); spine.add(sh);
    mesh(new THREE.SphereGeometry(.066, 10, 8), top, [0, 0, 0], [0, 0, 0], sh);
    mesh(new THREE.CylinderGeometry(.06, .052, .3, 10), top, [0, -.16, 0], [0, 0, 0], sh);
    const el = new THREE.Group(); el.position.y = -.31; sh.add(el);
    mesh(new THREE.CylinderGeometry(.051, .047, .26, 10), top, [0, -.13, 0], [0, 0, 0], el);
    const glove = k.hat === 'leather' && !o.noGloves; const hand = mesh(new THREE.CapsuleGeometry(.03, .05, 4, 8), glove ? mat(0x2a1a10, .6) : skin, [.005, -.3, 0], [0, 0, 0], el); hand.scale.set(1.1, 1, .7);
    return { sh, el, hand }; });
  // head
  const neck = new THREE.Group(); neck.position.y = .56; spine.add(neck);
  mesh(new THREE.CylinderGeometry(.048, .054, .1, 10), skin, [0, .02, 0], [0, 0, 0], neck);
  const head = new THREE.Group(); head.position.y = .115; neck.add(head);
  buildFace(head, { seed: o.seed || 1, skin: skinC, hair: hairC, eye: o.eye || ['#3a2a1a', '#4a6a7a', '#4a5a3a', '#5a4a2a'][Math.floor(r() * 4)], beard: male && o.beard ? o.beard : 0, noMustache: !(male && o.mustache), y0: .02 });
  if (!male) head.children[0].scale.multiplyScalar(.95);
  const hairM = mat(hairC, .85);
  const H = k.hat;
  // hair: women have soft short bob / bun, men cropped
  if (H !== 'leather' && H !== 'stahlhelm') { const cap = mesh(new THREE.SphereGeometry(.114, 16, 10, 0, Math.PI * 2, 0, Math.PI * .5), hairM, [-.012, .058, 0], [0, 0, -.14], head); cap.scale.set(1.04, .78, 1);
    if (!male) { for (const s of [-1, 1]) mesh(new THREE.BoxGeometry(.085, .17, .04), hairM, [-.03, -.02, s * .1], [0, 0, 0], head); mesh(new THREE.BoxGeometry(.09, .2, .2), hairM, [-.075, -.02, 0], [0, 0, 0], head); if (o.bun) mesh(new THREE.SphereGeometry(.05, 10, 8), hairM, [-.11, .04, 0], [0, 0, 0], head); } }
  if (H === 'leather') { // leather flying helmet with ear flaps and goggles pushed up on the forehead
    const hm = mat(0x4a3020, .45, .1); const c = mesh(new THREE.SphereGeometry(.122, 20, 8, 0, Math.PI * 2, 0, Math.PI * .3), hm, [-.008, .045, 0], [0, 0, -.18], head); c.scale.set(1.04, .92, 1.0); const c2 = mesh(new THREE.SphereGeometry(.122, 20, 8, Math.PI + .95, Math.PI * 2 - 1.9, Math.PI * .29, Math.PI * .36), hm, [-.008, .045, 0], [0, 0, -.18], head); c2.scale.set(1.04, .92, 1.0); c2.material = hm; c2.material.side = THREE.DoubleSide;
    for (const s of [-1, 1]) { mesh(new THREE.BoxGeometry(.09, .13, .025), hm, [-.02, -.035, s * .108], [0, 0, 0], head); mesh(new THREE.BoxGeometry(.012, .1, .012), mat(0x2a1a10, .6), [.02, -.12, s * .1], [0, 0, 0], head); }
    if (!male) mesh(new THREE.BoxGeometry(.05, .08, .16), hairM, [-.1, -.08, 0], [0, 0, 0], head);
    const gog = new THREE.Group(); gog.position.set(.07, .095, 0); gog.rotation.z = -.35; head.add(gog); g.userData.goggles = gog;
    mesh(new THREE.TorusGeometry(.125, .01, 6, 24, Math.PI * 1.1), mat(0x2a2018, .6), [-.06, 0, 0], [Math.PI / 2, 0, -Math.PI * .05], gog).rotation.set(Math.PI / 2, 0, Math.PI * -.05 - .2);
    for (const s of [-1, 1]) { mesh(new THREE.CylinderGeometry(.034, .034, .03, 14), mat(0x6a5a40, .3, .7), [.0, 0, s * .045], [0, 0, Math.PI / 2], gog); const gl = mesh(new THREE.CircleGeometry(.028, 14), new THREE.MeshStandardMaterial({ color: 0x9ab8c8, roughness: .05, metalness: .3 }), [.016, 0, s * .045], [0, Math.PI / 2, 0], gog); gl.userData.noOutline = true; } }
  if (H === 'pilotka') { const pc = mat(k.top, .9); const p = mesh(new THREE.BoxGeometry(.2, .065, .1), pc, [-.01, .135, 0], [0, 0, -.05], head); p.scale.set(1, 1, 1); mesh(new THREE.BoxGeometry(.2, .02, .105), mat(new THREE.Color(k.top).multiplyScalar(.8), .9), [-.01, .105, 0], [0, 0, -.05], head); const st = mesh(new THREE.ConeGeometry(.017, .005, 5), mat(0xc8241c, .5), [.09, .13, 0], [0, 0, Math.PI / 2], head); }
  if (H === 'kerchief' || H === 'kerchiefW') { const kc = mat(H === 'kerchief' ? 0x7a3a3a : 0xe8e0d0, .9); const c = mesh(new THREE.SphereGeometry(.122, 16, 10, 0, Math.PI * 2, 0, Math.PI * .5), kc, [-.015, .06, 0], [0, 0, -.2], head); c.scale.set(1.04, .85, 1.02); mesh(new THREE.ConeGeometry(.05, .08, 8), kc, [-.13, .0, 0], [0, 0, -.6], head); }
  if (H === 'beret') { mesh(new THREE.CylinderGeometry(.125, .118, .04, 18), mat(o.beretC ?? 0x2a2a3a, .9), [-.02, .13, 0], [0, 0, .18], head); }
  if (H === 'peaked') { const hc = mat(k.hatC ?? 0x2c3448, .8); mesh(new THREE.CylinderGeometry(.14, .118, .06, 22), hc, [-.01, .15, 0], [0, 0, .06], head); mesh(new THREE.CylinderGeometry(.119, .119, .035, 22), mat(k.band ?? 0x3a6ab0, .7), [-.005, .115, 0], [0, 0, .06], head); mesh(new THREE.CylinderGeometry(.11, .11, .01, 18, 1, false, 0, Math.PI), mat(0x0c0c0c, .3), [.045, .1, 0], [0, 0, -.12], head); mesh(new THREE.ConeGeometry(.02, .006, 5), mat(0xc8241c, .5), [.118, .125, 0], [0, 0, Math.PI / 2], head); }
  if (H === 'cap') { mesh(new THREE.CylinderGeometry(.125, .115, .06, 18), mat(0x2a2a30, .9), [-.01, .13, 0], [0, 0, .08], head); mesh(new THREE.CylinderGeometry(.1, .1, .01, 16, 1, false, 0, Math.PI), mat(0x2a2a30, .9), [.06, .1, 0], [0, 0, -.12], head); }
  if (H === 'stahlhelm') { const hm = mat(0x4e5448, .55, .3); const dome = mesh(new THREE.SphereGeometry(.14, 20, 12, 0, Math.PI * 2, 0, Math.PI * .5), hm, [-.015, .095, 0], [0, 0, .1], head); dome.scale.set(1.08, .95, 1.02);
    const skirt = mesh(new THREE.CylinderGeometry(.152, .17, .07, 22, 1, true), hm, [-.03, .07, 0], [0, 0, .16], head); skirt.material.side = THREE.DoubleSide; skirt.scale.set(1.08, 1, 1.05); mesh(new THREE.BoxGeometry(.06, .025, .1), hairM, [-.09, .02, 0], [0, 0, 0], head); }
  if (H === 'feldmutze') { mesh(new THREE.BoxGeometry(.2, .07, .11), mat(k.top, .9), [-.01, .135, 0], [0, 0, -.05], head); }
  // carried props
  if (o.wrench) { const w = mesh(new THREE.BoxGeometry(.03, .28, .02), mat(0x8a8c90, .3, .8), [.02, -.38, 0], [0, 0, 0], arms[1].el); g.userData.wrench = w; }
  if (o.mapcase) { const mc = mesh(new THREE.BoxGeometry(.03, .26, .2), mat(0x5a3a22, .5), [-.04, -.1, 0], [0, 0, 0], arms[0].sh); mc.position.set(.0, -.62, .06); g.userData.mapcase = mc; }
  g.userData.rig = { legs, arms, spine, head, neck, pelvis };
  g.userData.pose = (t, p = {}) => {
    if (g.userData.sk) { g.userData.sk.visible = true; g.userData.lap.visible = false; }
    const sp = p.speed ?? 6.5, ph = t * sp + (o.seed || 0), w = p.walk ? Math.sin(ph) : 0, w2 = p.walk ? Math.sin(ph + Math.PI) : 0, amp = p.run ? .85 : (k.skirt && !k.boots ? .38 : .48);
    legs[0].hip.rotation.z = w * amp; legs[1].hip.rotation.z = w2 * amp; legs.forEach(l => { l.hip.rotation.x = 0; });
    legs[0].knee.rotation.z = p.walk ? -Math.max(0, -Math.cos(ph)) * (p.run ? 1.3 : .8) : 0; legs[1].knee.rotation.z = p.walk ? -Math.max(0, Math.cos(ph)) * (p.run ? 1.3 : .8) : 0;
    const swing = p.walk ? (p.run ? .8 : .36) : 0;
    arms[0].sh.rotation.z = (p.armL ?? 0) - w * swing; arms[1].sh.rotation.z = (p.armR ?? 0) + w * swing;
    arms[0].sh.rotation.x = p.armLx ?? .1; arms[1].sh.rotation.x = -(p.armRx ?? .1);
    arms[0].el.rotation.z = (p.elL ?? 0) + (p.walk ? (p.run ? 1.1 : .25) : .1); arms[1].el.rotation.z = (p.elR ?? 0) + (p.walk ? (p.run ? 1.1 : .25) : .1);
    const bob = p.walk ? Math.abs(Math.cos(ph)) * (p.run ? .07 : .03) : Math.sin(t * 1.7 + (o.seed || 0)) * .004;
    pelvis.position.y = .95 + bob; spine.position.y = .95 + bob; spine.rotation.z = (p.lean ?? 0) + (p.walk ? (p.run ? .18 : .04) : 0); spine.rotation.x = 0; pelvis.rotation.set(0, 0, 0); neck.rotation.set(0, 0, 0);
    head.rotation.y = (p.look ?? 0) + Math.sin(t * .45 + (o.seed || 0) * 3) * .05; head.rotation.z = p.nod ?? 0; head.rotation.x = 0;
    if (g.userData.goggles) { g.userData.goggles.rotation.set(0, 0, -.35); g.userData.goggles.position.set(.07, .095, 0); }
  };
  g.userData.pose(0);
  // eyes sit slightly forward so they read at film distance (coordinator eye fix)
  g.traverse(q => { const ey = q.userData && q.userData.eyes; if (!ey || q.userData.eyeFix) return; q.userData.eyeFix = 1; const S0 = ey[0].geometry.parameters.radius / .14; ey.forEach((e, k) => { e.position.x += .09 * S0; e.scale.setScalar(1.15); const l = q.userData.lids && q.userData.lids[k]; if (l) { l.position.x += .09 * S0; l.scale.setScalar(1.15); } }); });
  const sc = o.height || ((male ? 1.0 : .94) + r() * .05); g.scale.setScalar(sc);
  g.traverse(m => { if (m.isMesh) { m.castShadow = true; m.receiveShadow = true; } });
  return g; }
// extra poses (on top of L.pose)
export function act(m, t, kind, p = {}) { const r = m.userData.rig, u = m.userData;
  if (kind === 'cockpit') { // seated in an open cockpit: thighs forward, hands forward on stick / map
    for (const l of r.legs) { l.hip.rotation.z = 1.45; l.knee.rotation.z = -1.35; } r.pelvis.position.y = .5; r.spine.position.y = .5; r.spine.rotation.z = -.05 + (p.lean ?? 0);
    r.arms[0].sh.rotation.z = .55 + (p.armL ?? 0); r.arms[0].el.rotation.z = 1.0; r.arms[1].sh.rotation.z = .6 + (p.armR ?? 0); r.arms[1].el.rotation.z = .9; if (u.sk) { u.sk.visible = false; u.lap.visible = true; } }
  if (kind === 'crouch') { r.legs[0].hip.rotation.z = 1.9; r.legs[1].hip.rotation.z = 1.7; r.legs[0].knee.rotation.z = -2.3; r.legs[1].knee.rotation.z = -2.3; r.pelvis.position.y = .4; r.spine.position.y = .4; r.spine.rotation.z = -.35; r.head.rotation.z = -.3;
    r.arms[1].sh.rotation.z = 1.2; r.arms[1].el.rotation.z = .3; r.arms[0].sh.rotation.z = .9; r.arms[0].el.rotation.z = .6; if (u.sk) u.sk.visible = false; }
  if (kind === 'work') { const s = Math.sin(t * (p.rate || 5)); r.arms[1].sh.rotation.z = 1.25 + s * .15; r.arms[1].el.rotation.z = .5 + s * .2; r.arms[0].sh.rotation.z = 1.1; r.arms[0].el.rotation.z = .6; r.head.rotation.z = -.15 + (p.headZ ?? 0); }
  if (kind === 'reachUp') { const s = Math.sin(t * (p.rate || 4)); r.arms[1].sh.rotation.z = 2.5 + s * .1; r.arms[1].el.rotation.z = .2 + s * .15; r.arms[0].sh.rotation.z = 2.3; r.arms[0].el.rotation.z = .3; r.head.rotation.z = .4; }
  if (kind === 'carry') { r.arms[0].sh.rotation.z = .55; r.arms[0].el.rotation.z = 1.3; r.arms[1].sh.rotation.z = .55; r.arms[1].el.rotation.z = 1.3; r.arms[0].sh.rotation.x = .25; r.arms[1].sh.rotation.x = -.25; }
  if (kind === 'carryLow') { r.arms[0].sh.rotation.z = .25; r.arms[0].el.rotation.z = .6; r.arms[1].sh.rotation.z = .25; r.arms[1].el.rotation.z = .6; r.arms[0].sh.rotation.x = .2; r.arms[1].sh.rotation.x = -.2; r.spine.rotation.z = -.12; }
  if (kind === 'lookUp') { r.head.rotation.z = .5 + (p.k ?? 0); }
  if (kind === 'lookDown') { r.head.rotation.z = -.5; }
  if (kind === 'cheer') { r.arms[0].sh.rotation.z = -2.6 + Math.sin(t * 6) * .3; r.arms[1].sh.rotation.z = -2.6 - Math.sin(t * 6) * .3; r.arms[0].sh.rotation.x = .4; r.arms[1].sh.rotation.x = -.4; }
  if (kind === 'wave') { r.arms[1].sh.rotation.z = 2.6; r.arms[1].sh.rotation.x = -.5 + Math.sin(t * 7) * .35; r.arms[1].el.rotation.z = .3; }
  if (kind === 'hug') { r.arms[0].sh.rotation.z = 1.2; r.arms[0].sh.rotation.x = .9; r.arms[0].el.rotation.z = .9; r.arms[1].sh.rotation.z = 1.2; r.arms[1].sh.rotation.x = -.9; r.arms[1].el.rotation.z = .9; }
  if (kind === 'hold') { r.arms[1].sh.rotation.z = .9; r.arms[1].el.rotation.z = 1.2; r.arms[0].sh.rotation.z = .9; r.arms[0].el.rotation.z = 1.2; r.head.rotation.z = -.35; }
  if (kind === 'phone') { r.arms[1].sh.rotation.z = .4; r.arms[1].sh.rotation.x = -1.0; r.arms[1].el.rotation.z = 2.4; }
  if (kind === 'point') { r.arms[1].sh.rotation.z = 1.45 + (p.up ?? 0); r.arms[1].el.rotation.z = .1; r.arms[1].sh.rotation.x = -.15; }
  if (kind === 'goggles') { if (u.goggles) u.goggles.rotation.z = -.35 + (p.down ?? 0) * .62, u.goggles.position.set(.07 + (p.down ?? 0) * .015, .095 - (p.down ?? 0) * .07, 0); }
  if (kind === 'sitBench') { for (const l of r.legs) { l.hip.rotation.z = 1.5; l.knee.rotation.z = -1.5; } r.pelvis.position.y = .5; r.spine.position.y = .5; if (u.sk) { u.lap.visible = true; } }
  if (kind === 'crank') { const s = Math.sin(t * (p.rate || 3)); r.arms[0].sh.rotation.z = 1.8 + s * .6; r.arms[1].sh.rotation.z = 1.8 + s * .6; r.arms[0].el.rotation.z = .2; r.arms[1].el.rotation.z = .2; r.spine.rotation.z = -.2 - s * .1; }
}
// ---------- props ----------
export function lampPost(h = 2.2, lit = true) { const g = new THREE.Group(); mesh(new THREE.CylinderGeometry(.04, .05, h, 8), mat(0x3a2a1e, .8), [0, h / 2, 0], [0, 0, 0], g);
  mesh(new THREE.CylinderGeometry(.09, .11, .2, 10), mat(0x2a2a26, .5, .5), [0, h + .1, 0], [0, 0, 0], g); const gl = mesh(new THREE.CylinderGeometry(.075, .075, .14, 10), new THREE.MeshBasicMaterial({ color: lit ? 0xffd890 : 0x555048 }), [0, h - .04, 0], [0, 0, 0], g); gl.userData.noToon = true;
  const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: L.FIRE_T, color: 0xffc070, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, opacity: lit ? .8 : 0 })); sp.position.y = h - .04; sp.scale.setScalar(1.0); g.add(sp); g.userData.glow = sp; return g; }
export function flarePot(lit = true) { const g = new THREE.Group(); mesh(new THREE.CylinderGeometry(.12, .14, .22, 10), mat(0x2a2a26, .6, .4), [0, .11, 0], [0, 0, 0], g); const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: L.FIRE_T, color: 0xffb060, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, opacity: lit ? .95 : 0 })); sp.position.y = .38; sp.scale.set(.55, .75, 1); g.add(sp); g.userData.glow = sp; return g; }
export function searchlight() { const g = new THREE.Group(), m = mat(0x4e5448, .55, .4), dk = mat(0x1e201c, .6);
  for (let i = 0; i < 4; i++) { const a = i / 4 * Math.PI * 2 + .4; strut([0, .9, 0], [Math.cos(a) * .8, 0, Math.sin(a) * .8], .04, m, g); }
  mesh(new THREE.CylinderGeometry(.3, .35, .2, 14), m, [0, .9, 0], [0, 0, 0], g); const yoke = new THREE.Group(); yoke.position.y = 1.05; g.add(yoke);
  for (const s of [-1, 1]) mesh(new THREE.BoxGeometry(.1, .9, .08), m, [0, .4, s * .72], [0, 0, 0], yoke);
  const drum = new THREE.Group(); drum.position.y = .75; yoke.add(drum); mesh(new THREE.CylinderGeometry(.66, .66, .95, 24), m, [0, 0, 0], [0, 0, Math.PI / 2], drum); mesh(new THREE.CylinderGeometry(.6, .6, .05, 24), dk, [-.5, 0, 0], [0, 0, Math.PI / 2], drum);
  const lens = mesh(new THREE.CircleGeometry(.6, 28), new THREE.MeshBasicMaterial({ color: 0xfffbe8 }), [.49, 0, 0], [0, Math.PI / 2, 0], drum); lens.userData.noToon = true;
  // light beam: long additive cone along +x
  const beamG = new THREE.CylinderGeometry(.55, 9, 600, 24, 1, true); beamG.translate(0, 300, 0); beamG.rotateZ(-Math.PI / 2);
  const cv = document.createElement('canvas'); cv.width = 4; cv.height = 256; const x = cv.getContext('2d'), gr = x.createLinearGradient(0, 0, 0, 256); gr.addColorStop(0, 'rgba(255,255,255,0)'); gr.addColorStop(.55, 'rgba(255,255,255,.3)'); gr.addColorStop(.97, 'rgba(255,255,255,1)'); gr.addColorStop(1, 'rgba(255,255,255,.4)'); x.fillStyle = gr; x.fillRect(0, 0, 4, 256); const bt = new THREE.CanvasTexture(cv);
  const beam = new THREE.Mesh(beamG, new THREE.MeshBasicMaterial({ color: 0xdfe8ff, map: bt, transparent: true, opacity: .2, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, fog: false })); beam.position.x = .5; beam.userData.noToon = true; beam.castShadow = false; drum.add(beam);
  const flare = new THREE.Sprite(new THREE.SpriteMaterial({ map: L.FIRE_T, color: 0xeef4ff, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, opacity: .9 })); flare.position.x = .6; flare.scale.setScalar(2.4); drum.add(flare);
  g.userData = { yoke, drum, beam, flare };
  g.userData.aim = (tx, ty, tz) => { const p = V3(); g.updateMatrixWorld(true); drum.getWorldPosition(p); const d = V3(tx, ty, tz).sub(p); const inv = new THREE.Quaternion(); g.getWorldQuaternion(inv); d.applyQuaternion(inv.invert()); yoke.rotation.y = Math.atan2(-d.z, d.x); drum.rotation.z = Math.atan2(d.y, Math.hypot(d.x, d.z)); };
  g.userData.on = (v = 1) => { beam.visible = v > 0; flare.visible = v > 0; beam.material.opacity = .2 * v; lens.material.color.set(v > 0 ? 0xfffbe8 : 0x3a3a3a); };
  return g; }
// 20 mm flak gun on a cruciform platform
export function flak() { const g = new THREE.Group(), m = mat(0x5a6052, .55, .35), dk = mat(0x1e201c, .5, .5);
  for (const r of [0, Math.PI / 2]) mesh(new THREE.BoxGeometry(2.6, .14, .22), m, [0, .15, 0], [0, r, 0], g); for (const [x, z] of [[1.25, 0], [-1.25, 0], [0, 1.25], [0, -1.25]]) mesh(new THREE.CylinderGeometry(.1, .12, .16, 8), dk, [x, .08, z], [0, 0, 0], g);
  const tur = new THREE.Group(); tur.position.y = .3; g.add(tur); mesh(new THREE.CylinderGeometry(.35, .4, .25, 14), m, [0, .12, 0], [0, 0, 0], tur); mesh(new THREE.BoxGeometry(.1, .7, .9), m, [-.1, .5, 0], [0, 0, 0], tur); mesh(new THREE.BoxGeometry(.06, .5, .02), m, [0, .5, .48], [0, 0, 0], tur);
  const gun = new THREE.Group(); gun.position.set(0, .75, 0); tur.add(gun); mesh(new THREE.BoxGeometry(.9, .2, .18), dk, [.1, 0, 0], [0, 0, 0], gun); mesh(new THREE.CylinderGeometry(.03, .035, 1.5, 8), dk, [1.2, .02, 0], [0, 0, Math.PI / 2], gun); mesh(new THREE.CylinderGeometry(.05, .05, .2, 8), dk, [1.95, .02, 0], [0, 0, Math.PI / 2], gun); mesh(new THREE.BoxGeometry(.25, .3, .08), dk, [.05, -.15, .14], [0, 0, 0], gun);
  const seat = mesh(new THREE.BoxGeometry(.3, .05, .3), dk, [-.65, .3, 0], [0, 0, 0], tur);
  const mf = new THREE.Sprite(new THREE.SpriteMaterial({ map: L.FIRE_T, color: 0xffd080, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true })); mf.position.set(2.15, .02, 0); mf.scale.setScalar(.9); gun.add(mf);
  g.userData = { tur, gun, mf, muzzle: V3(2.15, .02, 0) }; g.userData.aim = (tx, ty, tz) => { const p = V3(); g.updateMatrixWorld(true); gun.getWorldPosition(p); const d = V3(tx, ty, tz).sub(p); tur.rotation.y = Math.atan2(-d.z, d.x) - g.rotation.y; gun.rotation.z = Math.atan2(d.y, Math.hypot(d.x, d.z)); };
  return g; }
// tracer streams: pool of sprites; update(t, from Vec3, to Vec3 (direction*len), on)
export function tracers(n = 14, col = 0xffc050) { const g = new THREE.Group(), sp = []; for (let i = 0; i < n; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: L.SPARK_T, color: col, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, fog: false })); s.scale.set(.9, .9, 1); g.add(s); sp.push(s); }
  g.userData.update = (t, A, B, on = 1, rate = 1.3) => sp.forEach((s, i) => { const ph = ((t * rate + i / n) % 1); s.position.copy(A).lerp(B, ph); s.visible = on > 0; s.material.opacity = on * (1 - ph * .6); const k = 1.4 - ph * .6; s.scale.set(k, k, 1); }); return g; }
// flak burst: flash + dark puff
export function burst() { const g = new THREE.Group(); const fl = new THREE.Sprite(new THREE.SpriteMaterial({ map: L.FIRE_T, color: 0xffe0a0, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, fog: false })); g.add(fl);
  const pf = []; for (let i = 0; i < 6; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: smokeTex(), color: 0x3a3836, transparent: true, depthWrite: false, opacity: .8 })); g.add(s); pf.push(s); }
  g.userData.update = tt => { g.visible = tt >= 0 && tt < 4; if (!g.visible) return; fl.visible = tt < .3; fl.scale.setScalar(6 * (1 - tt / .3) + 1); pf.forEach((s, i) => { const r = rng(i + 3); s.position.set((r() - .5) * 2.4 * Math.min(1, tt * 3), (r() - .5) * 1.6 * Math.min(1, tt * 3) + tt * .4, (r() - .5) * 2.4 * Math.min(1, tt * 3)); s.scale.setScalar(2 + tt * 1.4); s.material.opacity = .8 * clamp(tt * 8) * (1 - tt / 4); }); }; return g; }
let SMT = null; function smokeTex() { if (SMT) return SMT; const cv = document.createElement('canvas'); cv.width = cv.height = 64; const x = cv.getContext('2d'), gr = x.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, 'rgba(255,255,255,.9)'); gr.addColorStop(.6, 'rgba(255,255,255,.5)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = gr; x.fillRect(0, 0, 64, 64); return SMT = new THREE.CanvasTexture(cv); }
// lorry (GAZ-AA style) with optional fuel tank or tarp
export function lorry(o = {}) { const g = new THREE.Group(), m = mat(o.col ?? 0x4a5a3a, .7), dk = mat(0x1a1a18, .6), tyre = mat(0x141210, .9);
  mesh(new THREE.BoxGeometry(5.2, .2, 1.2), dk, [0, .62, 0], [0, 0, 0], g); mesh(new THREE.BoxGeometry(1.3, .8, 1.5), m, [1.95, 1.1, 0], [0, 0, 0], g); mesh(new THREE.BoxGeometry(.2, .7, 1.1), dk, [2.62, 1.05, 0], [0, 0, 0], g);
  for (const s of [-1, 1]) { const f = mesh(new THREE.CylinderGeometry(.48, .48, .3, 14, 1, false, 0, Math.PI), m, [2.0, .55, s * .78], [Math.PI / 2, 0, 0], g); f.material.side = THREE.DoubleSide; }
  mesh(new THREE.BoxGeometry(1.3, 1.3, 1.9), m, [.75, 1.45, 0], [0, 0, 0], g); for (const s of [-1, 1]) mesh(new THREE.BoxGeometry(.6, .5, .02), mat(0x1c2630, .2, .3), [.85, 1.75, s * .96], [0, 0, 0], g); mesh(new THREE.BoxGeometry(.02, .45, 1.5), mat(0x1c2630, .2, .3), [1.41, 1.78, 0], [0, 0, 0], g);
  if (o.tank) { mesh(new THREE.CylinderGeometry(.75, .75, 2.9, 20), mat(0x5a6448, .5, .3), [-1.25, 1.5, 0], [0, 0, Math.PI / 2], g); mesh(new THREE.CylinderGeometry(.2, .2, .2, 12), dk, [-1.0, 2.3, 0], [0, 0, 0], g); }
  else { mesh(new THREE.BoxGeometry(3.0, .5, 2.0), mat(0x6a5a40, .9), [-1.25, 1.0, 0], [0, 0, 0], g); if (o.tarp) mesh(new THREE.CylinderGeometry(1.0, 1.0, 3.0, 14, 1, false, -Math.PI / 2, Math.PI), mat(0x5a5a40, .95), [-1.25, 1.25, 0], [0, 0, Math.PI / 2], g); }
  const wheels = []; for (const [x, s] of [[2.0, -1], [2.0, 1], [-.9, -1], [-.9, 1], [-1.9, -1], [-1.9, 1]]) { const w = mesh(new THREE.CylinderGeometry(.42, .42, .26, 16), tyre, [x, .42, s * .82], [Math.PI / 2, 0, 0], g); wheels.push(w); }
  const lamps = []; for (const s of [-1, 1]) { const l = mesh(new THREE.CylinderGeometry(.1, .1, .1, 10), new THREE.MeshBasicMaterial({ color: o.lights ? 0xffe0a0 : 0x6a6a60 }), [2.62, 1.0, s * .55], [0, 0, Math.PI / 2], g); l.userData.noToon = true; lamps.push(l); }
  g.userData = { wheels }; return g; }
// bomb trolley with two bombs
export function bombCart(n = 2) { const g = new THREE.Group(), m = mat(0x3a3a34, .6, .4); mesh(new THREE.BoxGeometry(1.4, .08, .7), m, [0, .32, 0], [0, 0, 0], g); for (const x of [-.55, .55]) mesh(new THREE.CylinderGeometry(.18, .18, .82, 12), mat(0x141210, .9), [x, .18, 0], [Math.PI / 2, 0, 0], g); strut([.7, .36, 0], [1.5, .9, 0], .025, m, g);
  const bm = mat(0x3a4232, .5, .3); for (let i = 0; i < n; i++) { const b = new THREE.Group(); b.position.set(0, .48, (i - (n - 1) / 2) * .26); g.add(b); mesh(new THREE.CylinderGeometry(.11, .11, .62, 14), bm, [0, 0, 0], [0, 0, Math.PI / 2], b); mesh(new THREE.SphereGeometry(.11, 12, 8), bm, [.31, 0, 0], [0, 0, 0], b).scale.set(1.6, 1, 1); mesh(new THREE.ConeGeometry(.11, .3, 12), bm, [-.46, 0, 0], [0, 0, Math.PI / 2], b); } return g; }
export function bomb(col = 0x3a4232) { const b = new THREE.Group(), bm = mat(col, .5, .3); mesh(new THREE.CylinderGeometry(.11, .11, .62, 14), bm, [0, 0, 0], [0, 0, Math.PI / 2], b); mesh(new THREE.SphereGeometry(.11, 12, 8), bm, [.31, 0, 0], [0, 0, 0], b).scale.set(1.6, 1, 1); mesh(new THREE.ConeGeometry(.11, .3, 12), bm, [-.46, 0, 0], [0, 0, Math.PI / 2], b); for (const r of [0, Math.PI / 2]) mesh(new THREE.BoxGeometry(.28, .26, .012), bm, [-.55, 0, 0], [r, 0, 0], b); return b; }
export function fuelDrum(col = 0x4a5a3a) { const g = new THREE.Group(); mesh(new THREE.CylinderGeometry(.29, .29, .88, 16), mat(col, .55, .3), [0, .44, 0], [0, 0, 0], g); for (const y of [.25, .63]) mesh(new THREE.TorusGeometry(.295, .015, 6, 18), mat(0x2a2a26, .5), [0, y, 0], [Math.PI / 2, 0, 0], g); return g; }
export function tent(w = 4, d = 3, col = 0x5a5a40) { const g = new THREE.Group(); const sh = new THREE.Shape(); sh.moveTo(-d / 2, 0); sh.lineTo(0, 2.2); sh.lineTo(d / 2, 0); sh.closePath(); const geo = new THREE.ExtrudeGeometry(sh, { depth: w, bevelEnabled: false }); geo.translate(0, 0, -w / 2); mesh(geo, mat(col, .95), [0, 0, 0], [0, Math.PI / 2, 0], g); mesh(new THREE.PlaneGeometry(.8, 1.3), mat(0x14100c, 1), [w / 2 + .01, .65, 0], [0, Math.PI / 2, 0], g); return g; }
export function dugout(w = 4, d = 3) { const g = new THREE.Group(), earth = mat(0x4a3e2e, 1), log = mat(0x5a4632, .9); const mound = mesh(new THREE.SphereGeometry(1, 16, 8, 0, Math.PI * 2, 0, Math.PI / 2), earth, [0, 0, 0], [0, 0, 0], g); mound.scale.set(w / 2, 1.1, d / 2);
  for (const s of [-.5, .5]) mesh(new THREE.BoxGeometry(.18, 1.3, .18), log, [w / 2 - .1, .65, s], [0, 0, 0], g); mesh(new THREE.BoxGeometry(.2, .2, 1.4), log, [w / 2 - .1, 1.32, 0], [0, 0, 0], g); const door = mesh(new THREE.PlaneGeometry(.9, 1.2), new THREE.MeshBasicMaterial({ color: 0xffb860 }), [w / 2 - .05, .6, 0], [0, Math.PI / 2, 0], g); door.userData.noToon = true; g.userData.door = door; return g; }
export function birch(h = 9, seed = 1, o = {}) { const g = new THREE.Group(), r = rng(seed), bark = mat(0xe8e4d8, .8); mesh(new THREE.CylinderGeometry(.09, .16, h, 7), bark, [0, h / 2, 0], [0, 0, (r() - .5) * .08], g); for (let i = 0; i < 6; i++) mesh(new THREE.BoxGeometry(.05, .06, .3), mat(0x1a1a18, .8), [0, 1 + i * h / 8, 0], [0, r() * 6, 0], g).scale.set(1, 1, .7);
  if (!o.bare) for (let i = 0; i < 5; i++) { const b = mesh(new THREE.IcosahedronGeometry(1, 1), toon(o.leaf ?? [0x5a7a32, 0x6a8a3a, 0x4a6a2a][i % 3]), [(r() - .5) * 2, h * (.62 + r() * .35), (r() - .5) * 2], [r(), r(), r()], g); b.scale.setScalar(1.2 + r() * 1.0); b.userData.noToon = true; } return g; }
export function pineRow(n, x0, x1, z0, z1, seed = 3, o = {}) { const r = rng(seed), dark = toon(o.col ?? 0x22382a), g = new THREE.Group(); const coneG = new THREE.ConeGeometry(1, 1, 8); const cones = new THREE.InstancedMesh(coneG, dark, n * 3), m = new THREE.Matrix4(), q = new THREE.Quaternion(), sv = new THREE.Vector3(), pv = new THREE.Vector3(); let k = 0;
  for (let i = 0; i < n; i++) { const x = lerp(x0, x1, r()), z = lerp(z0, z1, r()), h = (o.h || 9) + r() * (o.hv || 8); for (let j = 0; j < 3; j++) { const w = h * (.3 - j * .07), y = h * (.3 + j * .22); pv.set(x, y, z); sv.set(w, h * .4, w); m.compose(pv, q, sv); cones.setMatrixAt(k++, m); } }
  cones.castShadow = true; cones.receiveShadow = true; cones.userData.noToon = true; g.add(cones); if (o.snow) { const caps = new THREE.InstancedMesh(coneG, toon(0xe8eef4), n * 3); for (let i = 0; i < n * 3; i++) { cones.getMatrixAt(i, m); m.decompose(pv, q, sv); pv.y += sv.y * .08; sv.multiplyScalar(.8); m.compose(pv, q, sv); caps.setMatrixAt(i, m); } caps.userData.noToon = true; g.add(caps); } return g; }
export function hangar(w = 18, d = 14, h = 7) { const g = new THREE.Group(), wall = mat(0x8a7a62, .9), roof = mat(0x5a5a54, .8, .2); mesh(new THREE.CylinderGeometry(h, h, d, 24, 1, true, -Math.PI / 2, Math.PI), roof, [0, 0, 0], [-Math.PI / 2, 0, 0], g).scale.set(w / 2 / h, 1, 1); g.children[0].material.side = THREE.DoubleSide;
  const back = mesh(new THREE.CircleGeometry(1, 24, 0, Math.PI), wall, [0, 0, -d / 2], [0, 0, 0], g); back.scale.set(w / 2, h, 1); back.material = back.material.clone(); back.material.side = THREE.DoubleSide; return g; }
export function windsock() { const g = new THREE.Group(); mesh(new THREE.CylinderGeometry(.05, .06, 6, 8), mat(0xe8e4d8, .6), [0, 3, 0], [0, 0, 0], g); const sock = new THREE.Group(); sock.position.y = 5.8; g.add(sock); const s = mesh(new THREE.CylinderGeometry(.35, .15, 1.8, 12, 1, true), mat(0xe8742a, .8), [.9, 0, 0], [0, 0, Math.PI / 2], sock); s.material.side = THREE.DoubleSide; g.userData.sock = sock; return g; }
export function lantern(lit = true) { const g = new THREE.Group(); mesh(new THREE.CylinderGeometry(.08, .1, .04, 10), mat(0x2a2a26, .5, .5), [0, .02, 0], [0, 0, 0], g); const gl = mesh(new THREE.CylinderGeometry(.07, .07, .16, 10), new THREE.MeshBasicMaterial({ color: lit ? 0xffd890 : 0x504a40, transparent: true, opacity: .9 }), [0, .12, 0], [0, 0, 0], g); gl.userData.noToon = true; mesh(new THREE.ConeGeometry(.09, .08, 10), mat(0x2a2a26, .5, .5), [0, .24, 0], [0, 0, 0], g); mesh(new THREE.TorusGeometry(.05, .008, 6, 12, Math.PI), mat(0x2a2a26, .5, .5), [0, .3, 0], [0, 0, 0], g);
  const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: L.FIRE_T, color: 0xffc070, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, opacity: lit ? .7 : 0 })); sp.position.y = .12; sp.scale.setScalar(.55); g.add(sp); return g; }
export function stand(w = 1.4, h = 1.4) { const g = new THREE.Group(), m = mat(0x6a4a2a, .8); mesh(new THREE.BoxGeometry(w, .05, .6), m, [0, h, 0], [0, 0, 0], g); for (const [x, z] of [[-w / 2 + .05, -.25], [w / 2 - .05, -.25], [-w / 2 + .05, .25], [w / 2 - .05, .25]]) mesh(new THREE.BoxGeometry(.05, h, .05), m, [x, h / 2, z], [0, 0, 0], g); return g; }
export function ladder(h = 1.8) { const g = new THREE.Group(), m = mat(0x7a5a3a, .8); for (const s of [-.22, .22]) mesh(new THREE.BoxGeometry(.05, h, .05), m, [0, h / 2, s], [0, 0, 0], g); for (let i = 0; i < 6; i++) mesh(new THREE.BoxGeometry(.04, .04, .44), m, [0, .25 + i * (h - .3) / 5, 0], [0, 0, 0], g); return g; }
export { strut };
