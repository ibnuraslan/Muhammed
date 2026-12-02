// ===================== BERLIN 5: the mature border, 9 November 1989, journeys recovered (cues 103-128) =====================
import * as L from './lib3.js';
import * as B from './berlin.js';
import * as Z from './bsets.js';
import * as BM from './bmaps.js';
import * as K from './bh.js';
import * as M from './maps.js';
const { THREE, cam, U, at, lerp, clamp, ease, overlay, OV, pose, facing, SETS } = L;
const { ct, hide } = Z; const { tag, cap, fade } = BM; const { walk, stand, mill, sp, V3 } = K;
export const RANGE = { from: 103, to: 128, fadeOut: 1.6 };
export const SHOTS = {};
export async function build() { Z.skies(); Z.stripSet(); Z.checkSet(); Z.roomSet(); Z.gateSet(); Z.streetSet(); Z.bernSet(); Z.xroomSet();
  U.outerL = B.wall75(196, { graffiti: true, seed: 6 }); at(U.outerL, -101, 0, 0); SETS.strip.add(U.outerL); U.outerR = B.wall75(196, { graffiti: true, seed: 7 }); at(U.outerR, 101, 0, 0); SETS.strip.add(U.outerR);
  U.sperr = B.sign(['SPERRGEBIET'], { w: 2.2, h: .6, size: 90, post: false, y: 1.9, bg: '#f2f0ea', fg: '#a8140c' }); at(U.sperr, 6, 0, -40.18, Math.PI); SETS.strip.add(U.sperr);
  { const cv = document.createElement('canvas'); cv.width = 256; cv.height = 192; BM.tvScreen(cv.getContext('2d'), 0); const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace; U.tvScreen.material.map = tx; U.tvScreen.material.needsUpdate = true; }
  U.spot = new THREE.SpotLight(0xfff4d0, 0, 120, .12, .4, 1); L.S.add(U.spot); L.S.add(U.spot.target);
}
function stripLook(sky = 'day', o = {}) { L.show('strip'); if (sky === 'night') Z.nightLook('strip', { tz: -15, ...o }); else Z.dayLook('strip', sky, { sunPos: [-40, 60, 40], tz: -15, ...o });
  hide(U.stGuards, U.stPeople, U.kids, U.ball, U.ladder, U.crane, U.seg, U.gapCover, U.crane.userData.cable); U.outer.visible = !o.gap; U.outerL.visible = U.outerR.visible = !!o.gap; U.spot.intensity = 0;
  U.lamps.forEach(l => l.userData.glow.material.emissiveIntensity = sky === 'night' ? 1.8 : .2); U.towers.forEach(tw => tw.userData.lens.material.emissiveIntensity = sky === 'night' ? 1.4 : .2); }
// ===== 103 formidable =====
SHOTS[103] = (t, lt, d) => { stripLook('day'); U.stGuards.slice(0, 2).forEach((g, i) => walk(g, t, lt, [-30 + i * 2.5, .04, -23.5], [-10 + i * 2.5, .04, -23.5], 0, 14, { p: { port: true } }));
  ct('strip', lt, d, [40, 26, 30, -10, 0, -18], [20, 22, 30, -20, 0, -18], [44, 44]); };
// ===== 104 layered: labelled components =====
SHOTS[104] = (t, lt, d) => { stripLook('day'); U.stGuards.slice(0, 2).forEach((g, i) => walk(g, t, lt, [20 + i * 2.5, .04, -23.5], [0 + i * 2.5, .04, -23.5], 0, 14, { p: { port: true } }));
  ct('strip', lt, d, [26, 9, 14, 18, 2, -20], [12, 9, 14, 4, 2, -20], [46, 46]);
  overlay(c => { const items = [['WALL', 14, 3.8, 0], ['ANTI-VEHICLE OBSTACLES', 12, 1.6, -11], ['PATROL ROAD', 8, .1, -24], ['LIGHTING', 0, 6, -27], ['OBSERVATION TOWER', 30, 11, -30], ['SIGNAL FENCE', 4, 2.3, -33]];
    items.forEach(([n, x, y, z], i) => { const s = sp('strip', x, y, z); if (s[2] > 1) return; tag(c, n, Math.min(L.W - 200, Math.max(200, s[0])), Math.max(80, s[1] - 30), 28, '#f2e8d2', clamp((lt - .3 - i * 1.0) / .4)); }); }); };
// ===== 105 fatal: night, searchlight =====
SHOTS[105] = (t, lt, d) => { stripLook('night'); const tw = U.towers[1]; const a = -1.9 + Math.sin(lt * .9) * .7; tw.userData.light.rotation.y = a; const lp = Z.wp('strip', 30, 11, -30); U.spot.position.copy(lp); U.spot.target.position.copy(Z.wp('strip', 30 + Math.cos(-a) * 25 * 0 + Math.sin(lt * .9) * 22, 0, -12)); U.spot.intensity = 900;
  stand(U.stGuards[0], t, 18, .04, -23.5, [1, 0], { port: true }); Z.light(0, 'strip', 10, 6, -27, 1.6, 0xfff4d0, 30);
  ct('strip', lt, d, [6, 2.5, -4, 24, 4, -22], [8, 2.5, -4.5, 24, 4.5, -22], [44, 44]); overlay(c => cap(c, 'CROSSING WITHOUT PERMISSION', 'COULD BE FATAL', fade(lt, d))); };
// ===== 106 purpose: the ring around West Berlin =====
SHOTS[106] = (t, lt, d) => { OV.noGL = true; overlay(c => { const pr = BM.proj(13.3, 52.5, 2300); BM.berlinMap(c, pr, {}); const ring = BM.LINE.concat(BM.LINE.length ? [] : []).concat([[13.42, 52.375], [13.37, 52.39], [13.31, 52.4], [13.24, 52.39], [13.15, 52.39], [13.1, 52.42], [13.12, 52.47], [13.11, 52.53], [13.12, 52.58], [13.18, 52.6], [13.22, 52.64], [13.28, 52.66], [13.34, 52.665]]);
  const p = clamp(lt / 3.6); BM.line(c, pr, ring, '#1a120a', 13, p); BM.line(c, pr, ring, '#e8e2d0', 7, p); const [x, y] = pr(13.25, 52.5); tag(c, 'WEST BERLIN', x, y, 40, '#f2e8d2', 1); const [ex, ey] = pr(13.6, 52.52); tag(c, 'EAST BERLIN', ex, ey, 32, '#f2c8b8', 1);
  tag(c, 'A WALL AROUND THE WESTERN ENCLAVE', 90, 110, 40, '#f2e8d2', clamp(lt / .4), 'left'); tag(c, 'TO STOP PEOPLE LEAVING', 92, 166, 26, '#e0d0b0', clamp((lt - .8) / .4), 'left'); }); };
// ===== 107 elaborate: more lights and fences going in =====
SHOTS[107] = (t, lt, d) => { stripLook('grey', { fogC: 0xc0c4c8 }); const k = clamp(lt / (d - .5)); U.lamps.forEach((l, i) => { const show = i <= 4 + Math.floor(k * 9); l.position.y = show ? 0 : -80; });
  const W = U.stPeople; stand(W[0], t, 12.8, .04, -27, [0, 1], {}); B.act(W[0], t, 'hammer'); stand(W[1], t, 14, .04, -26.4, [-1, 0], {}); B.act(W[1], t, 'carryBox'); stand(U.stGuards[0], t, 16, .04, -23.4, [-1, .2], { port: true });
  ct('strip', lt, d, [30, 5, -14, 10, 3, -26], [28, 5, -15, 12, 3, -26], [42, 42]); };
// ===== 108 escape_success: down a ladder into the West =====
SHOTS[108] = (t, lt, d) => { stripLook('night'); at(U.ladder, 2, 0, .9, 0); U.ladder.rotation.x = -.22; const m = U.stPeople[0]; stand(m, t, 2, lerp(2.4, .02, ease(clamp(lt / 3))), .55 + (1 - clamp(lt / 3)) * .4, [0, -1], {}); if (lt < 3) B.act(m, t, 'climb');
  const h1 = U.stPeople[1], h2 = U.stPeople[2]; stand(h1, t, 1, .02, 2, [0, -1], {}); B.act(h1, t, 'lookUp'); stand(h2, t, 3.2, .02, 2.2, [-.3, -1], { armR: 1, elR: .3 }); Z.light(0, 'strip', 2, 5, 4, 1.4, 0xfff0d0, 14);
  ct('strip', lt, d, [7, 1.6, 7, 2, 2, 0], [6, 1.6, 6.5, 2, 1.8, 0], [42, 40]); };
// ===== 109 each_death: white crosses =====
SHOTS[109] = (t, lt, d) => { stripLook('dawn'); ct('strip', lt, d, [-32, 1.2, 6.5, -38, 1.1, 1.4], [-33, 1.3, 5.8, -39, 1.0, 1.6], [42, 40]); overlay(c => tag(c, 'IN MEMORY OF THOSE WHO DIED', L.W / 2, L.H - 110, 34, '#f2e8d2', fade(lt, d))); };
// ===== 110 years28: timeline =====
SHOTS[110] = (t, lt, d) => { OV.noGL = true; overlay(c => { c.fillStyle = '#1e1a16'; c.fillRect(0, 0, L.W, L.H); const k = ease(clamp(lt / (d - .6))); const x0 = 260, x1 = L.W - 260, y = L.H / 2 + 60; c.fillStyle = '#3a3430'; c.fillRect(x0, y - 10, x1 - x0, 20); c.fillStyle = '#c8a050'; c.fillRect(x0, y - 10, (x1 - x0) * k, 20);
  for (let yr = 1961; yr <= 1989; yr++) { const x = lerp(x0, x1, (yr - 1961) / 28); c.fillStyle = '#e8e0cc'; c.fillRect(x - 1, y - 24, 2, yr % 5 === 0 || yr === 1961 || yr === 1989 ? 48 : 18); } tag(c, '1961', x0, y + 80, 36, '#f2e8d2', 1); tag(c, '1989', x1, y + 80, 36, '#f2e8d2', clamp((k - .9) / .1));
  tag(c, Math.round(28 * k) + ' YEARS', L.W / 2, y - 130, 90, '#f2c050', 1); M.vignette(c, .4); }); };
// ===== 111 children_grew: kids at the closed street =====
SHOTS[111] = (t, lt, d) => { stripLook('summer'); const K0 = U.kids; const ph = (lt % 1.6) / 1.6, dir = Math.floor(lt / 1.6) % 2; const A = [2, .02, -45], Bp = [9, .02, -47]; stand(K0[0], t, ...A, [Bp[0] - A[0], Bp[2] - A[2]], { armR: .9 }); stand(K0[1], t, ...Bp, [A[0] - Bp[0], A[2] - Bp[2]], { armR: .9 });
  const s = dir ? 1 - ph : ph; at(U.ball, lerp(A[0], Bp[0], s), .9 + Math.sin(ph * Math.PI) * 2, lerp(A[2], Bp[2], s)); walk(K0[2], t, lt, [14, .02, -44], [4, .02, -44.5], 0, 5, { run: true, speed: 9 });
  ct('strip', lt, d, [-4, 1.6, -54, 6, 1.8, -41], [-2, 1.7, -53, 6, 1.9, -41], [44, 44]); };
// ===== 112 older_mem: an old man at the viewing platform, a memory =====
SHOTS[112] = (t, lt, d) => { stripLook('autumn'); const m = U.stPeople[3]; stand(m, t, 20, 2.9, 5.6, [0, -1], { nod: .1 }); B.act(m, t, 'pocket');
  ct('strip', lt, d, [24, 3.6, 9.5, 19, 4.2, 4], [23, 3.8, 9, 19, 4.2, 4], [40, 38]);
  overlay(c => { const a = clamp((lt - 1.2) / .6); if (a <= 0) return; c.save(); c.globalAlpha = a; c.translate(1360, 330); c.rotate(.05); c.fillStyle = '#efe6d0'; c.fillRect(-250, -170, 500, 340); c.fillStyle = '#9a8a6a'; c.fillRect(-230, -150, 460, 260); c.fillStyle = '#c8b898'; c.fillRect(-230, -150, 460, 130);
    c.fillStyle = '#6a5a44'; for (let i = 0; i < 6; i++) c.fillRect(-230 + i * 78, -110 + (i % 2) * 20, 60, 130 - (i % 2) * 20); c.fillStyle = '#4a3e30'; c.beginPath(); c.moveTo(-230, 110); c.lineTo(-20, -10); c.lineTo(20, -10); c.lineTo(230, 110); c.fill(); for (let i = 0; i < 4; i++) { c.fillStyle = '#2a2018'; c.fillRect(-80 + i * 50, 30 + i * 6, 10, 30); }
    c.fillStyle = '#2a2018'; c.font = 'italic 24px DejaVu Serif, serif'; c.textAlign = 'center'; c.fillText('the open street, 1950s', 0, 150); c.restore(); BM.sepia(c, 0); }); };
// ===== 113 nov9: date card over the night checkpoint =====
SHOTS[113] = (t, lt, d) => { Z.checkLook('night'); stand(U.cGuards[0], t, -10, .03, -1, [1, 0], {}); stand(U.cGuards[1], t, -14, .03, 3, [1, 0], {}); ct('check', lt, d, [14, 3, 3, -10, 1.6, 0], [12, 2.8, 2.5, -10, 1.6, 0], [40, 38]);
  overlay(c => { const s = ease(clamp(lt / .6)); BM.calendar(c, L.W / 2, lerp(-300, L.H / 2 - 20, s), 9, 'NOVEMBER', 1989, 1, { weekday: 'THURSDAY', w: 380, h: 440 }); }); };
// ===== 114 announcement: the news on television, then the streets =====
SHOTS[114] = (t, lt, d) => { if (lt < 2.8) { L.show('room'); L.look('black', null, .6, .2, 0xfff0d8, [60, 30, 0], [Z.POS.room[0], 0, Z.POS.room[1]]); U.outside.material.map = L.SKY.night; hide(U.rPeople, U.rBundles, U.rCase); U.tv.visible = true; Z.light(0, 'room', -1.6, 1.2, -.4, 1.6, 0xa8c0d8, 6); Z.light(1, 'room', .4, 2.4, 1, .8, 0xffc880, 6);
    const P = U.rPeople; stand(P[1], t, .2, 0, -.8, [-1, .2], {}); B.act(P[1], t, 'sit'); stand(P[2], t, .6, 0, .2, [-1, -.2], { look: .2 }); B.act(P[2], t, lt > 1.8 ? 'handsFace' : 'pocket'); at(U.rChairs[0], .2, 0, -.8, Math.PI);
    ct('room', lt, 2.8, [1.6, 1.7, 1.9, -2.4, 1.0, -.4], [1.3, 1.6, 1.7, -2.4, 1.0, -.4], [40, 36]); }
  else { Z.checkLook('night'); const C = U.cCrowd; for (let i = 0; i < 30; i++) { const k = walk(C[i], t, lt, [-40 - (i % 6) * 2, .03, -5 + (i % 7) * 1.6], [-14 - (i % 6) * 1.1, .03, -5 + (i % 7) * 1.6], 2.8, 2.6); } ct('check', lt - 2.8, d - 2.8, [-4, 3, 8, -24, 1.4, 0], [-5, 3, 7, -26, 1.4, 0], [42, 42]); }
  overlay(c => { if (lt < 2.8) tag(c, 'NEW TRAVEL RULES ANNOUNCED', L.W / 2, L.H - 110, 34, '#f2e8d2', clamp(lt / .4)); const x = Math.abs(lt - 2.8); if (x < .2) BM.darken(c, 1 - x / .2); }); };
// ---------- the crowd at the checkpoint ----------
function eastCrowd(t, n, x0, push = 0) { const C = U.cCrowd; const r = M.mulberry(4); for (let i = 0; i < n; i++) { const x = x0 - r() * 14, z = -5.5 + r() * 11; stand(C[i], t, x + push, .03, z, [1, (r() - .5) * .3], { look: (r() - .5) * .5 }); if (i % 4 === 0) B.act(C[i], t + i, 'cheer'); else if (i % 5 === 0) B.act(C[i], t + i, 'wave'); } }
// ===== 115 unprepared =====
SHOTS[115] = (t, lt, d) => { Z.checkLook('night'); eastCrowd(t, 50, -12, Math.sin(t * 2) * .1); U.cGuards.slice(0, 4).forEach((g, i) => stand(g, t, -9.6, .03, -4.5 + i * 3, [-1, 0], { look: Math.sin(t * 3 + i) * .4 })); Z.light(0, 'check', -14, 5, 0, 2.2, 0xfff0d0, 24);
  ct('check', lt, d, [-3, 2.4, 6, -14, 1.6, 0], [-4, 2.6, 5.5, -15, 1.6, 0], [42, 40], .004); overlay(c => tag(c, 'TOR AUF!', L.W - 140, 130, 44, '#f2c050', fade(lt, d), 'right')); };
// ===== 116 opened: the barriers go up =====
SHOTS[116] = (t, lt, d) => { Z.checkLook('night'); eastCrowd(t, 50, -12 + lt * .8); const k = ease(clamp((lt - .3) / 1.2)); U.booms.forEach(b => b.userData.arm.rotation.z = 1.35 * k); U.cGuards.slice(0, 2).forEach((g, i) => stand(g, t, -8, .03, i ? 6.6 : -6.6, [0, i ? -1 : 1], {})); Z.light(0, 'check', -10, 5, 0, 2.2, 0xfff0d0, 24);
  ct('check', lt, d, [2, 1.8, 7.5, -8, 2.2, 0], [1, 1.8, 7, -8, 2.2, 0], [42, 42]); };
// ===== 117 walked_through: the crowd crosses =====
SHOTS[117] = (t, lt, d) => { Z.checkLook('night'); U.booms.forEach(b => b.userData.arm.rotation.z = 1.35); const C = U.cCrowd; const r = M.mulberry(9);
  for (let i = 0; i < 44; i++) { const z = -5.2 + r() * 10.4, x = -22 + r() * 14 + lt * (1.1 + r() * .3); at(C[i], x, .03, z, facing([1, 0])); pose(C[i], t + i, { walk: true, speed: 6 }); if (i % 6 === 0) B.act(C[i], t + i, 'cheer'); }
  for (let i = 44; i < 56; i++) { stand(C[i], t, 9 + r() * 5, .03, -5.5 + r() * 11, [-1, 0], {}); B.act(C[i], t + i, i % 2 ? 'cheer' : 'wave'); } U.cars.slice(0, 3).forEach((c, i) => at(c, -30 + lt * 2.2 - i * 6, .03, i % 2 ? 2.8 : -2.8, 0));
  U.fireworks.forEach((f, i) => { f.visible = true; f.position.set(10 + i * 14, 18 + i * 3, -30 + i * 8); f.userData.update(t + i * .4); }); Z.light(0, 'check', -4, 5, 0, 3.2, 0xfff0d0, 26); Z.light(1, 'check', 8, 5, 0, 2.6, 0xfff0d0, 22);
  Z.light(2, 'check', -8, 4, 3, 2.4, 0xfff0d0, 18); ct('check', lt, d, [3, 2.1, 6.5, -12, 1.4, -.5], [1.5, 2.0, 6, -12, 1.4, -.5], [44, 44]); overlay(c => cap(c, '9 NOVEMBER 1989', 'THE CROSSINGS OPEN', fade(lt, d))); };
// ===== 118 concrete_longer: on the wall at the Brandenburg Gate =====
SHOTS[118] = (t, lt, d) => { L.show('gate'); Z.nightLook('gate', { tz: -20, hemi: .8 }); U.gWire.visible = false; U.gGuards.forEach(g => g.position.y = -80); const P = U.gPeople; const r = M.mulberry(6);
  for (let i = 0; i < 18; i++) { stand(P[i], t, -24 + i * 2.7 + r(), 2.45, -12 + (r() - .5) * 1.2, [0, 1], {}); B.act(P[i], t + i, i % 3 ? 'cheer' : 'wave'); }
  for (let i = 18; i < 36; i++) stand(P[i], t, -26 + r() * 52, .02, -8 + r() * 6, [0, -1], {});
  [0, 1].forEach(k => { const m = P[36 + k]; stand(m, t, -4 + k * 7, .02, -10.6, [0, -1], {}); B.act(m, t, 'hammer'); const s = U.gSparks[k]; s.position.copy(Z.wp('gate', -4 + k * 7, 1.6, -10.85)).sub(SETS.gate.position); s.rotation.y = -Math.PI / 2; s.userData.update(t * 1.5, Math.sin(t * 14) > .3 ? 1 : 0); });
  Z.light(0, 'gate', 0, 8, -6, 2.4, 0xfff0d0, 40); Z.light(1, 'gate', 0, 14, -40, 2.4, 0xffd890, 50);
  ct('gate', lt, d, [10, 2.2, 6, 0, 5, -20], [8, 2.6, 5, 0, 6, -20], [46, 46]); };
// ===== 119 reconnect: a segment lifted out =====
SHOTS[119] = (t, lt, d) => { stripLook('grey', { gap: true, fogC: 0xc0c4c8 }); const k = ease(clamp(lt / (d - .4))); at(U.crane, 0, .04, 12, Math.PI); U.crane.userData.boom.rotation.x = -.5; const tipY = .04 + 2 + 14 * Math.sin(.5), tipZ = 12 - 14 * Math.cos(.5); at(U.seg, 0, k * 3, tipZ + .55); U.seg.rotation.y = k * .2; const cb = U.crane.userData.cable, top = 3.4 + k * 3, len = Math.max(.2, tipY - top); cb.position.set(0, top + len / 2, tipZ); cb.scale.set(1, len, 1);
  stand(U.stPeople[0], t, 4, .02, 4, [-.4, -1], {}); stand(U.stPeople[1], t, -4, .02, 5, [.5, -1], {}); B.act(U.stPeople[1], t, 'pocket'); ct('strip', lt, d, [16, 4, 22, 0, 3, 2], [13, 4, 20, 0, 3, 2], [42, 42]); };
// ===== 120 choose_cross: stepping through the gap =====
SHOTS[120] = (t, lt, d) => { stripLook('autumn', { gap: true }); const m = U.stPeople[2]; walk(m, t, lt, [0, .02, -10], [0, .02, 6], .3, 4.6, { speed: 6 });
  ct('strip', lt, d, [3.4, .9, 7, 0, 1, -2], [2.6, 1.0, 6.4, 0, 1.1, 0], [40, 40]); overlay(c => cap(c, 'CHOOSING TO CROSS', '', fade(lt, d))); };
// ===== 121 world_image: headlines =====
SHOTS[121] = (t, lt, d) => { OV.noGL = true; overlay(c => { c.fillStyle = '#1e1a16'; c.fillRect(0, 0, L.W, L.H); M.newspaper(c, lt, ['THE WALL', 'IS OPEN'], ['Berliners cross freely for the first time in 28 years'], { paper: 'THE EVENING CHRONICLE', date: 'FRIDAY, 10 NOVEMBER 1989', scale: .7 }); M.vignette(c, .45); }); };
// ===== 122 recovering: an open street again =====
SHOTS[122] = (t, lt, d) => { Z.streetLook('autumn', { wire: false, coils: false, line: true }); const P = U.sCrowd; for (let i = 0; i < 12; i++) { const dir = i % 2 ? 1 : -1; at(P[i], dir * (-16 + i * 3 + lt * 1.3), 0, -6 + (i % 5) * 2.6, facing([dir, 0])); pose(P[i], t + i, { walk: true }); }
  ct('street', lt, d, [-14, 2, 6, 6, 1.6, 0], [-10, 2, 6.5, 8, 1.6, 0], [42, 42]); };
// ===== 123 visit_rel: a door opens to a relative =====
SHOTS[123] = (t, lt, d) => { L.show('xroom'); L.look('black', null, 1.0, 1.0, 0xfff0d8, [60, 30, 0], [Z.POS.xroom[0], 0, Z.POS.xroom[1]]); U.xOutside.material.map = L.SKY.autumn; U.tree.visible = false; hide(U.xPeople); Z.light(0, 'xroom', 0, 2.4, 0, 1.6, 0xffe0b0, 8);
  const a = U.xPeople[0], b = U.xPeople[3]; stand(a, t, -.4, 0, 1.0, [1, 0], {}); B.act(a, t, 'hug'); stand(b, t, .05, 0, 1.0, [-1, 0], {}); B.act(b, t, 'hug'); ct('xroom', lt, d, [1.8, 1.6, -.6, -.2, 1.4, 1.0], [1.6, 1.6, -.4, -.2, 1.4, 1.0], [38, 36]); };
// ===== 124 walk_street =====
SHOTS[124] = (t, lt, d) => { Z.streetLook('autumn', { wire: false, coils: false }); const m = U.sCrowd[3]; walk(m, t, lt, [-8, .14, 11], [-4, .14, 11], 0, 2.5, { speed: 6 }); ct('street', lt, d, [-1, 1.3, 8, -6, 1.2, 11], [-1.5, 1.3, 7.6, -5, 1.2, 11], [40, 40]); };
// ===== 125 childhood: grandfather and child through the gap =====
SHOTS[125] = (t, lt, d) => { stripLook('autumn', { gap: true }); const g = U.stPeople[4], k = U.kids[0]; walk(g, t, lt, [-.6, .02, 8], [-.6, .02, -6], 0, 7, { speed: 5.5 }); walk(k, t, lt, [.4, .02, 8.2], [.4, .02, -5.8], 0, 7, { speed: 8 }); if (lt > 2.5) { const r = g.userData.rig; r.arms[1].sh.rotation.z = 1.4; r.arms[1].sh.rotation.x = -.3; r.arms[1].el.rotation.z = .1; }
  ct('strip', lt, d, [-4, 2.2, 14, 0, 1.2, 2], [-3, 2.0, 11, 0, 1.2, -2], [42, 40]); overlay(c => { if (lt > 2.5) { c.save(); c.globalAlpha = .18 * clamp((lt - 2.5) / .8); c.fillStyle = '#c8a878'; c.fillRect(0, 0, L.W, L.H); c.restore(); } }); };
// ===== 126 aug61_perm: an echo of 1961 =====
SHOTS[126] = (t, lt, d) => { Z.streetLook('night', { wire: true, coils: true }); U.sGuards.slice(0, 5).forEach((g, i) => stand(g, t, -3.4, 0, -10 + i * 5, [1, 0], { port: true })); Z.light(0, 'street', -2, 3, 0, 2.6, 0xfff4d8, 24);
  ct('street', lt, d, [6, 1.6, -6, -3, 1.6, 0], [6, 1.7, 6, -3, 1.6, 2], [40, 40]); overlay(c => { BM.sepia(c, .5); cap(c, 'AUGUST 1961', 'JOURNEYS THAT REQUIRED PERMISSION', fade(lt, d)); }); };
// ===== 127 waited_years: an old couple crosses =====
SHOTS[127] = (t, lt, d) => { Z.checkLook('night'); U.booms.forEach(b => b.userData.arm.rotation.z = 1.35); const a = U.cCrowd[50], b = U.cCrowd[51]; a.scale.setScalar(.92); walk(a, t, lt, [-10, .03, 1], [-6.5, .03, 1], 0, 3, { speed: 4.5 }); walk(b, t, lt, [-10, .03, 1.55], [-6.5, .03, 1.55], 0, 3, { speed: 4.5 });
  ct('check', lt, d, [-3, 1.5, 5, -8.5, 1.3, 1.2], [-3.5, 1.5, 4.6, -7.5, 1.3, 1.2], [38, 38]); };
// ===== 128 ida_never: Bernauer Strasse, the plaque =====
SHOTS[128] = (t, lt, d) => { Z.bernLook('dusk', { remnants: true, plaque: true, sign: false }); U.south.forEach(b => b.visible = false); at(U.wreath, .1, .14, .7); U.candles.forEach((c, i) => { at(c, -.7 + i * .25, .14, .8); c.userData.flame.scale.set(.12, .2 + Math.sin(t * 9 + i) * .03, 1); }); Z.light(0, 'bern', 0, .6, 1.4, 1.2, 0xffb060, 5);
  ct('bern', lt, d, [.6, 1.9, 2.4, 0, 2.0, 0], [5, 4, 12, 0, 2.2, 0], [34, 42]); overlay(c => tag(c, 'IDA SIEKMANN · 1902 – 1961', L.W / 2, L.H - 120, 34, '#f2e8d2', clamp((lt - 1) / .6) * (1 - clamp((lt - d + 1.2) / .6)))); };
