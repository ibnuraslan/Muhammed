import json, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
SR = 44100
TL = json.load(open('../three/tl_berlin.json')); SH = TL['shots']; DUR = TL['duration']; N = int(DUR * SR) + SR
rng = np.random.default_rng(13)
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
C = [s['start'] for s in SH]; NAMES = [s['shot'] for s in SH]
def dur(i): return SH[i]['end'] - SH[i]['start']
def mood(i):
    if i <= 10: return 'sad'
    if i <= 22: return 'tense'
    if i <= 43: return 'neutral'
    if i <= 51: return 'sad'
    if i <= 62: return 'tense'
    if i <= 70: return 'grief'
    if i <= 78: return 'tense'
    if i <= 87: return 'eerie'
    if i <= 102: return 'tender'
    if i <= 110: return 'tense'
    if i <= 112: return 'sad'
    if i <= 114: return 'tense'
    if i <= 125: return 'hope'
    return 'grief'
def mood_at(t):
    k = 0
    for i, s in enumerate(SH):
        if t >= s['start']: k = i
    return mood(k)
# ---------- instruments: string pad, piano, low pulse, bell ----------
def pad(ms, d, bright=1.0):
    n = int((d + 1.5) * SR); t = np.arange(n) / SR; y = np.zeros(n)
    for m in ms:
        for det in (-.004, .004):
            f = mf(m) * (1 + det) * (1 + .002 * np.sin(2 * np.pi * 4.8 * t)); ph = np.cumsum(f) / SR; y += 2 * (ph % 1) - 1
    e = np.minimum(1, t / 1.2) * np.where(t > d, np.exp(-(t - d) / .7), 1)
    return lp(y * e, 1100 * bright, 2) * .08
def piano(m, d=2.5):
    n = int(d * SR); t = np.arange(n) / SR; f = mf(m)
    y = sum(a * np.sin(2 * np.pi * f * k * t * (1 + .0004 * k * k)) * np.exp(-t * (1.6 + k * 1.1)) for k, a in enumerate([1, .45, .25, .12, .06], 1))
    return y * np.minimum(1, t / .003) * .3
def pulse(m, g=1.0):
    n = int(.7 * SR); t = np.arange(n) / SR; return np.sin(2 * np.pi * mf(m) * t) * np.exp(-t * 6) * g * .5
def bell(m, d=3.0):
    n = int(d * SR); t = np.arange(n) / SR; f = mf(m); return sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * (1.2 + r)) for r, a in [(1, 1), (2.76, .45), (5.4, .2)]) * .25
MIN = [0, 2, 3, 5, 7, 8, 10]; MAJ = [0, 2, 4, 5, 7, 9, 11]
ROOT = {'sad': 57, 'tense': 50, 'neutral': 55, 'grief': 53, 'eerie': 45, 'tender': 60, 'hope': 60}
CH = {'sad': [[0, 3, 7], [-4, 0, 3], [-7, -3, 0], [-2, 2, 5]], 'grief': [[0, 3, 7], [-4, 0, 3], [-5, -2, 2], [-7, -4, 0]], 'tense': [[0, 3, 7], [1, 4, 8], [0, 3, 7], [-1, 3, 6]],
      'neutral': [[0, 3, 7], [-2, 2, 5], [-4, 0, 3], [-5, -1, 2]], 'eerie': [[0, 6, 12], [1, 7, 13]], 'tender': [[0, 4, 7], [-3, 0, 4], [-7, -3, 0], [-5, -1, 2]], 'hope': [[0, 4, 7], [5, 9, 12], [-3, 0, 4], [-5, -1, 2]]}
SLOT = 4.4; t = 0.0; slot = 0
while t < DUR - 1:
    md = mood_at(t + SLOT / 2); r = ROOT[md]; ch = CH[md][slot % len(CH[md])]
    add(mus, pad([r - 12 + c for c in ch], SLOT, .7 if md in ('eerie', 'tense') else 1.0), t, .9 if md != 'eerie' else .6)
    sc = MAJ if md in ('tender', 'hope') else MIN
    if md in ('sad', 'grief', 'tender', 'hope'):
        pat = [0, 2, 1, 2] if md in ('sad', 'grief') else [0, 1, 2, 3, 2, 1]
        for k, p in enumerate(pat): add(mus, piano(r + ch[p % 3] + (12 if md in ('tender', 'hope') else 0)), t + k * SLOT / len(pat), .55 if md != 'grief' else .4)
    if md == 'neutral':
        for k in range(2): add(mus, piano(r + ch[(k * 2) % 3]), t + k * SLOT / 2, .35)
    if md == 'tense':
        for k in range(8): add(mus, pulse(r - 12, 1 if k % 4 == 0 else .55), t + k * SLOT / 8, .7)
    if md == 'eerie':
        add(mus, bell(r + 24 + (slot % 2), 3.5), t + .5, .18)
    if md == 'tender' and slot % 2 == 0: add(mus, bell(r + 24, 3), t + .2, .15)
    t += SLOT; slot += 1
add(mus, pad([53 - 12, 53 - 5, 53, 56], 8), DUR - 9.5, .8); add(mus, piano(53), DUR - 7, .5); add(mus, piano(48), DUR - 5, .4)
# ---------- sfx ----------
D1, D2 = '/home/user/Muhammed/toolkit/sfx/wav/', '/home/user/Muhammed/toolkit/sfx2/wav/'
_c = {}
def smp(name):
    if name not in _c:
        try: a, sr = sf.read(D2 + name + '.wav')
        except Exception: a, sr = sf.read(D1 + name + '.wav')
        if a.ndim > 1: a = a.mean(1)
        _c[name] = a / (np.abs(a).max() + 1e-9)
    return _c[name]
def seg(name, d, off=None, fa=.4, fb=.5):
    a = smp(name); n = int(d * SR)
    if len(a) < n: a = np.tile(a, n // len(a) + 1)
    o = int((off if off is not None else rng.random() * max(0, len(a) / SR - d)) * SR); o = max(0, min(o, len(a) - n))
    return fade(a[o:o + n].copy(), fa, fb)
def one(name, t, g): add(amb, smp(name), t, g)
def engine(d, f0=38, rough=1.0):
    n = int(d * SR); tt = np.arange(n) / SR; f = f0 * (1 + .04 * np.sin(2 * np.pi * .7 * tt)); ph = 2 * np.pi * np.cumsum(f) / SR
    y = sum(np.sign(np.sin(ph * h)) / h ** 1.5 for h in range(1, 6)) * .3 + lp(noise(n), 400) * .4 * rough
    return fade(lp(y, 900), .5, .6)
def drill(d):
    n = int(d * SR); tt = np.arange(n) / SR; y = bp(noise(n), 300, 3000) * (.6 + .4 * np.sign(np.sin(2 * np.pi * 22 * tt))) + np.sin(2 * np.pi * 70 * tt) * .3; return fade(y * .6, .1, .2)
def rumble(d, f=60):  # rail rumble
    n = int(d * SR); tt = np.arange(n) / SR; y = lp(noise(n), 220) * 1.2 + np.sin(2 * np.pi * f * tt) * .2; clack = np.zeros(n)
    for k in range(int(d * 1.6)): i = int((k / 1.6 + .2) * SR); m = int(.06 * SR)
    for k in range(int(d * 1.6)):
        i = int((k / 1.6 + .2) * SR); m = int(.05 * SR)
        if i + m < n: clack[i:i + m] += bp(noise(m), 600, 3000) * np.exp(-np.arange(m) / SR * 60)
    return fade(y + clack * .6, .8, .8)
def city(d, g=1.0): return fade(lp(noise(int(d * SR)), 500) * .25 * g, .6, .6)
def bricks(d, rate=1.2):
    out = np.zeros(int(d * SR))
    for k in range(int(d * rate)):
        m = int(.12 * SR); y = bp(noise(m), 800, 4000) * np.exp(-np.arange(m) / SR * 40); i = int((k / rate + .15) * SR)
        if i + m < len(out): out[i:i + m] += y
    return out * .7
DAYCITY = set(range(0, 11)) | set(range(30, 33)) | {47, 48, 52, 56, 57, 58, 60, 61, 62, 63, 66, 74, 75, 84, 88, 122, 124}
NIGHT = set(range(11, 14)) | {42, 105, 108, 113, 126}
for i, s in enumerate(SH):
    d, t0 = dur(i), C[i]
    if i in DAYCITY: add(amb, city(d), t0, .5); add(amb, seg('murmur_' + str(i % 3), d, fa=.6, fb=.6), t0, .08)
    if i in NIGHT: add(amb, seg('wind_' + str(i % 3), d, fa=.6, fb=.6), t0, .15)
    if 79 <= i <= 87 and i not in (80, 84, 85): add(amb, seg('drip_0', d, fa=.5, fb=.5), t0, .25)
    if i in (7, 14, 18, 19, 20, 21, 115, 116, 118): add(amb, seg('murmur_' + str(i % 3), d, fa=.5, fb=.5), t0, .3 if i < 100 else .45)
    if 95 <= i <= 102 and i not in (96, 97, 101): add(amb, seg('wind_1', d, fa=.6, fb=.6), t0, .12)
    if 103 <= i <= 109 and i != 106: add(amb, seg('wind_' + str(i % 3), d, fa=.8, fb=.8), t0, .14)
# events
add(amb, engine(dur(12), 34), C[12], .5); add(amb, engine(dur(11), 30) * .5, C[11], .3)
for k in range(6): one('marching_' + str(k % 3), C[12] + 3.0, .0)
add(amb, seg('marching_1', dur(12) - 3), C[12] + 3, .3)
add(amb, drill(dur(13)), C[13], .35); [one('metalclang_' + str(k % 3), C[13] + .5 + k * 1.1, .18) for k in range(4)]
add(amb, seg('marching_2', 2.5), C[14], .15); one('metalclang_1', C[17] + .4, .3)
add(amb, bricks(dur(16), 1.5), C[16], .35); add(amb, bricks(dur(4), 2), C[4], .35)
add(amb, engine(dur(9) * .6, 0 + 40, .2) * 0, C[9], 0)
one('paper_0', C[20] + .2, .35); add(amb, seg('marching_0', dur(22)), C[22], .2)
add(amb, engine(dur(30), 45, .5), C[30], .25); add(amb, rumble(dur(31), 50) * .5, C[31], .3)
one('pen_0', C[41] + .4, .35); one('thud_1', C[41] + 1.6, .5); one('paper_1', C[41] + .1, .3)
add(amb, engine(dur(42) * .7, 30, .3), C[42], .2); one('metalclang_2', C[42] + 2.5, .15)
one('doorbang_1', C[35] + 1.6, .35); one('thud_0', C[35] + 2.0, .4)
add(amb, seg('clock_0', dur(46)), C[46], .45); add(amb, seg('clock_1', dur(44)), C[44], .2)
add(amb, rumble(dur(48) * .6, 40), C[48], .35); add(amb, rumble(dur(49), 45), C[49], .45); one('metalclang_0', C[49] + 4.2, .3)
add(amb, bricks(dur(60), 2.2), C[60], .35); add(amb, bricks(dur(62), 2), C[62], .3); add(amb, bricks(dur(71), 1.6), C[71], .3)
one('cheer_0', C[57] + 2.0, .0); one('thud_2', C[57] + 2.0, .35); one('paper_0', C[57] + 2.75, .5)
for k in range(3): one('thud_' + str(k), C[64] + 1.9 + k * 1.4, .3)
add(amb, engine(4, 38), C[64], .35); add(amb, seg('wind_2', dur(65)), C[65], .25)
add(amb, seg('wind_0', dur(68)), C[68], .3)
add(amb, engine(dur(72), 36), C[72], .3); one('doorbang_2', C[72] + 1.0, .25)
for k in range(3): one('explosion_' + str(k), C[73] + .3 + k * 1.2, .25); one('thud_0', C[73] + 2.6, .3)
add(amb, rumble(dur(81), 55), C[81], .55); add(amb, rumble(dur(82), 45) * .8, C[82], .45); add(amb, rumble(dur(86), 50), C[86], .5); add(amb, rumble(dur(85), 50) * .5, C[85], .3)
for k in range(5): one('metalclang_' + str(k % 3), C[87] + .4 + k * 1.2, .2)
one('paper_1', C[92] + .1, .4); one('pen_1', C[92] + .8, .3); add(amb, seg('clock_1', dur(93)), C[93], .5); one('pen_0', C[97] + 1.7, .4); one('paper_0', C[101] + .2, .35)
add(amb, seg('murmur_1', dur(98)), C[98], .15); add(amb, seg('murmur_2', dur(99)), C[99], .2); add(amb, seg('murmur_0', dur(100)), C[100], .15)
add(amb, engine(dur(119), 45, .4), C[119], .3)
add(amb, seg('cheer_0', dur(116)), C[116], .3); add(amb, seg('cheer_1', dur(117)), C[117], .55); add(amb, seg('cheer_2', dur(118)), C[118], .45)
for k in range(10): one('metalclang_' + str(k % 3), C[118] + .2 + k * .27, .08)
add(amb, seg('murmur_0', 2.8), C[114] + 2.8, .4); add(amb, engine(dur(117), 50, .5), C[117], .15)
add(amb, seg('marching_1', dur(126)), C[126], .12); add(amb, seg('wind_0', dur(128) + 2), C[128], .2)
# ---------- VO + mix ----------
vo, _ = sf.read('vo_full.wav'); vo = resample_poly(vo, 147, 80); vo = hp(vo, 70); vo = vo / np.abs(vo).max() * .85
v = np.zeros(N); v[:min(N, len(vo))] = vo[:N]
envv = lp(np.abs(v), 5, 1); duck = 1 - .4 * np.clip(envv / .06, 0, 1)
r = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)
MG, AG = .11, .3
print('VO dB', round(r(v), 1), 'music dB', round(r(mus * MG), 1), 'amb dB', round(r(amb * AG), 1))
Lm = (mus * MG + amb * AG) * duck + v
end = int(DUR * SR); Lm = Lm[:end]; Lm[-int(2.4 * SR):] *= np.linspace(1, 0, int(2.4 * SR))
Lm = np.tanh(Lm / np.abs(Lm).max() * 1.15) * .9
sf.write('mix_berlin.wav', np.stack([Lm, Lm], 1), SR, subtype='PCM_16'); print('mix', round(len(Lm) / SR, 1))
