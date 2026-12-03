import json, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
SR = 44100
TL = json.load(open('../vo_pow/timeline.json')); SH = TL['shots']; DUR = TL['duration']; N = int(DUR * SR) + SR
rng = np.random.default_rng(9)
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

# ---------- moods ----------
WAR = set(range(9, 19)) | {31, 33, 40, 94, 95, 97}
GRIM = {6, 8, 19, 20, 21, 23, 24, 25, 26, 52, 58, 85, 89, 90, 91, 92, 103, 120}
HOPE = {0, 46, 55, 65, 67, 84, 101, 102, 113, 122, 123, 124}
def mood(i):
    if i in WAR: return 'war'
    if i in GRIM: return 'grim'
    if i in HOPE: return 'hope'
    if 45 <= i <= 80: return 'tense'
    return 'neutral'
def mood_at(t):
    k = 0
    for i, s in enumerate(SH):
        if t >= s['start']: k = i
    return mood(k)
# ---------- music: low string pad + piano-like line, D minor (Russian elegiac) ----------
def strings(m, d, bright=1.0):
    n = int((d + 1.5) * SR); t = np.arange(n) / SR; y = 0
    for det in (-.004, 0, .005):
        f = mf(m) * (1 + det) * (1 + .004 * np.sin(2 * np.pi * 5.0 * t + det * 900)); ph = 2 * np.pi * np.cumsum(f) / SR
        y = y + sum(np.sin(ph * h) / h for h in range(1, 10))
    e = np.minimum(1, t / 1.4) * np.where(t > d, np.exp(-(t - d) / .7), 1)
    return lp(y * e, 1100 * bright) * .12
def piano(m, d=2.4):
    n = int(d * SR); t = np.arange(n) / SR; f = mf(m)
    y = sum(a * np.sin(2 * np.pi * f * k * 1.0008 ** k * t) * np.exp(-t * (1.6 + k * 1.4)) for k, a in enumerate([1, .45, .3, .15, .08, .05], 1))
    return y * np.minimum(1, t / .003) * .3
def timp(g=1.0, f0=55):
    n = int(1.6 * SR); t = np.arange(n) / SR; f = f0 * (1 + .15 * np.exp(-t * 15))
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.5) + lp(noise(n), 250) * np.exp(-t * 12) * .5) * g
def snare(g=.5):
    n = int(.3 * SR); t = np.arange(n) / SR; return bp(noise(n), 1500, 6000) * np.exp(-t * 18) * g
# chord progression in D minor: i - VI - III - VII  /  i - iv - V - i
PROG = {'neutral': [50, 46, 41, 48], 'grim': [50, 55, 45, 50], 'tense': [50, 51, 50, 49], 'war': [38, 38, 41, 37], 'hope': [41, 46, 50, 48]}
MIN = {50: [0, 3, 7], 46: [0, 4, 7], 41: [0, 4, 7], 48: [0, 4, 7], 55: [0, 3, 7], 45: [0, 4, 7], 51: [0, 4, 7], 49: [0, 3, 6], 38: [0, 3, 7], 37: [0, 4, 7]}
SLOT, BEAT = 4.8, .6
t = 0.0; slot = 0
while t < DUR - 1:
    md = mood_at(t + SLOT / 2); r = PROG[md][slot % 4]; ch = MIN.get(r, [0, 3, 7])
    add(mus, strings(r - 12, SLOT, .7), t, .8)
    for c in ch[1:]: add(mus, strings(r + c, SLOT, .8), t, .35 if md != 'war' else .25)
    if md in ('neutral', 'hope'):
        seq = [0, 7, 12, 7] if slot % 2 == 0 else [ch[1], 7, ch[1] + 12, 12]
        for k, s in enumerate(seq): add(mus, piano(r + 12 + s), t + k * BEAT * 2, .5 if md == 'hope' else .38)
    if md == 'grim':
        add(mus, piano(r + 12, 4.0), t + .3, .3); add(mus, piano(r + 12 + ch[1], 4.0), t + 2.7, .25)
    if md == 'tense':
        for k in range(8): add(mus, piano(r + (12 if k % 2 else 0), 1.0), t + k * BEAT, .22)
    if md == 'war':
        for k in range(8):
            if k in (0, 3, 4): add(mus, timp(1 if k == 0 else .6), t + k * BEAT, .6)
            if k in (2, 6): add(mus, snare(.5), t + k * BEAT, .35)
    t += SLOT; slot += 1
add(mus, strings(38, 9, 1.0) + strings(50, 9, 1.0) + strings(53, 9, 1.1) + strings(57, 9, 1.0), DUR - 10.5, .7)
# ---------- sfx library ----------
D1, D2 = '../sfx/wav/', '../sfx2/wav/'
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
def peak(name, d, pre=.5):   # segment whose loudest moment sits at fraction `pre`
    a = smp(name); w = int(.25 * SR); cs = np.concatenate([[0], np.cumsum(a ** 2)]); en = np.zeros(len(a)); en[w // 2:len(a) - w // 2] = (cs[w:] - cs[:-w])[:len(a) - 2 * (w // 2)]; i = int(np.argmax(en)); n = int(d * SR); o = max(0, min(len(a) - n, i - int(pre * n)))
    return fade(a[o:o + n].copy(), .3, .6)
def one(name, t, g): add(amb, smp(name), t, g)
def beep(n=3, gap=.35):
    out = np.zeros(int((n * gap + .2) * SR))
    for k in range(n): tt = np.arange(int(.09 * SR)) / SR; b = np.sin(2 * np.pi * 1800 * tt) * fade(np.ones(len(tt)), .005, .02); i = int(k * gap * SR); out[i:i + len(b)] += b
    return out * .5
def engine(d, f0=38, rough=1.0):
    n = int(d * SR); tt = np.arange(n) / SR; f = f0 * (1 + .04 * np.sin(2 * np.pi * .7 * tt)); ph = 2 * np.pi * np.cumsum(f) / SR
    y = sum(np.sign(np.sin(ph * h)) / h ** 1.5 for h in range(1, 6)) * .3 + lp(noise(n), 400) * .4 * rough
    return fade(lp(y, 900), .5, .6)
def digs(d, rate=1.4):
    out = np.zeros(int(d * SR))
    for k in range(int(d * rate)):
        n = int(.18 * SR); tt = np.arange(n) / SR; y = bp(noise(n), 200, 2500) * np.exp(-tt * 22) + np.sin(2 * np.pi * 90 * tt) * np.exp(-tt * 30) * .6; i = int((k / rate + .1) * SR)
        if i + n < len(out): out[i:i + n] += y
    return out * .8
def bell(d=2.5):
    n = int(d * SR); tt = np.arange(n) / SR; return sum(a * np.sin(2 * np.pi * 880 * r * tt) * np.exp(-tt * (1.5 + r)) for r, a in [(1, 1), (2.76, .5), (5.4, .25)]) * .4
def muffle(x): return lp(x, 500)

# ---------- ambience ----------
WIND = {9, 13, 16, 19, 20, 21, 23, 25, 26, 50, 70, 74, 89, 103, 105, 121, 124}
MURMUR = {0, 7, 44, 48, 51, 65, 66, 67, 68, 71, 79, 110}
ROOM = {1, 6, 27, 41, 52, 53, 57, 58, 61, 63, 77, 78, 87, 92, 93, 96, 100, 104, 106, 107, 109}
for i, s in enumerate(SH):
    d, t0 = dur(i), C[i]
    if i in WIND: add(amb, seg('wind_' + str(i % 3), d, fa=.8, fb=.8), t0, .22)
    if i in MURMUR: add(amb, seg('murmur_' + str(i % 3), d, fa=.6, fb=.6), t0, .2)
    if i in ROOM: add(amb, seg('clock_' + str(i % 2), d, fa=.6, fb=.6), t0, .12)
    if i in (4, 85, 26): add(amb, seg('crickets_' + ('0' if i % 2 else '2'), d, fa=.6, fb=.6), t0, .22)
def boom(t, g=.5, k=0, muff=False): x = smp('explosion_' + str(k % 3)); add(amb, muffle(x) if muff else x, t, g)
# opening: jeep, cheering
add(amb, engine(dur(0), 45, .5), C[0], .3); add(amb, seg('cheer_' + '1', dur(0)), C[0] + 1, .25)
add(amb, seg('steampass_1', dur(2), fa=.5, fb=.8), C[2], .45); add(amb, seg('steamidle_0', 2.0), C[2] + dur(2) - 2, .2)
one('thud_0', C[3] + 1.4, .6); one('paper_0', C[3] + .2, .4)
add(amb, engine(dur(4), 32, .6), C[4], .3); one('doorbang_0', C[4] + dur(4) - 1.2, .3)
one('paper_1', C[5] + .3, .3)
one('metalclang_1', C[6] + .5, .3)
one('pen_0', C[8] + .4, .4)
# 1941
add(amb, seg('battle_0', dur(11)), C[11], .3); [boom(C[11] + .8 + k * 1.1, .4, k) for k in range(3)]
add(amb, seg('battle_1', dur(13)) * .5, C[13], .15)
add(amb, seg('battle_2', dur(14)), C[14], .35); [one('rifle_' + str(k % 4), C[14] + .4 + k * .6, .3) for k in range(5)]; boom(C[14] + 1.5, .5, 1)
add(amb, seg('battle_0', dur(15)) * .5, C[15], .15)
one('rifle_2', C[16] + .5, .15)
add(amb, seg('marching_0', dur(17)), C[17], .2); add(amb, seg('marching_1', dur(18)), C[18], .4)
add(amb, digs(dur(21), 1.2), C[21], .4)
one('paper_0', C[27] + .2, .3); one('paper_1', C[28] + .2, .4); one('doorbang_1', C[29] + .4, .4)
add(amb, seg('battle_1', dur(31)) * .6, C[31], .18); [boom(C[33] + k * 1.0, .3, k, True) for k in range(3)]
one('pen_1', C[34] + .3, .3)
one('paper_0', C[41] + .2, .35)
add(amb, seg('stove_2', dur(40)), C[40], .4); boom(C[40] + 1.0, .3, 2, True)
one('metalclang_0', C[46] + .5, .3); add(amb, seg('cheer_0', dur(46)), C[46] + .8, .2)
one('pen_0', C[49] + .3, .3); one('paper_1', C[53] + .2, .3); add(amb, seg('cheer_2', dur(54)), C[54] + .5, .2)
add(amb, engine(dur(55), 45, .5), C[55], .25); one('paper_0', C[57] + .3, .3); one('paper_1', C[59] + .3, .3)
one('thud_1', C[63] + 1.0, .5)
add(amb, seg('waves_0', dur(70)) , C[70], .12); add(amb, seg('marching_2', dur(70)), C[70], .25)
add(amb, seg('steamleave_0', dur(71)), C[71], .4); add(amb, seg('marching_1', dur(75)), C[75], .2)
one('pen_1', C[77] + .2, .3); [one('paper_' + str(k % 2), C[78] + .3 + k * .7, .3) for k in range(4)]
add(amb, engine(dur(79), 45, .5), C[79], .2); add(amb, engine(dur(80), 36, .6), C[80], .3)
one('thud_2', C[81] + 1.0, .5); add(amb, seg('marching_0', dur(82)), C[82], .4)
add(amb, digs(dur(83), 1.4), C[83], .35); one('doorbang_2', C[84] + .3, .2)
add(amb, engine(2.5, 32, .6), C[85] + dur(85) - 2.5, .3); one('doorbang_0', C[85] + dur(85) - .6, .35)
one('thud_0', C[88] + 1.6, .6)
add(amb, seg('wind_2', dur(89)), C[89], .3); add(amb, seg('marching_2', dur(89)), C[89], .25)
add(amb, seg('steamidle_0', dur(91)), C[91], .3); one('metalclang_2', C[92] + .5, .3)
one('paper_1', C[95] + dur(95) / 2, .3); one('paper_0', C[96] + .3, .3); one('pen_1', C[100] + .3, .35)
one('thud_1', C[102] + .6, .4); one('doorbang_1', C[103] + .3, .25)
one('pen_0', C[107] + .3, .3)
add(amb, seg('marching_0', dur(110)), C[110], .3); add(amb, seg('cheer_1', dur(110)), C[110], .25)
add(amb, seg('steamleave_1', dur(123)), C[123], .35)
# ---------- VO + mix ----------
vo, _ = sf.read('../vo_pow/vo_full.wav'); vo = resample_poly(vo, 147, 80); vo = hp(vo, 70); vo = vo / np.abs(vo).max() * .85
v = np.zeros(N); v[:min(N, len(vo))] = vo[:N]
envv = lp(np.abs(v), 5, 1); duck = 1 - .35 * np.clip(envv / .06, 0, 1)
r = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)
MG, AG = .09, .3
print('VO dB', round(r(v), 1), 'music dB', round(r(mus * MG), 1), 'amb dB', round(r(amb * AG), 1))
Lm = (mus * MG + amb * AG) * duck + v
end = int(DUR * SR); Lm = Lm[:end]; Lm[-int(2.4 * SR):] *= np.linspace(1, 0, int(2.4 * SR))
Lm = np.tanh(Lm / np.abs(Lm).max() * 1.15) * .9
sf.write('mix_pow.wav', np.stack([Lm, Lm], 1), SR, subtype='PCM_16'); print('mix', round(len(Lm) / SR, 1))
