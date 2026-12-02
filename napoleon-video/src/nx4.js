// ===================== NAPOLEON 4: White Terror, exile, Champ d'Asile, Les Invalides (cues 86-111) =====================
import * as L from './lib3.js';
import * as M from './maps.js';
import * as N from './nap.js';
import * as Z from './napsets.js';
import * as B from './napbuild.js';
import * as G from './napmaps.js';
import * as F from './napfx.js';
const { THREE, cam, U, V3, at, lerp, clamp, ease, show, fx, overlay, OV, pose, facing, SETS } = L;
const { ct, put, light, hide, hAt } = Z, { fade, lk, headPos, camAt, camHead, walk, stand, hideAll, flagUpd, sepia } = F;
export const RANGE = { from: 86, to: 111 };
export const SHOTS = {};
export async function build() { Z.skies(); B.parisSet(); B.studySet(); B.seaSet(); B.texasSet(); B.roadSet(); B.invalidesSet(); }
function parisLook(sky = 'day', fog = [0xd8dce0, .0025], hemi = 1.5, sun = 2.2) { show('paris'); lk('paris', sky, fog, hemi, sun, 0xfff0dc, [-60, 70, 50], 0, -20); U.winP.emissive.set(0); hideAll([...U.crowd, ...U.royals, ...U.prussP, ...U.mob, U.fugitive, U.spy, U.walker, ...U.gendarmes, U.coach, ...U.coachH, U.nCoach, ...U.nCoachH, U.neyP]); U.escort.forEach(h => h.position.y = -60); U.royalFlag.position.y = -60; U.prFlagP.position.y = -60; U.cBlock.position.y = -60; U.prBlockP.position.y = -60; U.pBench.position.y = -60; U.notice.position.y = -60; U.palace.userData.flag.visible = false; U.palBour.visible = true; flagUpd(U.palBour, 0); U.lamps.forEach(l => l.userData.glass.material.color.set(0x8a8a80)); }
function nightParis() { parisLook('night', [0x141c30, .008], .75, .4); U.winP.emissive.set(0x8a6020); U.lamps.forEach(l => l.userData.glass.material.color.set(0xffd890)); }
function mobRun(t, lt, z0, sp, x0 = 0) { U.mob.forEach((m, i) => { const x = x0 - 3 + (i % 4) * 1.6 + ((i * 7) % 3) * .3, z = z0 - lt * sp + Math.floor(i / 4) * 1.5; put('paris', m, x, z, facing([0, -1])); pose(m, t + i * .3, { walk: true, run: sp > 3, speed: sp > 3 ? 10 : 6 }); if (i % 2 === 0) N.act(m, t, 'torch'); else if (i % 3 === 1) N.act(m, t + i, 'fist'); }); U.mobT.forEach((tc, i) => tc.userData.fire.userData.update(t + i)); }
// 86 reprisals beyond the courtroom
SHOTS[86] = (t, lt, d) => { nightParis(); mobRun(t, lt, 22, 1.2); light(0, 'paris', -2, 2.8, 22 - lt * 1.2, 26, 0xff9040, 14); light(1, 'paris', 2, 2.8, 25 - lt * 1.2, 20, 0xff9040, 14);
  ct('paris', lt, d, [3, 2.6, 6, 0, 1.6, 22], [2.4, 2.4, 7.5, 0, 1.6, 20], [42, 40]); };
// 87 the White Terror: a pursuit
SHOTS[87] = (t, lt, d) => { nightParis(); const fz = 26 - lt * 4.2; put('paris', U.fugitive, 4, fz, facing([0, -1])); pose(U.fugitive, t, { walk: true, run: true, speed: 11 }); mobRun(t, lt, 34, 3.8, 1);
  light(0, 'paris', 0, 2.8, 34 - lt * 3.8, 30, 0xff9040, 16); light(1, 'paris', 13, 3.2, 12, 16, 0xffc070, 14); light(2, 'paris', -13, 3.2, 23, 14, 0xffc070, 14);
  ct('paris', lt, d, [-3, 1.7, 2, 2, 1.5, 22], [-2.2, 1.7, -3, 3, 1.5, 12], [42, 40]); overlay(c => G.caption(c, 'THE WHITE TERROR', 'SOUTHERN FRANCE · 1815', fade(lt, d + .3))); };
// 88 leaving France: packing by candlelight
function studyLook(t, night = false) { show('study'); U.sChair.position.y = 0; lk('study', 'interior', null, night ? .7 : 1.6, .3, 0xfff0dc, [-10, 20, 10], 0, 0, [0xf0ece0, 0x6a5a48]); light(0, 'study', -3.6, 2.6, -.4, night ? 4 : 14, 0xc8d4f0, 12); light(1, 'study', .2, 1.4, -1.2, night ? 16 : 6, 0xffb060, 6); light(2, 'study', 4.2, 1.0, 0, 10, 0xff9040, 8);
  U.fireF.userData.update(t); if (U.cand2) U.cand2.position.y = -60; hideAll([U.louis, U.offS, U.napS, U.neyM]); U.trunk.position.y = -60; U.baton.position.y = -60; U.letter.position.y = -60; U.armchair.position.y = -60; U.sTri.position.y = -60; U.sBour.position.y = -60; U.decree.visible = false; }
SHOTS[88] = (t, lt, d) => { studyLook(t, true); U.trunk.position.set(-1.6, 0, .6); U.trunk.rotation.y = .3; U.trunk.userData.lid.rotation.x = -1.7; light(2, 'study', -1.2, 1.6, .2, 10, 0xffb060, 6);
  const o = U.offS; stand('study', o, -1.55, 1.45, [-.1, -1], t, { kneel: true, nod: -.3 }); const s = Math.sin(t * 2.4); o.userData.rig.arms[1].sh.rotation.set(-.2, 0, .9 + s * .3); o.userData.rig.arms[1].el.rotation.z = .5; o.userData.rig.spine.rotation.z = .25;
  if (!U.cand2) { U.cand2 = Z.candle(); SETS.study.add(U.cand2); } U.cand2.position.set(-.9, .55, .5);
  ct('study', lt, d, [.6, 1.4, 2.6, -1.6, .6, .8], [.2, 1.3, 2.3, -1.6, .6, .8], [38, 36]); };
// sea / harbour
function seaLook(sky = 'day', fog = [0xc8d8e0, .0012], sunCol = 0xfff0dc, sunPos = [-60, 80, 40]) { show('sea'); lk('sea', sky, fog, 1.4, 2.2, sunCol, sunPos, 0, 0); U.seaM.userData.update(0); U.gulls.forEach(gl => gl.position.y = -60); U.frig.position.y = -60;
  U.exiles.forEach(m => m.position.y = -60); U.portFolk.forEach(m => m.position.y = -60); U.deckMen.forEach(m => m.position.y = -60); U.lalle.position.y = -60; U.trunkS.position.y = -60; flagUpd(U.brig.userData.flag, 0); flagUpd(U.docked.userData.flag, 0); }
function quayPut(m, x, z, dir, t, p = {}) { m.position.set(x, 2.5, z); m.rotation.y = typeof dir === 'number' ? dir : facing(dir); pose(m, t, p); }
SHOTS[89] = (t, lt, d) => { seaLook('evening', [0xd8a888, .0016], 0xffb070, [-200, 40, -100]); U.seaM.userData.update(t); flagUpd(U.docked.userData.flag, t, .3);
  const e = U.exiles; quayPut(e[0], 2, -8.6, [0, 1], t, { look: -.3 }); [1, 2, 3, 4].forEach((k, i) => { const m = e[k]; const z = -9.5 - i * .3 + clamp(lt / d) * 1.5; quayPut(m, -2 + i * 1.3, Math.min(-7, z), [0, 1], t + i, { walk: lt < d - .5, speed: 4 }); }); U.trunkS.position.set(3.2, 2.5, -9.2);
  for (let i = 0; i < 3; i++) { const gl = U.gulls[i]; gl.position.set(Z.POS.sea[0] - 400 + Math.sin(t * .4 + i * 2) * 20, 14 + i * 2, Z.POS.sea[1] - 10 + Math.cos(t * .4 + i * 2) * 10); gl.rotation.y = -t * .4 - i * 2; }
  ct('sea', lt, d, [-406, 4.4, -16, -400, 4.6, 3], [-405, 4.2, -15.4, -400, 4.6, 3], [44, 42]); overlay(c => G.caption(c, 'EXILE', '1815 – 1816', fade(lt, d + .3))); };
// 90 rank abroad
SHOTS[90] = (t, lt, d) => { seaLook('day', [0xd0dce4, .0012]); U.seaM.userData.update(t); const o = U.exiles[0]; quayPut(o, -2, -12, [1, .3], t, { look: .4 }); N.act(o, t, 'behind');
  U.portFolk.forEach((m, i) => { const z = -10.5 - (i % 3) * 1.6, x = -16 + i * 3.6 + lt * (1.2 + (i % 3) * .1); quayPut(m, x, z, [1, 0], t + i, { walk: true, speed: 6 }); if (i % 2 === 0) N.act(m, t, 'carry'); });
  ct('sea', lt, d, [-396, 4.3, -15.5, -402, 4.0, -11.5], [-396.6, 4.2, -16.6, -402, 4.0, -11.8], [40, 38]); };
// 91 across the Atlantic
SHOTS[91] = (t, lt, d) => { OV.noGL = true; overlay(c => { const pr = G.view(-44, 40, 44); G.base(c, pr); const a = pr(-1.5, 49.3), b = pr(-74, 39.8); G.arrow(c, a, b, ease(clamp(lt / 2.2)), '#b8241c', 14, { bend: 90 }); G.place(c, pr, 'FRANCE', 2, 46.5, 30, 1); G.place(c, pr, 'UNITED STATES', -86, 39.5, 30, clamp((lt - 1) / .4)); G.place(c, pr, 'ATLANTIC OCEAN', -40, 35, 30, .8, '#d8e8f0'); M.vignette(c, .45); }); };
// 92 General Charles Lallemand on deck
SHOTS[92] = (t, lt, d) => { seaLook('day', [0xd0dce4, .0012]); U.seaM.userData.update(t); const b = U.brig; b.position.set(lt * 2.5, .3, 0); b.rotation.set(Math.sin(t * .8) * .025, 0, Math.sin(t * .6) * .02); flagUpd(b.userData.flag, t, .4);
  U.lalle.position.set(3, 2.62, 1.2); U.lalle.rotation.y = facing([.4, 1]); pose(U.lalle, t, { look: -.2 }); N.act(U.lalle, t, 'behind'); U.deckMen.forEach((m, i) => { m.position.set(-3 - i * 2, 2.62, -1 + i); m.rotation.y = facing([1, .3]); pose(m, t + i, {}); });
  const h = headPos(U.lalle), k = ease(clamp(lt / d)); camAt(V3(h.x + 2.4 - k * .4, h.y - .1, h.z + 2.6 - k * .5), V3(h.x - .2, h.y - .25, h.z), 34); overlay(c => G.caption(c, 'GENERAL CHARLES LALLEMAND', 'IN EXILE · 1817', fade(lt, d + .3))); };
// 93 Texas on the map
SHOTS[93] = (t, lt, d) => { OV.noGL = true; overlay(c => { const pr = G.viewLerp([-88, 33, 22], [-95, 30.3, 7], ease(clamp(lt / 2.6))); G.base(c, pr); G.river(c, pr, G.TRINITY, clamp((lt - 1) / 1.2), '#3a6a9a', 5); G.place(c, pr, 'TEXAS', -98.5, 31.5, 40, clamp((lt - .8) / .4));
  G.city(c, pr, 'Galveston', { a: clamp((lt - 1.6) / .3), dy: 34 }); G.city(c, pr, 'New Orleans', { a: clamp(lt / .3) }); if (lt > 2.2) G.place(c, pr, 'TRINITY RIVER', -95.9, 31.2, 22, clamp((lt - 2.2) / .4), '#cfe8ff'); M.vignette(c, .45); G.title(c, 'A REFUGE IN TEXAS', null, clamp(lt / .4)); }); };
// Texas helpers
function texasLook(sky = 'texas', fog = [0xe0e0d0, .0016], hemi = 1.6, sun = 2.6, sunCol = 0xfff0d8, sunPos = [-60, 80, 40], tx = 0, tz = -10) { show('texas'); lk('texas', sky, fog, hemi, sun, sunCol, sunPos, tx, tz); hideAll([...U.settlers, ...U.spanF, U.spOff]); U.spanR.forEach(h => h.position.y = -60); U.spFlag.position.y = -60; U.fortFlag.position.y = 0; U.fortFlagF.position.y = 8.98; U.tFire.userData.fire.userData.update(0); U.sickBed.position.y = -60; U.tBundles.forEach(b => { if (b.parent) b.parent.remove(b); }); }
SHOTS[94] = (t, lt, d) => { texasLook(); flagUpd(U.fortFlagF, t, .3); U.tFire.userData.fire.userData.update(t); U.tSmoke.visible = true; U.tSmoke.userData.update(t, Z.wp('texas', 4, 1, -10));
  U.settlers.slice(0, 10).forEach((m, i) => { const a = i * .9; stand('texas', m, -2 + Math.cos(a) * (3 + i % 3), -10 + Math.sin(a) * (2.5 + i % 2), [Math.sin(a), -Math.cos(a)], t + i, { look: Math.sin(t * .4 + i) * .2 }); if (m.userData.rifle) N.act(m, t, 'order'); });
  ct('texas', lt, d, [40, 14, 34, 0, 2, -10], [34, 11, 30, 0, 2, -10], [40, 40]); overlay(c => G.caption(c, 'CHAMP D\'ASILE · 1818', 'THE FIELD OF ASYLUM, TRINITY RIVER', fade(lt, d + .3))); };
// 95 a place to begin again: felling and building
SHOTS[95] = (t, lt, d) => { texasLook('morning', [0xe8dcc8, .0018], 1.5, 2.3, 0xffe0b0, [80, 40, 60], 34, 6); const S2 = U.settlers;
  [0, 3, 6].forEach((k, i) => { const m = S2[k], st = U.stumps[i]; stand('texas', m, st.position.x - .9, st.position.z, [1, 0], t + i * .7, {}); const s = Math.sin(t * 3 + i * 2); m.userData.rig.arms[1].sh.rotation.set(-.1, 0, 1.0 + s * .9); m.userData.rig.arms[1].el.rotation.z = .4 + s * .2; m.userData.rig.spine.rotation.z = -.12; });
  [1, 2].forEach((k, i) => { const m = S2[k]; stand('texas', m, 33 + i * 1.5, 9.4, [0, -1], t, {}); N.act(m, t, 'carry'); N.act(m, t, 'nogun'); });
  ct('texas', lt, d, [52, 1.8, 7, 44, 1.0, -3], [51, 1.7, 6.4, 43.5, 1.0, -3], [42, 40]); };
// 96 Spanish territory
SHOTS[96] = (t, lt, d) => { OV.noGL = true; overlay(c => { const pr = G.view(-98, 31, 16); G.base(c, pr); const a = clamp(lt / .6); c.save(); c.globalAlpha = a * .45; c.fillStyle = '#c8a040'; c.beginPath(); [[-93.7, 29.7], [-93.8, 31.5], [-94.04, 33.0], [-100, 36.5], [-106, 36.5], [-106, 25], [-97, 25.8], [-97.3, 27.8], [-94.8, 29.3]].forEach(([lo, la], i) => { const [x, y] = pr(lo, la); i ? c.lineTo(x, y) : c.moveTo(x, y); }); c.fill(); c.restore();
  G.river(c, pr, G.TRINITY, 1, '#3a6a9a', 4); const [x, y] = pr(...G.CITY["Champ d'Asile"]); c.fillStyle = '#22386e'; c.beginPath(); c.arc(x, y, 9, 0, 7); c.fill(); G.tag(c, 'CHAMP D\'ASILE', x + 16, y + 40, 22, '#fff4e0', 1, 'left');
  G.place(c, pr, 'NEW SPAIN', -101, 31, 44, a, '#fff0c8'); G.place(c, pr, 'UNITED STATES', -90.6, 33.5, 28, 1); if (lt > .8) { c.save(); c.globalAlpha = clamp((lt - .8) / .4); c.translate(...pr(-101, 33.4)); c.fillStyle = '#f4f2ea'; c.fillRect(-60, -40, 120, 80); c.strokeStyle = '#b01a14'; c.lineWidth = 10; c.beginPath(); c.moveTo(-50, -30); c.lineTo(50, 30); c.moveTo(50, -30); c.lineTo(-50, 30); c.stroke(); c.restore(); } M.vignette(c, .45); }); };
// 97 suspicion: watched from the ridge
SHOTS[97] = (t, lt, d) => { texasLook('texas', [0xe0e0d0, .0016], 1.6, 2.6, 0xfff0d8, [-60, 80, 40], -150, -120); flagUpd(U.fortFlagF, t, .3); const o = U.spOff; o.position.set(-150, 8, -120); o.rotation.y = facing([150, 110]); pose(o, t, {}); const r = o.userData.rig; r.arms[1].sh.rotation.set(-.3, 0, 1.75); r.arms[1].el.rotation.z = 1.2; r.head.rotation.z = .05;
  U.scope.rotation.set(0, 0, 0); const h = headPos(o), k = ease(clamp(lt / d)); camAt(V3(h.x - 3.2 + k * .6, h.y + .4, h.z - 1.4), V3(Z.POS.texas[0] + 0, 2, Z.POS.texas[1] - 10), lerp(36, 28, k)); };
// 98 a Spanish expedition
SHOTS[98] = (t, lt, d) => { texasLook('texas', [0xe0e0d0, .0016], 1.6, 2.6, 0xfff0d8, [-60, 80, 40], -60, -60); const adv = lt * 2.2;
  U.spanR.forEach((h, i) => { put('texas', h, -70 + adv + Math.floor(i / 2) * -3.4, -62 + (i % 2) * 2.2, 0); h.userData.update(t + i, 1); pose(h.userData.rd, t, {}); N.act(h.userData.rd, t, 'ride'); });
  U.spanF.forEach((m, i) => { put('texas', m, -82 + adv * .8 - Math.floor(i / 2) * 1.3, -61.6 + (i % 2) * 1.2, 0); pose(m, t + i * .2, { walk: true, speed: 6 }); N.act(m, t, 'shoulder'); }); put('texas', U.spFlag, -73 + adv, -64.4); flagUpd(U.spFlag.userData.flag, t, .3);
  ct('texas', lt, d, [-58, 1.4, -52, -70, 1.8, -62], [-56, 1.5, -53, -66, 1.8, -62], [42, 40]); overlay(c => G.caption(c, 'SPANISH TROOPS', 'NEW SPAIN · 1818', fade(lt, d + .3))); };
// 99 hardship: drilling, sickness, a storm coming
SHOTS[99] = (t, lt, d) => { texasLook('storm', [0x9a9a96, .003], 1.2, 1.0, 0xd8dce8, [-60, 80, 40], 0, -10); flagUpd(U.fortFlagF, t, .55);
  const men = U.settlers.filter(m => m.userData.rifle).slice(0, 5); men.forEach((m, i) => { stand('texas', m, 4 + i * 1.1, -12, [1, 0], t + i * .1, { still: true }); N.act(m, t, Math.floor(t * .8) % 2 ? 'shoulder' : 'order'); });
  const sk = U.settlers[14]; U.sickBed.position.set(-6, 0, -6.5); U.sickBed.rotation.y = 0; at(sk, -6.75, .66, -6.5, 0); sk.rotation.z = Math.PI / 2; sk.rotation.y = 0; pose(sk, t, { still: true }); N.act(sk, t, 'nogun'); sk.rotation.set(0, 0, 0); sk.position.set(-5.12, .8, -6.5); sk.rotation.z = Math.PI / 2;
  const nurse = U.settlers[2]; stand('texas', nurse, -5.6, -5.4, [-.3, -1], t, { kneel: true }); N.act(nurse, t, 'nogun');
  if (lt < 4) ct('texas', lt, 4, [13, 2.0, -6.5, 6, 1.3, -12], [12.4, 1.9, -7.2, 6, 1.3, -12], [40, 38]); else ct('texas', lt - 4, d - 4, [-3, 1.6, -3.4, -6, .7, -6.5], [-3.6, 1.5, -3.8, -6, .7, -6.5], [38, 36]); };
// 100 a few months
SHOTS[100] = (t, lt, d) => { OV.noGL = true; overlay(c => { c.fillStyle = '#1a140e'; c.fillRect(0, 0, L.W, L.H); G.paperTex(c, .3); const months = ['MARCH', 'APRIL', 'MAY', 'JUNE', 'JULY']; const k = clamp((lt - .3) / 2.2) * (months.length - 1), i = Math.min(months.length - 1, Math.floor(k)), f = k - i;
  const page = (s, y, a, rot) => { c.save(); c.globalAlpha = a; c.translate(L.W / 2, L.H / 2 + y); c.rotate(rot); c.fillStyle = '#f0e6cc'; c.shadowColor = 'rgba(0,0,0,.6)'; c.shadowBlur = 30; c.fillRect(-260, -220, 520, 440); c.shadowBlur = 0; c.fillStyle = '#a81a10'; c.fillRect(-260, -220, 520, 90); c.fillStyle = '#f2e8d2'; c.font = '700 40px Cinzel, serif'; c.textAlign = 'center'; c.fillText('1818', 0, -160); c.fillStyle = '#2a1a10'; c.font = '700 76px Cinzel, serif'; c.fillText(s, 0, 40); c.restore(); };
  if (i < months.length - 1) page(months[i + 1], 0, 1, 0); page(months[i], f * -500, 1, -f * .5); G.tag(c, 'THE SETTLEMENT LASTED ONLY A FEW MONTHS', L.W / 2, L.H - 70, 32, '#f2e8d2', clamp((lt - 1) / .4)); M.vignette(c, .45); }); };
// 101 leaving the refuge
SHOTS[101] = (t, lt, d) => { texasLook('evening', [0xd8b090, .002], 1.3, 1.8, 0xffb070, [-200, 40, 60], 20, 0); const lowered = clamp((lt - .5) / 3); U.fortFlagF.position.y = 9 - .02 - lowered * 6; flagUpd(U.fortFlagF, t, .2);
  U.settlers.slice(0, 9).forEach((m, i) => { const k = clamp((lt - i * .35) / 7); walk('texas', m, [16 + i * .3, -9 + (i % 3) * 1.2], [44 + i * .6, 26 + (i % 3) * 1.4], k, t + i, { speed: 5, always: true }); N.act(m, t, i % 2 ? 'carry' : 'nogun'); });
  ct('texas', lt, d, [28, 2.6, 32, 22, 1.6, 0], [31, 2.5, 33, 26, 1.6, 4], [42, 40]); };
// 102 abandoned
SHOTS[102] = (t, lt, d) => { texasLook('evening', [0xc89878, .003], 1.1, 1.3, 0xffa060, [-200, 30, 60], 0, -10); U.fortFlagF.position.y = -60;
  ct('texas', lt, d, [31, 2.1, -10.6, 0, 1.6, -10], [27, 2.0, -10.3, 0, 1.6, -10], [42, 40]); overlay(c => F.darken(c, .1)); };
// 103 no single destination: the crossroads signpost
SHOTS[103] = (t, lt, d) => { show('road'); lk('road', 'summer', [0xe0e0d0, .002], 1.6, 2.5, 0xfff0dc, [-60, 70, 40], 4, -4); hideAll([...U.walkers, U.homeMan, U.sleeper]); U.napHorse.position.y = -60; U.rBlocks.forEach(b => b.position.y = -60);
  const a = 2.6 + lt * .14; ct('road', 0, 1, [4.5 + Math.cos(a) * 4.2, 2.4, -4.5 + Math.sin(a) * 4.2, 4.5, 2.6, -4.5], [0, 0, 0, 0, 0, 0], [40, 40]); };
// 104 three paths: soldier, civilian, exile
SHOTS[104] = (t, lt, d) => { const part = lt < 1.45 ? 0 : lt < 2.95 ? 1 : 2, q = lt - [0, 1.45, 2.95][part];
  if (part === 0) { parisLook('day', [0xd8dce0, .002], 1.6, 2.2); U.royals.forEach((m, i) => { const r = Math.floor(i / 4), c = i % 4; put('paris', m, -6 + q * 1.2 - r * 1.3, -18 + c * 1.1, 0); pose(m, t, { walk: true, speed: 5.8 }); N.act(m, t, 'shoulder'); }); ct('paris', q, 1.5, [-1, 1.4, -12, -5, 1.6, -17], [-.6, 1.4, -12, -4.4, 1.6, -17], [38, 38]); }
  else if (part === 1) { parisLook('day', [0xd8dce0, .002], 1.6, 2.2); const w = U.crowd[3]; walk('paris', w, [8, 20], [8, 12], q / 4, t, { speed: 5.5 }); [0, 1, 2, 4].forEach((k, i) => walk('paris', U.crowd[k], [-6 + i * 3, 28], [-6 + i * 3, 18], q / 5 + i * .1, t + i, { speed: 5.5 })); ct('paris', q, 1.5, [5, 1.6, 10, 8, 1.5, 18], [5.2, 1.6, 10.4, 8, 1.5, 17.6], [36, 36]); }
  else { seaLook('day', [0xd0dce4, .0012]); U.seaM.userData.update(t); const b = U.brig; b.position.set(lt * 2.5, .3, 0); b.rotation.set(Math.sin(t * .8) * .025, 0, Math.sin(t * .6) * .02); flagUpd(b.userData.flag, t, .4); U.deckMen.forEach((m, i) => { m.position.set(2 - i * 2, 2.62, 1 + i * .3); m.rotation.y = facing([.3, 1]); pose(m, t + i, {}); }); ct('sea', q, 1.5, [10 + lt * 2.5, 5, 14, lt * 2.5, 3, 0], [9 + lt * 2.5, 5, 13, lt * 2.5, 3, 0], [40, 40]); }
  overlay(c => G.tag(c, ['SOME REMAINED SOLDIERS', 'SOME BECAME CIVILIANS', 'SOME LIVED ABROAD'][part], L.W / 2, L.H - 70, 34, '#f2e8d2', fade(q, 1.5, .25))); };
// Invalides helpers
function invLook(sky = 'summer', fog = [0xd8dcd8, .0012], hemi = 1.5, sun = 2.4, tz = -40, snow = false) { show('invalides'); lk('invalides', sky, fog, hemi, sun, 0xfff0dc, [-80, 90, 60], 0, tz); hideAll([...U.pens, ...U.liners, ...U.oldGuard, ...U.iCrowd]); U.chariot.position.y = -60; U.chH.forEach(h => h.position.y = -60); U.iFlags.forEach(f => f.position.y = -60); U.iCBlocks.forEach(b => b.position.y = -60); U.iSnow.visible = snow;
  U.iGround.material.color.set(snow ? 0xf0f2f6 : 0xc8bca0); U.lawns.forEach(l => l.material.color.set(snow ? 0xe8ecf2 : 0x7a9a52)); }
function wardLook() { show('invalides'); U.bowls.forEach(b => b.position.y = -60); lk('invalides', 'interior', null, 1.6, .2, 0xfff0dc, [-10, 20, 10], 0, 400, [0xf4ece0, 0x6a5a48]); light(0, 'invalides', -10, 4.5, 398, 30, 0xfff0e0, 18); light(1, 'invalides', 6, 4.5, 398, 30, 0xfff0e0, 18); light(2, 'invalides', 0, 4.5, 403, 20, 0xffe8d0, 14); hideAll([...U.pens]); }
const LIE = new THREE.Matrix4().makeBasis(V3(0, 1, 0), V3(0, 0, -1), V3(-1, 0, 0));
SHOTS[105] = (t, lt, d) => { wardLook(); U.bedMen.forEach((m, i) => { pose(m, t + i, { still: true }); m.quaternion.setFromRotationMatrix(LIE); m.position.set(-14 + i * 2.2, .86, -2.9); m.userData.rig.head.rotation.y = .4 * Math.sin(i * 2); });
  U.diners.forEach(m => m.position.y = -60); U.bowls.forEach(b => b.position.y = -60); const w = U.diners[0]; walk('invalides', w, [-7.5, 1.0], [-11.5, 1.6], clamp(lt / d), t, { speed: 3.5 }); if (!U.cr2) { U.cr2 = N.crutch(); B.inHand(w, U.cr2, 1, [0, -.3, 0]); } N.act(w, t, 'cane');
  ct('invalides', lt, d, [-4, 2.0, 402.5, -12.5, 1.0, 397], [-5, 1.8, 402.2, -12.5, 1.0, 397], [42, 40]); overlay(c => G.caption(c, 'LES INVALIDES', 'A HOME FOR OLD SOLDIERS', fade(lt, d + .3))); };
SHOTS[106] = (t, lt, d) => { invLook(); U.pens.forEach((m, i) => { const x = -14 + (i % 7) * 4.5 + ((i * 3) % 2), z0 = 10 + Math.floor(i / 7) * 14; walk('invalides', m, [x, z0], [x + (i % 2 ? 1 : -1) * 2, z0 - 14], clamp((lt + i * .3) / 16), t + i, { speed: 3.8 }); if (m.userData.stick) N.act(m, t, 'cane'); });
  ct('invalides', lt, d, [0, 3, 60, 0, 30, -100], [0, 2.4, 44, 0, 32, -100], [46, 44]); overlay(c => { G.tag(c, '5,000+', L.W - 260, 200, 90, '#f2c050', clamp((lt - 1.4) / .5)); G.tag(c, 'SURVIVORS OF THE GRANDE ARMÉE', L.W - 430, 270, 26, '#f2e8d2', clamp((lt - 1.8) / .5)); G.tag(c, 'LISTED AT LES INVALIDES · 1815', L.W - 400, 318, 24, '#e0d0b0', clamp((lt - 2.1) / .5)); }); };
SHOTS[107] = (t, lt, d) => { invLook(); U.pens.forEach((m, i) => { const x = -14 + (i % 7) * 4.5, z0 = 4 + Math.floor(i / 7) * 14; walk('invalides', m, [x, z0], [x, z0 - 14], clamp((lt + 4 + i * .3) / 16), t + i, { speed: 3.8 }); });
  ct('invalides', lt, d, [30, 20, 70, 0, 20, -60], [60, 90, 150, 0, 30, -80], [44, 46]); };
SHOTS[108] = (t, lt, d) => { OV.noGL = true; overlay(c => { const pr = G.view(14, 47, 30); G.europe(c, pr); const P = n => pr(...G.CITY[n]); const dest = ['Madrid', 'Lisbon', 'Vienna', 'Berlin', 'Moscow', 'Naples', 'Amsterdam', 'Warsaw'];
  dest.forEach((n, i) => { G.arrow(c, P('Paris'), P(n), ease(clamp((lt - .2 - i * .15) / 1.0)), '#22386e', 9, { bend: (i % 2 ? 1 : -1) * 60 }); if (lt > 1.1 + i * .15) G.city(c, pr, n, { a: clamp((lt - 1.1 - i * .15) / .3), size: 20 }); }); G.city(c, pr, 'Paris', { a: 1, dot: '#f2c050' }); M.vignette(c, .45); G.title(c, 'ACROSS EUROPE', '1792 – 1815', clamp(lt / .4)); }); };
SHOTS[109] = (t, lt, d) => { wardLook(); U.bedMen.forEach(m => m.position.y = -60); U.diners.forEach((m, i) => { const k = i % 5, side = Math.floor(i / 5); m.quaternion.identity(); at(m, 3 + k * 1.4, 0, side ? -.1 : -1.9, facing([0, side ? -1 : 1])); pose(m, t + i, { sit: true, nod: -.1 }); if (i % 2) N.act(m, t + i, 'eat'); m.position.y = 0;
    const bw = U.bowls[i]; bw.position.set(3 + k * 1.4 + .05, .82, side ? -.68 : -1.32); });
  ct('invalides', lt, d, [12.5, 2.4, 402.6, 5, 1.0, 399], [11, 2.2, 402.9, 4.4, 1.0, 399], [42, 40]); overlay(c => G.caption(c, 'LES INVALIDES', 'THE REFECTORY', fade(lt, d + .3))); };
SHOTS[110] = (t, lt, d) => { OV.noGL = true; overlay(c => { c.fillStyle = '#1e1610'; c.fillRect(0, 0, L.W, L.H); G.doc(c, lt, [['ÉTAT DE SERVICES', 42, 'b'], ['Garnier, Claude — grenadier', 26, 'i'], ['', 12], ['1805 · Austerlitz', 28], ['1806 · Iéna', 28], ['1807 · Eylau — blessé', 28], ['1812 · Russie', 28], ['1815 · Waterloo — blessé', 28]], { cps: 140, w: 900, h: 720, tilt: .02 }); M.vignette(c, .45); }); };
SHOTS[111] = (t, lt, d) => { invLook('grey', [0xc8cccc, .0016], 1.5, 1.6, 0); const m = U.pegLeg; if (!U.pegCr) { U.pegCr = N.crutch(); B.inHand(m, U.pegCr, 1, [0, -.3, 0]); }
  if (!U.iBench) { U.iBench = Z.bench(2.4); SETS.invalides.add(U.iBench); } U.iBench.position.set(-20, 0, 6); U.iBench.rotation.y = 0; const k = clamp((lt - .6) / 1.6);
  at(m, -20.2, 0, 6.05 + k * .45, facing([0, 1])); if (k < 1) { pose(m, t, { sit: true }); m.userData.rig.pelvis.position.y = lerp(.5, .95, ease(k)); m.userData.rig.spine.position.y = lerp(.5, .95, ease(k)); m.userData.rig.legs.forEach(l => { l.hip.rotation.z *= 1 - ease(k); l.knee.rotation.z *= 1 - ease(k); }); } else pose(m, t, {}); N.act(m, t, 'cane'); m.userData.rig.spine.rotation.z += .2 * (1 - k);
  ct('invalides', lt, d, [-17.6, 1.4, 9.6, -20.2, 1.0, 6.2], [-17.9, 1.5, 9.2, -20.2, 1.1, 6.4], [38, 36]); };
