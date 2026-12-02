// ===================== BERLIN 1: Bernauer Strasse, the night of 13 August 1961 (cues 0-22) =====================
import * as L from './lib3.js';
import * as B from './berlin.js';
import * as Z from './bsets.js';
import * as BM from './bmaps.js';
import * as K from './bh.js';
const { THREE, cam, U, at, lerp, clamp, ease, overlay, OV, pose, facing, SETS } = L;
const { ct, hide } = Z; const { tag, cap, fade } = BM; const { walk, stand, mill, sp, V3 } = K;
export const RANGE = { from: 0, to: 22 };
export const SHOTS = {};
export async function build() { Z.skies(); Z.bernSet(); Z.streetSet(); }
const DOORX = 0;
function idaWin() { const h = U.ida.userData.holes.find(q => q.f === 3); return { x: h.x, y: h.y, y0: h.y0, fl: h.floorY, zIn: h.zIn - 6 }; }
function westWalkers(t, lt, n = 6, o = {}) { const P = U.bPeople; for (let i = 0; i < n; i++) { const m = P[i], dir = i % 2 ? 1 : -1, sp0 = 1.25 + (i % 3) * .15, x = (o.x0 ?? 0) + dir * (-22 + i * 9 + lt * sp0 * 1) ; at(m, x, .14, (o.z0 ?? 1.8) + (i % 3) * (o.dz ?? .9), facing([dir, 0])); pose(m, t + i, { walk: true, speed: 6.5 }); } }
// ===== 0 bern_door =====
SHOTS[0] = (t, lt, d) => { Z.bernLook('summer'); westWalkers(t, lt, 6, { x0: 4 });
  stand(U.idaP, t, DOORX, .14, .45, [0, 1], { armL: .1, armR: .1, look: -.3 + Math.sin(lt * .8) * .3 });
  ct('bern', lt, d, [16, 1.9, 13, 0, 2.6, 0], [7.5, 1.7, 8.5, 0, 2.4, 0], [40, 36]);
  overlay(c => cap(c, 'BERNAUER STRASSE', 'BERLIN · AUGUST 1961', fade(lt, d + 1))); };
// ===== 1 apt_east: crane up the facade =====
SHOTS[1] = (t, lt, d) => { Z.bernLook('summer'); westWalkers(t, lt + 4, 4, { x0: 4 }); stand(U.idaP, t, DOORX, .14, .45, [0, 1], {});
  ct('bern', lt, d, [5, 2.5, 11, 0, 4, 0], [4, 9, 16, 0, 11, 0], [42, 40]);
  overlay(c => { const s = sp('bern', 0, 15, 0); tag(c, 'EAST BERLIN', s[0], Math.max(120, s[1]), 54, '#f2c8b8', clamp(lt / .5)); tag(c, 'SOVIET SECTOR', s[0], Math.max(120, s[1]) + 56, 28, '#f2e8d2', clamp((lt - .4) / .5)); }); };
// ===== 2 pavement_west: low along the pavement, border line at the facade =====
SHOTS[2] = (t, lt, d) => { Z.bernLook('summer'); westWalkers(t, lt + 6, 6, { x0: 8, z0: 1.0, dz: .6 }); hide(U.idaP);
  ct('bern', lt, d, [-11.6, .7, 4.0, 12, .8, 1.4], [-9, .75, 4.1, 14, .9, 1.4], [44, 44]);
  overlay(c => { const a = sp('bern', -60, .16, .02), b = sp('bern', 60, .16, .02); const p = clamp((lt - .5) / 1.2); c.save(); c.strokeStyle = '#e83a2a'; c.lineWidth = 6; c.setLineDash([22, 12]); c.shadowColor = 'rgba(0,0,0,.6)'; c.shadowBlur = 8; c.beginPath(); c.moveTo(a[0], a[1]); c.lineTo(lerp(a[0], b[0], p), lerp(a[1], b[1], p)); c.stroke(); c.restore();
    const q = sp('bern', 6, .2, 3.2); tag(c, 'WEST BERLIN', q[0], q[1] - 150, 54, '#c8d8f2', clamp((lt - .3) / .5)); tag(c, 'THE PAVEMENT', q[0], q[1] - 96, 28, '#f2e8d2', clamp((lt - .7) / .5)); }); };
// ===== 3 sister_visit: memory, sepia — she steps out and walks off =====
SHOTS[3] = (t, lt, d) => { Z.bernLook('morning'); hide(U.bPeople);
  const k = walk(U.idaP, t, lt, [DOORX, .14, .3], [DOORX, .14, 2.4], .2, 1.6); if (k >= 1) walk(U.idaP, t, lt, [DOORX, .14, 2.4], [DOORX + 9, .14, 2.4], 1.8, 6.5);
  for (let i = 0; i < 3; i++) { const m = U.bPeople[i]; at(m, -10 + i * 7 + lt * 1.2, .14, 3.4 - i * .5, facing([1, 0])); pose(m, t + i, { walk: true }); }
  ct('bern', lt, d, [-3, 2.2, 12.5, 1, 1.4, 1.8], [2, 2.0, 12, 6, 1.3, 2.2], [40, 40]);
  overlay(c => { BM.sepia(c, .55); tag(c, 'BEFORE 13 AUGUST 1961', 90, 110, 34, '#f2e0b8', fade(lt, d), 'left'); }); };
// ===== 4 door_sealed: the doorway is bricked up =====
SHOTS[4] = (t, lt, d) => { Z.bernLook('grey', { fogC: 0xb8bcc0 }); hide(U.bPeople); B.brickSet(U.ida.userData.doorBricks, lerp(.35, 1, clamp(lt / 1.8)));
  ct('bern', lt, d, [2.8, 1.5, 5.5, 0, 1.6, 0], [2.2, 1.6, 4.6, 0, 1.6, 0], [40, 38]); };
// ===== 5 ida_name: at her window =====
SHOTS[5] = (t, lt, d) => { Z.bernLook('grey', { doors: 1, fogC: 0xb8bcc0 }); U.idaOpen.visible = true; const w = idaWin();
  stand(U.idaP, t, w.x, w.fl + .32, -.72, [0, 1], { lean: .2, look: -.25 + lt * .1, nod: -.2, armL: .2, armR: .2, elL: .4, elR: .4 });
  ct('bern', lt, d, [-.9, w.y - .2, 4.4, w.x, w.y + .05, -.6], [-.6, w.y - .1, 3.7, w.x, w.y + .08, -.6], [34, 32]);
  overlay(c => { tag(c, 'IDA SIEKMANN', 1340, 860, 58, '#f2e8d2', clamp((lt - .3) / .5)); }); };
// ===== 6 ida_age: wide, crane down from her window to the street =====
SHOTS[6] = (t, lt, d) => { Z.bernLook('grey', { doors: 1, fogC: 0xb8bcc0 }); U.idaOpen.visible = true; const w = idaWin(); stand(U.idaP, t, w.x, w.fl + .32, -.72, [0, 1], { lean: .22, nod: -.45, look: .2 });
  westWalkers(t, lt, 4, { x0: 2 }); for (let i = 0; i < 4; i++) U.bPeople[i].position.z += 1;
  ct('bern', lt, d, [-6, 13, 16, 0, 10.5, 0], [-8, 2.2, 15, 0, 6, 0], [40, 46]);
  overlay(c => { tag(c, 'AGED 58', 260, 150, 44, '#f2c050', fade(lt, d)); }); };
// ===== 7 across_berlin: crowds at the wire =====
SHOTS[7] = (t, lt, d) => { Z.streetLook('summer'); mill(U.sCrowd.slice(0, 22), t, 2.5, 7, -8, 8, 0, [-1, 0], { seed: 7, act: (i, r) => r < .15 ? 'handsFace' : r < .3 ? 'lookUp' : null });
  U.sGuards.slice(0, 5).forEach((m, i) => stand(m, t, -4.5, 0, -8 + i * 4, [1, 0], { port: i % 2 === 0 }));
  ct('street', lt, d, [26, 9, 10, 0, 1, 0], [18, 6, 6, -2, 1, 0], [40, 40]); };
// ===== 8 relatives_still: split — East window wave / West family waves back =====
SHOTS[8] = (t, lt, d) => { Z.streetLook('summer'); const P = U.sCrowd; const cE = [P[0], P[1]], cW = [P[2], P[3], P[4]];
  stand(cE[0], t, -6, .14, -11, [1, .4], { look: .3 }); B.act(cE[0], t, 'wave'); stand(cE[1], t, -7, .14, -10.4, [1, .3], {});
  stand(cW[0], t, 4, 0, -4, [-1, -.3], {}); B.act(cW[0], t, 'wave'); stand(cW[1], t, 4.8, 0, -3.2, [-1, -.3], {}); B.act(cW[1], t + 1, 'wave'); stand(cW[2], t, 5.4, 0, -4.5, [-1, -.2], {});
  OV.split = [() => { cam.position.copy(Z.wp('street', -3, 1.6, -4)); cam.lookAt(Z.wp('street', -6.5, 1.5, -10.8)); cam.fov = 34; cam.updateProjectionMatrix(); }, () => { cam.position.copy(Z.wp('street', 1, 1.6, -7.2 + lt * .1)); cam.lookAt(Z.wp('street', 4.6, 1.5, -3.8)); cam.fov = 34; cam.updateProjectionMatrix(); }];
  overlay(c => { tag(c, 'EAST', L.W * .25, 110, 40, '#f2a898', 1); tag(c, 'WEST', L.W * .75, 110, 40, '#a8c8f2', 1); }); };
// ===== 9 permission: a guard stops a man at the wire =====
SHOTS[9] = (t, lt, d) => { Z.streetLook('summer'); const g = U.sGuards[0], m = U.sCrowd[5];
  stand(g, t, -2.0, 0, 1.2, [1, -.1], {}); { const k = clamp((lt - .4) / .3), r = g.userData.rig; r.arms[1].sh.rotation.z = 1.45 * k; r.arms[1].sh.rotation.x = -.1 - .2 * k; r.arms[1].el.rotation.z = .1 + (1 - k) * .1; }
  walk(m, t, lt, [-6.5, 0, .4], [-3.4, 0, .9], 0, 1.2, { endFace: facing([1, .1]) });
  U.sGuards.slice(1, 4).forEach((q, i) => stand(q, t, -3.8, 0, -4 + i * 4.5, [1, 0], {}));
  ct('street', lt, d, [-1.2, 1.6, 4.5, -3, 1.5, .6], [-1.0, 1.6, 3.8, -3, 1.55, .8], [36, 32]); };
// ===== 10 routes_vanish: map, crossing points going out =====
SHOTS[10] = (t, lt, d) => { OV.noGL = true; overlay(c => { const pr = BM.proj(13.4, 52.51, 2600); BM.berlinMap(c, pr, { sectors: 0 }); BM.wallLine(c, pr, 1);
  const pts = []; for (let i = 0; i < BM.LINE.length - 1; i++) for (let k = 0; k < 4; k++) { const a = BM.LINE[i], b = BM.LINE[i + 1]; pts.push([lerp(a[0], b[0], k / 4), lerp(a[1], b[1], k / 4)]); }
  pts.forEach((q, i) => { const keep = i % 11 === 3; const off = clamp((lt - .4 - (i * 37 % pts.length) / pts.length * 2.2) / .2); const [x, y] = pr(q[0], q[1]); BM.dot(c, x, y, 9, keep ? '#6ad080' : off > .5 ? '#3a2a24' : '#f2c050', keep ? 1 : 1 - off * .6); });
  tag(c, 'CROSSING POINTS CLOSED', 90, 110, 42, '#f2e8d2', clamp(lt / .4), 'left'); tag(c, 'EAST BERLIN', 1450, 380, 30, '#f2c8b8', 1); tag(c, 'WEST BERLIN', 520, 620, 30, '#c8d8f2', 1); }); };
// ===== 11 date_card: night street + calendar =====
SHOTS[11] = (t, lt, d) => { Z.streetLook('night', { coils: false, wire: false }); U.sTrucks.forEach((tr, i) => { at(tr, -26 - i * 9, 0, -3 + i * 6); tr.userData.hl.forEach(h => h.material.emissiveIntensity = 1.4); }); Z.light(0, 'street', -20, 2, -1, 2.2, 0xfff0d0, 30);
  ct('street', lt, d, [12, 2.2, 6, -20, 1.5, 0], [10, 2.0, 5, -20, 1.6, 0], [40, 38]);
  overlay(c => { const s = ease(clamp(lt / .6)); BM.calendar(c, L.W / 2, lerp(-300, L.H / 2 - 20, s), 13, 'AUGUST', 1961, 1, { weekday: 'SUNDAY', w: 380, h: 440 }); }); };
// ===== 12 night_closing: trucks arrive, guards deploy, floodlights =====
SHOTS[12] = (t, lt, d) => { Z.streetLook('night', { coils: false, wire: false, hemi: .95 }); const k = ease(clamp(lt / 3));
  U.sTrucks.forEach((tr, i) => { at(tr, lerp(-60 - i * 10, -14 - i * 9, k), 0, -3 + i * 6); tr.userData.hl.forEach(h => h.material.emissiveIntensity = 1.4); });
  U.sGuards.forEach((m, i) => { if (lt < 3) { m.position.y = -80; return; } walk(m, t, lt, [-16 - (i % 3), 0, -4 + i * .9], [-3.2, 0, -12 + i * 2.6], 3, 1.6, { run: true, endFace: facing([1, 0]) }); });
  U.floods.forEach((f, i) => at(f, -6, 0, -12 + i * 24, i ? -Math.PI / 4 : Math.PI / 4)); Z.light(0, 'street', -4, 3, -10, 2.5 * clamp((lt - 2) / .3), 0xfff4d8, 26); Z.light(1, 'street', -4, 3, 10, 2.5 * clamp((lt - 2.2) / .3), 0xfff4d8, 26); Z.light(2, 'street', -14, 2, 0, 1.8, 0xfff0d0, 25);
  mill(U.sCrowd.slice(0, 8), t, 6, 12, -7, 7, 0, [-1, 0], { seed: 3 });
  ct('street', lt, d, [20, 12, 6, -10, 0, 0], [15, 10, 5.5, -8, 0, 0], [44, 44]); };
// ===== 13 tear_roads: drills, picks, wire unrolled =====
SHOTS[13] = (t, lt, d) => { Z.streetLook('night', { debris: true, coils: true, wire: false }); const W = U.workers;
  [[-4.5, -3], [-4.2, 1], [-4.8, 4.5]].forEach(([x, z], i) => { stand(W[i], t, x, 0, z, [1, 0], {}); B.act(W[i], t + i, i === 1 ? 'pick' : 'drill'); if (i !== 1) { const h = U.hammers[i]; at(h, x + .55, 0, z); h.position.y = Math.abs(Math.sin(t * 40)) * .02; } });
  U.coils.forEach((c, i) => { c.scale.x = i === 1 ? lerp(.15, 1, ease(clamp(lt / 3.5))) : 1; c.position.z = -8 + i * 8 + (i === 1 ? (1 - c.scale.x) * 4 : 0); });
  const gz = 4 - 8 * ease(clamp(lt / 3.5)) * 0; walk(U.sGuards[0], t, lt, [-2.4, 0, 4], [-2.4, 0, 0], 0, 3.5, { endFace: facing([0, -1]) }); B.act(U.sGuards[0], t, 'carryBox');
  U.floods.forEach((f, i) => at(f, -6, 0, -12 + i * 24, i ? -Math.PI / 4 : Math.PI / 4)); Z.light(0, 'street', -2, 3, -2, 4.2, 0xfff4d8, 24); Z.light(1, 'street', -2, 3, 5, 3.6, 0xfff4d8, 24); Z.light(2, 'street', 1.5, 2.5, 3, 2.2, 0xfff0d0, 14);
  ct('street', lt, d, [.5, 1.3, 7, -4.5, .8, 0], [1.2, 1.6, 5.5, -4.2, .9, .5], [40, 38], .004); };
// ===== 14 armed_streets: line of armed men across the road =====
SHOTS[14] = (t, lt, d) => { Z.streetLook('dawn', { coils: true, wire: true }); U.sGuards.forEach((m, i) => stand(m, t, -3.4, 0, -12 + i * 2.65, [1, 0], { port: true, look: Math.sin(t * .5 + i) * .2 }));
  mill(U.sCrowd.slice(0, 14), t, 3, 9, -8, 8, 0, [-1, 0], { seed: 11 });
  ct('street', lt, d, [-1.2, 1.7, -12, -3.4, 1.6, -6], [-1.2, 1.7, 6, -3.4, 1.6, 12], [38, 38]); };
// ===== 15 not_formed: dawn, only wire and posts =====
SHOTS[15] = (t, lt, d) => { Z.streetLook('dawn', { coils: true, wire: true }); stand(U.sGuards[0], t, -4, 0, 3, [1, 0], { port: true }); stand(U.sGuards[1], t, -4, 0, -5, [1, 0], {});
  ct('street', lt, d, [4, .9, -7, -1, 1, 4], [3, 1.0, -3, -1, 1.1, 6], [36, 36]);
  overlay(c => cap(c, '13 AUGUST 1961: WIRE AND POSTS', 'THE CONCRETE WALL CAME LATER', fade(lt, d))); };
// ===== 16 develop_years: block wall rises course by course =====
SHOTS[16] = (t, lt, d) => { const k = clamp(lt / (d - .6)), n = Math.floor(k * 8.99); Z.streetLook('grey', { coils: false, wire: false, courses: n, wallTop: n >= 8 });
  U.workers.slice(0, 4).forEach((m, i) => { stand(m, t, -2.0, 0, -9 + i * 5, [1, 0], {}); B.act(m, t + i * .7, 'lay'); }); stand(U.workers[4], t, -3.5, 0, 2.5, [1, 0], {}); B.act(U.workers[4], t, 'carryBox');
  U.sGuards.slice(0, 2).forEach((m, i) => stand(m, t, -5, 0, -4 + i * 8, [1, 0], { port: true }));
  ct('street', lt, d, [6, 2.2, 10, -1.5, 1, 0], [5, 2.6, 8, -1.5, 1.2, 0], [42, 42]);
  overlay(c => { const yrs = ['AUGUST 1961', 'AUTUMN 1961', '1962', '1960s']; tag(c, yrs[Math.min(3, Math.floor(k * 4))], L.W - 120, 120, 48, '#f2c050', 1, 'right'); }); };
// ===== 17 closure_first: the last gap is closed =====
SHOTS[17] = (t, lt, d) => { Z.streetLook('dawn', { coils: true, wire: false }); const k = ease(clamp(lt / 1.6)); const c1 = U.coils[1]; c1.scale.x = lerp(.3, 1, k); c1.position.z = (1 - c1.scale.x) * -4;
  const g = U.sGuards[0]; stand(g, t, -2.9, 0, c1.position.z + 4 * c1.scale.x + .4, [0, 1], { lean: -.1 }); B.act(g, t, 'carryBox'); g.position.x = -2.9;
  ct('street', lt, d, [2.5, 1.0, 6, -2.2, .5, 1], [2.2, 1.0, 5.4, -2.2, .5, 1.5], [36, 34]); };
// ===== 18 wake_discover: morning, residents reach the wire =====
SHOTS[18] = (t, lt, d) => { Z.streetLook('morning', { coils: true, wire: true }); const P = U.sCrowd;
  for (let i = 0; i < 9; i++) { const z = -6 + i * 1.5; const k = walk(P[i], t, lt, [-14 - (i % 3), 0, z], [-4.2 - (i % 2) * .8, 0, z * .9], i * .25, 2.4, { endFace: facing([1, 0]) }); if (k >= 1 && i % 3 === 0) B.act(P[i], t, 'handsFace'); }
  at(U.bike, -4.8, 0, 3.7, Math.PI / 2 + .3); U.sGuards.slice(0, 4).forEach((m, i) => stand(m, t, 1.0, 0, -9 + i * 6, [-1, 0], { port: true }));
  ct('street', lt, d, [-20, 2.4, 3, -3, 1.4, 0], [-15, 2.0, 2, -2, 1.4, 0], [40, 40]); };
// ===== 19 decide: a man with a suitcase at the wire =====
SHOTS[19] = (t, lt, d) => { Z.streetLook('morning', { coils: true, wire: true }); const m = U.sCrowd[10]; const look = Math.sin(lt * 1.3) * .7;
  stand(m, t, -4.2, 0, 1.0, [1, 0], { look, armL: .05 }); const cs = U.sCase; at(cs, -4.15, 0, .55, Math.PI / 2);
  U.sGuards.slice(0, 3).forEach((g, i) => stand(g, t, -6 - i * .5, 0, -6 + i * 7, [1, 0], { port: true }));
  ct('street', lt, d, [-6.0, 1.7, 3.6, -3.2, 1.35, -.8], [-5.8, 1.7, 3.2, -3.0, 1.3, -1.0], [36, 32]); };
// ===== 20 wait_expl: crowd waits, a man reads a notice =====
SHOTS[20] = (t, lt, d) => { Z.streetLook('morning', { coils: true, wire: true }); const P = U.sCrowd; mill(P.slice(11, 18), t, -8, -5, -4, 3, 0, [1, 0], { seed: 4 });
  const r = P[18]; stand(r, t, -5.2, 0, 1.6, [.3, 1], {}); B.act(r, t, 'readDoc'); K.inHands(r, U.flyer, 'street', { dy: .14, tilt: -.45 });
  ct('street', lt, d, [-3.0, 1.6, 4.2, -5.2, 1.4, 1.2], [-3.2, 1.6, 3.8, -5.2, 1.4, 1.3], [38, 36]); };
// ===== 21 another_crossing: she turns away to try elsewhere =====
SHOTS[21] = (t, lt, d) => { Z.streetLook('morning', { coils: true, wire: true }); const m = U.sCrowd[19]; walk(m, t, lt, [-5, 0, -2], [-5.8, .14, -10.5], .2, 1.8, { speed: 8 });
  mill(U.sCrowd.slice(11, 16), t, -8, -5, -3, 4, 0, [1, 0], { seed: 9 });
  ct('street', lt, d, [-1.5, 1.6, 2.5, -5.2, 1.2, -4], [-1.8, 1.7, 1.5, -5.8, 1.2, -8], [40, 40]); };
// ===== 22 leave_now: a young man runs through a gap before it closes =====
SHOTS[22] = (t, lt, d) => { Z.streetLook('morning', { coils: true, wire: false }); U.coils[1].scale.x = .55; U.coils[1].position.z = -1.8; const m = U.runner;
  walk(m, t, lt, [-10, 0, 3.4], [8, 0, 3.4], .2, 2.6, { run: true, speed: 11 }); const g = U.sGuards[0]; stand(g, t, -4.2, 0, -2, [lt > 1.2 ? .3 : 1, lt > 1.2 ? 1 : 0], { port: true });
  U.sGuards.slice(1, 3).forEach((q, i) => stand(q, t, -6, 0, -8 + i * 4, [1, 0], {}));
  mill(U.sCrowd.slice(0, 6), t, 5, 9, 5, 8, 0, [-1, 0], { seed: 2, act: 'cheer' });
  ct('street', lt, d, [3, 1.2, 10, -3, 1, 3], [4, 1.3, 9, 4, 1, 3], [40, 42]); };
