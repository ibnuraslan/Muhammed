import { W, H, FPS, clamp, seg, eoutb, mkCanvas } from './k.js';
const q = new URLSearchParams(location.search);
const OUT = document.getElementById('c'), ctx = OUT.getContext('2d');
const A = mkCanvas(W, H), ax = A.getContext('2d'), B = mkCanvas(W / 4, H / 4), bx = B.getContext('2d');
let CAPS = [];
function buildCaps(words, script) {
  const toks = script.split(/\s+/).filter(Boolean);
  if (toks.length !== words.length) console.error('caption token mismatch', toks.length, words.length);
  const W2 = words.map((w, i) => ({ ...w, w: toks[i] || w.w }));
  const out = []; let cur = [];
  const flush = () => { if (cur.length) out.push({ txt: cur.map(c => c.w).join(' '), s: cur[0].s, e: cur[cur.length - 1].e }); cur = []; };
  W2.forEach((w) => { const tryTxt = [...cur, w].map(c => c.w).join(' '); if (cur.length && (tryTxt.length > 16 || cur.length >= 2 || /[,.?!]$/.test(cur[cur.length - 1].w))) flush(); cur.push(w); });
  flush();
  out.forEach((c, i) => { c.end = i + 1 < out.length ? Math.min(out[i + 1].s, c.e + .6) : c.e + .8; });
  return out;
}
function drawCaption(t) {
  const c = CAPS.find(c => t >= c.s - .03 && t < c.end); if (!c) return;
  const k = seg(t, c.s - .03, c.s + .12), sc = .75 + .25 * eoutb(k);
  ctx.save(); ctx.translate(W / 2, H * .78); ctx.scale(sc, sc);
  let fs = 92; ctx.font = `900 ${fs}px Mont`; const tw = ctx.measureText(c.txt).width; if (tw > W * .8) { fs *= W * .8 / tw; ctx.font = `900 ${fs}px Mont`; }
  ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round';
  ctx.shadowColor = 'rgba(0,0,0,.55)'; ctx.shadowBlur = 16; ctx.shadowOffsetY = 6;
  ctx.lineWidth = fs * .2; ctx.strokeStyle = '#0b0b0b'; ctx.strokeText(c.txt, 0, 0);
  ctx.shadowColor = 'transparent'; ctx.fillStyle = '#ffffff'; ctx.fillText(c.txt, 0, 0);
  ctx.restore();
}
let SH = null;
window.READY = (async () => {
  for (const [f, wt] of [['mont900.woff2', 900], ['mont800.woff2', 800]]) { const ff = new FontFace('Mont', `url(${f})`, { weight: String(wt) }); await ff.load(); document.fonts.add(ff); }
  const TLD = await (await fetch('../timeline.json')).json();
  const words = await (await fetch('../words.json')).json();
  CAPS = buildCaps(words, TLD.shots.map(s => s.text).join(' '));
  const mod = await import('./' + (q.get('mod') || 'shots') + '.js');
  SH = await mod.init(TLD);
  return { frames: Math.ceil(SH.duration * FPS), duration: SH.duration };
})();
window.renderAt = async (f) => {
  const t = f / FPS; ax.setTransform(1, 0, 0, 1, 0, 0); ax.filter = 'none'; ax.globalAlpha = 1; ax.globalCompositeOperation = 'source-over';
  const r = SH.frame(ax, t) || {};
  // grade + bloom
  ctx.save(); ctx.filter = `saturate(${r.sat ?? 1.12}) contrast(${r.con ?? 1.06}) brightness(${r.bri ?? 1})`;
  const mb = r.whip || r.mblur; if (mb && Math.hypot(mb[0], mb[1]) > 2) { const N = 9; for (let i = 0; i < N; i++) { const k = i / (N - 1) - .5; ctx.globalAlpha = 1 / (i + 1); ctx.drawImage(A, mb[0] * k, mb[1] * k); } ctx.globalAlpha = 1; } else ctx.drawImage(A, 0, 0); ctx.restore();
  bx.filter = 'none'; bx.clearRect(0, 0, W / 4, H / 4); bx.drawImage(A, 0, 0, W / 4, H / 4);
  ctx.save(); ctx.globalCompositeOperation = 'screen'; ctx.globalAlpha = r.bloom ?? .22; ctx.filter = 'blur(10px) brightness(1.1) contrast(1.6)'; ctx.drawImage(B, 0, 0, W, H); ctx.restore();
  // vignette
  const g = ctx.createRadialGradient(W / 2, H / 2, H * .45, W / 2, H / 2, H * 1.05); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, `rgba(10,5,0,${r.vig ?? .42})`); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
  if (r.flash) { ctx.fillStyle = `rgba(255,255,255,${r.flash})`; ctx.fillRect(0, 0, W, H); }
  if (r.ui) { ctx.save(); r.ui(ctx, t); ctx.restore(); }
  if (!q.has('nocap') && !r.nocap) drawCaption(t);
  if (r.fade) { ctx.fillStyle = `rgba(0,0,0,${r.fade})`; ctx.fillRect(0, 0, W, H); }
  return OUT.toDataURL('image/jpeg', .92);
};
