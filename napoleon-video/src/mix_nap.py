import json, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
SR = 44100
TL = json.load(open('../vo/timeline.json')); SH = TL['shots']; DUR = TL['duration']; N = int(DUR * SR) + SR
rng = np.random.default_rng(7)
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
# ---------- moods by cue ----------
def mood(i):
    if i <= 6: return 'calm'
    if i == 7: return 'tense'
    if i <= 11: return 'somber' if i < 11 else 'warm'
    if i <= 21: return 'battle'
    if i <= 24: return 'somber'
    if i <= 40: return 'tense'
    if i <= 52: return 'march'
    if i <= 55: return 'warm'
    if i <= 62: return 'somber'
    if i <= 74: return 'intrigue'
    if i <= 85: return 'dark'
    if i <= 90: return 'dark'
    if i <= 95: return 'hope'
    if i <= 102: return 'tense'
    if i <= 111: return 'calm'
    if i <= 115: return 'legend'
    if i <= 119: return 'grand'
    return 'elegy'
def mood_at(t):
    k = 0
    for i, s in enumerate(SH):
        if t >= s['start']: k = i
    return mood(k)
# ---------- instruments ----------
def strings(m, d, bright=1.0, att=.8):
    n = int((d + 1.5) * SR); t = np.arange(n) / SR; out = np.zeros(n)
    for det in (-.06, 0, .07):
        f = mf(m + det) * (1 + .004 * np.sin(2 * np.pi * 5.0 * t + det * 20)); ph = 2 * np.pi * np.cumsum(f) / SR
        out += sum(np.sin(ph * h) / h ** 1.2 for h in range(1, 10))
    e = np.minimum(1, t / att) * np.where(t > d, np.exp(-(t - d) / .7), 1)
    return lp(out * e, 1400 * bright) * .08
def pluck(m, d=1.8):
    n = int(d * SR); t = np.arange(n) / SR; f = mf(m)
    y = sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * (2.5 + k * 1.8)) for k, a in enumerate([1, .55, .4, .25, .15, .1], 1))
    return y * np.minimum(1, t / .003) * .3
def flute(m, d, vib=1.0):
    n = int((d + .4) * SR); t = np.arange(n) / SR; f = mf(m) * (1 + .006 * vib * np.sin(2 * np.pi * 5.5 * t) * np.minimum(1, t / .4)); ph = 2 * np.pi * np.cumsum(f) / SR
    y = np.sin(ph) + .25 * np.sin(2 * ph) + .08 * np.sin(3 * ph) + lp(noise(n), 3000) * .04
    e = np.minimum(1, t / .08) * np.where(t > d, np.exp(-(t - d) / .15), 1); return y * e * .18
def brass(m, d):
    n = int((d + .5) * SR); t = np.arange(n) / SR; f = mf(m); ph = 2 * np.pi * f * t
    y = sum(np.sin(ph * h) / h for h in range(1, 12)); e = np.minimum(1, t / .12) * np.where(t > d, np.exp(-(t - d) / .25), 1)
    return lp(y * e, 1600) * .1
def timp(g=1.0, f0=55):
    n = int(1.6 * SR); t = np.arange(n) / SR; f = f0 * (1 + .15 * np.exp(-t * 8))
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.6) + lp(noise(n), 400) * np.exp(-t * 18) * .3) * g
def snare(g=1.0):
    n = int(.25 * SR); t = np.arange(n) / SR; return (bp(noise(n), 1500, 6000) * np.exp(-t * 22) + np.sin(2 * np.pi * 190 * t) * np.exp(-t * 30) * .5) * g * .5
def roll(d, g=1.0):
    out = np.zeros(int((d + .3) * SR))
    for k in range(int(d * 22)): x = snare(g * (.5 + .5 * k / max(1, d * 22))); i = int(k / 22 * SR); out[i:i + len(x)] += x[:len(out) - i]
    return out
MINOR = [(50, [0, 3, 7]), (46, [0, 4, 7]), (43, [0, 3, 7]), (45, [0, 4, 7])]
MAJOR = [(50, [0, 4, 7]), (43, [0, 4, 7]), (47, [0, 3, 7]), (45, [0, 4, 7])]
SLOT = 4.0; t = 0.0; slot = 0
while t < DUR - 1:
    md = mood_at(t + SLOT / 2); prog = MAJOR if md in ('calm', 'warm', 'hope', 'grand', 'elegy', 'march') else MINOR
    root, ch = prog[slot % 4]
    g = {'calm': .8, 'warm': .9, 'somber': .9, 'tense': .9, 'battle': 1.0, 'march': .7, 'intrigue': .8, 'dark': .9, 'hope': .9, 'legend': 1.0, 'grand': 1.0, 'elegy': 1.0}[md]
    for k in ch: add(mus, strings(root + k, SLOT, .8 if md in ('somber', 'dark', 'intrigue') else 1.0), t, .55 * g)
    add(mus, strings(root - 12, SLOT, .6), t, .5 * g)
    if md == 'calm':
        for j, s in enumerate([0, 7, 12, 7, 4, 7, 12, 16]): add(mus, pluck(root + 12 + (ch[1] if s == 4 else s)), t + j * .5, .22)
    if md == 'warm' or md == 'hope':
        mel = [12, 14, 16, 19, 16, 14, 12, 7] if slot % 2 == 0 else [16, 19, 21, 19, 16, 14, 12, 12]
        for j, s in enumerate(mel[::2]): add(mus, flute(root + 12 + s, .9), t + j * 1.0, .5)
    if md == 'somber':
        add(mus, flute(root + 12 + ch[1], 1.6), t + .4, .35); add(mus, flute(root + 12 + ch[2], 1.6), t + 2.2, .3)
    if md == 'tense' or md == 'intrigue':
        for j in range(8): add(mus, strings(root - 12, .22, .7, .02), t + j * .5, .5 if md == 'tense' else .3)
        if md == 'intrigue':
            for j, s in enumerate([0, 3, 2, 0]): add(mus, pluck(root + 12 + s, 2.0), t + j * 1.0, .2)
    if md == 'dark':
        add(mus, timp(.8, mf(root - 24)), t, .4); add(mus, timp(.6, mf(root - 24)), t + 2, .3)
    if md == 'battle':
        for j in range(8): add(mus, timp(1 if j % 4 == 0 else .55, mf(root - 24)), t + j * .5, .45)
        add(mus, brass(root, 1.0), t, .55); add(mus, brass(root + ch[1], .9), t + 1.0, .45); add(mus, brass(root + 7, 1.6), t + 2.0, .5)
        add(mus, roll(.9, .7), t + 3.0, .35)
    if md == 'march':
        for j in range(16): add(mus, snare(1 if j % 4 == 0 else .55), t + j * .25, .5 if j % 2 == 0 else .25)
        mel = [7, 12, 12, 14, 16, 14, 12, 7] if slot % 2 == 0 else [16, 16, 14, 12, 14, 12, 11, 12]
        for j, s in enumerate(mel): add(mus, flute(root + 24 + s, .4, .3), t + j * .5, .3)
    if md in ('legend', 'grand', 'elegy'):
        mel = [12, 16, 19, 24] if slot % 2 == 0 else [21, 19, 16, 14]
        for j, s in enumerate(mel): add(mus, (brass(root + s, .9) if md == 'grand' else flute(root + s + 12, .9)), t + j * 1.0, .45 if md == 'grand' else .4)
        if md == 'grand': add(mus, timp(.8, mf(root - 24)), t, .5); add(mus, roll(1.2, .6), t + 2.6, .3)
    t += SLOT; slot += 1
# final chord
for k in [0, 4, 7, 12]: add(mus, strings(50 + k, 7, 1.0, 1.5), DUR - 8.5, .6)
add(mus, strings(38, 7, .7, 1.5), DUR - 8.5, .6)
# ---------- sfx ----------
D1 = '/home/user/Muhammed/toolkit/sfx/wav/'
_c = {}
def smp(name):
    if name not in _c:
        a, sr = sf.read(D1 + name + '.wav')
        if a.ndim > 1: a = a.mean(1)
        _c[name] = a / (np.abs(a).max() + 1e-9)
    return _c[name]
def seg(name, d, off=None, fa=.4, fb=.5):
    a = smp(name); n = int(d * SR)
    if len(a) < n: a = np.tile(a, n // len(a) + 1)
    o = int((off if off is not None else rng.random() * max(0, len(a) / SR - d)) * SR); o = max(0, min(o, len(a) - n))
    return fade(a[o:o + n].copy(), fa, fb)
def one(name, t, g): add(amb, smp(name), t, g)
def musket(t, g=.5, k=0): x = smp('rifle_' + str(k % 4)); add(amb, lp(x, 2500), t, g)
def volley(t, n=6, g=.35, spread=.25):
    for j in range(n): musket(t + rng.random() * spread, g * (.7 + .3 * rng.random()), j)
def cannon(t, g=.5, k=0, far=False): x = smp('explosion_' + str(k % 3)); x = lp(x, 500 if far else 1500); add(amb, x, t, g)
def hooves(t, d, rate=3.2, g=.2):
    out = np.zeros(int(d * SR))
    for k in range(int(d * rate)):
        n = int(.08 * SR); tt = np.arange(n) / SR; y = bp(noise(n), 200, 1800) * np.exp(-tt * 45) + np.sin(2 * np.pi * 120 * tt) * np.exp(-tt * 40) * .4; i = int((k / rate + (k % 2) * .07) * SR)
        if i + n < len(out): out[i:i + n] += y
    add(amb, out, t, g)
def wheels(t, d, g=.15): add(amb, fade(lp(noise(int(d * SR)), 300) * (1 + .4 * np.sin(np.arange(int(d * SR)) / SR * 2 * np.pi * 2.2)), .5, .5), t, g)
def drumroll(t, d, g=.3): add(amb, roll(d, 1.0), t, g)
for i, s in enumerate(SH):
    n, d, t0 = NAMES[i], dur(i), C[i]; md = mood(i)
    if i <= 6 or i in (124, 132, 134): add(amb, seg('clock_0', d), t0, .12); add(amb, seg('murmur_' + str(i % 3), d), t0, .05)
    if md == 'battle': add(amb, seg('wind_' + str(i % 3), d), t0, .12)
    if n in ('evening_attack', 'prussians', 'rallied', 'under_arms', 'regiment_life', 'marching_years', 'needed_soldiers', 'paris_capitulates', 'spanish_expedition', 'retreats', 'walked_away', 'escape_route', 'captivity'): add(amb, seg('marching_' + str(i % 3), d), t0, .22 if n not in ('retreats',) else .12)
    if n in ('loire_camp', 'mess_fire', 'orphan_army', 'sorting', 'disband', 'reorganised'): add(amb, seg('murmur_' + str(i % 3), d), t0, .12); add(amb, seg('stove_' + str(i % 3), d), t0, .1)
    if n in ('demi_soldes', 'legend_image', 'worn_coat', 'politics', 'not_bonapartist', 'hostile', 'lost_careers'): add(amb, seg('murmur_' + str(i % 3), d), t0, .14)
    if n in ('conspiracy',): add(amb, lp(seg('murmur_1', d), 700), t0, .1)
    if n in ('fled_abroad', 'exile', 'rank_abroad', 'lallemand', 'louis_philippe', 'st_helena', 'legend', 'decided'): add(amb, seg('waves_' + str(i % 2), d, fa=.6, fb=.6), t0, .25); add(amb, seg('wind_' + str(i % 3), d), t0, .1)
    if n in ('families', 'taken_away', 'peace_life', 'no_living', 'wounded_work', 'households', 'going_home', 'recognition', 'could_not', 'honour', 'continues', 'paths', 'no_single'): add(amb, seg('wind_' + str(i % 3), d, fa=.7, fb=.7), t0, .08)
    if n in ('champ_found', 'promise', 'suspicion_texas', 'colonists_hard', 'no_escape', 'abandon', 'spanish_expedition'): add(amb, seg('wind_' + str(i % 3), d, fa=.7, fb=.7), t0, .16 if n != 'colonists_hard' else .25)
    if n in ('insecure',): add(amb, hp(seg('wind_2', d), 1500) * .5 + lp(noise(int(d * SR)) * .2, 3000), t0, .25)
    if n in ('reprisals', 'white_terror'): add(amb, seg('cheer_' + str(i % 3), d), t0, .14); add(amb, seg('stove_1', d), t0, .12)
    if n in ('coffin_arrives', 'monarchy_honours', 'veterans_watch'): add(amb, seg('wind_' + str(i % 3), d), t0, .2); add(amb, seg('murmur_' + str(i % 3), d), t0, .08)
    if n in ('louis_returns',): add(amb, seg('cheer_0', d), t0, .25)
    if n in ('invalides_ext', 'scale', 'institution', 'care', 'bodies'): add(amb, seg('murmur_' + str(i % 3), d), t0, .07)
    if n in ('abdication', 'officer_income', 'medal_desk', 'officials_asked'): add(amb, seg('pen_0', min(d, 9)), t0 + .2, .22)
    if n in ('nap3_decree', 'discharge', 'half_pay', 'trust', 'records', 'ney_condemned', 'recording', 'q_enlist'): one('paper_' + str(i % 2), t0 + .1, .3)
# specific events
volley(C[10] + 1.1, 12, .3, .15)
cannon(C[12] + .3, .35, 0, True); cannon(C[13] + 1.0, .3, 1, True)
for k in range(3): cannon(C[14] + .6 + k * 1.6, .35, k, True)
drumroll(C[14], dur(14), .12)
volley(C[15] + .7, 5, .45, .2)
for k in range(4): cannon(C[16] + .5 + k * .7, .25, k, True)
for k in range(5): cannon(C[18] + .3 + k * .8, .3, k, True)
volley(C[18] + 1.5, 4, .15, 1.5)
wheels(C[19], dur(19), .12); hooves(C[19], dur(19), 2.4, .08)
hooves(C[16], dur(16), 3.0, .12)
volley(C[28] + .9, 3, .4, .2); volley(C[28] + 2.6, 3, .25, .4)
hooves(C[25], dur(25), 6, .2); wheels(C[25], dur(25), .2)
hooves(C[32], dur(32), 3, .18); wheels(C[32], dur(32), .12)
add(amb, seg('cheer_1', dur(35)), C[35] + .4, .35)
hooves(C[42], dur(42), 6, .12)
one('metalclang_0', C[47] + 1.7, .2)
add(amb, seg('doorbang_0', 1.2, 0.5), C[69] + 2.4, .2)
one('paper_1', C[72] + .8, .4)
add(amb, seg('wind_1', dur(74)), C[74], .1)
hooves(C[77], 1.0, 2, .0)
drumroll(C[81] + .2, dur(81) - .2, .35)
volley(C[83] - .05, 12, .32, .12)
add(amb, seg('cheer_2', dur(87)), C[87], .2)
for k in range(3): add(amb, seg('thud_0', .5, 2 + k), C[95] + .4 + k * 1.3, .2)
hooves(C[98], dur(98), 3.4, .2)
add(amb, seg('wind_2', dur(102)), C[102], .3)
hooves(C[117], dur(117), 2.2, .14); wheels(C[117], dur(117), .15); hooves(C[118], dur(118), 2.2, .14); wheels(C[118], dur(118), .12)
cannon(C[117] + 1.2, .3, 0, True); cannon(C[118] + 2.5, .3, 1, True); cannon(C[119] + 1.5, .25, 2, True)
drumroll(C[117], dur(117), .08)
# ---------- VO + mix ----------
vo, _ = sf.read('../vo/vo_full.wav'); vo = resample_poly(vo, 147, 80); vo = hp(vo, 70); vo = vo / np.abs(vo).max() * .85
v = np.zeros(N); v[:min(N, len(vo))] = vo[:N]
envv = lp(np.abs(v), 5, 1); duck = 1 - .4 * np.clip(envv / .06, 0, 1)
r = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)
MG, AG = .08, .33
mus = lp(mus, 6000)
print('VO dB', round(r(v), 1), 'music dB', round(r(mus * MG), 1), 'amb dB', round(r(amb * AG), 1))
Lm = (mus * MG + amb * AG) * duck + v
end = int(DUR * SR); Lm = Lm[:end]; Lm[-int(2.4 * SR):] *= np.linspace(1, 0, int(2.4 * SR))
Lm = np.tanh(Lm / np.abs(Lm).max() * 1.15) * .9
sf.write('mix_nap.wav', np.stack([Lm, Lm], 1), SR, subtype='PCM_16'); print('mix', round(len(Lm) / SR, 1))
