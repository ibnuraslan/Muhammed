// ===================== BERLIN 2: a divided city before the Wall; the decision; first consequences (cues 23-51) =====================
import * as L from './lib3.js';
import * as B from './berlin.js';
import * as Z from './bsets.js';
import * as BM from './bmaps.js';
import * as K from './bh.js';
const { THREE, cam, U, at, lerp, clamp, ease, overlay, OV, pose, facing, SETS } = L;
const { ct, hide } = Z; const { tag, cap, fade } = BM; const { walk, stand, mill, sp, V3 } = K;
export const RANGE = { from: 23, to: 51 };
export const SHOTS = {};
export async function build() { Z.skies(); Z.streetSet(); Z.govSet(); Z.officeSet(); Z.roomSet(); Z.factorySet(); Z.railSet();
  // Berlin map on the office wall
  { const cv = document.createElement('canvas'); cv.width = 1024; cv.height = 736; const x = cv.getContext('2d'); x.fillStyle = '#e8dcc0'; x.fillRect(0, 0, 1024, 736); const pr = (lon, lat) => [512 + (lon - 13.42) * 1300 * .61, 368 - (lat - 52.52) * 1300]; BM.berlin(x, pr, { east: '#c88a78', west: '#a8b8c8' }); x.strokeStyle = '#a8140c'; x.lineWidth = 6; x.setLineDash([14, 8]); x.beginPath(); BM.LINE.forEach(([a, b], i) => { const [p, q] = pr(a, b); i ? x.lineTo(p, q) : x.moveTo(p, q); }); x.stroke(); x.strokeStyle = '#2a1a10'; x.lineWidth = 10; x.setLineDash([]); x.strokeRect(5, 5, 1014, 726);
    const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; U.oMap.material.map = t; U.oMap.material.needsUpdate = true; }
  U.campSign = B.sign(['NOTAUFNAHMELAGER', 'EMERGENCY RECEPTION CENTRE'], { w: 12, h: 2.4, size: 90, post: false, y: 9.6 }); at(U.campSign, 0, 0, -3.85); SETS.factory.add(U.campSign);
  U.cases = [0x6a4a2a, 0x3a4a5a, 0x5a3a2a, 0x4a4a3a, 0x7a5a3a].map(c => { const s = B.suitcase(c); SETS.factory.add(s); return s; });
}
const mapBg = (c, pr) => BM.base(c, pr, { land: '#a89a7c' });
// ===== 23 divided_since: 1945, the city in ruins on the map =====
SHOTS[23] = (t, lt, d) => { OV.noGL = true; overlay(c => { const k = ease(clamp(lt / 3.2)); const pr = BM.viewLerp([13.4, 52.5, 300], BM.BERLIN_V, k); mapBg(c, pr); BM.germany(c, pr, { west: '#a89a7c', east: '#a89a7c' });
  c.save(); M_poly(c, pr, BM.BERLIN); c.fillStyle = '#8a7a64'; c.fill(); c.strokeStyle = '#1a120a'; c.lineWidth = 4; c.stroke(); c.restore(); BM.sepia(c, .45); M.vignette(c, .5);
  tag(c, 'BERLIN · 1945', 90, 110, 46, '#f2e8d2', clamp(lt / .4), 'left'); tag(c, 'THE END OF THE SECOND WORLD WAR', 92, 170, 26, '#e0d0b0', clamp((lt - .5) / .4), 'left'); }); };
import * as M from './maps.js';
const M_poly = (c, pr, pts) => M.pathPoly(c, pr, pts);
const SEC = [['SOVIET', '#b06a58', 13.6, 52.52], ['AMERICAN', '#6a8ab0', 13.33, 52.44], ['BRITISH', '#7a9a6a', 13.2, 52.51], ['FRENCH', '#5a7ab8', 13.32, 52.585]];
function sectorMap(c, lt, o = {}) { const pr = BM.proj(...BM.BERLIN_V); BM.berlinMap(c, pr, { sectors: o.sectors ?? 1, west: '#6a8ab0', east: '#b06a58' });
  if (o.dimWest) { c.save(); M_poly(c, pr, BM.WB); c.fillStyle = `rgba(30,24,18,${o.dimWest})`; c.fill(); c.restore(); } if (o.dimEast) { c.save(); M_poly(c, pr, BM.EB); c.fillStyle = `rgba(30,24,18,${o.dimEast})`; c.fill(); c.restore(); } return pr; }
// ===== 24 allies_sectors =====
SHOTS[24] = (t, lt, d) => { OV.noGL = true; overlay(c => { const pr = sectorMap(c, lt, { sectors: 1 }); SEC.forEach(([n, col, lon, lat], i) => { const a = clamp((lt - .3 - i * .55) / .4); const [x, y] = pr(lon, lat); tag(c, n, x, y, 32, '#f2e8d2', a); });
  tag(c, 'FOUR SECTORS', 90, 110, 46, '#f2e8d2', clamp(lt / .4), 'left'); }); };
// ===== 25 soviet_east =====
SHOTS[25] = (t, lt, d) => { OV.noGL = true; overlay(c => { const pr = sectorMap(c, lt, { dimWest: .55 * clamp(lt / .5) }); const pulse = .5 + .5 * Math.sin(lt * 5); c.save(); M_poly(c, pr, BM.EB); c.strokeStyle = `rgba(255,220,160,${.5 + pulse * .5})`; c.lineWidth = 6; c.stroke(); c.restore();
  const [x, y] = pr(13.6, 52.52); tag(c, 'SOVIET SECTOR', x, y, 44, '#f2d8c8', 1); tag(c, 'EAST', x, y + 52, 28, '#f2e8d2', clamp(lt / .4)); }); };
// ===== 26 west_sectors =====
SHOTS[26] = (t, lt, d) => { OV.noGL = true; overlay(c => { const pr = sectorMap(c, lt, { dimEast: .55 }); SEC.slice(1).forEach(([n, col, lon, lat], i) => { const a = clamp((lt - .2 - i * .8) / .35); const [x, y] = pr(lon, lat); tag(c, ['UNITED STATES', 'BRITAIN', 'FRANCE'][i], x, y, 34, '#f2e8d2', a); });
  tag(c, 'THE WESTERN SECTORS', 90, 110, 46, '#f2e8d2', clamp(lt / .4), 'left'); }); };
// ===== 27 cold_war: Europe, the Iron Curtain falls into place =====
const CURTAIN = [[10.9, 54.0], [10.8, 53.5], [11.5, 53.1], [10.8, 52.8], [11.0, 52.2], [10.5, 51.6], [10.1, 51.4], [10.1, 50.6], [11.3, 50.4], [12.1, 50.3], [12.6, 49.7], [13.8, 48.8], [15.0, 48.9], [16.9, 48.6], [17.1, 48.0], [16.4, 47.0], [16.0, 46.6], [13.7, 45.6]];
SHOTS[27] = (t, lt, d) => { OV.noGL = true; overlay(c => { const pr = BM.viewLerp([13, 51, 120], BM.EUR_V, ease(clamp(lt / 2))); mapBg(c, pr); const p = clamp((lt - 1.2) / 3);
  BM.line(c, pr, CURTAIN, '#1a120a', 14, p); BM.line(c, pr, CURTAIN, '#c8241c', 8, p); const [bx, by] = pr(13.4, 52.52); BM.dot(c, bx, by, 9, '#f2c050');
  const [wx, wy] = pr(3, 49), [ex, ey] = pr(24, 52); tag(c, 'WEST', wx, wy, 44, '#a8c8f2', clamp((lt - 2) / .5)); tag(c, 'EAST', ex, ey, 44, '#f2a898', clamp((lt - 2.4) / .5)); tag(c, 'BERLIN', bx + 70, by - 18, 24, '#f2e8d2', clamp((lt - 1) / .4));
  tag(c, 'THE COLD WAR', 90, 110, 46, '#f2e8d2', clamp(lt / .4), 'left'); M.vignette(c, .4); }); };
// ===== 28 two_states =====
SHOTS[28] = (t, lt, d) => { OV.noGL = true; overlay(c => { const pr = BM.proj(...BM.GER_V); mapBg(c, pr); BM.germany(c, pr, { west: '#c8b48a', east: '#b07a64', eastA: clamp(lt / .8) }); BM.line(c, pr, BM.INNER, '#2a1a10', 4, clamp(lt / 1));
  const a = clamp((lt - .6) / .5); const [fx, fy] = pr(8.4, 50.8), [gx, gy] = pr(12.6, 52.0); tag(c, 'FEDERAL REPUBLIC', fx, fy, 32, '#f2e8d2', a); tag(c, 'WEST GERMANY', fx, fy + 40, 22, '#f2e8d2', a); tag(c, 'GERMAN DEMOCRATIC', gx, gy, 30, '#f2e8d2', clamp((lt - 1.1) / .5)); tag(c, 'REPUBLIC · EAST GERMANY', gx, gy + 38, 22, '#f2e8d2', clamp((lt - 1.1) / .5));
  const [bx, by] = pr(13.4, 52.52); BM.dot(c, bx, by, 8, '#f2c050'); tag(c, '1949', L.W - 110, 120, 60, '#f2c050', clamp(lt / .4), 'right'); M.vignette(c, .4); }); };
// ===== 29 enclave: zoom into Berlin, an island in the East =====
SHOTS[29] = (t, lt, d) => { OV.noGL = true; overlay(c => { const k = ease(clamp(lt / 3)); const pr = BM.viewLerp(BM.GER_V, [13.4, 52.5, 900], k); mapBg(c, pr); BM.germany(c, pr, {}); BM.line(c, pr, BM.INNER, '#2a1a10', 4);
  c.save(); M_poly(c, pr, BM.WB); c.fillStyle = '#6a8ab0'; c.fill(); const pulse = .5 + .5 * Math.sin(lt * 5); c.strokeStyle = `rgba(255,240,200,${.4 + pulse * .6})`; c.lineWidth = 5; c.stroke(); M_poly(c, pr, BM.EB); c.fillStyle = '#9a5a48'; c.fill(); c.restore();
  const [x, y] = pr(13.25, 52.5); tag(c, 'WEST BERLIN', x - 60, y - 30, 40, '#f2e8d2', clamp((lt - 2) / .5)); tag(c, 'SURROUNDED BY EAST GERMANY', L.W / 2, L.H - 120, 32, '#f2e8d2', clamp((lt - 2.6) / .5)); M.vignette(c, .4); }); };
// ===== 30 east_centre: government quarter, flags =====
SHOTS[30] = (t, lt, d) => { L.show('gov'); Z.dayLook('gov', 'summer', { sunPos: [-30, 60, 60] }); U.govFlags.forEach((p, i) => p.userData.flag.userData.update(t + i, .25));
  U.govCars.forEach((c, i) => at(c, (i ? 1 : -1) * (-40 + lt * 9), 0, 14 + i * 3, i ? Math.PI : 0)); U.govPeople.forEach((m, i) => { const dir = i % 2 ? 1 : -1; at(m, dir * (-30 + i * 6 + lt * 1.3), .02, 6 + (i % 3) * 1.5, facing([dir, 0])); pose(m, t + i, { walk: true }); });
  ct('gov', lt, d, [-18, 2, 30, 0, 9, -4], [-6, 6, 26, 0, 10, -4], [44, 42]); overlay(c => cap(c, 'EAST BERLIN', 'SEAT OF THE EAST GERMAN GOVERNMENT', fade(lt, d))); };
// ===== 31 not_severed: open sector boundary, people and tram pass =====
SHOTS[31] = (t, lt, d) => { Z.streetLook('summer', { wire: false, coils: false, line: true }); const P = U.sCrowd;
  for (let i = 0; i < 12; i++) { const dir = i % 2 ? 1 : -1, z = (i % 2 ? 10.5 : -10.5) + ((i >> 1) % 3) * .6 - .6; at(P[i], dir * (-30 + (i >> 1) * 8 + lt * 1.4), .14, z, facing([dir, 0])); pose(P[i], t + i, { walk: true }); }
  at(U.tram, 30 - lt * 6, 0, -1.6, Math.PI); U.tram.scale.set(1, .9, .85);
  const sg = U.endSign; at(sg, 6, .14, 9.4, 0); U.endSign.position.y = -80;
  ct('street', lt, d, [10, 4, 6, -4, 1, -2], [6, 3, 7, -6, 1, -1], [44, 44]); overlay(c => { const s = sp('street', 0, .1, 4); tag(c, 'SECTOR BOUNDARY', s[0], s[1] + 60, 28, '#f2e8d2', clamp(lt / .5)); tag(c, 'BEFORE 1961', 90, 110, 34, '#f2e0b8', fade(lt, d), 'left'); }); };
// ===== 32 still_crossed: feet crossing the white line =====
SHOTS[32] = (t, lt, d) => { Z.streetLook('summer', { wire: false, coils: false, line: true }); const P = U.sCrowd; for (let i = 0; i < 6; i++) { const dir = i % 2 ? 1 : -1; const x = dir * (-6 + i * 1.6 + lt * 1.4); at(P[i], x, 0, -2 + i * .9, facing([dir, 0])); pose(P[i], t + i, { walk: true }); }
  ct('street', lt, d, [1.8, .45, 4.5, 0, .3, 0], [1.2, .5, 4.2, 0, .35, 0], [40, 40]); }
// ===== 33 relationships: map arcs between homes and workplaces =====
SHOTS[33] = (t, lt, d) => { OV.noGL = true; overlay(c => { const pr = BM.proj(13.4, 52.52, 4200); BM.berlinMap(c, pr, {}); BM.line(c, pr, BM.LINE, '#f2ece0', 3, 1, [10, 8]); const r = M.mulberry(5);
  for (let i = 0; i < 14; i++) { const a = pr(13.43 + r() * .12, 52.47 + r() * .1), b = pr(13.25 + r() * .1, 52.47 + r() * .1); const flip = i % 3 === 0; const A = flip ? b : a, Bp = flip ? a : b; const p = clamp((lt - i * .15) / 1.6);
    BM.arrow(c, A, Bp, p, flip ? '#a8c8f2' : '#f2c050', 5, { bend: 60 + (i % 4) * 25, a: .85 }); }
  tag(c, 'HOME · WORK · FAMILY', 90, 110, 44, '#f2e8d2', clamp(lt / .4), 'left'); tag(c, 'ACROSS THE SECTOR BOUNDARY', 92, 168, 26, '#e0d0b0', clamp((lt - .4) / .4), 'left'); }); };
// ===== 34 route_west: through Berlin to the West =====
SHOTS[34] = (t, lt, d) => { OV.noGL = true; overlay(c => { const pr = BM.proj(11.6, 52.0, 165); mapBg(c, pr); BM.germany(c, pr, {}); BM.line(c, pr, BM.INNER, '#2a1a10', 4); const bl = pr(13.4, 52.52);
  [[12.37, 51.34], [13.74, 51.05], [12.1, 54.09], [11.63, 52.13], [11.03, 50.98], [14.55, 52.35], [12.92, 50.83]].forEach(([lo, la], i) => { const a = pr(lo, la); BM.dot(c, a[0], a[1], 6, '#f2e8d2'); BM.arrow(c, a, bl, clamp((lt - i * .12) / 1.4), '#f2c050', 6, { bend: 20 }); });
  [[10.0, 53.55], [9.73, 52.37], [8.68, 50.11]].forEach(([lo, la], i) => { const b = pr(lo, la); c.save(); c.setLineDash([16, 12]); BM.arrow(c, bl, b, clamp((lt - 1.8 - i * .2) / 1.4), '#a8c8f2', 5, { bend: -50 }); c.restore(); BM.dot(c, b[0], b[1], 6, '#f2e8d2'); });
  BM.dot(c, bl[0], bl[1], 11, '#f2c050'); tag(c, 'BERLIN', bl[0] + 80, bl[1] - 20, 28, '#f2e8d2', 1); tag(c, 'THE ROUTE WEST', 90, 110, 46, '#f2e8d2', clamp(lt / .4), 'left'); M.vignette(c, .4); }); };
// ===== office helpers =====
function officeLook(night = true) { L.show('office'); L.look('black', null, night ? .55 : 1.2, night ? .3 : 1.0, 0xfff0d8, [20, 40, 30], [Z.POS.office[0], 0, Z.POS.office[1]]); Z.light(0, 'office', 0, 2.2, 0, 3.2, 0xffd8a0, 9); Z.light(1, 'office', -3, 2.6, 2, 1.0, 0xffe0b0, 8); }
function seatMen(t, n = 6, o = {}) { U.oMen.forEach((m, i) => { if (i >= n) { m.position.y = -80; return; } const s = i < 3 ? -1 : 1; stand(m, t, -1.4 + (i % 3) * 1.4, 0, s * 1.25, [0, -s], { armL: .9, armR: .9, elL: .6, elR: .6, look: o.look ? o.look(i) : 0 }); B.act(m, t, 'sit'); m.userData.rig.arms.forEach(a => { a.sh.rotation.z = .9; a.el.rotation.z = .5; }); }); }
// ===== 35 intolerable =====
SHOTS[35] = (t, lt, d) => { officeLook(); seatMen(t, 5, { look: i => (i === 1 ? .4 : -.3) }); const m = U.oMen[5]; stand(m, t, -2.9, 0, 0, [1, 0], {}); B.act(m, t, lt > 1.5 ? 'hammer' : 'pocket'); if (lt > 1.5) { const r = m.userData.rig; r.arms[1].sh.rotation.z = lerp(-.4, 1.2, Math.abs(Math.sin((lt - 1.5) * 3))); }
  U.oFlag.userData.flag.userData.update(t, .05); ct('office', lt, d, [3.6, 1.9, 2.9, -2, 1.2, 0], [3.0, 1.7, 2.4, -2.2, 1.3, 0], [40, 38]); };
// ===== 36 drivers: a family packs by lamplight; reasons =====
function roomLook(o = {}) { L.show('room'); U.tv.visible = true; L.look('black', null, o.hemi ?? .7, o.sun ?? .9, o.sunC ?? 0xfff0d8, [60, 30, 0], [Z.POS.room[0], 0, Z.POS.room[1]]); U.outside.material.map = L.SKY[o.sky || 'day']; hide(U.rPeople, U.rBundles, U.rCase); }
SHOTS[36] = (t, lt, d) => { roomLook({ sky: 'night', sun: .1, hemi: .5 }); Z.light(0, 'room', .4, 2.2, .6, 2.4, 0xffc880, 7); const P = U.rPeople;
  stand(P[1], t, -.3, 0, -1.0, [-1, -.2], { lean: -.4 }); B.act(P[1], t, 'lay'); at(U.rCase, -1.3, .52, -1.6, .2); stand(P[2], t, -1.6, 0, -.2, [0, -1], { armR: .6, elR: 1.0, armL: .6, elL: 1.0 }); U.tv.visible = false; stand(P[3], t, .8, 0, -.4, [-1, 0], { look: .4 });
  at(U.rBundles[0], -1.1, .54, -2.0); ct('room', lt, d, [2.4, 1.7, 2.0, -1.2, .8, -1.2], [2.0, 1.6, 1.4, -1.2, .8, -1.3], [42, 40]);
  overlay(c => { ['POLITICAL REPRESSION', 'ECONOMIC HARDSHIP', 'PERSONAL REASONS'].forEach((s, i) => tag(c, s, 1500, 260 + i * 90, 34, '#f2e8d2', clamp((lt - .4 - i * 1.4) / .4))); }); };
// ===== 37 workforce: icons drain away =====
SHOTS[37] = (t, lt, d) => { OV.noGL = true; overlay(c => { c.fillStyle = '#1e242a'; c.fillRect(0, 0, L.W, L.H); const r = M.mulberry(3); for (let j = 0; j < 6; j++) for (let i = 0; i < 18; i++) { const x = 260 + i * 80, y = 330 + j * 95, gone = r() < .35, k = gone ? clamp((lt - .5 - r() * 2.5) / .6) : 0;
    c.save(); c.globalAlpha = 1 - k * .8; c.fillStyle = gone && k > .5 ? '#6a6a6a' : '#e8c890'; c.translate(x + k * 60, y); c.beginPath(); c.arc(0, -26, 11, 0, 7); c.fill(); c.fillRect(-12, -14, 24, 30); c.fillRect(-11, 16, 9, 22); c.fillRect(2, 16, 9, 22); c.restore(); }
  tag(c, "THE STATE'S WORKFORCE", L.W / 2, 160, 50, '#f2e8d2', clamp(lt / .4)); tag(c, 'EVERY DEPARTURE A LOSS', L.W / 2, 220, 28, '#e0d0b0', clamp((lt - .6) / .4)); M.vignette(c, .4); }); };
// ===== 38 demonstrated: a reception centre in the West =====
SHOTS[38] = (t, lt, d) => { L.show('factory'); Z.dayLook('factory', 'day', { sunPos: [-30, 60, 60] }); U.fSign.visible = false; U.campSign.visible = true; U.gateL.rotation.y = -1.4; hide(U.clock);
  U.fWorkers.forEach((m, i) => { const z = 16 - i * 1.6 + Math.max(0, lt * .4 - i * .1); stand(m, t, .2 + (i % 2) * .3, 0, Math.max(7, z), [0, -1], { armL: .05 }); }); U.cases.forEach((s, i) => at(s, .7 + (i % 2) * .3, 0, Math.max(7, 16 - i * 1.6 + Math.max(0, lt * .4 - i * .1)) + .1, Math.PI / 2));
  ct('factory', lt, d, [10, 2.4, 20, 0, 5, 2], [8, 2.2, 17, 0, 5, 2], [44, 44]); };
// ===== 39 inner_1952 =====
SHOTS[39] = (t, lt, d) => { OV.noGL = true; overlay(c => { const pr = BM.proj(...BM.GER_V); mapBg(c, pr); BM.germany(c, pr, {}); const p = clamp(lt / 3);
  BM.line(c, pr, BM.INNER, '#1a120a', 14, p); BM.line(c, pr, BM.INNER, '#e83a2a', 7, p, [18, 10]);
  const [bx, by] = pr(13.4, 52.52); BM.dot(c, bx, by, 9, '#6a8ab0'); tag(c, '1952', L.W - 110, 120, 60, '#f2c050', 1, 'right'); tag(c, 'THE INNER GERMAN BORDER IS SEALED', L.W / 2, L.H - 100, 34, '#f2e8d2', clamp((lt - 1) / .5)); M.vignette(c, .4); }); };
// ===== 40 opening =====
SHOTS[40] = (t, lt, d) => { OV.noGL = true; overlay(c => { const k = ease(clamp(lt / 1.6)); const pr = BM.viewLerp(BM.GER_V, [13.0, 52.4, 380], k); mapBg(c, pr); BM.germany(c, pr, {}); BM.line(c, pr, BM.INNER, '#e83a2a', 7, 1, [18, 10]);
  c.save(); M_poly(c, pr, BM.WB); c.fillStyle = '#6a8ab0'; c.fill(); c.restore(); const [bx, by] = pr(13.3, 52.5); const r = 40 + 20 * Math.sin(lt * 6); c.save(); c.strokeStyle = '#f2c050'; c.lineWidth = 5; c.beginPath(); c.arc(bx, by, r + 40, 0, 7); c.stroke(); c.restore();
  tag(c, 'BERLIN: THE OPENING', L.W / 2, 140, 50, '#f2e8d2', clamp((lt - .4) / .4)); M.vignette(c, .4); }); };
// ===== 41 soviet_approval: the secret resolution =====
SHOTS[41] = (t, lt, d) => { officeLook(); seatMen(t, 6); ct('office', lt, d, [0, 3.2, 3, 0, .8, 0], [0, 2.8, 2.2, 0, .8, 0], [40, 40]);
  overlay(c => { BM.darken(c, .35); BM.paperDoc(c, lt, { w: 720, h: 900, scale: .9, lines: [['STRENG GEHEIM', 40, 110, '700 40px DejaVu Sans, sans-serif', '#a8140c'], ['MINISTERRAT DER DDR', 30, 200], ['BESCHLUSS', 64, 300], ['12. AUGUST 1961', 30, 370], ['MASSNAHMEN ZUR SICHERUNG', 26, 450], ['DER STAATSGRENZE', 26, 490]], rules: [[560, 6]], stamp: { t: 1.6, x: 150, y: 330, text: 'GEHEIM', round: true } }); tag(c, 'TOP SECRET', 1560, 980, 30, '#f2e8d2', clamp((lt - .8) / .4)); }); };
// ===== 42 secrecy: night depot, posts and wire loaded quietly =====
SHOTS[42] = (t, lt, d) => { Z.streetLook('night', { wire: false, coils: false }); at(U.posts, -62, 0, -4); at(U.wireRolls, -60, 0, 3); const tr = U.sTrucks[0]; at(tr, -54, 0, -1, Math.PI); tr.userData.hl.forEach(h => h.material.emissiveIntensity = 0); at(U.sTrucks[1], -70, 0, 5);
  const W = U.workers; walk(W[0], t, lt, [-61.5, 0, -3], [-56.5, 0, -2], 0, 3, { p: {} }); B.act(W[0], t, 'carryBox'); walk(W[1], t, lt, [-56.5, 0, -1.5], [-61, 0, -3.4], 2.5, 3); stand(W[2], t, -59.6, 0, 2.4, [0, 1], {}); B.act(W[2], t, 'lay'); stand(U.sGuards[0], t, -64, 0, 6, [1, -.4], { port: true });
  Z.light(0, 'street', -58, 3, 0, 2.6, 0xffd8a0, 18); ct('street', lt, d, [-46, 3.5, 9, -60, 1, 0], [-48, 2.6, 8, -60, 1, 0], [40, 38]); overlay(c => tag(c, 'NIGHT OF 12–13 AUGUST 1961', 90, 110, 34, '#f2e8d2', fade(lt, d), 'left')); };
// ===== 43 evening_choice: an evening goodbye, a morning of wire =====
SHOTS[43] = (t, lt, d) => { const late = lt > 4.2; if (!late) Z.streetLook('dusk', { wire: false, coils: false, line: true }); else Z.streetLook('dawn', { wire: true, coils: true });
  const girl = U.sCrowd[20], ma = U.sCrowd[21], pa = U.sCrowd[22];
  stand(ma, t, -6, .14, 10.2, [1, -.4], {}); B.act(ma, t, late ? 'handsFace' : 'wave'); stand(pa, t, -6.8, .14, 10.6, [1, -.3], {});
  if (!late) { walk(girl, t, lt, [-5, 0, 7.5], [5, 0, 6.5], .3, 3.6, { endFace: facing([-1, .5]) }); }
  else { stand(girl, t, 4, 0, 6.5, [-1, .4], {}); B.act(girl, t, 'handsFace'); U.sGuards.slice(0, 3).forEach((g, i) => stand(g, t, -3.4, 0, 2 + i * 3, [1, 0], { port: true })); }
  ct('street', late ? lt - 4.2 : lt, late ? d - 4.2 : 4.2, late ? [9, 2, 2, -2, 1.2, 7] : [3, 2, 0, -1, 1.2, 8], late ? [8, 2, 1.5, -2, 1.2, 7.5] : [5, 2, 1, 1, 1.2, 7.5], [42, 40]);
  overlay(c => { tag(c, late ? '13 AUGUST · MORNING' : '12 AUGUST · EVENING', 90, 110, 38, '#f2e8d2', 1, 'left'); if (Math.abs(lt - 4.2) < .2) BM.darken(c, 1 - Math.abs(lt - 4.2) / .2); }); };
// ===== 44 households: morning radio, the news =====
SHOTS[44] = (t, lt, d) => { roomLook({ sky: 'morning', sun: 1.6, hemi: 1.4 }); Z.light(0, 'room', 1.5, 2.4, 0, 1.6, 0xfff0d8, 8); const P = U.rPeople; stand(P[1], t, -.62, 0, 1.4, [1, 0], { look: -.2 }); B.act(P[1], t, 'sit'); stand(P[2], t, 1.42, 0, 1.4, [-1, 0], {}); B.act(P[2], t, 'sit'); B.act(P[2], t, 'handsFace');
  stand(P[0], t, 2.3, 0, -.6, [1, .3], { look: .2 }); ct('room', lt, d, [-1.8, 1.7, -1.0, .6, 1.0, 1.3], [-1.6, 1.6, -.4, .6, 1.0, 1.3], [44, 40]); };
// ===== factory helpers =====
function factoryLook() { L.show('factory'); Z.dayLook('factory', 'grey', { fogC: 0xc0c4c8, sunPos: [-30, 60, 60] }); U.fSign.visible = true; U.campSign.visible = false; U.gateL.rotation.y = 0; U.clock.position.y = 0; hide(U.cases, U.fWorkers); }
// ===== 45 fifty_thousand =====
SHOTS[45] = (t, lt, d) => { factoryLook(); U.gateL.rotation.y = -1.4; U.fWorkers.slice(0, 3).forEach((m, i) => walk(m, t, lt, [2 + i, 0, 16 + i], [1 + i * .5, 0, 6], 0, 4, {}));
  ct('factory', lt, d, [-16, 3, 26, 0, 5, 0], [-12, 3, 23, 0, 5, 0], [44, 44]); overlay(c => { BM.statCard(c, '50,000+', ['EAST BERLINERS', 'CUT OFF FROM JOBS IN THE WEST'], L.W - 470, 360, clamp((lt - .3) / .4)); }); };
// ===== 46 jobs_not_moved: the clock-in rack, cards untouched =====
SHOTS[46] = (t, lt, d) => { factoryLook(); U.clock.userData.hand.rotation.z = -lt * .6; U.gateL.rotation.y = -.2; ct('factory', lt, d, [1.2, 1.6, -1.2, .6, 1.4, -3.6], [.9, 1.55, -1.6, .6, 1.4, -3.6], [40, 36]); };
// ===== 47 families_problem: a child held up to grandparents across the wire =====
SHOTS[47] = (t, lt, d) => { Z.streetLook('summer', { wire: true, coils: true }); const P = U.sCrowd; stand(P[0], t, -6, .14, 11.2, [1, -.5], {}); B.act(P[0], t, 'wave'); stand(P[1], t, -6.8, .14, 11.6, [1, -.5], {}); B.act(P[1], t + 1, 'wave');
  const dad = P[2]; stand(dad, t, 3.2, 0, 8, [-1, .4], {}); B.act(dad, t, 'cheer'); const kid = U.runner; kid.scale.setScalar(.5); kid.userData.rig.head.scale.setScalar(1.25); dad.updateMatrixWorld(true); const hp = K.headPos(dad).sub(SETS.street.position); stand(kid, t, hp.x, hp.y + .25, hp.z, [-1, .4], {}); B.act(kid, t, 'wave');
  mill(P.slice(3, 9), t, 3, 7, 3, 7.5, 0, [-1, .3], { seed: 5 }); ct('street', lt, d, [10, 3, 0, -2, 1.6, 9], [8, 2.6, 1, -2, 1.8, 9], [44, 42]); };
// ===== 48 depended: the tram line ends at the wire =====
SHOTS[48] = (t, lt, d) => { Z.streetLook('summer', { wire: true, coils: true }); const k = ease(clamp(lt / 2.4)); at(U.tram, lerp(30, 9.5, k), 0, -1.6, Math.PI); at(U.endSign, 6.5, 0, -4.2, -Math.PI / 2);
  const P = U.sCrowd; for (let i = 0; i < 4; i++) { if (lt < 2.6) { P[i].position.y = -80; continue; } walk(P[i], t, lt, [8 + i * 1.5, 0, -3.4], [9 + i * 2, .14, -9.6], 2.6 + i * .3, 2.2); }
  ct('street', lt, d, [-2, 2.2, 7, 12, 1.6, -3], [-1.5, 2.2, 7.5, 12, 1.6, -3.5], [42, 42]); overlay(c => tag(c, 'END OF THE LINE', 90, 110, 38, '#f2e8d2', fade(lt, d), 'left')); };
// ===== 49 transport: S-Bahn halted before the wire =====
SHOTS[49] = (t, lt, d) => { L.show('rail'); Z.dayLook('rail', 'grey', { fogC: 0xc0c4c8, sunPos: [-30, 60, 60] }); const k = 1 - Math.pow(1 - clamp(lt / 4.5), 2); at(U.rTrain, lerp(-90, -3.5, k), 3.05, 2); stand(U.rGuard, t, 10, 3.05, -1.5, [-1, 0], { port: true });
  ct('rail', lt, d, [22, 6, 18, -10, 4, 0], [18, 5, 14, -6, 4, 0], [42, 42]); };
// ===== 50 rail_map: destination nearby =====
SHOTS[50] = (t, lt, d) => { OV.noGL = true; overlay(c => { const pr = BM.railMap(c, lt + 1.5, { ghost: 0 }); const a = pr(13.379, 52.545), b = pr(13.3875, 52.532); BM.arrow(c, a, b, clamp((lt - .6) / .9), '#f2c050', 7, { bend: 30 }); tag(c, 'ONE STOP AWAY', b[0] + 170, b[1] + 8, 28, '#f2c050', clamp((lt - 1.3) / .4)); tag(c, 'BERLIN RAIL NETWORK', 90, 110, 44, '#f2e8d2', 1, 'left'); }); };
// ===== 51 no_guarantee: the route is cut =====
SHOTS[51] = (t, lt, d) => { OV.noGL = true; overlay(c => { const pr = BM.railMap(c, 3, { ghost: 0 }); const a = pr(13.379, 52.545), b = pr(13.3875, 52.532); BM.arrow(c, a, b, 1, '#6a6a6a', 7, { bend: 30 }); const m = pr(13.383, 52.5385); const k = clamp((lt - .3) / .3), s = 34 * k; c.save(); c.strokeStyle = '#e83a2a'; c.lineWidth = 12; c.lineCap = 'round'; c.beginPath(); c.moveTo(m[0] - s, m[1] - s); c.lineTo(m[0] + s, m[1] + s); c.moveTo(m[0] + s, m[1] - s); c.lineTo(m[0] - s, m[1] + s); c.stroke(); c.restore();
  tag(c, 'NO LONGER REACHABLE', L.W - 90, 110, 40, '#f2a898', clamp((lt - .7) / .4), 'right'); tag(c, 'BERLIN RAIL NETWORK', 90, 110, 44, '#f2e8d2', 1, 'left'); }); };
