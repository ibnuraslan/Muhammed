// ===================== BERLIN 4: ghost stations, separated families, the 1963 permits (cues 79-102) =====================
import * as L from './lib3.js';
import * as B from './berlin.js';
import * as Z from './bsets.js';
import * as BM from './bmaps.js';
import * as K from './bh.js';
import * as M from './maps.js';
const { THREE, cam, U, at, lerp, clamp, ease, overlay, OV, pose, facing, SETS } = L;
const { ct, hide } = Z; const { tag, cap, fade } = BM; const { walk, stand, mill, sp, V3 } = K;
export const RANGE = { from: 79, to: 102 };
export const SHOTS = {};
export async function build() { Z.skies(); Z.underSet(); Z.streetSet(); Z.officeSet(); Z.checkSet(); Z.xroomSet();
  // soil section above the tunnel for the cutaway
  L.mesh(new THREE.BoxGeometry(120, 6.1, 19), B.toon(0x5a4632), [0, 9.75, 0], [0, 0, 0], U.cut);
  U.ladder2 = new THREE.Group(); for (const s of [-1, 1]) L.mesh(new THREE.BoxGeometry(.06, 2.2, .06), B.toon(0x6a4a2a), [s * .3, 1.1, 0], [0, 0, 0], U.ladder2); for (let i = 0; i < 7; i++) L.mesh(new THREE.BoxGeometry(.6, .05, .05), B.toon(0x6a4a2a), [0, .2 + i * .3, 0], [0, 0, 0], U.ladder2); SETS.street.add(U.ladder2);
  
}
// ---------- ghost station helpers ----------
function underLook(o = {}) { L.show('under'); L.look('black', [0x0a0a0c, o.fog ?? .015], o.hemi ?? .85, .15, 0xfff0d8, [10, 40, 10], [Z.POS.under[0], 0, Z.POS.under[1]], [0x8a8070, 0x1a1810]); hide(U.uGuards, U.trains); U.torch.visible = false; U.grille.position.y = -80;
  U.uLamps.forEach((l, i) => l.material.emissiveIntensity = i % 3 === 1 ? .9 : .15); Z.light(0, 'under', o.lx ?? 0, 5, 0, o.li ?? 3.6, 0xffe0a8, 26); Z.light(1, 'under', (o.lx ?? 0) - 24, 5, 0, 2.0, 0xffe0a8, 22); }
function trainAt(i, x, z = 6.2) { const tr = U.trains[i]; at(tr, x, 0, z); }
function guardOn(t, i, x, z, dir, p = { port: true }) { stand(U.uGuards[i], t, x, 1.0, z, dir, p); }
// ===== 79 underground: down the sealed stairs =====
SHOTS[79] = (t, lt, d) => { underLook({ lx: 40 }); guardOn(t, 0, 30, 1.5, [1, 0]); ct('under', lt, d, [53, 4.6, -2.4, 30, 1.5, -1], [47, 3.2, -2.4, 20, 1.6, -1], [44, 42]); overlay(c => BM.darken(c, .2 * (1 - clamp(lt / 2)))); };
// ===== 80 lines_beneath: trains through the East on the map =====
SHOTS[80] = (t, lt, d) => { OV.noGL = true; overlay(c => { const pr = BM.railMap(c, lt + 2, { ghost: 1 }); ['U8', 'U6', 'S'].forEach((k, li) => { const st = BM.RAIL[k].st, n = st.length - 1; const q = ((lt * .25 + li * .3) % 1) * n, i = Math.floor(q), f = q - i; const a = pr(st[i][1], st[i][2]), b = pr(st[i + 1][1], st[i + 1][2]); const x = lerp(a[0], b[0], f), y = lerp(a[1], b[1], f); c.save(); c.fillStyle = '#fff4d0'; c.shadowColor = '#ffd870'; c.shadowBlur = 20; c.beginPath(); c.arc(x, y, 12, 0, 7); c.fill(); c.restore(); });
  tag(c, 'WEST BERLIN LINES UNDER EAST BERLIN', 90, 110, 40, '#f2e8d2', 1, 'left'); tag(c, 'GREY = CLOSED EASTERN STATIONS', 92, 166, 24, '#c8c4b8', clamp((lt - .6) / .4), 'left'); }); };
// ===== 81 no_stop: a train runs straight through =====
SHOTS[81] = (t, lt, d) => { underLook(); trainAt(0, -40 + lt * 14, 6.2); guardOn(t, 0, 6, 2.5, [0, 1], { port: true }); ct('under', lt, d, [-14, 2.4, 2.8, 10, 2, 4], [-12, 2.4, 2.4, 12, 2, 4], [44, 44], .002); overlay(c => tag(c, 'NO STOP', L.W - 120, 120, 40, '#f2a898', fade(lt, d), 'right')); };
// ===== 82 platforms: a guard on the deserted platform; slow train =====
SHOTS[82] = (t, lt, d) => { underLook({ lx: 2 }); trainAt(0, 30 - lt * 5, 6.2); guardOn(t, 0, 2, 3.2, [0, 1], { port: true, look: -.3 }); guardOn(t, 1, -16, 0, [1, 0], {}); ct('under', lt, d, [6.5, 1.8, -1.5, 2, 2.1, 3.2], [5.2, 1.9, -1.2, 2, 2.1, 3.2], [36, 32]); };
// ===== 83 ghost_name =====
SHOTS[83] = (t, lt, d) => { underLook({ hemi: .4, li: 1.6 }); guardOn(t, 0, -10, 0, [1, 0], {}); ct('under', lt, d, [40, 3.4, -2, 0, 2.2, 0], [34, 3.2, -1.5, 0, 2.2, 0], [42, 42]);
  overlay(c => { BM.darken(c, .25); tag(c, 'GEISTERBAHNHÖFE', L.W / 2, L.H / 2 - 20, 84, '#f2e8d2', clamp(lt / .5)); tag(c, 'GHOST STATIONS', L.W / 2, L.H / 2 + 60, 38, '#e0d0b0', clamp((lt - .4) / .5)); }); };
// ===== 84 sealed_above: the street entrance walled over =====
SHOTS[84] = (t, lt, d) => { Z.streetLook('grey', { sealed: true, wire: true, coils: true, courses: 8, wallTop: true, fogC: 0xc0c4c8 }); stand(U.sGuards[0], t, -36.5, .14, -10, [-1, -.2], { port: true });
  ct('street', lt, d, [-46, 2.6, -6, -40, .8, -12], [-44.5, 2.2, -6.5, -39.5, .6, -12], [40, 40]); overlay(c => { const s = sp('street', -37.3, 2.75, -10.6); tag(c, 'SIGN REMOVED', s[0] + 60, s[1] - 40, 24, '#f2e8d2', clamp((lt - .8) / .4)); }); };
// ===== 85 below_connected: cutaway — the wall above, the tunnel beneath =====
SHOTS[85] = (t, lt, d) => { OV.noGL = true; overlay(c => { c.fillStyle = '#26303a'; c.fillRect(0, 0, L.W, L.H); const gy = 430; c.fillStyle = '#5a4632'; c.fillRect(0, gy, L.W, L.H - gy); c.fillStyle = '#6a6660'; c.fillRect(0, gy - 14, L.W, 14);
  c.fillStyle = '#1a1612'; c.fillRect(0, 690, L.W, 200); c.fillStyle = '#3a3630'; c.fillRect(0, 860, L.W, 30); c.fillStyle = '#d8c060'; c.fillRect(0, 856, L.W, 4);
  c.fillStyle = '#d8d6cc'; c.fillRect(L.W / 2 - 16, gy - 230, 32, 230); c.fillRect(L.W / 2 - 60, gy - 14, 120, 14); c.beginPath(); c.arc(L.W / 2, gy - 230, 22, 0, 7); c.fill();
  [[480, 'WEST'], [L.W - 480, 'EAST']].forEach(([x, n]) => tag(c, n, x, 150, 44, n === 'WEST' ? '#a8c8f2' : '#f2a898', 1)); const tx = -700 + lt * 520; for (let k = 0; k < 3; k++) { const x = tx - k * 330; c.fillStyle = '#d8b060'; c.fillRect(x, 730, 320, 60); c.fillStyle = '#8a2a1e'; c.fillRect(x, 790, 320, 60); c.fillStyle = '#fff0b0'; for (let w = 0; w < 5; w++) c.fillRect(x + 20 + w * 60, 742, 40, 34); }
  tag(c, 'THE WALL ABOVE', L.W / 2, gy - 280, 36, '#f2e8d2', clamp(lt / .5)); tag(c, 'THE TRACKS BELOW', L.W / 2, 960, 36, '#f2e8d2', clamp((lt - .8) / .5)); M.vignette(c, .4); }); };
// ===== 86 travel_through: from the train window, the platform slides by =====
SHOTS[86] = (t, lt, d) => { const x = -30 + lt * 6; underLook({ lx: x - 2, li: 4.5 }); trainAt(0, x + 22, 6.2); guardOn(t, 0, -9, 2.2, [0, 1], { port: true }); guardOn(t, 1, -21, 1.6, [0, 1], {});
  K.camAt(Z.wp('under', x, 2.6, 4.55), Z.wp('under', x - 1, 2.0, 0), 44); overlay(c => { c.save(); c.fillStyle = '#2a1410'; c.beginPath(); c.rect(0, 0, L.W, L.H); c.roundRect ? c.roundRect(150, 110, L.W - 300, L.H - 260, 60) : c.rect(150, 110, L.W - 300, L.H - 260); c.fill('evenodd'); c.restore(); c.fillStyle = 'rgba(255,240,200,.05)'; c.fillRect(150, 110, L.W - 300, L.H - 260); }); };
// ===== 87 tunnels: grilles and alarms in the tunnel =====
SHOTS[87] = (t, lt, d) => { underLook({ lx: -50 }); U.grille.position.set(-56, 0, 6.2); const g = U.uGuards[0]; stand(g, t, -53.5, 1.0, 3.4, [-1, .3], { armR: 1.3, elR: .2, armRx: .3 }); U.torch.visible = true; const hp = K.headPos(g).sub(SETS.under.position); U.torch.position.set(hp.x - .6, hp.y - .35, hp.z + .3); Z.light(2, 'under', hp.x - 2, hp.y, hp.z + 1, 2.2, 0xfff4d0, 10);
  const w = U.uGuards[1]; stand(w, t, -55.6, 0, 4.6, [0, 1], {}); B.act(w, t, 'hammer'); ct('under', lt, d, [-44, 2.2, 1.0, -56, 1.6, 5], [-46, 2.2, 1.6, -56, 1.6, 5.5], [40, 40]); };
// ===== 88 closeness: a woman on a ladder waves over the wall =====
SHOTS[88] = (t, lt, d) => { Z.streetLook('summer', { wire: false, coils: false, courses: 8, wallTop: true }); at(U.ladder2, -.2, 0, 4, Math.PI / 2); U.ladder2.rotation.z = .25; const w = U.sCrowd[2]; stand(w, t, .45, .95, 4, [-1, 0], {}); B.act(w, t, 'wave');
  stand(U.sCrowd[0], t, -6.5, .14, 10.2, [1, -.5], {}); B.act(U.sCrowd[0], t, 'wave'); stand(U.sCrowd[1], t, -7.3, .14, 10.8, [1, -.5], {}); B.act(U.sCrowd[1], t + 1, 'wave'); stand(U.sCrowd[3], t, 2, 0, 5.5, [-1, 0], {});
  ct('street', lt, d, [6.5, 2.6, 1.0, -3, 2, 7], [5.5, 2.8, 1.2, -4, 2, 8], [44, 42]); };
// ===== 89 same_city =====
SHOTS[89] = (t, lt, d) => { OV.noGL = true; overlay(c => { const k = ease(clamp(lt / 3)); const pr = BM.viewLerp([13.4, 52.52, 2600], [13.39, 52.53, 9000], k); BM.berlinMap(c, pr, {}); BM.wallLine(c, pr, 1); const a = pr(13.385, 52.536), b = pr(13.392, 52.531); BM.dot(c, a[0], a[1], 12, '#a8c8f2'); BM.dot(c, b[0], b[1], 12, '#f2a898');
  tag(c, 'THE SAME CITY', 90, 110, 46, '#f2e8d2', 1, 'left'); tag(c, 'OUT OF REACH', L.W / 2, L.H - 110, 40, '#f2c050', clamp((lt - 2.6) / .5)); }); };
// ===== 90 political_q: negotiators across a table =====
SHOTS[90] = (t, lt, d) => { L.show('office'); L.look('black', null, 1.0, .9, 0xfff0d8, [20, 40, 30], [Z.POS.office[0], 0, Z.POS.office[1]]); Z.light(0, 'office', 0, 2.4, 0, 2.6, 0xfff0d0, 10);
  U.oMen.forEach((m, i) => { const s = i < 3 ? -1 : 1; stand(m, t, -1.4 + (i % 3) * 1.4, 0, s * 1.25, [0, -s], { look: Math.sin(t + i) * .2 }); B.act(m, t, 'sit'); m.userData.rig.arms.forEach(a => { a.sh.rotation.z = .9; a.el.rotation.z = .5; }); });
  ct('office', lt, d, [4.2, 1.5, 0, 0, 1.0, 0], [3.6, 1.45, .4, 0, 1.0, 0], [42, 40]); overlay(c => tag(c, 'EAST · WEST', L.W / 2, 110, 40, '#f2e8d2', fade(lt, d))); };
// ===== 91-93 questions =====
SHOTS[91] = (t, lt, d) => { Z.checkLook('day', { fogC: 0xd8e0e8 }); const g = U.cGuards61[0], v = U.cCrowd[0]; stand(g, t, -10, .03, 1, [1, 0], {}); B.act(g, t, 'readDoc'); stand(v, t, -9.2, .03, 1.1, [-1, 0], {}); ct('check', lt, d, [-8, 1.7, 3.4, -9.6, 1.5, 1], [-8.2, 1.7, 3.0, -9.6, 1.5, 1], [36, 34]); overlay(c => BM.question(c, 'WHO COULD CROSS?', clamp(lt / .3))); };
SHOTS[92] = (t, lt, d) => { OV.noGL = true; overlay(c => { c.fillStyle = '#1e1a16'; c.fillRect(0, 0, L.W, L.H); BM.paperDoc(c, lt + .5, { w: 700, h: 860, scale: .85, lines: [['BEDINGUNGEN', 52, 140], ['CONDITIONS', 30, 200]], rules: [[280, 14]], stamp: { t: .9, x: 120, y: 280, text: 'GENEHMIGT', round: true } }); BM.question(c, 'UNDER WHAT CONDITIONS?', clamp(lt / .3)); }); };
SHOTS[93] = (t, lt, d) => { OV.noGL = true; overlay(c => { c.fillStyle = '#1e1a16'; c.fillRect(0, 0, L.W, L.H); c.save(); c.translate(L.W / 2, L.H / 2); c.fillStyle = '#efe6d0'; c.beginPath(); c.arc(0, 0, 300, 0, 7); c.fill(); c.strokeStyle = '#2a1a10'; c.lineWidth = 14; c.stroke(); for (let i = 0; i < 12; i++) { c.save(); c.rotate(i / 12 * Math.PI * 2); c.fillStyle = '#2a1a10'; c.fillRect(-5, -280, 10, 40); c.restore(); }
  c.save(); c.rotate(lt * 2); c.fillRect(-6, -230, 12, 230); c.restore(); c.save(); c.rotate(lt * .3 + 1); c.fillRect(-9, -160, 18, 160); c.restore(); c.restore(); BM.question(c, 'FOR HOW LONG?', clamp(lt / .3)); }); };
// ===== 94 answers_changed: rules by place of residence =====
SHOTS[94] = (t, lt, d) => { OV.noGL = true; overlay(c => { c.fillStyle = '#1e242a'; c.fillRect(0, 0, L.W, L.H); const rows = ['WEST BERLINERS', 'WEST GERMANS', 'FOREIGNERS', 'EAST GERMANS'];
  rows.forEach((r, i) => { const y = 340 + i * 150, a = clamp((lt - i * .3) / .4); tag(c, r, 520, y, 38, '#f2e8d2', a, 'right'); const segs = 8; for (let k = 0; k < segs; k++) { const v = (Math.sin(k * 1.7 + i * 2.3) + 1) / 2; const col = i === 3 ? '#a8241c' : v > .6 ? '#4a9a5a' : v > .3 ? '#d8a830' : '#a8241c'; c.save(); c.globalAlpha = a * clamp((lt - .5 - k * .2) / .3); c.fillStyle = col; c.fillRect(600 + k * 150, y - 50, 136, 60); c.restore(); } });
  tag(c, 'THE RULES CHANGED · AND DEPENDED ON WHERE YOU LIVED', L.W / 2, 160, 36, '#f2e8d2', clamp(lt / .4)); }); };
// ---------- checkpoint in winter ----------
function snowOn(t) { U.snow.visible = true; U.snow.position.copy(SETS.check.position); U.snow.userData.update(t); }
// ===== 95 xmas63: Christmas visitors cross into East Berlin =====
SHOTS[95] = (t, lt, d) => { Z.checkLook('winter', { snow: true }); snowOn(t); U.booms[0].userData.arm.rotation.z = 1.3; const C = U.cCrowd;
  for (let i = 0; i < 16; i++) { const x = 9 - i * 1.4 + lt * 1.1, k = x < -12; at(C[i], x, .03, -4.8 + (i % 2) * .7, facing([-1, 0])); pose(C[i], t + i, { walk: true, speed: 5.5 }); if (i < 3) { at(U.gifts[i], 0, 0, 0); const h = C[i]; h.updateMatrixWorld(true); const p = V3(); h.userData.rig.arms[0].hand.getWorldPosition(p); U.gifts[i].position.copy(p.sub(SETS.check.position)); U.gifts[i].position.y -= .12; U.gifts[i].rotation.y = h.rotation.y; } }
  U.cGuards61.forEach((g, i) => stand(g, t, -10, .03, -3 + i * 3, [1, 0], {})); ct('check', lt, d, [16, 3.2, 6, -6, 1.2, -4], [12, 2.8, 5, -8, 1.2, -4], [42, 42]); overlay(c => cap(c, 'CHRISTMAS 1963', 'WEST BERLINERS VISIT THE EAST', fade(lt, d))); };
// ===== 96 months28 =====
SHOTS[96] = (t, lt, d) => { OV.noGL = true; overlay(c => { c.fillStyle = '#1e1a16'; c.fillRect(0, 0, L.W, L.H); const n = Math.min(28, Math.floor(lt / (d - .8) * 28.99)); const mo = (7 + n) % 12, yr = 1961 + Math.floor((7 + n) / 12); const MN = ['JANUARY', 'FEBRUARY', 'MARCH', 'APRIL', 'MAY', 'JUNE', 'JULY', 'AUGUST', 'SEPTEMBER', 'OCTOBER', 'NOVEMBER', 'DECEMBER'];
  BM.calendar(c, L.W / 2 - 300, L.H / 2, yr, MN[mo], '', 1, { w: 380, h: 440, daySize: .27 }); BM.statCard(c, String(n), 'MONTHS', L.W / 2 + 320, L.H / 2, 1, { size: 150, minW: 300 }); M.vignette(c, .4); }); };
// ===== 97 permit: the Passierschein =====
SHOTS[97] = (t, lt, d) => { Z.checkLook('winter', { snow: true }); snowOn(t); ct('check', lt, d, [40, 3, -10, 60, 3, -20], [42, 3, -11, 60, 3, -20], [40, 40]);
  overlay(c => { BM.darken(c, .4); BM.paperDoc(c, lt, { w: 760, h: 900, scale: .92, lines: [['PASSIERSCHEIN', 64, 140], ['FÜR EINEN BESUCH BEI VERWANDTEN', 26, 210], ['IN BERLIN (OST)', 26, 250], ['NAME ...................................', 24, 360, '24px DejaVu Sans Mono, monospace'], ['BESUCH BEI ..............................', 24, 410, '24px DejaVu Sans Mono, monospace'], ['GÜLTIG AM ...............................', 24, 460, '24px DejaVu Sans Mono, monospace']], rules: [[560, 5]], stamp: { t: 1.8, x: 170, y: 330, text: 'GENEHMIGT', round: true } }); tag(c, 'A FAMILY-VISIT PERMIT', L.W / 2, L.H - 60, 30, '#f2e8d2', clamp((lt - .6) / .4)); }); };
// ===== 98 visits_stat: queue at the permit office, counters =====
SHOTS[98] = (t, lt, d) => { Z.checkLook('winter', { snow: true }); snowOn(t); const C = U.cCrowd; for (let i = 0; i < 40; i++) stand(C[i], t, 56 - i * .75, .16, -9 + (i % 2) * .5, [1, 0], { look: Math.sin(t + i) * .3 });
  ct('check', lt, d, [30, 4, -1, 48, 1.4, -10], [28, 3.6, -2, 46, 1.4, -10], [42, 42]);
  overlay(c => { const k = ease(clamp((lt - .3) / 2)); BM.statCard(c, Math.round(700000 * k).toLocaleString('en-US') + '+', 'WEST BERLINERS', 480, 340, clamp((lt - .2) / .3), { size: 100 }); BM.statCard(c, '≈ ' + (1.2 * ease(clamp((lt - 1.6) / 2))).toFixed(1) + ' MILLION', 'VISITS', 1440, 340, clamp((lt - 1.5) / .3), { size: 90 }); }); };
// ===== 99 scale: aerial over the long queue =====
SHOTS[99] = (t, lt, d) => { Z.checkLook('winter', { snow: true }); snowOn(t); const C = U.cCrowd; for (let i = 0; i < 60; i++) stand(C[i], t, 56 - i * .72, .16, -9.6 + (i % 3) * .5, [1, 0], {});
  ct('check', lt, d, [70, 22, 6, 35, 0, -9], [60, 18, 8, 25, 0, -9], [44, 44]); };
// ===== 100 not_restore: reunion at the Christmas table =====
SHOTS[100] = (t, lt, d) => { L.show('xroom'); L.look('black', null, .9, .9, 0xfff0d8, [60, 30, 0], [Z.POS.xroom[0], 0, Z.POS.xroom[1]]); Z.light(0, 'xroom', .2, 2.2, .3, 2.2, 0xffc880, 8); U.xCandles.forEach((c, i) => c.userData.flame.scale.set(.12, .2 + Math.sin(t * 9 + i) * .03, 1));
  const P = U.xPeople; stand(P[0], t, 1.6, 0, -1.2, [1, 0], {}); B.act(P[0], t, 'hug'); stand(P[2], t, 2.05, 0, -1.2, [-1, 0], {}); B.act(P[2], t, 'hug'); stand(P[1], t, 1.0, 0, -.2, [1, -.3], { armL: .1 }); stand(P[3], t, 2.4, 0, -.1, [-1, -.4], { armR: .2 }); stand(P[4], t, -.6, 0, 1.6, [1, -.6], {});
  ct('xroom', lt, d, [-1.6, 1.7, 1.4, 1.8, 1.2, -.8], [-1.2, 1.6, 1.0, 1.8, 1.25, -.8], [40, 36]); };
// ===== 101 dates_conditions: valid dates on the permit =====
SHOTS[101] = (t, lt, d) => { OV.noGL = true; overlay(c => { c.fillStyle = '#1e1a16'; c.fillRect(0, 0, L.W, L.H); BM.paperDoc(c, lt + .6, { w: 760, h: 900, scale: .92, lines: [['PASSIERSCHEIN', 64, 140], ['GÜLTIG', 34, 300], ['19.12.1963 – 5.1.1964', 46, 370]], rules: [[480, 8]], highlight: [370, 560, 56] }); tag(c, 'A LIMITED HOLIDAY PERIOD', L.W / 2, L.H - 60, 30, '#f2e8d2', clamp((lt - .5) / .4)); }); };
// ===== 102 goodbye: visitors walk back to the West at dusk =====
SHOTS[102] = (t, lt, d) => { Z.checkLook('dusk', { snow: true, fogC: 0x9a8a90 }); snowOn(t); const C = U.cCrowd; U.booms[1].userData.arm.rotation.z = 1.3;
  for (let i = 0; i < 6; i++) { const x = -14 + i * 1.3 + lt * 1.1; at(C[i], x, .03, 4.6 + (i % 2) * .6, facing([1, 0])); pose(C[i], t + i, { walk: true, speed: 5 }); if (i % 2) { B.act(C[i], t, 'wave'); C[i].userData.rig.head.rotation.y = 2.2; } }
  for (let i = 6; i < 10; i++) { stand(C[i], t, -24 - (i - 6) * .8, .03, 5 + (i % 2) * .6, [1, 0], {}); B.act(C[i], t + i, 'wave'); } U.cGuards61.forEach((g, i) => stand(g, t, -11, .03, 2 + i * 2, [1, 0], {}));
  ct('check', lt, d, [6, 1.8, 9, -14, 1.4, 4], [5, 1.8, 8.5, -16, 1.4, 4], [40, 40]); };
