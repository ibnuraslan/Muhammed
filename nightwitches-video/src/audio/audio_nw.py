# Night Witches - audio mix: narration + procedural score (bayan / strings / balalaika, minor keys) + effects
import json, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
SR = 44100
TL = json.load(open('timeline.json')); SH = TL['shots']; DUR = TL['duration']; N = int(DUR * SR) + SR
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
C = [s['start'] for s in SH]; NM = [s['shot'] for s in SH]
def dur(i): return SH[i]['end'] - SH[i]['start']
# ---------- instruments ----------
def bayan(m, d, bright=1.0):   # accordion-like reed: two slightly detuned reeds, bellows swell
    n = int((d + .8) * SR); t = np.arange(n) / SR; y = 0
    for det in (1.0, 1.0035):
        f = mf(m) * det; ph = 2 * np.pi * f * t + .3 * np.sin(2 * np.pi * 4.8 * t) * 0
        y = y + sum(np.sin(ph * h) * (1 / h ** .9) * (1 if h % 2 else .6) for h in range(1, 10))
    e = np.minimum(1, t / .35) * np.where(t > d, np.exp(-(t - d) / .25), 1) * (1 + .08 * np.sin(2 * np.pi * .7 * t))
    return lp(y * e, 1800 * bright) * .08
def strings(m, d, bright=1.0):
    n = int((d + 1.5) * SR); t = np.arange(n) / SR; y = 0
    for det in (.997, 1.0, 1.004):
        f = mf(m) * det * (1 + .004 * np.sin(2 * np.pi * 5.5 * t + det * 9))
        ph = 2 * np.pi * np.cumsum(f) / SR; y = y + sum(np.sin(ph * h) / h for h in range(1, 7))
    e = np.minimum(1, t / 1.0) * np.where(t > d, np.exp(-(t - d) / .7), 1)
    return lp(y * e, 1400 * bright) * .07
def pluck(m, d=.9, trem=False):   # balalaika-like pluck (optionally tremolo-picked)
    n = int(d * SR); t = np.arange(n) / SR; f = mf(m)
    y = sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * (4 + k * 3)) for k, a in enumerate([1, .6, .45, .3, .2, .1], 1))
    if trem: y = sum(a * np.sin(2 * np.pi * f * k * t) for k, a in enumerate([1, .5, .3, .2], 1)) * (.55 + .45 * np.abs(np.sin(2 * np.pi * 7 * t))) * np.exp(-t * 1.2)
    return y * np.minimum(1, t / .002) * .22
def drum(g=1.0, f0=55):
    n = int(1.2 * SR); t = np.arange(n) / SR; f = f0 + 70 * np.exp(-t * 18)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 3.5) + lp(noise(n), 300) * np.exp(-t * 14) * .3) * g
def snare(g=1.0):
    n = int(.4 * SR); t = np.arange(n) / SR; return bp(noise(n), 900, 5000) * np.exp(-t * 18) * g * .5
# ---------- moods per cue ----------
def mood(i):
    if i <= 5: return 'night'
    if i <= 9: return 'tense'
    if i == 10: return 'title'
    if i == 17: return 'war'
    if 11 <= i <= 22: return 'hope'
    if 23 <= i <= 45: return 'neutral'
    if 46 <= i <= 59: return 'tense'
    if 60 <= i <= 61: return 'mystic'
    if 62 <= i <= 73: return 'war'
    if 74 <= i <= 80: return 'drive'
    if 81 <= i <= 84: return 'war'
    if 85 <= i <= 95: return 'night'
    if 96 <= i <= 101: return 'war'
    if 102 <= i <= 105: return 'proud'
    if 106 <= i <= 115: return 'sad'
    if 116 <= i <= 118: return 'proud'
    return 'hope'
def mood_at(t):
    k = 0
    for i, s in enumerate(SH):
        if t >= s['start']: k = i
    return mood(k)
# A minor / C major material (Russian-romance style progressions)
PROG = {'night': [[45, 52, 57, 60], [41, 53, 57, 60], [43, 50, 55, 59], [40, 52, 56, 59]],
        'tense': [[45, 52, 57, 60], [46, 53, 58, 61], [45, 52, 57, 60], [44, 52, 56, 59]],
        'war': [[38, 45, 50, 53], [39, 46, 51, 54], [38, 45, 50, 53], [37, 44, 49, 52]],
        'neutral': [[45, 52, 57, 60], [50, 53, 57, 62], [40, 52, 56, 59], [45, 52, 57, 60]],
        'hope': [[48, 55, 60, 64], [45, 52, 57, 60], [41, 53, 57, 60], [43, 50, 55, 59]],
        'proud': [[48, 55, 60, 64], [43, 50, 55, 59], [45, 52, 57, 60], [41, 53, 57, 60]],
        'sad': [[45, 52, 57, 60], [41, 53, 57, 60], [38, 50, 53, 57], [40, 52, 56, 59]],
        'drive': [[45, 52, 57, 60], [43, 50, 55, 59], [41, 53, 57, 60], [40, 52, 56, 59]],
        'mystic': [[45, 52, 57, 63], [44, 51, 56, 62], [45, 52, 57, 63], [44, 51, 56, 62]],
        'title': [[45, 52, 57, 64], [45, 52, 57, 64], [45, 52, 57, 64], [45, 52, 57, 64]]}
MEL = {'night': [69, 72, 71, 69, 67, 69, 64, 65], 'hope': [72, 74, 76, 72, 69, 71, 72, 74], 'proud': [72, 76, 79, 76, 74, 72, 74, 71], 'sad': [69, 67, 65, 64, 65, 64, 62, 64], 'neutral': [69, 71, 72, 69, 74, 72, 71, 69]}
BAR = 3.2
t = 0.0; bar = 0
while t < DUR - 1:
    md = mood_at(t + BAR / 2); ch = PROG[md][bar % 4]
    if md in ('night', 'sad', 'mystic', 'title'):
        for k, m in enumerate(ch[1:]): add(mus, strings(m, BAR, .8), t, .55 if md != 'title' else .8)
        add(mus, strings(ch[0] - 12, BAR, .6), t, .5)
        if md in ('night', 'sad'):
            mel = MEL[md]; add(mus, bayan(mel[(bar * 2) % 8], BAR * .48, .8), t + .1, .5); add(mus, bayan(mel[(bar * 2 + 1) % 8], BAR * .45, .8), t + BAR * .52, .45)
        if md == 'mystic':
            for k in range(4): add(mus, pluck(ch[3] + 12 + [0, 3, 7, 10][k], 1.6), t + k * BAR / 4, .35)
        if md == 'title': add(mus, drum(1.2, 45), t, .6); add(mus, bayan(ch[3] + 12, BAR, 1.0), t, .55)
    if md in ('hope', 'proud', 'neutral'):
        add(mus, bayan(ch[0], BAR * .95, .7), t, .55); add(mus, bayan(ch[1], BAR * .95, .7), t, .4); add(mus, bayan(ch[2], BAR * .95, .7), t, .35)
        mel = MEL[md]
        for k in range(4): add(mus, pluck(mel[(bar * 4 + k) % 8], .8, trem=(md != 'neutral')), t + k * BAR / 4, .55 if md != 'neutral' else .4)
        for k in range(3): add(mus, pluck(ch[0] - 12, .5), t + k * BAR / 3, .35)
        if md == 'proud': add(mus, drum(.8, 60), t, .45); add(mus, snare(.6), t + BAR / 2, .35)
    if md in ('tense', 'war', 'drive'):
        add(mus, strings(ch[0] - 12, BAR, .5), t, .7); add(mus, strings(ch[2], BAR, .7), t, .35)
        beats = 6 if md == 'war' else (8 if md == 'drive' else 3)
        for k in range(beats):
            if md == 'war': add(mus, drum(1 if k % 3 == 0 else .55, 48), t + k * BAR / beats, .6)
            elif md == 'drive': add(mus, pluck(ch[0] + (12 if k % 2 else 0), .35), t + k * BAR / beats, .45); (k % 4 == 0) and add(mus, drum(.7, 55), t + k * BAR / beats, .4)
            else: add(mus, pluck(ch[1] + [0, 1, 0][k], 1.2), t + k * BAR / 3, .3)
        if md == 'war': add(mus, strings(ch[3] + 12, BAR, .9), t, .25)
    t += BAR; bar += 1
# final chord swell
[add(mus, x, DUR - 8.0, .8) for x in (strings(57, 7, 1.0), strings(64, 7, 1.0), strings(69, 7, 1.0), bayan(45, 6, .8))]
# ---------- sfx library ----------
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
def one(name, t, g, f=None): x = smp(name); add(amb, lp(x, f) if f else x, t, g)
def engine(d, rpm=1.0, dist=1.0, ramp=None):   # 5-cylinder radial (M-11): uneven firing pulses + exhaust noise
    n = int(d * SR); tt = np.arange(n) / SR; base = 62 * rpm * (1 + .02 * np.sin(2 * np.pi * .4 * tt))
    if ramp is not None: base = base * (ramp[0] + (ramp[1] - ramp[0]) * np.clip(tt / max(.01, d), 0, 1))
    ph = 2 * np.pi * np.cumsum(base) / SR
    y = sum(np.maximum(0, np.sin(ph * h + h)) ** 3 / h ** 1.2 for h in (1, 2, 3, 5)) + lp(noise(n), 900) * .35 + .25 * np.sin(ph / 5)
    y = lp(y - y.mean(), 1600 / dist) ; return fade(y / (np.abs(y).max() + 1e-9), .4, .5)
def wind(d, f0=400, f1=1400): n = int(d * SR); return fade(bp(noise(n), f0, f1) * (.6 + .4 * np.sin(2 * np.pi * np.arange(n) / SR * .3)), .6, .6) * .5
def whoosh(d): n = int(d * SR); tt = np.arange(n) / SR; return fade(bp(noise(n), 300, 2400) * np.sin(np.pi * tt / d) ** 2, .1, .2) * .6
def flak(t0, d, rate=6, g=.35, f=None):
    k = 0
    while k / rate < d: one('rifle_' + str(k % 3), t0 + k / rate + rng.random() * .04, g, f); k += 1
def boom(t, g=.6, k=0, f=None): one('explosion_' + str(k % 3), t, g, f)
def tick(d, rate=1.0):
    out = np.zeros(int(d * SR))
    for k in range(int(d * rate)):
        n = int(.03 * SR); y = bp(noise(n), 2000, 6000) * np.exp(-np.arange(n) / SR * 200); i = int(k / rate * SR); out[i:i + n] += y
    return out
def rain(d): n = int(d * SR); return fade(hp(noise(n), 1500) * .5 + lp(noise(n), 400) * .2, .5, .5) * .5
# ---------- per-cue ambience & events ----------
NIGHT_AF = [0, 1, 2, 3, 5, 29, 30, 47, 61, 75, 76, 85, 86, 87, 88, 89, 90, 92, 96, 112, 127, 129]
for i in NIGHT_AF: add(amb, seg('crickets_' + ('0' if i % 2 else '2'), dur(i), fa=.5, fb=.5), C[i], .22)
for i in [6, 7, 44, 45, 48, 49, 51, 53, 54, 72, 94, 100, 107, 110, 116, 121, 122]: add(amb, wind(dur(i), 300, 1200), C[i], .35)
FLY = {6: 1.0, 7: 1.0, 37: 1.0, 44: .9, 45: 1.0, 48: 1.0, 49: 1.0, 51: 1.0, 52: 1.0, 53: 1.0, 54: 1.0, 55: 1.0, 67: 1.0, 69: 1.0, 70: 1.0, 71: 1.0, 73: 1.0, 94: 1.0, 98: .8, 100: 1.0, 106: 1.0, 110: 1.0, 111: 1.0, 122: 1.0}
for i, r in FLY.items(): add(amb, engine(dur(i), r, 1.0 if i in (7, 48, 49, 53, 54, 70, 73, 110, 111) else 1.8), C[i], .32 if i in (7, 48, 49, 53, 54, 70, 73, 110, 111) else .22)
# take-offs, landings, taxi
for i, g in [(9, .4), (80, .35), (93, .45), (129, .4)]: add(amb, engine(dur(i), 1.0, 1.2, ramp=(.7, 1.25)), C[i], g)
for i in (30, 85): add(amb, engine(dur(i), .7, 1.6), C[i], .2)
for i in (74, 127): add(amb, engine(dur(i), .55, 1.5, ramp=(1, .5)), C[i], .25)
add(amb, engine(dur(78), .8, 1.4), C[78], .22)
add(amb, engine(dur(56), 1.0, 1.4, ramp=(1, .2)), C[56], .3)
# gliding: the air through the struts
for i in (56, 57, 58, 60, 62, 63, 64): add(amb, whoosh(dur(i)), C[i], .28)
add(amb, whoosh(3.0), C[60] + 4.2, .45)
# searchlights, flak, explosions
for i in (4, 8, 66, 67, 69, 70, 71, 73, 106, 111, 124): add(amb, lp(seg('wind_' + str(i % 3), dur(i)), 500), C[i], .2)
for k in range(4): one('metalclang_1', C[66] + .3 + k * .7, .18, 1500)
flak(C[4] + .3, dur(4) - .5, 5, .18, 2500); [boom(C[4] + .8 + k * 1.2, .25, k, 900) for k in range(3)]
flak(C[67] + 1.6, dur(67) - 1.8, 7, .25); flak(C[69], dur(69), 7, .25); flak(C[70], dur(70), 7, .3); flak(C[71], dur(71), 6, .28); boom(C[71] + 1.8, .55, 1)
flak(C[73] + 4.8, dur(73) - 4.8, 7, .25); flak(C[106], dur(106), 8, .3); [boom(C[106] + .4 + k * .8, .4, k) for k in range(4)]; flak(C[111], dur(111), 7, .26)
[boom(C[65] + k * .35, .6, k) for k in range(5)]; flak(C[65] + .5, dur(65) - .6, 6, .2)
[boom(C[82] + 1.4 + k * .35, .6, k) for k in range(5)]; add(amb, seg('marching_1', dur(81)), C[81], .22); add(amb, engine(dur(81), .5, 3), C[81], .15)
add(amb, seg('stove_2', dur(83)), C[83], .3)
for k in range(3): boom(C[97] + k * dur(97) / 3 + .4, .55, k)
[boom(C[101] + 1.2 + k * .55, .45, k, 1800) for k in range(5)]
boom(C[84] + 2.5, .7, 2, 300); one('thud_2', C[84] + 2.55, .4); one('thud_1', C[107] + 3.0, .15, 600)
add(amb, rain(dur(52)), C[52], .5); one('thud_0', C[52] + 1.2, .15, 300)
# people and places
add(amb, seg('cheer_' + '0', dur(12)), C[12], .35); add(amb, engine(dur(12), 1.1, 2.0), C[12], .25); add(amb, seg('cheer_1', dur(14)), C[14], .3); add(amb, seg('murmur_0', dur(13)), C[13], .15)
add(amb, seg('cheer_2', dur(120) * .5), C[120], .25)
for i in (11, 18, 37, 38, 39, 40, 123): add(amb, seg('wind_2', dur(i)), C[i], .1)
add(amb, engine(dur(38), 1.0, 1.5), C[38], .3); add(amb, engine(dur(39), .6, 1.5, ramp=(1, .4)), C[39], .25); add(amb, engine(dur(11), .5, 2.5, ramp=(1, .2)), C[11], .15)
for i in (15, 17, 19, 125): add(amb, lp(seg('murmur_1', dur(i)), 900), C[i], .05)
add(amb, lp(seg('murmur_2', dur(20)), 1200), C[20], .14); add(amb, seg('murmur_0', dur(31)), C[31], .14); add(amb, seg('murmur_1', dur(32) + dur(33) + dur(34)), C[32], .1)
one('paper_0', C[17] + 4.1, .4); one('paper_1', C[21] + .2, .5); one('thud_2', C[21] + 6.4, .5); one('paper_0', C[16] + .1, .3); one('paper_1', C[50] + .1, .4); one('paper_0', C[77] + .1, .45); one('pen_0', C[77] + .5, .4); one('pen_1', C[27] + 2.3, .3); one('pen_0', C[34] + .5, .25)
one('paper_1', C[91] + .1, .35); one('paper_0', C[92] + .2, .3); one('paper_1', C[125] + .1, .3); one('paper_0', C[18] + .3, .3)
add(amb, seg('marching_0', dur(24)), C[24], .35); add(amb, seg('marching_2', dur(43)), C[43], .2); add(amb, seg('marching_0', dur(103) * .5), C[103], .2)
for i in (22, 24, 25, 26, 27, 28, 35, 103, 104): add(amb, seg('wind_1', dur(i)), C[i], .14)
for k in range(6): one('metalclang_' + str(k % 3), C[26] + .2 + k * .4, .12, 3000)
for k in range(5): one('metalclang_' + str(k % 3), C[90] + .3 + k * .7, .14, 3000)
for k in range(3): one('metalclang_2', C[29] + .5 + k * 1.4, .08, 2500)
add(amb, tick(dur(79), 2.0), C[79], .35); add(amb, seg('clock_1', dur(77)), C[77], .2)
one('doorbang_1', C[76] + 2.2, .3); one('metalclang_0', C[78] + 1.7, .2); one('thud_1', C[78] + .05, .25)
add(amb, seg('stove_1', dur(5)), C[5], .1); add(amb, seg('steamidle_0', dur(5), fa=.3), C[5], .06)
for i in (113, 114, 115, 105, 108, 109, 128): add(amb, seg('wind_0', dur(i)), C[i], .12)
add(amb, lp(seg('playground_0', dur(121) * .55), 900), C[121], .05); add(amb, tick(dur(121) * .55, 1.0), C[121], .12)
add(amb, seg('crickets_2', dur(118)), C[118], .15)
for k in range(3): one('thud_0', C[75] + .5 + k * .35, .12, 1200)
add(amb, seg('cheer_1', dur(127)), C[127], .12)
# ---------- VO + mix ----------
vo, _ = sf.read('vo_full.wav'); vo = resample_poly(vo, 147, 80); vo = hp(vo, 70); vo = vo / np.abs(vo).max() * .85
v = np.zeros(N); v[:min(N, len(vo))] = vo[:N]
envv = lp(np.abs(v), 5, 1); duck = 1 - .45 * np.clip(envv / .05, 0, 1)
r = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)
mus = mus / (np.abs(mus).max() + 1e-9); amb = amb / (np.abs(amb).max() + 1e-9)
MG, AG = .16, .42
print('VO dB', round(r(v), 1), 'music dB', round(r(mus * MG), 1), 'amb dB', round(r(amb * AG), 1))
Lm = (mus * MG + amb * AG) * duck + v
end = int(DUR * SR); Lm = Lm[:end]; Lm[-int(2.4 * SR):] *= np.linspace(1, 0, int(2.4 * SR))
Lm = np.tanh(Lm / np.abs(Lm).max() * 1.15) * .9
sf.write('mix_nw.wav', np.stack([Lm, Lm], 1), SR, subtype='PCM_16'); print('mix', round(len(Lm) / SR, 1))
