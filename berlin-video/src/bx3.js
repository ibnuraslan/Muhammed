// ===================== BERLIN 3: Bernauer Strasse — windows, Ida Siekmann, the border reshaped (cues 52-78) =====================
import * as L from './lib3.js';
import * as B from './berlin.js';
import * as Z from './bsets.js';
import * as BM from './bmaps.js';
import * as K from './bh.js';
import * as M from './maps.js';
const { THREE, cam, U, at, lerp, clamp, ease, overlay, OV, pose, facing, SETS } = L;
const { ct, hide } = Z; const { tag, cap, fade } = BM; const { walk, stand, mill, sp, V3 } = K;
export const RANGE = { from: 52, to: 78 };
export const SHOTS = {};
export async function build() { Z.skies(); Z.bernSet(); Z.streetSet(); }
// world (set-local) info for a real window opening of south building i, floor f
function hole(i, f) { const b = U.south[i], h = b.userData.holes.find(q => q.f === f); return { x: b.position.x + h.x, y: h.y, y0: h.y0, fl: h.floorY, b }; }
const IDA = () => hole(5, 3);
function netCrew(t, x, z, k = 1) { at(U.net, x, .14 + 1.0 * k, z); U.firemen.slice(0, 4).forEach((m, i) => { const a = i / 4 * Math.PI * 2 + .4; stand(m, t, x + Math.cos(a) * 1.95, .14, z + Math.sin(a) * 1.95, [-Math.cos(a), -Math.sin(a)], {}); B.act(m, t, 'net'); B.act(m, t, 'lookUp'); }); }
function sitOnSill(m, t, h, look = 0) { stand(m, t, h.x, h.y0 + .05, -.08, [0, 1], { look }); B.act(m, t, 'sitLedge'); m.userData.rig.arms.forEach(a => { a.sh.rotation.z = .35; a.el.rotation.z = .3; }); }
// ===== 52 bern_geo: aerial, the border runs along the facades =====
SHOTS[52] = (t, lt, d) => { Z.bernLook('summer', { doors: 1 }); for (let i = 0; i < 8; i++) { const m = U.bPeople[i], dir = i % 2 ? 1 : -1; at(m, dir * (-30 + i * 7 + lt * 1.3), .14, 1.5 + (i % 3) * .8, facing([dir, 0])); pose(m, t + i, { walk: true }); }
  ct('bern', lt, d, [-30, 13, 12, 6, 3, 0], [-20, 11, 11.5, 10, 3, 0], [44, 44]);
  overlay(c => { const a = sp('bern', -14, .2, .05), b = sp('bern', 90, .2, .05); const p = clamp((lt - .4) / 1.5); c.save(); c.strokeStyle = '#e83a2a'; c.lineWidth = 7; c.setLineDash([24, 12]); c.shadowColor = 'rgba(0,0,0,.6)'; c.shadowBlur = 8; c.beginPath(); c.moveTo(a[0], a[1]); c.lineTo(lerp(a[0], b[0], p), lerp(a[1], b[1], p)); c.stroke(); c.restore();
    tag(c, 'BERNAUER STRASSE', 90, 110, 46, '#f2e8d2', clamp(lt / .4), 'left'); tag(c, 'THE BORDER RAN ALONG THE FACADES', 92, 168, 26, '#e0d0b0', clamp((lt - 1) / .4), 'left'); }); };
// ===== 53-55 cross-section diagram =====
SHOTS[53] = (t, lt, d) => { OV.noGL = true; overlay(c => BM.crossSection(c, lt, { pave: 99, line: 99 })); };
SHOTS[54] = (t, lt, d) => { OV.noGL = true; overlay(c => BM.crossSection(c, lt + 2, { pave: 2, line: 3.4 })); };
SHOTS[55] = (t, lt, d) => { OV.noGL = true; overlay(c => BM.crossSection(c, 9, { pave: 0, line: 0, person: ease(clamp((lt - 1.2) / 2.6)) })); };
// ===== 56 windows_used: doors bricked, a man climbs from a first-floor window =====
SHOTS[56] = (t, lt, d) => { Z.bernLook('summer', { doors: 1 }); const h = hole(5, 1); U.openWins.forEach(w => w.visible = true); const m = U.bPeople[9];
  if (lt < 2.4) sitOnSill(m, t, h, -.3); else { stand(m, t, h.x, h.y0 - 2.08 - Math.min(.25, (lt - 2.4) * .2), .22, [0, -1], {}); B.act(m, t, 'hang'); }
  [10, 11, 12].forEach((k, i) => { stand(U.bPeople[k], t, h.x - 1.2 + i * 1.2, .14, 2.0 + (i % 2) * .5, [0, -1], {}); B.act(U.bPeople[k], t + i, 'lookUp'); if (i === 1) B.act(U.bPeople[k], t, 'cheer'); });
  ct('bern', lt, d, [h.x - 6, 2.2, 10, h.x, 3.6, 0], [h.x - 4.5, 2.0, 9, h.x, 3.4, 0], [42, 40]); };
// ===== 57 photographs: a drop into the net, frozen as a press photo =====
SHOTS[57] = (t, lt, d) => { Z.bernLook('summer', { doors: 1 }); const h = hole(5, 1), tt = Math.min(lt, 2.75); U.openWins.forEach(w => w.visible = true); netCrew(Math.min(t, t - lt + 2.75), h.x, 2.4, 1);
  const m = U.bPeople[9], fall = clamp((tt - 1.2) / .6); if (tt < 1.2) { stand(m, tt, h.x, h.y0 - 2.08, .22, [0, -1], {}); B.act(m, tt, 'hang'); }
  else { const y = lerp(h.y0 - 2.08, 1.25, fall * fall), z = lerp(.22, 2.2, fall); stand(m, tt, h.x, y, z, [0, -1], {}); B.act(m, tt, 'hang'); if (fall >= 1) { m.rotation.x = 0; m.position.y = 1.2 - .4; m.userData.rig.legs.forEach(l => { l.hip.rotation.z = 1.4; l.knee.rotation.z = -1.2; }); } }
  mill(U.bPeople.slice(0, 6), t, h.x - 5, h.x + 5, 3.4, 4.3, .14, [0, -1], { seed: 6, act: 'lookUp' });
  ct('bern', tt, 2.75, [h.x + 7, 1.6, 10, h.x, 2.6, 1], [h.x + 6, 1.6, 9.5, h.x, 2.6, 1], [42, 42]);
  overlay(c => { const k = clamp((lt - 2.75) / .1), fl = lt > 2.75 ? clamp(1 - (lt - 2.75) / .35) : 0; if (lt > 2.75) { BM.sepia(c, .7); c.fillStyle = 'rgba(0,0,0,.08)'; c.fillRect(0, 0, L.W, L.H); BM.photoFrame(c, k, { b: 50 }); tag(c, 'PRESS PHOTOGRAPH · AUGUST 1961', L.W / 2, L.H - 120, 28, '#f2e8d2', k); } BM.flash(c, fl); }); };
// ===== 58 own_apts: down a rope of bedsheets =====
SHOTS[58] = (t, lt, d) => { Z.bernLook('summer', { doors: 1 }); const h = hole(6, 1); U.openWins.forEach(w => w.visible = true); at(U.sheetRope, h.x, h.y0 - .3, .22); const m = U.bPeople[9];
  stand(m, t, h.x, lerp(h.y0 - 2.0, h.y0 - 3.6, ease(clamp(lt / d))), .42, [0, -1], {}); B.act(m, t, 'climb');
  ct('bern', lt, d, [h.x + 4, 1.4, 6, h.x, 3, 0], [h.x + 3.4, 1.6, 5.4, h.x, 3, 0], [42, 42]); };
// ===== 59 officials_see: a policeman watches from an upper window =====
SHOTS[59] = (t, lt, d) => { Z.bernLook('summer', { doors: 1 }); const h = hole(3, 2); const g = U.bGuards[0]; stand(g, t, h.x, h.fl + .3, -.7, [0, 1], { lean: .1 }); B.act(g, t, 'binoc');
  ct('bern', lt, d, [h.x - 4, 1.8, 8, h.x, h.y, -.5], [h.x - 3, 2.6, 6.6, h.x, h.y, -.5], [32, 26]); };
// ===== 60 bricked: ground-floor windows walled up =====
SHOTS[60] = (t, lt, d) => { Z.bernLook('grey', { doors: 1, fogC: 0xb8bcc0 }); const k = clamp(lt / 1.8); U.south.forEach((b, bi) => b.userData.bricks.forEach((p, j) => { const wn = b.userData.wins.flat().find(w => w && w.brick === p); B.brickSet(p, wn && wn.f === 0 ? clamp(k * 1.4 - (j % 4) * .1) : 0); }));
  ct('bern', lt, d, [-8, 1.3, 6, 4, 1.8, 0], [-6, 1.3, 5.5, 6, 1.8, 0], [40, 40]); };
// ===== 61 higher: the camera rises to the open upper windows =====
SHOTS[61] = (t, lt, d) => { Z.bernLook('grey', { doors: 1, fogC: 0xb8bcc0 }); U.south.forEach(b => b.userData.bricks.forEach(p => { const wn = b.userData.wins.flat().find(w => w && w.brick === p); B.brickSet(p, wn && wn.f === 0 ? 1 : 0); })); U.openWins.forEach(w => w.visible = true); U.idaOpen.visible = true;
  ct('bern', lt, d, [3, 1.5, 9, 2, 2, 0], [3, 9, 13, 2, 9, 0], [42, 42]); };
// ===== 62 every_section: the sealing spreads up and along =====
SHOTS[62] = (t, lt, d) => { Z.bernLook('grey', { doors: 1, fogC: 0xb8bcc0 }); const k = clamp(lt / (d - .8)); U.south.forEach((b, bi) => b.userData.bricks.forEach(p => { const wn = b.userData.wins.flat().find(w => w && w.brick === p); const f = wn ? wn.f : 0; B.brickSet(p, clamp(k * 3 - f * .9 - Math.abs(bi - 5) * .08 + .4)); }));
  ct('bern', lt, d, [-24, 6, 12, 4, 5, 0], [-16, 6.5, 12, 8, 5, 0], [46, 46]); };
// ===== 63 number48 =====
SHOTS[63] = (t, lt, d) => { Z.bernLook('grey', { doors: 1, bricked: 0, fogC: 0xb8bcc0 }); const p = U.ida.userData.numPlate; const x = p.position.x, y = p.position.y; ct('bern', lt, d, [x + .1, y, 1.2, x, y, 0], [x + 1.5, y + .6, 6, x - .5, y + 1.2, 0], [30, 40]); };
// ===== 64 aug22: bundles thrown down; firemen arrive =====
SHOTS[64] = (t, lt, d) => { Z.bernLook('grey', { doors: 1, bricked: 1, fogC: 0xb8bcc0 }); const w = IDA(); U.idaOpen.visible = true; stand(U.idaP, t, w.x, w.fl + .32, -.72, [0, 1], { lean: .25 }); B.act(U.idaP, t, 'throw', { s: clamp(Math.sin(lt * 2.2) * .5 + .5) });
  U.bundles.forEach((b, i) => { const t0 = .6 + i * 1.4, k = clamp((lt - t0) / 1.3); if (lt < t0) { b.position.y = -80; return; } const y = lerp(w.y0 + .2, .14, k * k), z = lerp(.4, 3.2 + i * .4, k), x = w.x - 1 + i; at(b, x, y, z); b.rotation.set(k * 4, k * 3, 0); });
  const ft = ease(clamp(lt / 4)); at(U.fireTruck, lerp(-40, -12, ft), 0, 9.5); U.firemen.slice(0, 4).forEach((m, i) => { if (lt < 3.6) { m.position.y = -80; return; } walk(m, t, lt, [-10 + i, 0, 7.5 + (i % 2)], [-4 + i * 1.3, .14, 3 + (i % 2)], 3.6, 1.6, { run: true }); });
  ct('bern', lt, d, [-10, 2, 11.5, w.x, 7, 0], [-8, 2.6, 11, w.x, 8, 0], [44, 42]); overlay(c => tag(c, '22 AUGUST 1961', 90, 110, 46, '#f2e8d2', fade(lt, d), 'left')); };
// ===== 65 jumped =====
SHOTS[65] = (t, lt, d) => { Z.bernLook('grey', { doors: 1, bricked: 1, fogC: 0xb8bcc0 }); const w = IDA(); U.idaOpen.visible = true; const m = U.idaP; U.bundles.forEach((b, i) => { at(b, w.x - 1 + i, .14, 3.2 + i * .4); });
  if (lt < .35) { sitOnSill(m, t, w, 0); } else { const tf = lt - .35, y = w.y0 + .05 - 4.9 * tf * tf, z = -.08 + tf * 1.2; stand(m, t, w.x, y, z, [0, 1], {}); B.act(m, t, 'sitLedge'); m.userData.rig.arms.forEach(a => { a.sh.rotation.z = -1.2; }); m.rotation.x = 0; }
  U.firemen.slice(0, 4).forEach((q, i) => walk(q, t, lt + 2, [-6 + i * 1.3, .14, 3.4], [-1 + i * .8, .14, 2.6], 0, 4, { run: true }));
  ct('bern', lt, d, [4, 1.2, 9, w.x, 8.5, 0], [4, 1.2, 8.8, w.x, 7.5, 0], [44, 44]); overlay(c => BM.darken(c, .15)); };
// ===== 66 died: flowers and candles on the pavement =====
SHOTS[66] = (t, lt, d) => { Z.bernLook('grey', { doors: 1, bricked: 1, fogC: 0xb8bcc0 }); at(U.flowers, .4, .14, 1.2); U.candles.forEach((c, i) => { at(c, -.3 + i * .3, .14, 1.6 + (i % 2) * .2); c.userData.flame.scale.set(.12, .2 + Math.sin(t * 9 + i) * .03, 1); }); Z.light(0, 'bern', 0, .6, 1.8, .8, 0xffb060, 4);
  U.firemen.slice(0, 3).forEach((m, i) => stand(m, t, -4.6 + i * 1.1, .14, 2.6 + (i % 2) * .3, [.2, -1], { nod: -.35, armL: .05, armR: .05 }));
  ct('bern', lt, d, [2.2, .6, 3.2, 0, .3, 1.3], [1.6, .9, 4.2, 0, .5, 1.3], [40, 42]); overlay(c => { tag(c, 'IDA SIEKMANN · 23.8.1902 – 22.8.1961', L.W / 2, L.H - 110, 34, '#f2e8d2', clamp((lt - .5) / .5)); }); };
// ===== 67 sister_west: map, two sides of one city =====
SHOTS[67] = (t, lt, d) => { OV.noGL = true; overlay(c => { const pr = BM.proj(13.36, 52.52, 4200); BM.berlinMap(c, pr, {}); BM.wallLine(c, pr, 1); const a = pr(13.396, 52.5375), b = pr(13.3, 52.5); BM.dot(c, a[0], a[1], 11, '#f2c050'); BM.dot(c, b[0], b[1], 11, '#a8c8f2');
  c.save(); c.setLineDash([12, 10]); BM.arrow(c, a, b, clamp(lt / 1.2), '#f2e8d2', 5, { bend: 60 }); c.restore(); tag(c, 'IDA · NO. 48', a[0] + 120, a[1] - 20, 28, '#f2c050', 1); tag(c, 'HER SISTER · WEST BERLIN', b[0], b[1] + 60, 28, '#a8c8f2', clamp((lt - .6) / .4)); }); };
// ===== 68 journey_escape: looking down from the window =====
SHOTS[68] = (t, lt, d) => { Z.bernLook('grey', { doors: 1, bricked: 1, fogC: 0xb8bcc0 }); const w = IDA(); U.idaOpen.visible = true; U.bundles.forEach((b, i) => at(b, w.x - 1 + i, .14, 3.2 + i * .4)); mill(U.bPeople.slice(0, 6), t, -4, 4, 2.5, 4.4, .14, [0, -1], { seed: 3, act: 'lookUp' }); netCrew(t, w.x + 2, 2.6, .0);
  const k = ease(clamp(lt / d)); K.camAt(Z.wp('bern', w.x, w.y + .3, .35 + k * .2), Z.wp('bern', w.x + .3, .14, 3.8 - k * .4), 50 - k * 8); overlay(c => BM.darken(c, .1)); };
// ===== 69 first_death: plaque and wreath =====
SHOTS[69] = (t, lt, d) => { Z.bernLook('morning', { remnants: true, plaque: true, rubble: false, sign: false }); U.south.forEach(b => b.visible = false); at(U.wreath, .1, .14, .7); U.wreath.rotation.x = 0; U.candles.forEach((c, i) => at(c, -.7 + i * .25, .14, .8));
  ct('bern', lt, d, [1.8, 1.5, 4.6, 0, 1.6, 0], [1.2, 1.7, 3.6, 0, 1.9, 0], [36, 34]); overlay(c => cap(c, 'THE FIRST DEATH AT THE BERLIN WALL', '', fade(lt, d))); };
// ===== 70 nine_days =====
SHOTS[70] = (t, lt, d) => { OV.noGL = true; overlay(c => { c.fillStyle = '#1e1a16'; c.fillRect(0, 0, L.W, L.H); const day = 13 + Math.min(9, Math.floor(lt / (d - .9) * 9.99)); BM.calendar(c, L.W / 2 - 300, L.H / 2, day, 'AUGUST', 1961, 1, { w: 360, h: 420 }); BM.statCard(c, '9 DAYS', 'THE BORDER HAD BEEN CLOSED', L.W / 2 + 330, L.H / 2, clamp((lt - 1.4) / .4), { size: 120 }); M.vignette(c, .4); }); };
// ===== 71 continued_closing: upper windows walled up =====
SHOTS[71] = (t, lt, d) => { Z.bernLook('grey', { doors: 1, bricked: 1, fogC: 0xb8bcc0 }); U.south.forEach(b => b.userData.bricks.forEach(p => { const wn = b.userData.wins.flat().find(w => w && w.brick === p); B.brickSet(p, wn && wn.f === 2 ? clamp(lt / 2.6) : 1); }));
  const g = U.bGuards[1]; stand(g, t, -4, U.ida.userData.H + .15, -2.2, [0, 1], { port: true }); ct('bern', lt, d, [-8, 4, 12, -3, 8, 0], [-6, 5, 11, -3, 9, 0], [42, 42]); };
// ===== 72 forced_leave: residents' furniture loaded behind the houses =====
SHOTS[72] = (t, lt, d) => { Z.bernLook('grey', { doors: 1, bricked: 1, fogC: 0xb8bcc0, sunPos: [-30, 55, -60], tz: -14 }); const tr = U.bTruck; at(tr, 4, 0, -16, 0); const F = U.furn; at(F[0], 1.2, 1.0, -16.6, Math.PI / 2); at(F[1], 2.2, 1.0, -15.4); at(F[2], -3.5, 0, -14.3); at(F[3], -2.6, 0, -13.3, .3); at(F[4], -2.2, 0, -14.6, -.2);
  const P = U.bPeople; walk(P[0], t, lt, [-6, 0, -13], [-2, 0, -14.6], 0, 3.2); B.act(P[0], t, 'carryBox'); stand(P[1], t, -4.2, 0, -13.2, [1, -.3], {}); B.act(P[1], t, 'handsFace'); stand(P[2], t, -1.4, 0, -12.8, [-.3, -1], { armL: .1 }); walk(P[3], t, lt, [-8, 0, -12.6], [-5, 0, -13.6], .5, 3); B.act(P[3], t, 'carryBox');
  stand(U.bGuards[0], t, 0, 0, -11, [-.5, -1], { port: true }); stand(U.bGuards[1], t, 7, 0, -12.2, [-1, -.3], {});
  ct('bern', lt, d, [-12, 3, -24, 0, 1.5, -14], [-9, 2.6, -23, 0, 1.5, -14], [42, 42]); };
// ===== 73 demolished: dust, then only ground floors remain =====
SHOTS[73] = (t, lt, d) => { const late = lt > d * .55; Z.bernLook('grey', { doors: 1, bricked: 1, remnants: late, rubble: late, fogC: 0xb8bcc0, sign: false }); if (late) U.south.forEach(b => b.visible = false);
  U.dust.forEach((s, i) => { s.visible = true; s.userData.update(t + i * 2, Z.wp('bern', -20 + i * 20, 2, -10)); s.children.forEach(q => q.material.opacity *= .7); });
  ct('bern', lt, d, [-26, 7, 12, 0, 6, -4], [-20, 6, 11.5, 0, 5, -4], [46, 46]); overlay(c => { const x = Math.abs(lt - d * .55); if (x < .25) BM.darken(c, 1 - x / .25); }); };
// ===== 74 facades_remain =====
SHOTS[74] = (t, lt, d) => { Z.bernLook('dawn', { remnants: true, rubble: false, sign: false }); U.south.forEach(b => b.visible = false); U.bGuards.slice(0, 2).forEach((g, i) => walk(g, t, lt, [-20 + i * 3, 0, -5], [10 + i * 3, 0, -5], 0, 12, { p: { port: true } }));
  ct('bern', lt, d, [-30, 2.4, 9, 0, 2, 0], [-20, 2.4, 8.4, 10, 2, 0], [42, 42]); overlay(c => cap(c, 'BERNAUER STRASSE', 'GROUND-FLOOR FACADES BECOME PART OF THE WALL', fade(lt, d))); };
// ===== 75 absorbed: close along the remnants =====
SHOTS[75] = (t, lt, d) => { Z.bernLook('grey', { remnants: true, sign: false, fogC: 0xb8bcc0 }); U.south.forEach(b => b.visible = false); ct('bern', lt, d, [-12, 1.6, 2.6, -2, 1.9, 0], [-4, 1.6, 2.4, 6, 1.9, 0], [40, 40]); };
// ===== 76 reshaped: profile diagram, early stages =====
SHOTS[76] = (t, lt, d) => { OV.noGL = true; overlay(c => BM.borderProfile(c, lt, lerp(.6, 2.9, clamp(lt / (d - .5))), { years: lt < d / 2 ? '1961' : '1962–1965' })); };
// ===== 77 weakness: a gap found, more wire added =====
SHOTS[77] = (t, lt, d) => { Z.streetLook('grey', { courses: 8, wallTop: true, coils: true, wire: false, fogC: 0xc0c4c8 }); const g = U.sGuards[0]; stand(g, t, -2.6, 0, -3.2, [.2, 1], {}); B.act(g, t, 'lookDown'); { const r = g.userData.rig; r.arms[1].sh.rotation.z = 1.2; r.arms[1].el.rotation.z = .2; }
  U.coils.forEach((c, i) => c.visible = i !== 2); const add = U.coils[2]; add.visible = true; add.scale.x = lerp(.2, 1, ease(clamp((lt - 1) / 3))); add.position.z = 8 - (1 - add.scale.x) * 4;
  stand(U.workers[0], t, -3.1, 0, add.position.z + add.scale.x * 4 + .3, [0, -1], {}); B.act(U.workers[0], t, 'carryBox'); stand(U.workers[1], t, -4.2, 0, 2, [1, 0], {}); B.act(U.workers[1], t, 'hammer');
  ct('street', lt, d, [-8, 2.5, 9, -2, .6, 2], [-7, 2.2, 7.5, -2, .6, 3], [40, 40]); };
// ===== 78 harder: profile diagram, later stages =====
SHOTS[78] = (t, lt, d) => { OV.noGL = true; overlay(c => BM.borderProfile(c, lt, lerp(2.9, 5, clamp(lt / (d - .8))), { years: lt < d / 2 ? '1960s' : '1970s–1980s' })); };
