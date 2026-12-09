"""MeteorDagger v001: synthesised SFX bed (all sounds generated here: CC0 by construction).
python3 05_sfx.py <anchors.json> <vo.mp3> <out_sfx.wav> <out_mix.wav>
Events are placed on the ORIGINAL build frames and warped through the VO anchors, so they land on the picture.
SFX peaks sit ~12 dB under the voice peak and duck a further 6 dB while the voice speaks."""
import sys, json, subprocess, wave
import numpy as np
AN = json.load(open(sys.argv[1])); VO, OUT, MIX = sys.argv[2], sys.argv[3], sys.argv[4]
SR = 48000; P = [(o, n) for o, n, _ in AN["anchors"]]; END = AN["end"]
def warp(x):
    for (a0, b0), (a1, b1) in zip(P, P[1:]):
        if x <= a1: return b0 + (x - a0) * (b1 - b0) / (a1 - a0)
    return P[-1][1] + (x - P[-1][0])
def t_of(old_frame): return (warp(old_frame) - 1) / 60.0
N = int((END / 60.0 + 0.5) * SR); bed = np.zeros(N)
rng = np.random.default_rng(3)
def env(n, a, d):
    e = np.ones(n); a = max(1, int(a * SR)); d = max(1, int(d * SR))
    e[:a] = np.linspace(0, 1, a); e[-d:] *= np.linspace(1, 0, d); return e
def lp(x, k):   # one-pole low-pass (exponential kernel, FFT convolution), k in (0,1): smaller = darker
    tau = 1.0 / k; n = int(min(len(x), max(8, 6 * tau))); h = k * (1 - k) ** np.arange(n)
    L = len(x) + n - 1; F = 1 << (L - 1).bit_length()
    return np.fft.irfft(np.fft.rfft(x, F) * np.fft.rfft(h, F), F)[:len(x)]
def hp(x, k): return x - lp(x, k)
def put(t, x, g=1.0):
    i = int(t * SR); j = min(N, i + len(x))
    if i < N and j > i: bed[i:j] += g * x[:j - i]
def noise(sec): return rng.standard_normal(int(sec * SR))
def tone(f, sec, decay):
    t = np.arange(int(sec * SR)) / SR; return np.sin(2 * np.pi * f * t) * np.exp(-t / decay)
# ---- sound recipes
def crackle(sec, rate=18):
    x = np.zeros(int(sec * SR))
    for _ in range(int(sec * rate)):
        i = rng.integers(0, len(x) - 400); x[i:i + 300] += rng.standard_normal(300) * np.exp(-np.arange(300) / 40) * rng.uniform(0.2, 1)
    return hp(x, 0.3) + 0.15 * lp(noise(sec), 0.01) * env(int(sec * SR), 0.3, 0.3)
def tear(sec):
    x = noise(sec); grit = (rng.random(len(x)) < 0.02) * rng.standard_normal(len(x)) * 3
    return lp(hp(x + grit, 0.2), 0.35) * env(len(x), 0.05, 0.3) * 0.6
def shing():
    return sum(tone(f, 1.2, 0.35) for f in (2950, 4410, 6020)) / 3 * env(int(1.2 * SR), 0.005, 0.6)
def whoosh(sec, dark=0.05):
    x = lp(noise(sec), dark); e = np.sin(np.linspace(0, np.pi, len(x))) ** 2; return x * e * 4
def wind(sec):
    x = lp(noise(sec), 0.004); m = 0.6 + 0.4 * np.sin(np.linspace(0, 7, len(x))); return x * m * env(len(x), 0.8, 0.8) * 6
def clang(bright=1.0):
    t = np.arange(int(0.9 * SR)) / SR
    x = sum(np.sin(2 * np.pi * f * t) * np.exp(-t / d) * a for f, d, a in ((812, 0.25, 1), (1567, 0.18, 0.6), (2433, 0.12, 0.5 * bright), (3790, 0.08, 0.4 * bright)))
    thud = lp(noise(0.9), 0.05) * np.exp(-t / 0.03) * 2
    return (x + thud) * 0.5
def beep(f, sec=0.12): return tone(f, sec, 1.0) * env(int(sec * SR), 0.005, 0.03) * 0.5
def sweep(sec, f0, f1):
    t = np.arange(int(sec * SR)) / SR; ph = 2 * np.pi * np.cumsum(np.linspace(f0, f1, len(t))) / SR
    return np.sin(ph) * env(len(t), 0.1, 0.2) * 0.25
def rumble(sec): return lp(noise(sec), 0.002) * env(int(sec * SR), 0.5, 0.3) * 18
def boom():
    t = np.arange(int(3.0 * SR)) / SR
    return (lp(noise(3.0), 0.003) * 30 * np.exp(-t / 0.9) + np.sin(2 * np.pi * 42 * t) * np.exp(-t / 0.6) * 0.9) * env(len(t), 0.004, 0.5)
def shimmer(sec):
    t = np.arange(int(sec * SR)) / SR; return sum(np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) for f in (1760, 2217, 2637, 3520)) / 4 * env(len(t), 0.3, 0.8) * 0.3
# ---- placement (original build frames)
put(t_of(1), crackle(t_of(492) - t_of(1)), 0.25)                 # tomb torches (tomb shots only)
put(t_of(5), tear(t_of(200) - t_of(5)), 0.5)                     # the linen peel
put(t_of(205), shing(), 0.35)                                     # the iron blade revealed
put(t_of(430), shing(), 0.25)                                     # blade macro
put(t_of(470), whoosh(0.6, 0.08), 0.3)                            # into the torch fire
put(t_of(493), wind(t_of(760) - t_of(493)), 0.35)                 # wind over the sand, time-lapse
for f0, f1, br in ((700, 1012, 0.7), (2038, 2205, 1.0)):          # hammer on the anvil (bronze, then hot iron)
    f = f0
    while f + 26 <= f1:
        put(t_of(f + 26), clang(br), 0.4); f += 26
put(t_of(1000), whoosh(0.4, 0.15), 0.15); put(t_of(1225), whoosh(0.4, 0.15), 0.15)   # blade match moves
put(t_of(1262), beep(1320), 0.5); put(t_of(1262), sweep(t_of(1420) - t_of(1262), 300, 900), 0.6)   # scanner
put(t_of(1425), beep(1760, 0.25), 0.5)                            # the pattern appears
put(t_of(1690), rumble(t_of(1771) - t_of(1690)), 0.5)             # atmospheric entry
put(t_of(1762), whoosh(0.5, 0.12), 0.5)
put(t_of(1771), whoosh(t_of(1935) - t_of(1771), 0.04), 0.7)       # the streak over the desert
put(t_of(1932), boom(), 0.9)                                      # IMPACT
put(t_of(2038), crackle(t_of(2205) - t_of(2038), 30), 0.3)        # forge fire
put(t_of(2201), crackle(t_of(2318) - t_of(2201)), 0.2)            # back in the tomb
put(t_of(2390), shimmer(1.4), 0.5)                                # the shooting star
put(t_of(2318), wind(t_of(2545) - t_of(2318)), 0.15)              # night air
# ---- levels: SFX peak 12 dB under the VO peak, ducked 6 dB while the voice speaks
raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", VO, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"])
vo = np.frombuffer(raw, np.float32).astype(np.float64); vo = np.pad(vo, (0, max(0, N - len(vo))))[:N]
vpk = np.max(np.abs(vo)); win = int(0.05 * SR)
ve = np.sqrt(np.convolve(vo ** 2, np.ones(win) / win, mode="same")); speaking = ve > vpk * 0.05
duck = np.convolve(speaking.astype(float), np.ones(int(0.15 * SR)) / int(0.15 * SR), mode="same")
bed *= (1 - 0.5 * np.clip(duck, 0, 1))
bed *= (vpk * 10 ** (-12 / 20)) / max(1e-9, np.max(np.abs(bed)))
def wav(path, x):
    x = np.clip(x, -1, 1); w = wave.open(path, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((x * 32767).astype(np.int16).tobytes()); w.close()
wav(OUT, bed); wav(MIX, vo + bed)
print("SFX", OUT, "len %.2f s" % (N / SR), "VO peak %.3f SFX peak %.3f (%.1f dB under)" % (vpk, np.max(np.abs(bed)), 20 * np.log10(vpk / np.max(np.abs(bed)))))
