import numpy as np, soundfile as sf
from scipy.signal import resample_poly, butter, sosfilt
SR = 44100; DUR = 61.6; N = int(SR * DUR)
rs = np.random.RandomState(7)
def T(n): return np.arange(n) / SR
def env(n, a=.005, d=.3):
    t = T(n); e = np.minimum(1, t / a) * np.exp(-t / d); return e
def add(buf, x, t0, g=1.0):
    i = int(t0 * SR); x = x[:max(0, len(buf) - i)]; buf[i:i + len(x)] += x * g
def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
def bp(x, a, b): return sosfilt(butter(2, [a, b], 'band', fs=SR, output='sos'), x)
def mid(n): return 440 * 2 ** ((n - 69) / 12)
def pluck(f, dur=.35, br=1.0):
    n = int(SR * dur); t = T(n); x = (np.sin(2 * np.pi * f * t) + .4 * np.sin(4 * np.pi * f * t) * br + .15 * np.sin(6 * np.pi * f * t) * br) * env(n, .003, dur * .35); return x
def mallet(f, dur=.6):
    n = int(SR * dur); t = T(n); return (np.sin(2 * np.pi * f * t) + .25 * np.sin(2 * np.pi * f * 4.0 * t) * np.exp(-t / .05)) * env(n, .002, dur * .4)
def bass(f, dur=.3):
    n = int(SR * dur); t = T(n); return np.tanh(1.5 * np.sin(2 * np.pi * f * t)) * env(n, .004, dur * .45)
def noise(n): return rs.randn(n)
def hat(dur=.05): n = int(SR * dur); return hp(noise(n), 7000) * env(n, .001, dur * .3)
def kick(): n = int(SR * .25); t = T(n); f = 50 + 90 * np.exp(-t / .03); return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .002, .09)
def snap(): n = int(SR * .12); return bp(noise(n), 1500, 5000) * env(n, .001, .03)

# ---------------- MUSIC ----------------
mus = np.zeros(N)
BPM = 112; B = 60 / BPM
# chord progression (C major bouncy): C  Am  F  G
prog_bright = [(48, [60, 64, 67]), (45, [57, 60, 64]), (41, [57, 60, 65]), (43, [59, 62, 67])]
prog_dark = [(45, [57, 60, 64]), (41, [56, 60, 65]), (45, [57, 60, 64]), (40, [56, 59, 64])]
mel_a = [72, None, 76, 74, 72, None, 67, None, 69, 72, None, 69, 67, None, None, None]
mel_b = [72, 74, 76, None, 79, 76, 74, None, 72, None, 74, 72, 69, None, 67, None]
DARK0, DARK1 = 33.95, 42.68
t = 0.0; bar = 0
while t < 60.4:
    dark = DARK0 <= t < DARK1
    root, ch = (prog_dark if dark else prog_bright)[bar % 4]
    for beat in range(4):
        tb = t + beat * B
        if tb >= 60.4: break
        if dark:
            if beat in (0, 2): add(mus, bass(mid(root - 12), .7), tb, .5)
            add(mus, mallet(mid(ch[beat % 3] + 12), 1.0), tb, .1)
        else:
            add(mus, bass(mid(root - 12 + (7 if beat % 2 else 0)), .3), tb, .55)
            add(mus, kick(), tb, .45 if beat in (0, 2) else 0)
            if beat in (1, 3): add(mus, snap(), tb, .22)
            for e in range(2): add(mus, hat(), tb + e * B / 2, .12 if e else .07)
            for k, n in enumerate(ch): add(mus, pluck(mid(n), .22, .6), tb + B / 2 + k * .004, .1)
    if not dark:
        mel = mel_a if bar % 2 == 0 else mel_b
        for i, n in enumerate(mel):
            if n is not None: add(mus, mallet(mid(n), .45), t + i * B / 4, .16)
    t += 4 * B; bar += 1
mus = lp(mus, 9000)
# ending sting
for k, n in enumerate([72, 76, 79, 84]): add(mus, mallet(mid(n), 1.6), 60.35 + k * .06, .25)
add(mus, bass(mid(36), 1.2), 60.35, .6)

# ---------------- SFX ----------------
fx = np.zeros(N)
def wav(name, a=0, b=None):
    x, sr = sf.read('sfx/' + name + '.wav'); x = x[int(a * sr): int(b * sr) if b else None]; return x
def whoosh(dur=.35, up=True):
    n = int(SR * dur); x = noise(n); t = T(n); f = np.linspace(400, 3500, n) if up else np.linspace(3500, 400, n)
    out = np.zeros(n); ch = 2048
    for i in range(0, n, ch): seg = x[i:i + ch]; fc = f[i]; out[i:i + ch] = bp(np.concatenate([np.zeros(256), seg]), fc * .6, min(fc * 1.6, 18000))[256:256 + len(seg)]
    return out * np.sin(np.pi * t / dur) ** 2
def bellding(f=1320, dur=1.5): n = int(SR * dur); t = T(n); return (np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t / .2) + .3 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t / .08)) * env(n, .002, .5)
def chime(base=1568, n=4, gap=.05): out = np.zeros(int(SR * 1.5)); [add(out, mallet(base * 2 ** (k * 4 / 12), .8), k * gap, .5) for k in range(n)]; return out
def pop(f=600): n = int(SR * .12); t = T(n); fr = f * (1 + 2 * np.exp(-t / .02)); return np.sin(2 * np.pi * np.cumsum(fr) / SR) * env(n, .001, .04)
def tick(): n = int(SR * .03); return bp(noise(n), 2000, 6000) * env(n, .0005, .006)
def tap(): n = int(SR * .06); return lp(noise(n), 1800) * env(n, .001, .015)
def step(): n = int(SR * .09); t = T(n); return (lp(noise(n), 900) + np.sin(2 * np.pi * 90 * t)) * env(n, .002, .03)
def jackhammer(dur): n = int(SR * dur); t = T(n); m = (np.sin(2 * np.pi * 24 * t) > 0).astype(float); return lp(noise(n), 2500) * m * .8 + np.sin(2 * np.pi * 70 * t) * m * .5
def whistle(notes, t0, buf, g=.18):
    for i, (n, d) in enumerate(notes):
        nn = int(SR * d); t = T(nn); f = mid(n) * (1 + .01 * np.sin(2 * np.pi * 6 * t)); x = (np.sin(2 * np.pi * np.cumsum(f) / SR) + .05 * noise(nn)) * np.minimum(1, t / .03) * np.minimum(1, (d - t) / .05)
        add(buf, x, t0, g); t0 += d
def coins(): out = np.zeros(int(SR * 1.2)); [add(out, mallet(2600 + 900 * rs.rand(), .25), k * .05 + rs.rand() * .03, .35) for k in range(14)]; return out
def boing(): n = int(SR * .5); t = T(n); f = 220 + 160 * np.sin(2 * np.pi * 9 * t) * np.exp(-t / .2); return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .005, .2)

# whooshes on cuts
cuts = [1.40, 3.35, 5.55, 7.32, 9.05, 10.40, 11.85, 13.66, 16.19, 17.95, 19.89, 22.24, 23.30, 24.35, 26.14, 28.75, 30.97, 33.95, 36.70, 39.07, 39.90, 40.97, 42.68, 44.11, 44.95, 45.92, 48.56, 50.20, 52.43, 54.20, 56.23, 58.63]
for c in cuts: add(fx, whoosh(.32), c - .16, .22)
# C1 city
add(fx, lp(wav('murmur_0', 2, 4), 3000), 0, .25); add(fx, whoosh(1.1), .1, .25)
# C2 bell + papers
add(fx, bellding(2093, 1.2), 1.5, .35); add(fx, wav('paper_1', 0, 2.0), 1.45, .55)
for k in range(10): add(fx, hp(noise(int(SR * .08)), 3000) * env(int(SR * .08), .002, .03), 1.6 + k * .17, .12)
# C3 crowbar clang + rattle
add(fx, wav('metalclang_0', 0, 1.2), 4.42, .45)
for k in range(8): add(fx, tick(), 4.5 + k * .05, .3)
# C4 taps
for k in range(14): add(fx, tap(), 5.62 + k * .125 + (k % 3) * .01, .5)
# C5 watches ticking
add(fx, wav('clock_0', 0, 1.7), 7.35, .35)
for k in range(4): add(fx, pop(900), 7.32 + .2 + k * .32, .12)
# C6 hurried steps + door bang
for k in range(6): add(fx, step(), 9.1 + k * .16, .5)
add(fx, wav('doorbang_1'), 9.95, .45)
# C7 stairs running
for k in range(18): add(fx, step(), 10.45 + k * .078, .45)
add(fx, whoosh(1.3), 10.45, .2)
# C8 panting (breathy noise pulses) + boing
for k in range(5): n = int(SR * .18); add(fx, bp(noise(n), 400, 2000) * np.sin(np.pi * T(n) / .18), 11.95 + k * .2, .18)
add(fx, pop(500), 12.8, .25)
# C9 blueprint unroll
add(fx, wav('paper_0', 0, .8), 13.75, .5)
# C10 slam + hat boing
add(fx, wav('thud_0', 0, .7), 16.4, .8); add(fx, kick(), 16.4, .6); add(fx, boing(), 17.05, .35); add(fx, pop(700), 17.1, .3)
add(fx, coins()[:int(SR * .6)], 17.15, .4)
# C11 jackhammer + page flips
add(fx, jackhammer(1.9), 17.98, .28)
for k in range(7): add(fx, hp(noise(int(SR * .1)), 2500) * env(int(SR * .1), .002, .04), 18.0 + k * .277, .22)
add(fx, pop(800), 18.3, .2)
# C12 steps + glint
for k in range(10): add(fx, step(), 20.0 + k * .23, .3)
add(fx, chime(2093, 3, .04), 20.6, .2)
# C13 screw squeak + sparkle
for k in range(5): n = int(SR * .09); t = T(n); add(fx, np.sin(2 * np.pi * (1800 + 600 * np.sin(2 * np.pi * 11 * t)) * t) * env(n, .005, .05), 22.3 + k * .14, .06)
add(fx, chime(2637, 4, .035), 22.9, .22)
# C14 tap tap
add(fx, tap(), 23.6, .4); add(fx, tap(), 23.75, .4)
# C15 mop swish + whistle
for k in range(4): add(fx, whoosh(.3), 24.4 + k * .42, .12)
whistle([(76, .2), (79, .2), (84, .35), (79, .25), (81, .35)], 24.5, fx, .1)
# C16/17 pills + cards
add(fx, pop(700), 26.25, .3); add(fx, whoosh(.5, False), 27.5, .25); add(fx, pop(500), 27.5, .3)
add(fx, pop(900), 29.7, .3); add(fx, hp(noise(int(SR * .3)), 2500) * env(int(SR * .3), .01, .1), 30.0, .15)
# C18 machinery hum + stopwatch + stamp
n = int(SR * 3.0); add(fx, lp(noise(n), 200) * .6 + np.sin(2 * np.pi * 60 * T(n)) * .2, 30.97, .2)
add(fx, pop(800), 31.3, .3); add(fx, pop(800), 31.9, .3); add(fx, kick(), 32.7, .7); add(fx, wav('thud_1', 0, .5), 32.7, .4)
# C19-C22 the waiting: hum + slow ticks
n = int(SR * 8.7); add(fx, lp(noise(n), 300) * .35 + np.sin(2 * np.pi * 55 * T(n)) * .15, 33.95, .25)
for k in range(9): add(fx, tick(), 34.2 + k * .95, .35)
# lock-on beeps
for k in range(3): nb = int(SR * .07); add(fx, np.sin(2 * np.pi * 1760 * T(nb)) * env(nb, .002, .05), 39.92 + k * .09, .18)
# dragging ticks (slow, pitched down)
for k in range(2): add(fx, lp(tick(), 1500), 41.1 + k * .8, .6)
# C23 sparkle reveal
add(fx, chime(1568, 4, .05), 42.95, .3)
# C24 poof
n = int(SR * .5); add(fx, lp(noise(n), 1500) * env(n, .005, .12), 44.25, .5); add(fx, chime(2349, 3, .03), 44.3, .2)
# C25 heads turn pops
for k in range(4): add(fx, pop(500 + k * 150), 45.92 + .3 + k * .5, .3)
# C26 sparkle
add(fx, chime(2637, 3, .04), 48.7, .2)
# C27 coins
add(fx, coins(), 50.3, .45); add(fx, bellding(1760, .8), 50.25, .25)
# C28 fanfare chime
add(fx, chime(1047, 4, .07), 52.8, .35)
# C29 question boing
add(fx, boing(), 54.95, .35)
# C30 elevator ding + whistle
add(fx, bellding(1319, 1.4), 56.25, .45); add(fx, bellding(1047, 1.4), 56.5, .4); add(fx, whoosh(.6), 56.3, .2)
whistle([(79, .18), (81, .18), (83, .18), (84, .4), (83, .2), (79, .4)], 56.9, fx, .09)
# C31 comb strokes + wink ting
for k in range(5): add(fx, hp(noise(int(SR * .12)), 4000) * env(int(SR * .12), .01, .04), 58.7 + k * .45, .12)
add(fx, chime(3136, 2, .05), 59.9, .3)

# ---------------- VO ----------------
vo, vsr = sf.read('vo.wav'); vo = resample_poly(vo, 147, 80); vo = vo / np.max(np.abs(vo)) * .9
vob = np.zeros(N); add(vob, vo, 0)
# duck music under voice
e = np.abs(vob); win = int(SR * .25); e = np.convolve(e, np.ones(win) / win, 'same'); duck = 1 - .45 * np.clip(e / .08, 0, 1)
mix = vob * 1.0 + mus * .55 * duck + fx * .8
mix = np.tanh(mix * 1.05) * .92
mix[-int(SR * .4):] *= np.linspace(1, 0, int(SR * .4))
print('peak', np.max(np.abs(mix)))
sf.write('mix.wav', np.stack([mix, mix], 1).astype(np.float32), SR)
