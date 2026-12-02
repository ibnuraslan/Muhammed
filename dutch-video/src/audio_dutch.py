# audio mix for the 1672 water-line film: VO + procedural baroque-style music + sound effects
import json, sys, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
SR = 44100
TK = sys.argv[1] if len(sys.argv) > 1 else '../../toolkit'
TL = json.load(open('tl_dutch.json')); SH = TL['shots']; DUR = TL['duration']; N = int(DUR * SR) + SR
rng = np.random.default_rng(11)
mus = np.zeros(N); amb = np.zeros(N)
def bp(x, a, b, o=2): return sosfilt(butter(o, [a, b], 'band', fs=SR, output='sos'), x)
def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
def add(buf, x, t, g=1.0):
    i = int(t * SR)
    if i >= N or i + len(x) <= 0: return
    if i < 0: x = x[-i:]; i = 0
    x = x[:N - i]; buf[i:i + len(x)] += x * g
def mf(m): return 440 * 2 ** ((m - 69) / 12)
def noise(n): return rng.standard_normal(n)
def fade(x, a=.3, b=.3):
    n = len(x); e = np.ones(n); na, nb = min(n, int(a * SR)), min(n, int(b * SR)); e[:na] = np.linspace(0, 1, na); e[n - nb:] *= np.linspace(1, 0, nb); return x * e
C = [s['start'] for s in SH]; NAMES = [s['shot'].split(':')[0] for s in SH]
def dur(i): return SH[i]['end'] - SH[i]['start']
IDX = {}
for i, n in enumerate(NAMES): IDX.setdefault(n, []).append(i)
def at(name, k=0): return IDX[name][k]
# ---------- moods ----------
def mood(i):
    if i <= 9: return 'tense'
    if 10 <= i <= 19: return 'war'
    if 20 <= i <= 31: return 'calm'
    if 32 <= i <= 55: return 'neutral'
    if 56 <= i <= 72: return 'tense'
    if 73 <= i <= 89: return 'neutral'
    if 90 <= i <= 98: return 'winter'
    if 99 <= i <= 109: return 'war'
    if 110 <= i <= 122: return 'calm'
    return 'hope'
def mood_at(t):
    k = 0
    for i, s in enumerate(SH):
        if t >= s['start']: k = i
    return mood(k)
# ---------- instruments: viol drone, harpsichord pluck, low drum ----------
def viol(m, d, bright=1.0):
    n = int((d + 1.0) * SR); t = np.arange(n) / SR; f = mf(m) * (1 + .004 * np.sin(2 * np.pi * 5.0 * t))
    ph = 2 * np.pi * np.cumsum(f) / SR; y = sum(np.sin(ph * h) * (1 if h % 2 else .6) / h ** 1.2 for h in range(1, 10))
    e = np.minimum(1, t / .8) * np.where(t > d, np.exp(-(t - d) / .4), 1)
    return lp(y * e, 1100 * bright) * .22
def harp(m, d=1.4):
    n = int(d * SR); t = np.arange(n) / SR; f = mf(m)
    y = sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * (2.5 + k * 1.8)) for k, a in enumerate([1, .7, .5, .35, .25, .15], 1))
    return hp(y, 120) * np.minimum(1, t / .001) * .3
def drum(g=1.0, f0=70):
    n = int(.8 * SR); t = np.arange(n) / SR; f = f0 + 60 * np.exp(-t * 25)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 5) + bp(noise(n), 200, 1500) * np.exp(-t * 30) * .35) * g
ROOT = {'tense': 50, 'war': 50, 'calm': 53, 'neutral': 50, 'winter': 47, 'hope': 53}
MIN = [0, 2, 3, 5, 7, 8, 10]; MAJ = [0, 2, 4, 5, 7, 9, 11]
SLOT, BEAT = 4.8, .4
t = 0.0; slot = 0
while t < DUR - 1:
    md = mood_at(t + SLOT / 2); r = ROOT[md]; sc = MAJ if md in ('calm', 'hope') else MIN
    prog = [0, 5, 3, 4] if md in ('calm', 'hope') else [0, 5, 3, 4]
    deg = prog[slot % 4]; root = r + sc[deg % 7]
    add(mus, viol(root - 12, SLOT, .8), t, .7); add(mus, viol(root - 5, SLOT, .7), t, .3)
    chord = [root, root + (4 if md in ('calm', 'hope') and deg in (0, 3) else 3), root + 7]
    if md in ('calm', 'hope', 'neutral'):
        pat = [0, 1, 2, 1, 0, 2, 1, 2, 0, 1, 2, 1] if md != 'neutral' else [0, 2, 1, 2, 0, 2]
        step = BEAT if md != 'neutral' else BEAT * 2
        for k, p in enumerate(pat): add(mus, harp(chord[p] + 12, 1.3), t + k * step, .42 if md == 'hope' else .34)
    if md == 'tense':
        for k in range(6): add(mus, harp(chord[k % 2 * 2] + 12 + (1 if k == 5 else 0), 1.8), t + k * BEAT * 2, .26)
        add(mus, viol(root - 11, SLOT, .5), t, .18)
    if md == 'war':
        for k in range(12):
            if k % 3 == 0 or k == 11: add(mus, drum(1 if k % 6 == 0 else .6), t + k * BEAT, .5)
        for k, p in enumerate([0, 2, 1, 0]): add(mus, harp(chord[p] + 12, 1.6), t + k * BEAT * 3, .25)
    if md == 'winter':
        for k, p in enumerate([2, 1, 0]): add(mus, harp(chord[p] + 24, 3.0), t + .3 + k * BEAT * 3.5, .2)
    t += SLOT; slot += 1
add(mus, viol(41, 10) + viol(48, 10) + viol(53, 10, 1.2) + viol(57, 10), DUR - 11, .55)
# ---------- sfx ----------
D1, D2 = TK + '/sfx/wav/', TK + '/sfx2/wav/'
_c = {}
def smp(name):
    if name not in _c:
        try: a, sr = sf.read(D1 + name + '.wav')
        except Exception: a, sr = sf.read(D2 + name + '.wav')
        if a.ndim > 1: a = a.mean(1)
        _c[name] = a / (np.abs(a).max() + 1e-9)
    return _c[name]
def seg(name, d, off=None, fa=.4, fb=.5):
    a = smp(name); n = int(d * SR)
    if len(a) < n: a = np.tile(a, n // len(a) + 1)
    o = int((off if off is not None else rng.random() * max(0, len(a) / SR - d)) * SR); o = max(0, min(o, len(a) - n))
    return fade(a[o:o + n].copy(), fa, fb)
def one(name, t, g): add(amb, smp(name), t, g)
def digs(d, rate=1.4, hi=2500):
    out = np.zeros(int(d * SR))
    for k in range(int(d * rate)):
        n = int(.18 * SR); tt = np.arange(n) / SR; y = bp(noise(n), 200, hi) * np.exp(-tt * 22) + np.sin(2 * np.pi * 90 * tt) * np.exp(-tt * 30) * .6; i = int((k / rate + .1) * SR)
        if i + n < len(out): out[i:i + n] += y
    return out * .8
def chops(d, rate=1.3):
    out = np.zeros(int(d * SR))
    for k in range(int(d * rate)):
        n = int(.25 * SR); tt = np.arange(n) / SR; y = bp(noise(n), 1500, 7000) * np.exp(-tt * 18) + np.sin(2 * np.pi * 420 * tt) * np.exp(-tt * 25) * .5; i = int((k / rate + .05 + .1 * rng.random()) * SR)
        if i + n < len(out): out[i:i + n] += y
    return out * .7
def bell(d=3.0):
    n = int(d * SR); tt = np.arange(n) / SR; return sum(a * np.sin(2 * np.pi * 330 * r * tt) * np.exp(-tt * (1.0 + r * .6)) for r, a in [(1, 1), (2.76, .5), (5.4, .25)]) * .4
def water(d, g=1.0): return fade(lp(hp(noise(int(d * SR)), 300), 2400) * .25 * g, .6, .6)
def crackle(d): x = np.zeros(int(d * SR)); idx = rng.integers(0, len(x) - 200, int(d * 60)); x[idx] = rng.standard_normal(len(idx)); return fade(bp(x, 800, 6000) * 2 + lp(noise(len(x)), 300) * .2, .4, .4)
def ice_crack(): n = int(.6 * SR); tt = np.arange(n) / SR; return (bp(noise(n), 2000, 9000) * np.exp(-tt * 9) + np.sin(2 * np.pi * (900 - 600 * tt) * tt) * np.exp(-tt * 6) * .6) * .8
GROUPS = {
  'wind': list(range(0, 4)) + [6, 8, 9, 20, 21, 32, 33, 34, 43, 44, 52, 61, 62, 73, 88, 90, 91, 95, 96, 98, 103, 104, 105, 106, 109, 110, 115, 124, 126, 129, 131],
  'water': [3, 6, 25, 32, 33, 34, 36, 37, 38, 39, 40, 43, 46, 49, 50, 54, 56, 62, 71, 114, 122],
  'crowd': [0, 1, 60, 64, 65, 66, 83, 89, 113, 121],
  'march': [9, 13, 19, 76, 83, 100, 102, 106, 113],
  'paper': [4, 10, 92, 93],
  'fire': [0, 1, 60, 69, 86, 99, 100, 102, 107, 128],
  'dig': [1, 59, 68, 77, 116],
  'chop': [94, 95, 97],
}
for k, lst in GROUPS.items():
    for i in lst:
        if i >= len(SH): continue
        d, t0 = dur(i), C[i]
        if k == 'wind': add(amb, seg('wind_' + str(i % 3), d, fa=.6, fb=.6), t0, .22 if mood(i) != 'winter' else .32)
        if k == 'water': add(amb, water(d), t0, .5); add(amb, seg('waves_' + str(i % 2), d, fa=.6, fb=.6), t0, .12)
        if k == 'crowd': add(amb, seg('murmur_' + str(i % 3), d), t0, .32)
        if k == 'march': add(amb, seg('marching_' + str(i % 3), d), t0, .3)
        if k == 'paper': one('paper_' + str(i % 2), t0 + .2, .45); one('pen_0', t0 + .9, .3)
        if k == 'fire': add(amb, crackle(d), t0, .25)
        if k == 'dig': add(amb, digs(d - .3, 1.6), t0, .35)
        if k == 'chop': add(amb, chops(d - .3, 1.6), t0, .35)
# cascades and sluices
for i in (3, 25, 54): add(amb, water(dur(i), 2.2), C[i] + .5, .6)
one('metalclang_0', C[25] + .4, .25); one('metalclang_1', C[54] + .3, .2)
# sea battle: cannon
for k in range(6): one('explosion_' + str(k % 3), C[12] + .2 + k * .55, .35)
add(amb, seg('waves_0', dur(12)), C[12], .35)
# muskets and guns
for k in range(3): one('rifle_' + str(k), C[at('effective')] + .3 + k * 1.1, .45)
one('rifle_3', C[at('trapped')] + 1.0, .35); one('rifle_1', C[at('trapped')] + 2.6, .3)
# splash and stuck guns
add(amb, lp(noise(int(.6 * SR)), 1200) * np.exp(-np.arange(int(.6 * SR)) / SR * 6) * .8, C[37] + 1.5, .7)
one('thud_1', C[38] + .6, .25); one('thud_2', C[38] + 2.2, .2)
# horses / carts
for i in (45, 63, 87, 117): add(amb, digs(dur(i) - .5, 3.2, 900) * .4, C[i], .25)
# William pounds the table
for k in range(3): one('thud_' + str(k), C[at('william_rejects')] + .4 + k * .5, .35)
one('doorbang_1', C[at('gouda_hall')] + .5, .3)
# billets: chalk taps; disease: bell
for k in range(3): one('pen_1', C[at('billets')] + .5 + k * .8, .3)
add(amb, bell(), C[at('lodged', 1)] + .4, .3); add(amb, bell(), C[at('lodged', 1)] + 3.4, .22)
# ice cracking during the thaw
for k in range(5): add(amb, ice_crack(), C[at('thaw')] + .4 + k * .6, .4)
for k in range(3): add(amb, ice_crack(), C[at('no_return')] + .5 + k * 1.2, .35)
# plunder: fire and crowd panic
add(amb, crackle(dur(at('plunder'))) * 2, C[at('plunder')], .35); add(amb, seg('murmur_2', dur(at('plunder'))), C[at('plunder')], .25)
one('cheer_1', C[at('withdraw_1673', 1)] + 1.2, .25)
add(amb, seg('playground_0', dur(at('unesco'))) * .5, C[at('unesco')], .12)
# ---------- VO + mix ----------
vo, _ = sf.read('vo_full.wav'); vo = resample_poly(vo, 147, 80); vo = hp(vo, 70); vo = vo / np.abs(vo).max() * .85
v = np.zeros(N); v[:min(N, len(vo))] = vo[:N]
envv = lp(np.abs(v), 5, 1); duck = 1 - .4 * np.clip(envv / .06, 0, 1)
r = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)
MG, AG = .085, .26
print('VO dB', round(r(v), 1), 'music dB', round(r(mus * MG), 1), 'amb dB', round(r(amb * AG), 1))
Lm = (mus * MG + amb * AG) * duck + v
end = int(DUR * SR); Lm = Lm[:end]; Lm[-int(2.4 * SR):] *= np.linspace(1, 0, int(2.4 * SR))
Lm = np.tanh(Lm / np.abs(Lm).max() * 1.15) * .9
sf.write('mix_dutch.wav', np.stack([Lm, Lm], 1), SR, subtype='PCM_16'); print('mix', round(len(Lm) / SR, 1))
