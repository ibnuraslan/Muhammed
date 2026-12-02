// ===================== bh.js: shot helpers =====================
import * as L from './lib3.js';
import * as B from './berlin.js';
import * as Z from './bsets.js';
const { THREE, cam, U, at, lerp, clamp, ease, pose, facing, SETS } = L;
export const V3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
export const headPos = m => { const p = V3(); m.updateMatrixWorld(true); m.userData.rig.head.getWorldPosition(p); return p; };
export function camAt(p, q, fov = 35) { cam.position.copy(p); cam.lookAt(q); cam.fov = fov; cam.updateProjectionMatrix(); }
// walk m from a to b (set-local [x,y,z]) during [t0, t0+dur] of lt; stands at ends. returns progress
export function walk(m, t, lt, a, b, t0, dur, o = {}) { const k = clamp((lt - t0) / dur), x = lerp(a[0], b[0], k), y = lerp(a[1], b[1], k), z = lerp(a[2], b[2], k); const mv = k > 0 && k < 1;
  at(m, x, y, z, mv || o.keepFace ? facing([b[0] - a[0], b[2] - a[2]]) : (o.endFace ?? facing([b[0] - a[0], b[2] - a[2]]))); pose(m, t, { walk: mv, run: o.run, speed: o.speed ?? (o.run ? 10 : 6.5), ...(o.p || {}) }); return k; }
// stand m at [x,y,z] facing dir with pose opts
export function stand(m, t, x, y, z, dir, p = {}) { at(m, x, y, z, typeof dir === 'number' ? dir : facing(dir)); pose(m, t, p); }
// a crowd block standing/milling at x0..x1, z0..z1 facing dir
export function mill(list, t, x0, x1, z0, z1, y, dir, o = {}) { const r = L.rng(o.seed || 3); list.forEach((m, i) => { const x = lerp(x0, x1, r()), z = lerp(z0, z1, r()); at(m, x, y, z, facing(dir) + (r() - .5) * (o.spread ?? .6)); pose(m, t + i, { look: (r() - .5) * .5 }); if (o.act) { const a = typeof o.act === 'function' ? o.act(i, r()) : o.act; if (a) B.act(m, t + i * .3, a); } }); }
// screen tag anchored to a 3D set-local point
export const sp = (set, x, y, z) => Z.scr(set, x, y, z);
export const ok = s => s[2] < 1 && s[2] > -1;
// put a flat prop (paper) between a person's hands
export function inHands(m, obj, set, o = {}) { m.updateMatrixWorld(true); const a = V3(), b = V3(); m.userData.rig.arms[0].hand.getWorldPosition(a); m.userData.rig.arms[1].hand.getWorldPosition(b); const c = a.add(b).multiplyScalar(.5).sub(SETS[set].position); obj.position.copy(c); obj.position.y += o.dy ?? .12; const ry = m.rotation.y; obj.rotation.set(0, 0, 0); obj.rotation.order = 'YXZ'; obj.rotation.y = ry + Math.PI / 2; obj.rotation.x = o.tilt ?? -.5; }
