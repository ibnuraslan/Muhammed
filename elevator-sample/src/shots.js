// ===== "Why Every Elevator Has a Mirror": 31 cuts =====
import { W, H, lerp, clamp, seg, sm, eio, eout, ein, eoutb, rng, noise1, layer, shake, drawChar, standP, walkP, lin, rad, ell, rr, glow, shadow, text, INK, shade } from './k.js';
import { lobbyBack, lobbyFloor, LOBBY, wood, brass, wallpaper, dial, clockFace, plant, elevator, chandelier } from './sets.js';
import * as S2 from './sets2.js';
const { extSky, extCity, hotel, street, car, card, COMPLAINTS, bell, deskClose, deskTop, stairwell, stairPath, stairY, STAIR, office, bigDesk, blueprint, invoice, calendar, carInterior, carDoors, mirrorFrame, jar, cutaway, moneyBag, coin, sparkle, mop, bucket } = S2;

// ---------- cast ----------
const OWNER = { body: '#a3202c', style: 'suit', tie: '#e8c24a', hat: 'top', hatC: '#1d1b22', mustache: true };
const JAN = { body: '#3f6fa8', style: 'overalls', shirt: '#d9d2c2', hat: 'cap', hatC: '#2f4366', mustache: true, mustacheC: '#5a3a22', lid: .45 };
const MAN = { body: '#3f7a52', style: 'suit', tie: '#c43a2a', hair: 'swoop', hairC: '#4a2c18', glasses: true };
const LADY = { body: '#b0508a', style: 'dress', hat: 'flower', hatC: '#f0d8e0', hair: 'bun', hairC: '#6a3a1a' };
const KID = { body: '#e8b83a', style: 'vest', tie: false, hair: 'curly', hairC: '#3a2410', headK: 1.05 };
const BIZ = { body: '#5a5e6e', style: 'suit', tie: '#2a4a8a', hat: 'bowler', hatC: '#2a2a30', mustache: true };
const RECEP = { body: '#2a6a6c', style: 'vest', tie: '#c43a2a', hair: 'tuft', hairC: '#2a1a10' };
const ENG = { body: '#e8742a', style: 'vest', tie: false, vest: '#f4f0a0', hat: 'hard' };
const ENG2 = { ...ENG, body: '#d8622a', mustache: true };
const lobbyS = y => (y - LOBBY.vy) * .00142;

// ---------- props (drawn at hand) ----------
const P = {
  watch: x => { ell(x, 0, -14, 16, 16, '#d8b25a'); ell(x, 0, -14, 11, 11, '#fffaf0'); x.strokeStyle = INK; x.lineWidth = 2; x.beginPath(); x.moveTo(0, -14); x.lineTo(0, -22); x.moveTo(0, -14); x.lineTo(5, -14); x.stroke(); },
  crowbar: x => { x.save(); x.rotate(-.5); x.strokeStyle = lin(x, -6, 0, 6, 0, ['#e04040', '#a01818']); x.lineWidth = 16; x.lineCap = 'round'; x.beginPath(); x.moveTo(0, 160); x.lineTo(0, -170); x.arc(-24, -170, 24, 0, Math.PI * 1.1, true); x.stroke(); x.restore(); },
  screwdriver: x => { x.save(); x.rotate(-1.57); x.fillStyle = lin(x, 0, -14, 0, 14, ['#ffcf3a', '#e05a1a']); x.beginPath(); x.roundRect(-20, -16, 70, 32, 12); x.fill(); x.fillStyle = '#c8ccd4'; x.fillRect(50, -5, 60, 10); x.restore(); },
  comb: x => { x.save(); x.rotate(-.3); x.fillStyle = '#2a2a2a'; x.fillRect(-6, -60, 12, 70); for (let i = 0; i < 9; i++) x.fillRect(4, -58 + i * 7, 16, 3); x.restore(); },
  pointer: x => { x.save(); x.rotate(-2.2); x.strokeStyle = '#6a4a20'; x.lineWidth = 6; x.beginPath(); x.moveTo(0, 0); x.lineTo(0, 200); x.stroke(); x.restore(); },
  clip: x => { x.fillStyle = '#8a5a2a'; x.fillRect(-40, -110, 80, 110); x.fillStyle = '#fffaf0'; x.fillRect(-32, -96, 64, 90); x.fillStyle = '#9a9aa8'; for (let i = 0; i < 5; i++) x.fillRect(-24, -84 + i * 16, 48, 5); },
  mopH: (len, gold) => x => { x.save(); x.rotate(.35); mop(x, len, gold); x.restore(); },
  mopUp: (len) => x => { x.save(); x.rotate(Math.PI - .25); mop(x, len, true); x.restore(); },
};
function mirrorProp(x, w, h, t) { x.save(); x.translate(0, -h / 2 + 20); mirrorFrame(x, 0, 0, w, h, (x, cx, cy) => { glow(x, cx - w * .1, cy - h * .2, w * .7, 'rgba(255,255,255,.6)', .6); }); const k = (t * .7) % 1; x.save(); x.beginPath(); x.rect(-w / 2, -h / 2, w, h); x.clip(); x.globalCompositeOperation = 'lighter'; x.fillStyle = 'rgba(255,255,255,.45)'; x.beginPath(); const gx = -w + k * w * 3; x.moveTo(gx, -h / 2); x.lineTo(gx + 60, -h / 2); x.lineTo(gx - 100, h / 2); x.lineTo(gx - 160, h / 2); x.fill(); x.restore(); x.restore(); }
function pill(x, txt, cx, cy, k, o = {}) { if (k <= 0) return; const s = eoutb(clamp(k)); x.save(); x.translate(cx, cy); x.scale(s, s); x.font = `900 ${o.size || 56}px Mont`; const tw = x.measureText(txt).width + (o.icon ? 70 : 0); const h = (o.size || 56) * 1.5; x.shadowColor = 'rgba(0,0,0,.4)'; x.shadowBlur = 20; x.shadowOffsetY = 8; x.fillStyle = o.bg || '#ffffff'; rr(x, -tw / 2 - 34, -h / 2, tw + 68, h, h / 2); x.fill(); x.shadowColor = 'transparent'; x.lineWidth = 6; x.strokeStyle = o.ring || '#141414'; x.stroke(); if (o.icon) { ell(x, -tw / 2 + 24, 0, 26, 26, o.iconBg || '#e8453c'); text(x, o.icon, -tw / 2 + 24, 2, { size: 34, color: '#fff' }); } text(x, txt, o.icon ? 35 : 0, 3, { size: o.size || 56, color: o.color || '#141414' }); x.restore(); }
// motion lines / tap marks
function tapMarks(x, cx, cy, k) { if (k <= 0) return; x.save(); x.strokeStyle = `rgba(255,255,255,${.9 * (1 - k)})`; x.lineWidth = 5; x.lineCap = 'round'; for (const a of [-2.4, -1.57, -.7]) { x.beginPath(); x.moveTo(cx + Math.cos(a) * (28 + k * 20), cy + Math.sin(a) * (28 + k * 20)); x.lineTo(cx + Math.cos(a) * (46 + k * 26), cy + Math.sin(a) * (46 + k * 26)); x.stroke(); } x.restore(); }
function notes(x, cx, cy, t) { for (let i = 0; i < 3; i++) { const k = ((t * .8 + i / 3) % 1); x.save(); x.globalAlpha = Math.sin(k * Math.PI); x.translate(cx + Math.sin(k * 6 + i) * 30 + k * 60, cy - k * 160); x.fillStyle = '#ffe48a'; x.strokeStyle = INK; x.lineWidth = 4; ell(x, 0, 0, 14, 11, '#ffe48a'); x.stroke(); x.fillRect(11, -46, 5, 46); x.beginPath(); x.moveTo(16, -46); x.quadraticCurveTo(34, -36, 30, -18); x.stroke(); x.restore(); } }
function dustPuff(x, cx, cy, k, s = 1, seed = 1) { const r = rng(seed); for (let i = 0; i < 9; i++) { const a = r() * 6.28, d = eout(k) * (60 + r() * 120) * s; x.save(); x.globalAlpha = (1 - k) * .85; ell(x, cx + Math.cos(a) * d, cy + Math.sin(a) * d * .5 - k * 40 * s, (30 + r() * 30) * s * (.6 + k), (24 + r() * 20) * s * (.6 + k), '#e8e0d0'); x.restore(); } }
function speedLines(x, a, n = 26, seed = 3) { if (a <= 0) return; const r = rng(seed); x.save(); x.globalAlpha = a; x.strokeStyle = 'rgba(255,255,255,.7)'; for (let i = 0; i < n; i++) { const ang = r() * 6.28, r0 = 520 + r() * 200; x.lineWidth = 2 + r() * 5; x.beginPath(); x.moveTo(960 + Math.cos(ang) * r0, 540 + Math.sin(ang) * r0 * .7); x.lineTo(960 + Math.cos(ang) * (r0 + 300), 540 + Math.sin(ang) * (r0 + 300) * .7); x.stroke(); } x.restore(); }

// ---------- lobby helper ----------
function lobby(x, t, cam, s, mid, fg) {
  layer(x, cam, .92, x => lobbyBack(x, t, s), { blur: s.bgBlur || 0 });
  layer(x, cam, .96, x => chandelier(x, 960, -60, 1, t), { blur: s.bgBlur || 0 });
  layer(x, cam, 1, x => { lobbyFloor(x, t, s); if (mid) mid(x); });
  if (fg) layer(x, cam, 1.25, fg, { blur: 6 });
}
const CAM = (x, y, z, r = 0) => ({ x, y, z, r });
function hand(x, X, Y, s, rot = 0) { x.save(); x.translate(X, Y); x.rotate(rot); x.scale(s, s); x.strokeStyle = INK; x.lineWidth = 9; x.lineCap = 'round'; x.beginPath(); x.moveTo(0, 0); x.lineTo(-200, 260); x.stroke(); x.fillStyle = rad(x, 0, 0, 0, 22, ['#ffffff', '#f1ede6', '#cfc8bd'], -5, -6); x.beginPath(); x.arc(0, 0, 22, 0, 7); x.fill(); x.fillStyle = '#e9e4dc'; x.beginPath(); x.arc(14, -9, 9, 0, 7); x.fill(); x.restore(); }

// ================= CUTS =================
const CUTS = [];
const cut = (a, b, fn, o = {}) => CUTS.push({ a, b, fn, ...o });

// C1 exterior tilt down
cut(0, 1.40, (x, lt, d, t) => {
  const k = eio(seg(lt, 0, 1.38)); const cam = CAM(960 + lerp(220, 0, k), lerp(-2350, 560, k), lerp(.6, 1.02, k));
  layer(x, cam, .25, x => extSky(x, t)); layer(x, cam, .55, x => extCity(x, t), { blur: 2 });
  layer(x, cam, 1, x => { hotel(x, t); street(x, t);
    for (let i = 0; i < 4; i++) { const px = ((i * 520 + t * 120 * (i % 2 ? -1 : 1)) % 2400 + 2400) % 2400 - 240; const ch = [LADY, BIZ, KID, RECEP][i]; drawChar(x, px, 965, .42, ch, walkP(t * 120, t, { dir: i % 2 ? -1 : 1, seed: i })); } });
  layer(x, cam, 1.12, x => car(x, -500 + t * 900, 1150, 1.0, '#2f6db0', t), { blur: 3 });
  return { sat: 1.15 };
}, { whip: [0, 0] });
// C2 complaints raining on desk
cut(1.40, 3.35, (x, lt, d, t) => {
  const cam = CAM(960, 640, lerp(1.3, 1.42, eout(lt / d)));
  layer(x, cam, .9, x => deskClose(x, t), { blur: 3 });
  layer(x, cam, 1, x => {
    const pan = lt > .15 && lt < 1.8; drawChar(x, 960, 1010, 1.05, RECEP, standP(t, { face: { mouth: 'o', open: .6 + .3 * Math.sin(t * 20), eyes: 'ring', browAng: -.8, sweat: 1 }, hands: [[-60 + Math.sin(t * 22) * 14, -120], [60 - Math.sin(t * 22) * 14, -120]], head: [Math.sin(t * 14) * .08, 0] }));
    deskTop(x, 840); bell(x, 520, 840, 1.2);
    // pile on desk
    const n = Math.floor(clamp(lt / 1.6) * 34); const r = rng(5); for (let i = 0; i < n; i++) card(x, 760 + (r() - .5) * 700, 830 - (i / 34) * 120 - r() * 20, (r() - .5) * 1.2, .9, COMPLAINTS[i % 8]);
  });
  layer(x, cam, 1.1, x => { const r = rng(9); for (let i = 0; i < 18; i++) { const t0 = r() * 1.8, sp = 700 + r() * 500; const ft = lt - t0; if (ft < 0) continue; const yy = -150 + ft * sp; if (yy > 1300) continue; card(x, 200 + r() * 1500 + Math.sin(ft * 5 + i) * 60, yy, Math.sin(ft * 4 + i) * .9, 1.15, COMPLAINTS[i % 8]); } });
  return {};
}, { whip: [-1, 0] });
// C3 owner ready to rip it out
cut(3.35, 5.55, (x, lt, d, t) => {
  const k = eout(lt / d), cam = CAM(700, 650, lerp(1.45, 1.75, k), lerp(-.03, .02, k)); const shk = lt > 1.1 ? shake(t, 6, 3) : [0, 0]; cam.x += shk[0]; cam.y += shk[1];
  const pry = seg(lt, 1.05, 1.5);
  lobby(x, t, cam, { openL: .03 * pry + .02 * pry * Math.sin(t * 30), floorL: 9 }, x => {
    drawChar(x, 760, 1010, 1.0, OWNER, standP(t, { dir: -.25, lean: -.08 * pry, face: { mouth: pry > 0 ? 'teeth' : 'frown', browAng: 1, look: [-.6, -.2] }, hands: [[-150 + 60 * (1 - pry), -40 + 60 * (1 - pry)], [-110 + 40 * (1 - pry), 20 + 30 * (1 - pry)]], hold: [P.crowbar, null] }));
    for (let i = 0; i < 3; i++) { const kk = ((lt * 1.6 + i / 3) % 1); x.save(); x.globalAlpha = (1 - kk) * .9; ell(x, 770 + Math.sin(kk * 8 + i) * 20, 470 - kk * 160, 22 + kk * 40, 18 + kk * 30, '#f4f4f4'); x.restore(); }
  });
  return {};
}, { whip: [1, 0] });
// C4 tapping feet (low tracking)
cut(5.55, 7.32, (x, lt, d, t) => {
  const cam = CAM(lerp(520, 1400, eio(lt / d)), 985, 3.0);
  const legs = [[380, LADY, 0], [700, BIZ, .25], [1020, KID, .5], [1330, RECEP, .1], [1650, OWNER, .4]];
  lobby(x, t, cam, { bgBlur: 5, openL: 0 }, x => {
    legs.forEach(([px, ch, ph], i) => { const tp = Math.max(0, Math.sin((t * 5.5 + ph * 6.28))); const p = standP(t, { seed: i, feet: [[-34, 0], [34, -tp * 22]] }); p.footRot = [0, -tp * .35]; drawChar(x, px, 1010, 1.0, ch, p); tapMarks(x, px + 50, 990, ((t * 5.5 + ph * 6.28) / 6.28) % 1 < .25 ? ((t * 5.5 + ph * 6.28) / 6.28 % 1) * 4 : 0); });
  });
  return {};
}, { whip: [-1, 0] });
// C5 watches
cut(7.32, 9.05, (x, lt, d, t) => {
  const cam = CAM(lerp(1080, 960, eio(lt / d)), 560, 1.22);
  lobby(x, t, cam, { floorR: 9 + Math.sin(t * 13) * .05, floorL: 9 }, x => {
    const Q = [[690, 870, LADY], [960, 880, BIZ], [1230, 875, MAN], [1490, 885, KID]];
    Q.forEach(([px, py, ch], i) => { const k = eoutb(seg(lt, .15 + i * .32, .45 + i * .32)); const look = k > .5; drawChar(x, px, py, lobbyS(py) * 1.15, ch, standP(t, { seed: i, dir: -.1, face: { mouth: look ? 'frown' : 'flat', browAng: look ? .7 : .2, look: look ? [.5, .8] : [0, 0] }, head: [look ? .12 : 0, look ? 6 : 0], hands: [[lerp(-14, 50, k), lerp(116, -10, k)], [14, 116]], hold: [P.watch, null] })); });
    // velvet rope
    for (let i = 0; i < 5; i++) { const sx = 560 + i * 300; brass(x, sx - 7, 790, 14, 130, true); ell(x, sx, 785, 16, 16, '#e8c46c'); if (i < 4) { x.strokeStyle = '#8a1424'; x.lineWidth = 12; x.beginPath(); x.moveTo(sx, 800); x.quadraticCurveTo(sx + 150, 870, sx + 300, 800); x.stroke(); } }
  });
  return {};
}, { whip: [1, 0] });
// C6 man storms to the stairs
cut(9.05, 10.40, (x, lt, d, t) => {
  const k = seg(lt, 0, 1.0), px = lerp(1180, 1700, eio(k)); const cam = CAM(lerp(1250, 1500, eio(k)), 600, 1.35);
  lobby(x, t, cam, { stairsDoor: seg(lt, .9, 1.2) }, x => {
    // stairs door
    x.fillStyle = '#2a1a0e'; x.fillRect(1780, 470, 230, 300); const op = eout(seg(lt, .85, 1.15)); x.fillStyle = '#c9d6cc'; x.fillRect(1790, 480, 210, 290); x.save(); x.translate(1790, 480); x.scale(1 - op * .85, 1); x.fillStyle = lin(x, 0, 0, 210, 0, ['#8a3a22', '#b0583a']); x.fillRect(0, 0, 210, 290); ell(x, 180, 150, 9, 9, '#e8c24a'); x.restore(); x.fillStyle = '#1e7a3a'; rr(x, 1810, 410, 170, 50, 8); x.fill(); text(x, 'STAIRS', 1895, 437, { size: 32, color: '#fff' });
    drawChar(x, px, 990, .95, MAN, walkP(px * 1.3, t, { dir: 1, lean: .12, face: { mouth: 'frown', browAng: 1.1 }, arm: 1.5 }));
    ['', ''].forEach(() => {});
    drawChar(x, 980, 880, lobbyS(880) * 1.15, BIZ, standP(t, { dir: .5, face: { mouth: 'o', eyes: 'ring', look: [1, 0] } }));
  });
  return {};
}, { whip: [1, 0] });
// C7 stairwell climb
cut(10.40, 11.85, (x, lt, d, t) => {
  const u = lerp(.1, 9.95, eio(seg(lt, 0, d))); const [px, py, dr] = stairPath(u);
  const cam = CAM(lerp(960, px, .35), py - 170, .78);
  layer(x, cam, 1, x => { stairwell(x, t, { lightF: u }); drawChar(x, px, py, .9, MAN, walkP(u * 800, t, { dir: dr, lean: .25, stride: 110, lift: 30, face: { mouth: 'grin', browAng: .9, sweat: 1 }, arm: 1.7 })); });
  return { mblur: [0, 10] };
}, { whip: [0, -1] });
// C8 top floor, sweaty, point proved
cut(11.85, 13.66, (x, lt, d, t) => {
  const cam = CAM(1040, 700, lerp(1.05, 1.18, eout(lt / d)));
  layer(x, cam, .92, x => { x.fillStyle = '#9fc7b8'; x.fillRect(-600, -400, 3200, 1200); x.fillStyle = '#5f9a86'; x.fillRect(-600, 560, 3200, 200); text(x, '11', 420, 440, { size: 280, color: 'rgba(255,255,255,.9)' }); elevator(x, 1300, 760, 300, 440, 0, 3 + Math.sin(t * 2) * .03); });
  layer(x, cam, 1, x => { x.fillStyle = lin(x, 0, 760, 0, 1200, ['#d7d0c0', '#b9b2a2']); x.fillRect(-600, 760, 3200, 600);
    const pant = Math.sin(t * 16); const pt = seg(lt, .8, 1.1);
    drawChar(x, 860, 1010, 1.0, MAN, { dir: .2, bob: pant * 5 + 18 * (1 - pt), lean: lerp(.45, 0, pt), crouch: 20 * (1 - pt), head: [lerp(.2, -.05, pt), 0], feet: [[-50, 0], [50, 0]], hands: [[lerp(-20, -40, pt), lerp(150, 110, pt)], [lerp(40, 190, pt), lerp(150, -40, pt)]], face: { mouth: pt > .5 ? 'grin' : 'o', open: .5 + .4 * pant, sweat: 1, browAng: pt > .5 ? -.3 : .4, eyes: pt > .5 ? 'happy' : undefined } });
    if (lt < .9) for (let i = 0; i < 4; i++) { const k = ((t * 2 + i / 4) % 1); x.save(); x.globalAlpha = 1 - k; ell(x, 1000 + k * 120, 600 - k * 60 + i * 10, 18 + k * 20, 12 + k * 14, '#ffffff'); x.restore(); }
  });
  return {};
}, { whip: [0, -1] });
// C9 office: engineers present motor
cut(13.66, 16.19, (x, lt, d, t) => {
  const k = eio(lt / d), cam = CAM(lerp(1180, 880, k), 560, lerp(1.25, 1.12, k));
  layer(x, cam, .9, x => office(x, t), { blur: 2 });
  layer(x, cam, 1, x => {
    drawChar(x, 800, 1000, 1.0, OWNER, standP(t, { dir: .4, face: { mouth: 'o', open: .3, look: [1, 0], brow: .6 } }));
    bigDesk(x, 790);
    // easel + blueprint
    x.strokeStyle = '#6a4a20'; x.lineWidth = 14; x.beginPath(); x.moveTo(1260, 360); x.lineTo(1150, 1040); x.moveTo(1260, 360); x.lineTo(1370, 1040); x.stroke(); const un = eout(seg(lt, .1, .7)); blueprint(x, 1260, 540, 520, 340, un);
    drawChar(x, 1620, 1040, 1.0, ENG, standP(t, { dir: -.5, face: { mouth: 'smile', open: .4 + .3 * Math.sin(t * 9) }, hands: [[-80 + Math.sin(t * 3) * 20, -60], [14, 116]], hold: [P.pointer, null] }));
    drawChar(x, 420, 1040, 1.0, ENG2, standP(t, { dir: .5, seed: 3, face: { mouth: 'smile' }, hands: [[30, 60], [-14, 116]], hold: [P.clip, null] }));
  });
  return {};
}, { whip: [-1, 0] });
// C10 invoice slam + owner reaction
cut(16.19, 17.0, (x, lt, d, t) => {
  const sl = seg(lt, .05, .22), cam = CAM(960, 540, 1.05); const sh = lt > .22 && lt < .4 ? shake(t, 14, 5) : [0, 0]; cam.x += sh[0]; cam.y += sh[1];
  layer(x, cam, 1, x => { wood(x, -400, -400, 2800, 1900, '#8a4a22', { seed: 9 }); for (let i = 0; i < 14; i++) { x.strokeStyle = 'rgba(40,16,4,.25)'; x.lineWidth = 3; x.beginPath(); x.moveTo(-400, i * 90); x.bezierCurveTo(400, i * 90 + 20, 1200, i * 90 - 20, 2400, i * 90 + 10); x.stroke(); }
    invoice(x, 960, 560, lerp(1.6, 1.0, ein(sl)), lerp(-.25, -.04, sl)); if (lt > .22) dustPuff(x, 960, 900, seg(lt, .22, .7), 1.4, 3);
    if (lt < .45) hand(x, lerp(1500, 1180, ein(sl)), lerp(1300, 820, ein(sl)), 2.2, -.3); });
  return { flash: lt > .22 && lt < .3 ? .35 : 0 };
}, { whip: [0, 1] });
cut(17.0, 17.95, (x, lt, d, t) => {
  const cam = CAM(800, 640, lerp(1.9, 2.05, lt / d)); const pop = eoutb(seg(lt, .05, .3));
  layer(x, cam, .9, x => office(x, t), { blur: 6 });
  layer(x, cam, 1, x => { drawChar(x, 800, 1000, 1.0, { ...OWNER, hatTilt: 0 }, standP(t, { face: { eyes: 'ring', eyeScale: 1 + .4 * pop, mouth: 'o', open: pop, brow: 1.2 * pop }, head: [0, -30 * pop] })); bigDesk(x, 790); });
  return {};
}, { ui: (x, lt) => pill(x, '$500,000', 1450, 300, seg(lt, .05, .35), { size: 70, color: '#1d7a34', icon: '$', iconBg: '#2f9a4a' }) });
// C11 eight months of drilling
cut(17.95, 19.89, (x, lt, d, t) => {
  const sh = shake(t * 3, 7, 8); const cam = CAM(960 + sh[0], 540 + sh[1], 1.05);
  const pages = 7, pk = lt / d * pages, pg = Math.floor(pk), fl = pk - pg;
  layer(x, cam, .9, x => { x.fillStyle = lin(x, 0, -300, 0, 900, ['#c8c2b4', '#a8a294']); x.fillRect(-500, -400, 2900, 1400); for (let i = 0; i < 40; i++) { const r = rng(i); x.fillStyle = 'rgba(80,70,60,.15)'; ell(x, r() * 1920, r() * 800, 20 + r() * 40, 8 + r() * 10); x.fill(); } calendar(x, 480, 400, 1.15, pg, fl < .5 ? fl * 2 : 0); });
  layer(x, cam, 1, x => { x.fillStyle = lin(x, 0, 820, 0, 1200, ['#8a7a66', '#6a5a48']); x.fillRect(-500, 820, 2900, 600);
    // hole + debris
    ell(x, 1260, 1010, 190, 40, '#2a2018');
    const jit = Math.sin(t * 90) * 6;
    drawChar(x, 1260, 980 + jit * .3, 1.0, ENG2, { dir: 0, bob: jit, feet: [[-60, 0], [60, 0]], hands: [[30, 150 + jit], [-30, 150 + jit]], face: { mouth: 'teeth', eyeOpen: .5, brow: .3, browAng: .6 } });
    x.save(); x.translate(1260, 770 + jit); x.fillStyle = '#4a4a52'; x.fillRect(-20, 0, 40, 220); x.fillStyle = '#e05a1a'; x.fillRect(-70, -10, 140, 30); x.fillStyle = '#c8ccd4'; x.fillRect(-7, 220, 14, 50); x.restore();
    const r = rng(77); for (let i = 0; i < 26; i++) { const ph = (t * 1.6 + r()) % 1; ell(x, 1260 + (r() - .5) * 500 * ph, 1000 - Math.sin(ph * Math.PI) * 260 * r(), 6 + r() * 8, 6 + r() * 8, '#7a6a56'); }
    dustPuff(x, 1260, 980, (t * 1.3) % 1, 1.6, 4); dustPuff(x, 1200, 990, (t * 1.3 + .5) % 1, 1.3, 7);
  });
  return {};
}, { ui: (x, lt) => pill(x, '8 MONTHS', 1450, 220, seg(lt, .3, .6), { size: 62, icon: '⏱', iconBg: '#e08a1a' }) });
// C12 janitor walks in with mirror
cut(19.89, 22.24, (x, lt, d, t) => {
  const px = lerp(-150, 1150, eio(seg(lt, 0, d))); const cam = CAM(lerp(350, 1050, eio(seg(lt, 0, d))), 590, 1.3);
  lobby(x, t, cam, { floorL: 9, floorR: 9 }, x => {
    drawChar(x, 1500, 880, lobbyS(880) * 1.15, LADY, standP(t, { dir: -.4, face: { mouth: 'o', eyes: 'ring', look: [-1, 0] } }));
    drawChar(x, 1720, 885, lobbyS(885) * 1.15, BIZ, standP(t, { dir: -.4, seed: 2, face: { mouth: 'flat', look: [-1, 0], brow: .5 } }));
    drawChar(x, px, 1010, 1.0, JAN, walkP(px * 1.25, t, { dir: 1, face: { mouth: 'smirk', lid: .45 }, hands: [[95, 40], [125, 30]], hold: [null, null] }));
    x.save(); x.translate(px + 215, 1010 - 40 + Math.abs(Math.cos(px * 1.25 / 90 * Math.PI)) * -8); mirrorProp(x, 210, 300, t); x.restore();
  });
  return {};
}, { whip: [1, 0] });
// C13 screwdriver close-up
cut(22.24, 23.30, (x, lt, d, t) => {
  const cam = CAM(700, 700, lerp(1.7, 1.9, lt / d), .04);
  layer(x, cam, 1, x => { wood(x, -400, -300, 2800, 1700, '#7a4420', { seed: 6 }); x.strokeStyle = 'rgba(232,196,108,.6)'; x.lineWidth = 8; x.strokeRect(-200, 120, 900, 900);
    x.save(); x.translate(1100, 360); mirrorFrame(x, 600, 500, 1200, 1000, (x, cx, cy) => glow(x, cx - 200, cy - 200, 700, 'rgba(255,255,255,.5)', .5)); x.restore();
    const a = t * 14; x.save(); x.translate(560, 820); ell(x, 0, 0, 24, 24, '#c8ccd4'); x.rotate(a); x.fillStyle = '#6a6a76'; x.fillRect(-20, -4, 40, 8); x.restore();
    x.save(); x.translate(560, 820); x.rotate(-2.3); x.fillStyle = '#c8ccd4'; x.fillRect(-6, 20, 12, 140); x.fillStyle = lin(x, -30, 0, 30, 0, ['#e05a1a', '#ffcf3a', '#e05a1a']); x.beginPath(); x.roundRect(-34, 150, 68, 190, 26); x.fill(); x.strokeStyle = 'rgba(0,0,0,.25)'; x.lineWidth = 4; for (let i = 0; i < 4; i++) { const ox = ((i * 17 + a * 10) % 68) - 34; x.beginPath(); x.moveTo(ox, 160); x.lineTo(ox, 330); x.stroke(); } x.restore();
    { const hx = 560 + .746 * 250, hy = 820 - .666 * 250; x.strokeStyle = INK; x.lineWidth = 22; x.lineCap = 'round'; x.beginPath(); x.moveTo(hx, hy); x.lineTo(hx + 500, hy + 520); x.stroke(); x.fillStyle = rad(x, hx, hy, 0, 56, ['#ffffff', '#f1ede6', '#cfc8bd'], -12, -14); x.beginPath(); x.arc(hx, hy, 56, 0, 7); x.fill(); x.fillStyle = '#e9e4dc'; x.beginPath(); x.arc(hx - 40, hy - 26, 22, 0, 7); x.fill(); }
    if (lt > .6) sparkle(x, 600, 790, 50 * Math.sin(seg(lt, .6, 1) * Math.PI), 1);
  });
  return {};
}, { whip: [0, 1] });
// C14 mirror on the wall (interior wide)
cut(23.30, 24.35, (x, lt, d, t) => {
  const cam = CAM(960, 560, lerp(1.05, 1.15, lt / d)); const back = eout(seg(lt, 0, .6));
  layer(x, cam, 1, x => { carInterior(x, t, { mirror: (x, cx, cy) => { drawChar(x, cx - 110, cy + 400, .86 - back * .06, JAN, standP(t, { dir: 0, face: { mouth: 'smirk', lid: .45 }, hands: [[-40, 20 + back * 80], [40, 20 + back * 80]] })); } });
    drawChar(x, 1260, 1060 + back * 30, 1.05 + back * .1, JAN, standP(t, { back: true, dir: 0, hands: [[-40, 20 + back * 80], [40, 20 + back * 80]] })); });
  return {};
}, { whip: [-1, 0] });
// C15 back to mopping
cut(24.35, 26.14, (x, lt, d, t) => {
  const cam = CAM(lerp(820, 900, lt / d), 600, lerp(1.25, 1.35, lt / d));
  lobby(x, t, cam, { openL: eio(seg(lt, .2, .8)) * (1 - eio(seg(lt, 1.4, 1.75))), floorL: 1 }, x => {
    const ex = lerp(860, 700, eio(seg(lt, .3, 1.3))); drawChar(x, ex, lerp(880, 770, eio(seg(lt, .3, 1.3))), lobbyS(lerp(880, 770, eio(seg(lt, .3, 1.3)))) * 1.15, LADY, walkP(ex * 3, t, { dir: -1, face: { mouth: 'smile' } }));
    const sw = Math.sin(t * 5); x.save(); x.globalAlpha = .35; x.fillStyle = 'rgba(200,230,255,.8)'; ell(x, 1000, 1030, 260, 40); x.fill(); x.restore();
    bucket(x, 1300, 1030, 1.0);
    drawChar(x, 980 + sw * 10, 1010, 1.0, JAN, standP(t, { dir: .3, lean: .08, face: { mouth: 'whistle', lid: .45 }, hands: [[60 + sw * 50, 60], [100 + sw * 60, 140]], hold: [null, P.mopH(330)] }));
    notes(x, 1080, 520, t);
  });
  return {};
}, { whip: [1, 0] });
// C16 jar: next week, half
cut(26.14, 28.75, (x, lt, d, t) => {
  const cam = CAM(900, 540, lerp(1.1, 1.22, lt / d)); const fill = lerp(1, .5, eio(seg(lt, .7, 1.7)));
  layer(x, cam, .9, x => deskClose(x, t), { blur: 6 });
  layer(x, cam, 1, x => { drawChar(x, 1450, 1080, 1.1, OWNER, standP(t, { dir: -.5, lean: -.15, face: { mouth: 'o', open: .2, brow: .8, look: [-1, .5] } })); deskTop(x, 900); jar(x, 820, 905, 1.25, fill, t); bell(x, 1180, 905, 1.0); });
  return {};
}, { ui: (x, lt) => { pill(x, 'NEXT WEEK', 400, 150, seg(lt, .1, .35), { size: 46, icon: '📅', iconBg: '#3a7ad8' }); pill(x, '−50%', 1520, 300, seg(lt, 1.3, 1.6), { size: 80, color: '#c42020', icon: '↓', iconBg: '#c42020' }); } });
// C17 jar: almost zero
cut(28.75, 30.97, (x, lt, d, t) => {
  const cam = CAM(lerp(900, 980, lt / d), 520, lerp(1.25, 1.45, eio(lt / d))); const fill = lerp(.5, .03, eio(seg(lt, .2, 1.0)));
  layer(x, cam, .9, x => deskClose(x, t), { blur: 7 });
  layer(x, cam, 1, x => { deskTop(x, 900); jar(x, 820, 905, 1.25, fill, t); const lean = eio(seg(lt, .9, 1.4)); drawChar(x, lerp(1350, 1180, lean), 1150, 1.3, OWNER, standP(t, { dir: -.6, lean: -.3 * lean, face: { eyes: 'ring', mouth: 'o', open: .5, look: [-1, .6] } })); if (lt > 1.2) { const k = seg(lt, 1.2, 2.0); card(x, 830 + Math.sin(k * 9) * 40, lerp(120, 840, ein(k)), Math.sin(k * 7) * .8, .7, 'nice mirror :)', '#ffe9a8'); } });
  return {};
}, { ui: (x, lt) => pill(x, '0', 400, 220, seg(lt, .9, 1.2), { size: 110, color: '#1d7a34' }) });
// C18 cutaway: not one second faster
cut(30.97, 33.95, (x, lt, d, t) => {
  const cam = CAM(960, 190, .55); const carY = 1000 - lerp(0, 5.2 * 160, lt / d) - 20;
  layer(x, cam, 1, x => cutaway(x, t, carY, { people: (x, f, gy) => { if (f % 3 === 1) drawChar(x, 1300, gy, .3, [LADY, BIZ, KID, RECEP][f % 4], standP(t, { seed: f, face: { mouth: 'flat' } })); if (f % 4 === 2) drawChar(x, 620, gy, .3, [RECEP, KID, LADY][f % 3], standP(t, { seed: f + 3, dir: .5 })); }, carPeople: (x, cy) => drawChar(x, 960, cy - 14, .27, BIZ, standP(t, { face: { mouth: 'flat' } })) }));
  return {};
}, { whip: [0, -1], ui: (x, lt) => { const sw = (k, lab, X) => { if (k <= 0) return; const s = eoutb(k); x.save(); x.translate(X, 520); x.scale(s, s); x.shadowColor = 'rgba(0,0,0,.4)'; x.shadowBlur = 20; ell(x, 0, 0, 150, 150, '#fff'); x.shadowColor = 'transparent'; x.lineWidth = 14; x.strokeStyle = INK; x.stroke(); x.fillStyle = INK; x.fillRect(-20, -190, 40, 36); text(x, '0:48', 0, 10, { size: 74, color: INK }); text(x, lab, 0, 220, { size: 50, color: '#fff', stroke: 12 }); x.restore(); }; sw(seg(lt, .3, .6), 'BEFORE', 330); sw(seg(lt, .9, 1.2), 'AFTER', 1590); if (lt > 1.7) { const k = eoutb(seg(lt, 1.7, 2.0)); x.save(); x.translate(960, 130); x.rotate(-.05); x.scale(k, k); pill(x, 'SAME SPEED', 0, 0, 1, { size: 64, bg: '#ffde4a' }); x.restore(); } } });
// C19 waiting alone (no mirror, grey)
cut(33.95, 36.70, (x, lt, d, t) => {
  const cam = CAM(960, 560, lerp(1.0, 1.22, eio(lt / d)));
  layer(x, cam, 1, x => { carInterior(x, t, {}); const tap = Math.max(0, Math.sin(t * 6)); const p = standP(t, { face: { mouth: 'flat', eyeOpen: .6, lid: .35, look: [0, -1], brow: -.2 }, head: [0, 4] }); p.feet = [[-34, 0], [34, -tap * 16]]; drawChar(x, 960, 1040, 1.15, BIZ, p); });
  return { sat: .45, bri: .92, vig: .55 };
}, { whip: [0, 1] });
// C20 nothing to do
cut(36.70, 39.07, (x, lt, d, t) => {
  const cam = CAM(960, 600, lerp(1.08, .95, eio(lt / d)), lerp(0, -.02, lt / d));
  layer(x, cam, 1, x => { carInterior(x, t, {}); const lk = Math.floor(lt / .55) % 4; const look = [[-1, 0], [1, 0], [0, -1], [0, .6]][lk]; const tw = Math.sin(t * 10) * 10; drawChar(x, 960, 1010, 1.0, BIZ, standP(t, { face: { mouth: lk === 3 ? 'wavy' : 'flat', look, eyeOpen: .75, brow: lk === 2 ? .6 : 0 }, head: [look[0] * .1, look[1] * -8], hands: [[-30 + tw, 70], [30 - tw, 70]] })); });
  return { sat: .45, bri: .9, vig: .6 };
}, { ui: (x, lt) => { const k = seg(lt, .4, .7); if (k > 0) { x.save(); x.globalAlpha = k; for (let i = 0; i < 3; i++) ell(x, 1150 + i * 26, 300 - i * 30, 10 + i * 6, 10 + i * 6, '#fff'); x.fillStyle = '#fff'; rr(x, 1180, 120, 260, 120, 60); x.fill(); text(x, '. . .', 1310, 175, { size: 70, color: INK }); x.restore(); } } });
// C21 brain locks onto the clock
cut(39.07, 39.90, (x, lt, d, t) => {
  const cam = CAM(960, 650, lerp(2.4, 2.7, lt / d));
  layer(x, cam, 1, x => { carInterior(x, t, {}); drawChar(x, 960, 1010, 1.0, BIZ, standP(t, { noBlink: true, face: { mouth: 'flat', look: [0, -1], eyeScale: 1.15, brow: .3 } })); });
  return { sat: .45, bri: .9, vig: .6 };
});
cut(39.90, 40.97, (x, lt, d, t) => {
  const cam = CAM(960, 260, lerp(2.0, 2.4, eio(lt / d)));
  layer(x, cam, 1, x => carDoors(x, t, { floor: 3 + lt * .2 }));
  return { sat: .5, bri: .95, vig: .6 };
}, { ui: (x, lt) => { const k = eoutb(seg(lt, .0, .3)); const s = lerp(2.2, 1, k); x.save(); x.translate(960, 560); x.scale(s, s); x.rotate((1 - k) * 1.2); x.strokeStyle = '#ff3b30'; x.lineWidth = 10; x.beginPath(); x.arc(0, 0, 230, 0, 7); x.stroke(); for (let i = 0; i < 4; i++) { x.save(); x.rotate(i * Math.PI / 2); x.beginPath(); x.moveTo(0, -270); x.lineTo(0, -190); x.stroke(); x.restore(); } x.restore(); if (lt > .35) pill(x, 'LOCKED ON', 960, 900, seg(lt, .35, .55), { size: 54, color: '#fff', bg: '#ff3b30', ring: '#7a0f0f' }); } });
// C22 every second drags
cut(40.97, 42.68, (x, lt, d, t) => {
  const cam = CAM(960, 540, lerp(1.0, 1.12, lt / d), Math.sin(t * 1.5) * .02);
  layer(x, cam, 1, x => { x.fillStyle = rad(x, 960, 540, 0, 1200, ['#6a5a4a', '#2a2018']); x.fillRect(-200, -200, 2400, 1500); const sec = 12 + ein(seg(lt, 0, d)) * 1 + Math.sin(lt * 4) * .03; x.save(); x.translate(820, 520); x.scale(1 + Math.sin(t * 2) * .02, 1 - Math.sin(t * 2) * .02); clockFace(x, 0, 0, 380, sec, { hr: 10, min: 47 }); x.restore();
    const melt = seg(lt, .3, 1.5); drawChar(x, 1560, 1250, 1.4, BIZ, standP(t, { noBlink: true, lean: .1 * melt, face: { mouth: 'wavy', eyeOpen: lerp(.8, .25, melt), sweat: melt, brow: -.4 * melt, browAng: -.8 * melt }, head: [.15 * melt, 20 * melt] })); });
  return { sat: .5, bri: .9, vig: .65 };
}, { ui: (x, lt) => { const k = seg(lt, .2, .5); if (k > 0) { x.save(); x.globalAlpha = k; text(x, '1 s', 820, 130, { size: 80, color: '#fff', stroke: 14 }); text(x, '= forever', 820, 210, { size: 46, color: '#ffde4a', stroke: 10 }); x.restore(); } } });
// C23 give it something to look at (mirror, warm)
cut(42.68, 44.11, (x, lt, d, t) => {
  const cam = CAM(960, 560, lerp(1.08, 1.2, eio(lt / d))); const turn = eio(seg(lt, .15, .6));
  layer(x, cam, 1, x => { carInterior(x, t, { mirror: (x, cx, cy) => { drawChar(x, cx - 120, cy + 400, .85, BIZ, standP(t, { noBlink: true, face: { mouth: turn > .5 ? 'grin' : 'flat', eyes: turn > .6 ? 'ring' : undefined, eyeScale: 1.1, brow: turn * .8, blush: turn } })); if (turn > .7) { sparkle(x, cx - 80, cy - 40, 30 * Math.abs(Math.sin(t * 5)), 1); sparkle(x, cx + 60, cy - 90, 22 * Math.abs(Math.sin(t * 4 + 1)), 1); } } });
    drawChar(x, 1250, 1060, 1.12, BIZ, turn > .5 ? standP(t, { back: true }) : standP(t, { face: { mouth: 'flat', look: [-1, -.4] }, head: [-.05, 0] })); });
  return { sat: 1.15 };
}, { whip: [1, 0] });
// C24 the clock disappears
cut(44.11, 44.95, (x, lt, d, t) => {
  const cam = CAM(960, 260, 2.0); const k = seg(lt, .12, .45);
  layer(x, cam, 1, x => { carDoors(x, t, { floor: 4, dialA: 1 - eout(k) }); });
  layer(x, cam, 1, x => { if (k > 0) { const r = rng(4); for (let i = 0; i < 22; i++) { const a = r() * 6.28, dd = eout(k) * (120 + r() * 220); sparkle(x, 960 + Math.cos(a) * dd, 200 + Math.sin(a) * dd * .6, 16 * (1 - k) + 4, 1 - k); } dustPuff(x, 960, 210, k, 1.2, 9); } else { x.save(); x.translate(960, 225); x.scale(1 + Math.sin(lt * 40) * .03, 1); x.translate(-960, -225); x.restore(); } });
  return {};
});
cut(44.95, 45.92, (x, lt, d, t) => {
  const cam = CAM(1000, 520, lerp(1.25, 1.35, lt / d));
  layer(x, cam, 1, x => { carInterior(x, t, { mirror: (x, cx, cy) => { drawChar(x, cx - 120, cy + 400, .85, BIZ, standP(t, { face: { mouth: 'grin', eyes: 'happy', blush: 1 }, hands: [[-10, -10 + Math.sin(t * 8) * 6], [14, 116]] })); } }); drawChar(x, 1250, 1060, 1.12, BIZ, standP(t, { back: true, hands: [[10, -10 + Math.sin(t * 8) * 6], [-14, 116]] })); });
  return {};
});
// C25 everyone turns to the mirror
cut(45.92, 48.56, (x, lt, d, t) => {
  const cam = CAM(lerp(900, 1020, lt / d), 560, 1.1);
  const G = [[700, LADY, .3], [900, KID, .8], [1100, RECEP, 1.3], [1290, BIZ, 1.8]];
  layer(x, cam, 1, x => { carInterior(x, t, { mirror: (x, cx, cy) => { G.forEach(([px, ch, tt], i) => { const on = lt > tt + .2; drawChar(x, cx + (px - 960) * .62, cy + 330 - (i % 2) * 6, .68 * (ch === KID ? .85 : 1), ch, standP(t, { seed: i, face: on ? { mouth: ['smile', 'grin', 'smirk', 'teeth'][i], eyes: i === 1 ? 'happy' : undefined, blush: .7, brow: .5 } : { mouth: 'flat', eyeOpen: .6 } })); }); } });
    G.forEach(([px, ch, tt], i) => { const on = lt > tt; drawChar(x, px, 1070 + (i % 2) * 15, 1.05 * (ch === KID ? .82 : 1), ch, on ? standP(t, { back: true, seed: i }) : standP(t, { seed: i, face: { mouth: 'flat', eyeOpen: .6, lid: .3 } })); if (on && lt < tt + .3) tapMarks(x, px, 520, (lt - tt) / .3); }); });
  return {};
}, { whip: [-1, 0] });
// C26 mirror POV: their own faces
cut(48.56, 50.20, (x, lt, d, t) => {
  const cam = CAM(960, 560, lerp(1.0, 1.08, lt / d));
  layer(x, cam, .9, x => carDoors(x, t, { floor: 7 }), { blur: 5 });
  layer(x, cam, 1, x => {
    drawChar(x, 420, 1500, 2.0, LADY, standP(t, { dir: .1, face: { mouth: 'smile', open: .4, blush: 1, look: [.2, 0] }, hands: [[-100, -175 + Math.sin(t * 6) * 10], [14, 116]] }));
    drawChar(x, 960, 1560, 2.3, KID, standP(t, { face: { mouth: 'grin', open: .7, eyes: 'ring', eyeScale: 1.1 }, head: [Math.sin(t * 6) * .1, 0], hands: [[-60, -170], [60, -170]] }));
    drawChar(x, 1500, 1500, 2.0, BIZ, standP(t, { dir: -.1, face: { mouth: 'teeth', brow: .6, look: [-.2, 0] }, hands: [[-40, 20], [14, 116]] }));
    sparkle(x, 1370, 1060, 40 * Math.abs(Math.sin(t * 6)), 1);
  });
  return { ui: (x) => { x.save(); x.strokeStyle = lin(x, 0, 0, W, H, ['#fbe7a6', '#b07a28', '#fbe7a6', '#8a5f1c']); x.lineWidth = 60; x.beginPath(); x.roundRect(10, 10, W - 20, H - 20, 50); x.stroke(); x.globalCompositeOperation = 'lighter'; x.fillStyle = lin(x, 0, 0, W, H, ['rgba(255,255,255,0)', 'rgba(255,255,255,.12)', 'rgba(255,255,255,0)', 'rgba(255,255,255,.06)']); x.fillRect(40, 40, W - 80, H - 80); x.restore(); } };
}, { whip: [0, 1] });
// C27 owner keeps his half a million
cut(50.20, 52.43, (x, lt, d, t) => {
  const cam = CAM(900, 560, lerp(1.2, 1.35, eio(lt / d)));
  layer(x, cam, .9, x => office(x, t), { blur: 3 });
  layer(x, cam, 1, x => { drawChar(x, 760, 1000, 1.0, OWNER, standP(t, { dir: .2, lean: .06 + Math.sin(t * 5) * .03, face: { mouth: 'grin', eyes: 'happy', blush: 1 }, hands: [[40, 30], [-40, 30]], head: [Math.sin(t * 5) * .06, 0] })); moneyBag(x, 770, 735, .62, t); bigDesk(x, 790); [[1080, 790, .75], [1240, 790, .85], [1400, 790, .75], [1160, 650, .7], [1320, 655, .72]].forEach(([bx, by, s], i) => moneyBag(x, bx, by, s, t));
    const r = rng(6); for (let i = 0; i < 14; i++) { const ph = (lt * .9 + r()) % 1; coin(x, 1240 + (r() - .5) * 900 * ph, 640 - Math.sin(ph * Math.PI) * 420 + ph * 200, 26, t * 8 + i); } sparkle(x, 1180, 520, 40 * Math.abs(Math.sin(t * 5)), 1); });
  return {};
}, { whip: [-1, 0], ui: (x, lt) => pill(x, '$500,000 SAVED', 1400, 190, seg(lt, .4, .7), { size: 54, color: '#1d7a34', icon: '$', iconBg: '#2f9a4a' }) });
// C28 the janitor got a raise
cut(52.43, 54.20, (x, lt, d, t) => {
  const cam = CAM(960, 580, lerp(1.3, 1.42, lt / d)); const up = eoutb(seg(lt, .3, .7));
  lobby(x, t, cam, { floorL: 1, floorR: 1 }, x => {
    drawChar(x, 640, 1010, 1.0, OWNER, standP(t, { dir: .4, face: { mouth: 'grin', eyes: 'happy' }, hands: [[40 + Math.sin(t * 18) * 20, 40], [-40 - Math.sin(t * 18) * 20 + 80, 40]] }));
    drawChar(x, 1180, 1010, 1.0, JAN, standP(t, { dir: -.2, face: { mouth: up > .5 ? 'grin' : 'smirk', lid: up > .5 ? 0 : .45, eyes: up > .5 ? 'happy' : undefined, blush: up }, hands: [[lerp(20, -70, up), lerp(110, -150, up)], [-14, 116]], hold: [up > .3 ? P.mopUp(380) : P.mopH(380, true), null] }));
    if (up > .3) for (let i = 0; i < 6; i++) sparkle(x, 1240 + Math.cos(i + t * 2) * 140, 420 + Math.sin(i * 2 + t * 2) * 160, 26 * Math.abs(Math.sin(t * 6 + i)), 1);
  });
  return { flash: lt > .5 && lt < .6 ? .3 : 0 };
}, { whip: [1, 0], ui: (x, lt) => pill(x, 'PAY RAISE', 1450, 200, seg(lt, .5, .8), { size: 58, color: '#1d7a34', icon: '↑', iconBg: '#2f9a4a' }) });
// C29 the man who took the stairs?
cut(54.20, 56.23, (x, lt, d, t) => {
  const cam = CAM(lerp(1700, 1760, lt / d), 600, lerp(1.6, 1.8, eio(lt / d)));
  lobby(x, t, cam, {}, x => {
    x.fillStyle = '#2a1a0e'; x.fillRect(1780, 470, 230, 300); x.fillStyle = '#c9d6cc'; x.fillRect(1790, 480, 210, 290); x.fillStyle = '#1e7a3a'; rr(x, 1810, 410, 170, 50, 8); x.fill(); text(x, 'STAIRS', 1895, 437, { size: 32, color: '#fff' });
    const pk = eout(seg(lt, .1, .5)); x.save(); x.beginPath(); x.rect(1790, 300, 230, 470); x.clip(); drawChar(x, lerp(2000, 1900, pk), 790, .66, MAN, standP(t, { dir: -.5, face: { mouth: 'flat', sweat: 1, look: [-1, 0], brow: .3 }, head: [-.15, 0] })); x.restore();
    x.save(); x.translate(1790, 480); x.scale(.3, 1); x.fillStyle = lin(x, 0, 0, 210, 0, ['#8a3a22', '#b0583a']); x.fillRect(0, 0, 210, 290); x.restore();
  });
  return {};
}, { whip: [1, 0], ui: (x, lt) => { const k = eoutb(seg(lt, .7, 1.0)); if (k > 0) { x.save(); x.translate(640, 330); x.scale(k, k); x.rotate(Math.sin(lt * 6) * .08); text(x, '?', 0, 0, { size: 260, color: '#ffde4a', stroke: 26 }); x.restore(); } } });
// C30 he rides the elevator every day now
cut(56.23, 58.63, (x, lt, d, t) => {
  const op = eio(seg(lt, .05, .5)) * (1 - eio(seg(lt, 1.9, 2.35))); const px = lerp(1500, 1220, eio(seg(lt, .3, 1.5))), py = lerp(1010, 800, eio(seg(lt, .9, 1.6)));
  const cam = CAM(lerp(1300, 1220, lt / d), 560, 1.35);
  lobby(x, t, cam, { openR: op, floorR: 1, insideR: (x) => { if (lt > 1.4) drawChar(x, 1220, 760, lobbyS(800) * 1.1, MAN, standP(t, { face: { mouth: 'whistle', eyes: 'happy' } })); } }, x => {
    if (lt <= 1.4) drawChar(x, px, py, lobbyS(py) * 1.0 + .05, MAN, walkP(lt * 260, t, { dir: lt < .9 ? -1 : 0.0001, face: { mouth: 'whistle', eyes: 'happy', blush: .5 } }));
    if (lt < .6) glow(x, 1220, 250, 200, 'rgba(255,220,140,.9)', 1 - lt / .6);
  });
  return {};
}, { whip: [-1, 0], ui: (x, lt) => { if (lt < .7) { const k = seg(lt, 0, .3); x.save(); x.globalAlpha = 1 - seg(lt, .4, .7); text(x, 'DING!', 1320, 200, { size: 80 * eoutb(k), color: '#ffde4a', stroke: 14 }); x.restore(); } } });
// C31 just to fix his hair
cut(58.63, 61.48, (x, lt, d, t) => {
  const cam = CAM(1000, 520, lerp(1.2, 1.38, eio(lt / d))); const comb = Math.sin(t * 7) * 30; const wink = lt > 1.25 && lt < 2.1;
  layer(x, cam, 1, x => { carInterior(x, t, { mirror: (x, cx, cy) => { drawChar(x, cx - 120, cy + 410, .88, MAN, standP(t, { noBlink: true, face: { mouth: wink ? 'grin' : 'smile', open: wink ? .3 : 0, blush: .8, wink, eyeOpen: 1 }, hands: [[-40 + comb * .6, -195], [-14, 116]], hold: [P.comb, null] })); if (wink) { sparkle(x, cx + 70, cy - 110, 40 * Math.sin(seg(lt, 1.25, 2.1) * Math.PI), 1); } } });
    drawChar(x, 1250, 1080, 1.15, MAN, standP(t, { back: true, hands: [[-60 - comb, -170], [-14, 116]], hold: [P.comb, null] })); });
  return {};
}, { whip: [1, 0] });

// wink: patch face for C31 (left eye closed) -- done via eyes 'happy' on one side not supported; use lid.
export async function init(TL) {
  return {
    duration: 61.48, cuts: CUTS,
    frame(x, t) {
      let i = CUTS.findIndex(c => t >= c.a && t < c.b); if (i < 0) i = CUTS.length - 1; const c = CUTS[i]; const lt = t - c.a, d = c.b - c.a;
      x.fillStyle = '#000'; x.fillRect(0, 0, W, H);
      const r = c.fn(x, lt, d, t) || {};
      if (c.ui) r.ui = ((u0, u1) => (cx, tt) => { if (u0) u0(cx, tt - c.a); if (u1) u1(cx, lt); })(r.ui, c.ui);
      // whip-in motion blur on the first frames of a cut
      const wk = 1 - seg(lt, 0, .13); if (c.whip && wk > 0 && i > 0 && (c.whip[0] || c.whip[1])) r.whip = [c.whip[0] * 140 * wk, c.whip[1] * 140 * wk];
      return r;
    }
  };
}
