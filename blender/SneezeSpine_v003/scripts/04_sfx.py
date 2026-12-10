"""SneezeSpine v001: the SFX bed, every sound synthesised here (own work, CC0). No music, no constant noise.
python3 04_sfx.py <timing.json> <out.wav> [vo.mp3]   (with the VO: ducked under speech, peaks set 12 dB under the voice)
Events are placed on the same beat frames the animation uses (timing.json), so a retime re-runs this too."""
import sys, json, math, subprocess, wave, os
import numpy as np
T = json.load(open(sys.argv[1])); OUT = sys.argv[2]; VO = sys.argv[3] if len(sys.argv) > 3 else None
SR = 48000
W = T["words"]; X1, X2, X3, X4, X5, X6 = T["X"]; END = T["END"]
N = int((END / 60.0 + 0.5) * SR)
L = np.zeros(N); R = np.zeros(N)
rng = np.random.default_rng(12)
def t2s(f): return int((f - 1) / 60.0 * SR)          # frame 1 = sample 0
def noise(sec): return rng.standard_normal(int(sec * SR))
def band(x, lo, hi):
    X = np.fft.rfft(x); fr = np.fft.rfftfreq(len(x), 1 / SR)
    m = ((fr >= lo) & (fr <= hi)).astype(float)
    # soft skirts
    m = np.convolve(m, np.hanning(31) / np.hanning(31).sum(), mode="same")
    return np.fft.irfft(X * m, len(x))
def env(n, a, d, shape=2.0):
    t = np.arange(n) / SR; e = np.minimum(1.0, t / max(a, 1e-4)) * np.exp(-np.maximum(0, t - a) / max(d, 1e-4) * shape)
    return e
def put(x, f, gain_db, pan=0.0):
    s = t2s(f) if isinstance(f, (int, np.integer)) or float(f).is_integer() else int((f - 1) / 60.0 * SR)
    if s < 0: x = x[-s:]; s = 0
    e = min(N, s + len(x)); x = x[:e - s] * 10 ** (gain_db / 20)
    L[s:e] += x * math.sqrt(0.5 * (1 - pan)); R[s:e] += x * math.sqrt(0.5 * (1 + pan))
def norm(x): return x / (np.max(np.abs(x)) + 1e-9)
def sine(freq, sec, phase=0.0):
    t = np.arange(int(sec * SR)) / SR; f = np.broadcast_to(freq, t.shape) if np.ndim(freq) else freq
    return np.sin(2 * np.pi * np.cumsum(np.full(t.shape, f) if not np.ndim(freq) else freq) / SR + phase)
def whoosh(sec, lo, hi, rise=True):
    n = int(sec * SR); x = noise(sec); out = np.zeros(n); steps = 12
    for i in range(steps):
        a, b = i * n // steps, (i + 1) * n // steps; u = i / (steps - 1); u = u if rise else 1 - u
        c = lo * (hi / lo) ** u; seg = band(x[a:b] if b - a > 64 else np.zeros(64), c * 0.6, c * 1.6)
        out[a:b] = seg[:b - a]
    e = np.sin(np.linspace(0, np.pi, n)) ** (1.5 if rise else 0.8)
    if rise: e *= np.linspace(0.3, 1.0, n)
    return norm(out * e)
def thump(freq=70, sec=0.35, click=0.2):
    t = np.arange(int(sec * SR)) / SR
    x = np.sin(2 * np.pi * freq * t * (1 - 0.35 * t / sec)) * np.exp(-t * 14)
    c = band(noise(sec), 200, 2500) * np.exp(-t * 90) * click
    return norm(x + c)

# 1. the sneeze in slow motion: a stretched, pitched-down "CHOO" (breathy formant burst) + the spray hiss
sec = 1.1; t = np.arange(int(sec * SR)) / SR
form = band(noise(sec), 450, 1100) * 0.8 + band(noise(sec), 1800, 3200) * 0.5 + band(noise(sec), 4000, 7000) * 0.35
voice = 0.25 * np.sin(2 * np.pi * (180 - 60 * t) * t)
e = env(len(t), 0.04, 0.35, 1.0)
put(norm((form + voice) * e), 1, -6, -0.1)
put(norm(band(noise(1.6), 3000, 12000) * env(int(1.6 * SR), 0.05, 0.6, 1.2)), 3, -16, 0.2)
# 2. the whip round her and the pain jolt (low hit + two heartbeats)
put(whoosh(0.45, 300, 2500), W["jolt"] + 6, -14, 0.5)
put(thump(55, 0.5, 0.1), W["jolt"], -9)
for k, f in enumerate((W["jolt"] + 30, W["jolt"] + 62)):
    hb = thump(48, 0.25, 0.0); put(hb, f, -15); put(hb * 0.7, f + 11, -17)
# 3. every light transition: a rising air swell into a soft low "whump"
for X in (X1, X2, X3, X4, X5, X6):
    put(whoosh(0.55, 200, 3000), X - 32, -18)
    put(thump(60, 0.45, 0.05), X, -16)
# 4. spine: the disc ruptures (wet pop + crack + squelch), the nerve throbs in pain
RUP = W["ruptured"]
put(thump(80, 0.5, 0.6), RUP, -9)
sq = band(noise(0.35), 250, 900) * env(int(0.35 * SR), 0.01, 0.12, 1.0)
put(norm(sq), RUP + 2, -14, -0.2)
cr = band(noise(0.12), 1500, 6000) * env(int(0.12 * SR), 0.002, 0.03, 1.0)
for d in (0, 3, 7): put(norm(cr), RUP + d, -16, 0.3)
def throb(f0, f1, period):
    n = t2s(f1) - t2s(f0); tt = np.arange(n) / SR
    lfo = 0.5 + 0.5 * np.cos(2 * np.pi * tt / (period / 60.0)) ** 3
    x = np.sin(2 * np.pi * 52 * tt) * 0.8 + band(noise((n + 0.5) / SR), 40, 120)[:n] * 0.6
    fade = np.minimum(1, tt / 0.3) * np.minimum(1, (tt[-1] - tt + 1e-3) / 0.3)
    return norm(x * lfo * fade)
put(throb(W["trapped"], X2, 14), W["trapped"], -20)
put(throb(X5, W["relieve"], 16), X5, -22)
# 5. living room: the knees go, she drops onto the sofa (cushion thump), pained exhale air
put(thump(95, 0.4, 0.15), W["lost_move"], -12)
put(norm(band(noise(0.5), 150, 600) * env(int(0.5 * SR), 0.01, 0.15, 1.0)), W["lost_move"], -16)
# 6. OR: a quiet heart monitor, the three lamps clunk on with a rising hum
for f in range(X3 + 10, X4 - 5, 54):
    b = sine(1000, 0.09) * env(int(0.09 * SR), 0.004, 0.05, 1.0); put(b, f, -27, 0.4)
for f in (W["three"], W["separate"], W["times"]):
    put(norm(band(noise(0.08), 800, 5000) * env(int(0.08 * SR), 0.001, 0.02, 1.0)), f - 2, -15, -0.3)
    tt = np.arange(int(0.8 * SR)) / SR
    hum = (np.sin(2 * np.pi * 120 * tt) + 0.4 * np.sin(2 * np.pi * 240 * tt)) * np.minimum(1, tt / 0.05) * np.exp(-tt * 3)
    put(norm(hum), f, -22)
# 7. bedroom: the two years tick past (a clock speeding up), the pill shimmer, the hallucination warble
f = X4 + 10; gap = 40.0
while f < W["in_bed"] - 10:
    tk = band(noise(0.03), 2000, 7000) * env(int(0.03 * SR), 0.001, 0.008, 1.0); put(norm(tk), int(f), -22, 0.2)
    f += gap; gap = max(9.0, gap * 0.9)
HL0 = X5 - 88
for k in range(16):
    fq = rng.uniform(2200, 4200); f = rng.uniform(W["halluc"] - 60, X5 - 4)
    ch = sine(fq, 0.5) * env(int(0.5 * SR), 0.005, 0.15, 1.0); put(ch, int(f), -28, rng.uniform(-0.6, 0.6))
n = t2s(X5) - t2s(HL0); tt = np.arange(n) / SR
war = np.sin(2 * np.pi * (180 + 40 * np.sin(2 * np.pi * 0.7 * tt)) * tt) + np.sin(2 * np.pi * (271 + 55 * np.sin(2 * np.pi * 0.45 * tt)) * tt)
put(norm(war * np.minimum(1, tt / 0.4) * np.minimum(1, (tt[-1] - tt + 1e-3) / 0.15)), HL0, -22)
# 8. the cage slides in (plastic scrape), the screws ratchet in, the rod clacks home; the relief: an airy fall
CG = W["cage"]
n = t2s(CG + 40) - t2s(CG - 30); tt = np.arange(n) / SR
scr = band(noise(n / SR), 1500, 4500) * (0.6 + 0.4 * rng.random(n) ** 4) * np.sin(np.linspace(0, np.pi, n))
put(norm(scr), CG - 30, -19, 0.3)
for k, base in enumerate((W["damaged"], W["damaged"] + 18)):
    for i in range(10):
        c = band(noise(0.02), 2500, 8000) * env(int(0.02 * SR), 0.0005, 0.006, 1.0); put(norm(c), base + i * 4, -23, -0.2 + 0.4 * k)
tr0 = W["damaged"] + 66
put(norm(band(noise(0.06), 1200, 6000) * env(int(0.06 * SR), 0.001, 0.02, 1.0) + 0.5 * sine(1800, 0.06) * env(int(0.06 * SR), 0.001, 0.03, 1.0)), tr0 + 22, -14)
put(whoosh(1.4, 3000, 300, rise=False), W["relieve"], -20)
# 9. park: footsteps on the path while she walks, birds now and then, a breeze carries the seeds, the sniff, the held breath
WALK0, STOP = X6 - 40, W["terrified"]
f = X6 + 4; k = 0
while f < STOP:
    st = band(noise(0.09), 600, 3500) * env(int(0.09 * SR), 0.003, 0.03, 1.0) + 0.6 * band(noise(0.09), 80, 300) * env(int(0.09 * SR), 0.002, 0.02, 1.0)
    put(norm(st), int(f), -24, -0.15 if k % 2 else 0.15); f += 20 if f < STOP - 40 else 26; k += 1
for f in (X6 + 20, X6 + 95, X6 + 170, W["sneeze_caused"] + 30, STOP + 60, END - 50):
    tt = np.arange(int(0.22 * SR)) / SR
    chirp = np.sin(2 * np.pi * (3200 + 1800 * np.sin(2 * np.pi * 9 * tt)) * tt) * env(len(tt), 0.01, 0.06, 1.0)
    put(chirp, int(f), -30, rng.uniform(-0.8, 0.8)); put(chirp, int(f) + 14, -33, rng.uniform(-0.8, 0.8))
TW = STOP - 50
put(whoosh(1.6, 250, 1200), TW - 70, -24, -0.4)
put(norm(band(noise(0.25), 1200, 5000) * env(int(0.25 * SR), 0.05, 0.08, 1.0)), TW + 6, -20)      # the sniff
put(norm(band(noise(0.35), 300, 1500) * env(int(0.35 * SR), 0.02, 0.10, 1.0)), STOP + 2, -20)      # the sharp held breath
put(norm(band(noise(0.6), 200, 900) * env(int(0.6 * SR), 0.15, 0.2, 1.0)), END - 12, -24)         # the tiny exhale

mix = np.stack([L, R], 1)
peak_target_db = -14.0
if VO:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", VO, "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout
    vo = np.frombuffer(raw, np.int16).astype(float) / 32768.0
    vo = np.pad(vo, (0, max(0, N - len(vo))))[:N]
    vpk = np.max(np.abs(vo)) + 1e-9
    k = int(0.05 * SR) | 1; en = np.sqrt(np.convolve(vo ** 2, np.ones(k) / k, mode="same")); en = en / (en.max() + 1e-9)
    duck = 1.0 - 0.5 * np.clip(en * 3, 0, 1)
    mix *= duck[:, None]
    peak_target_db = 20 * math.log10(vpk) - 12.0
mix *= 10 ** (peak_target_db / 20) / (np.max(np.abs(mix)) + 1e-9)
os.makedirs(os.path.dirname(os.path.abspath(OUT)), exist_ok=True)
with wave.open(OUT, "wb") as w_:
    w_.setnchannels(2); w_.setsampwidth(2); w_.setframerate(SR)
    w_.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
print("SFX_OK", OUT, round(N / SR, 2), "s", "peak dBFS", round(peak_target_db, 1))
