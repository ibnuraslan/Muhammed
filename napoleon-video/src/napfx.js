// ===================== napfx.js: shot helpers =====================
import * as L from './lib3.js';
import * as Z from './napsets.js';
const { THREE, cam, U, V3, clamp, lerp, ease, SETS } = L;
export const fade = (lt, d, a = .4) => clamp(lt / a) * (1 - clamp((lt - d + a) / a));
export const fin = (lt, a = .4) => clamp(lt / a);
export function lk(set, sky, fog, hemi = 1.5, sunI = 2.4, sunCol = 0xfff0dc, sunPos = [-40, 60, 30], tx = 0, tz = 0, hemiCols) { const o = SETS[set].position; L.look(sky, fog, hemi, sunI, sunCol, sunPos, [o.x + tx, 0, o.z + tz], hemiCols); }
export function headPos(m) { const p = V3(); m.updateMatrixWorld(true); m.userData.rig.head.getWorldPosition(p); return p; }
export function handPos(m, side = 1) { const p = V3(); m.updateMatrixWorld(true); m.userData.rig.arms[side].hand.getWorldPosition(p); return p; }
export function camAt(p, q, fov = 35) { cam.position.copy(p); cam.lookAt(q); cam.fov = fov; cam.updateProjectionMatrix(); }
// camera relative to a character's head, in the character's own frame (x fwd, z side)
export function camHead(m, lt, d, a, b, fov = [30, 30], la = [0, 0, 0]) { const h = headPos(m), ry = m.rotation.y, k = ease(clamp(lt / d)); const loc = [lerp(a[0], b[0], k), lerp(a[1], b[1], k), lerp(a[2], b[2], k)]; const c = Math.cos(ry), s = Math.sin(ry);
  const off = V3(loc[0] * c + loc[2] * s, loc[1], -loc[0] * s + loc[2] * c); const lo = V3(la[0] * c + la[2] * s, la[1], -la[0] * s + la[2] * c); camAt(h.clone().add(off), h.clone().add(lo), lerp(fov[0], fov[1], k)); }
// walk a character from a to b (set coords [x,z]) at progress k
export function walk(set, m, a, b, k, t, p = {}) { const x = lerp(a[0], b[0], k), z = lerp(a[1], b[1], k); Z.put(set, m, x, z, L.facing([b[0] - a[0], b[1] - a[1]]), p.dy || 0); L.pose(m, t, { walk: k < 1 && k > 0 || p.always, speed: p.speed || 6.5, ...p.pose }); }
export function stand(set, m, x, z, dir, t, p = {}) { Z.put(set, m, x, z, typeof dir === 'number' ? dir : L.facing(dir), p.dy || 0); L.pose(m, t, p); }
export const hideAll = arr => arr.forEach(m => { if (m) m.position.y = -60; });
export function flagUpd(f, t, k = .2) { if (f && f.userData.update) f.userData.update(t, k); }
export function sepia(c, a) { if (a <= 0) return; c.save(); c.globalCompositeOperation = 'color'; c.fillStyle = `rgba(150,110,60,${a})`; c.fillRect(0, 0, L.W, L.H); c.restore(); }
export function darken(c, a) { if (a <= 0) return; c.fillStyle = `rgba(0,0,0,${a})`; c.fillRect(0, 0, L.W, L.H); }
// volley: flash + smoke burst at the musket muzzles of men in aim pose, fired at lt = tf
export function volley(men, puffs, flashes, lt, tf) { men.forEach((m, i) => { const pu = puffs[i], fl = flashes ? flashes[i] : null, hd = m.userData.rifle; if (!pu || !hd) return; m.updateMatrixWorld(true); const mz = V3(1.0, .04, 0), m2 = V3(2, .04, 0); hd.localToWorld(mz); hd.localToWorld(m2); const dir = m2.sub(mz).normalize(); const dt = lt - tf - (i % 4) * .04;
  if (dt > 0 && dt < 3.2) { pu.visible = true; pu.userData.update(dt, mz, dir); } if (fl && dt > 0 && dt < .1) { fl.visible = true; fl.position.copy(mz); fl.scale.setScalar(1.0); } }); }
