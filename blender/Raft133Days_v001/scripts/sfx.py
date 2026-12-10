"""Synthesised SFX bed for C23 (no samples -> CC0). python3 sfx.py out.wav [end_frame] [anchors.json]
Event frames are film frames at 60 fps (blocking timing); remap with anchors after a VO retime."""
import numpy as np, wave, sys, json
SR = 48000; FPS = 60
out = sys.argv[1]; END = int(sys.argv[2]) if len(sys.argv) > 2 else 3324
N = int(END / FPS * SR) + SR
rng = np.random.default_rng(23)
mix = np.zeros(N)
def t2s(f): return int((f - 1) / FPS * SR)
def band(x, lo, hi):
    X = np.fft.rfft(x); fr = np.fft.rfftfreq(len(x), 1 / SR)
    m = ((fr >= lo) & (fr <= hi)).astype(float)
    # soft edges
    return np.fft.irfft(X * m, len(x))
def noise(n): return rng.standard_normal(n)
def env(n, a, d, shape=3.0):
    t = np.arange(n) / SR; e = np.minimum(1, t / max(a, 1e-4)) * np.exp(-np.maximum(0, t - a) / max(d, 1e-4) * shape / 3)
    return e
def add(f, sig, gain):
    i = t2s(f); j = min(N, i + len(sig)); mix[i:j] += sig[: j - i] * gain
def splash(f, size=1.0, g=0.5):
    n = int(SR * (0.5 + 0.6 * size)); s = band(noise(n), 300, 9000) * env(n, 0.01, 0.25 * size)
    s += band(noise(n), 80, 600) * env(n, 0.005, 0.12 * size) * 0.8
    add(f, s, g)
def thump(f, freq=70, dur=0.35, g=0.6):
    n = int(SR * dur); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * freq * t * (1 - 0.4 * t / dur)) * env(n, 0.003, dur * 0.4) + band(noise(n), 100, 2500) * env(n, 0.001, 0.03) * 0.5
    add(f, s, g)
def twang(f, g=0.35):
    n = int(SR * 0.9); t = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * fr * t) / (k + 1) for k, fr in enumerate((620, 1290, 2010, 2780))) * np.exp(-t * 6) * (1 + 0.4 * np.sin(2 * np.pi * 9 * t))
    add(f, s, g)
def scrape(f, dur=0.15, g=0.15, lo=1500, hi=7000):
    n = int(SR * dur); add(f, band(noise(n), lo, hi) * env(n, 0.02, dur * 0.6), g)
def whoosh(f, dur=0.5, g=0.25):
    n = int(SR * dur); t = np.arange(n) / SR; e = np.sin(np.pi * t / dur) ** 2
    add(f, band(noise(n), 200, 3000) * e, g)
def bubbles(f, dur=0.8, g=0.2, k=14):
    n = int(SR * dur); s = np.zeros(n)
    for _ in range(k):
        i = rng.integers(0, n - 4000); fr = rng.uniform(300, 900); m = int(SR * 0.04); t = np.arange(m) / SR
        s[i:i + m] += np.sin(2 * np.pi * fr * (1 + 3 * t) * t) * np.exp(-t * 80)
    add(f, s, g)
def gull(f, g=0.18):
    n = int(SR * 0.7); t = np.arange(n) / SR
    fr = 1400 + 900 * np.sin(np.pi * t / 0.7) ** 0.5 - 600 * t
    ph = 2 * np.pi * np.cumsum(fr) / SR; s = (np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.25 * np.sin(3 * ph)) * env(n, 0.03, 0.4) * (0.7 + 0.3 * np.sin(2 * np.pi * 28 * t))
    add(f, s, g)
def flaps(f0, f1, rate=9, g=0.12):
    f = f0
    while f < f1: scrape(f, 0.07, g, 150, 1800); f += FPS / rate
def boom(f, g=0.9):
    n = int(SR * 4.0); t = np.arange(n) / SR
    s = band(noise(n), 20, 220) * env(n, 0.01, 1.6) * 1.6 + band(noise(n), 200, 4000) * env(n, 0.005, 0.4) * 0.5
    add(f, s, g)
def crackle(f0, f1, g=0.06):
    for f in range(f0, f1, 3):
        if rng.random() < 0.5: n = int(SR * 0.01); add(f + rng.integers(0, 3), band(noise(n), 1500, 8000) * env(n, 0.0005, 0.006), g * rng.uniform(0.3, 1))
    n = t2s(f1) - t2s(f0); add(f0, band(noise(n), 60, 400) * 0.25 * np.minimum(1, np.arange(n) / SR / 1.5), g)
def engine(f0, f1, g=0.12, rise=True):
    n = t2s(f1) - t2s(f0); t = np.arange(n) / SR; fr = 38 + 4 * np.sin(2 * np.pi * 0.3 * t)
    ph = 2 * np.pi * np.cumsum(fr) / SR
    s = (np.sin(ph) + 0.6 * np.sin(2 * ph) + 0.4 * np.sin(3 * ph)) * (1 + 0.3 * np.sin(2 * np.pi * 6.5 * t))
    s += band(noise(n), 80, 500) * 0.3
    e = np.minimum(1, t / (t[-1] * 0.75)) if rise else np.ones(n); add(f0, s * e, g)
# ---------------- ocean bed (lapping), muted under water
UNDER = [(470, 856), (1508, 1800)]
n = N; bed = band(noise(n), 100, 1600); t = np.arange(n) / SR
lap = 0.55 + 0.45 * np.sin(2 * np.pi * 0.23 * t) * np.sin(2 * np.pi * 0.11 * t + 1)
bed *= lap
under = band(noise(n), 30, 260) * 0.9
g = np.ones(n)
for a, b in UNDER:
    i, j = t2s(a), t2s(b); r = int(0.05 * SR); g[i:j] = 0; g[i - r:i] = np.linspace(1, 0, r); g[j:j + r] = np.linspace(0, 1, r)
mix += bed * g * 0.09 + under * (1 - g) * 0.12
# ---------------- events
for f in (40, 90, 120): scrape(f, 0.1, 0.08, 2500, 9000)          # spring scraping in the tube
twang(150); twang(200, 0.15)
for f in range(270, 337, 11): scrape(f, 0.12, 0.07, 3000, 10000)   # bending the wire
whoosh(425, 0.45, 0.22); splash(468, 0.5, 0.35)
bubbles(470, 0.6, 0.12); bubbles(534, 0.6, 0.2); whoosh(548, 0.3, 0.1)
splash(598, 0.4, 0.2); bubbles(604, 0.8, 0.12)
whoosh(790, 0.6, 0.18); thump(824, 55, 0.4, 0.45); bubbles(824, 1.0, 0.22)
splash(852, 1.2, 0.6)
for f in (868, 878, 890, 904): thump(f, 90, 0.18, 0.35); scrape(f, 0.12, 0.1, 400, 4000)
for f in range(888, 960, 12): scrape(f, 0.18, 0.1, 1200, 6000)     # sawing
for k in range(3): scrape(968 + 34 * k + 22, 0.15, 0.07, 300, 2500) # strips slapped on the deck
gull(1240, 0.08); gull(1288, 0.14); flaps(1290, 1326); gull(1350, 0.16)
for f in (1346, 1362, 1380): scrape(f, 0.05, 0.05, 1000, 5000)      # pecks
flaps(1404, 1450, 12, 0.14); gull(1410, 0.2)
splash(1505, 0.7, 0.35); bubbles(1508, 0.8, 0.15)
whoosh(1640, 0.6, 0.15); thump(1669, 50, 0.5, 0.5); bubbles(1669, 1.0, 0.25)
splash(1802, 1.4, 0.65)
for f in (1835, 1852, 1868, 1884, 1900, 1915): thump(f, 85, 0.2, 0.3); splash(f, 0.2, 0.12)
thump(1944, 120, 0.12, 0.45); scrape(1944, 0.08, 0.2, 800, 5000)   # jaw snap
for f in (2144, 2194, 2219): thump(f, 75, 0.3, 0.7); splash(f, 0.35, 0.3)
thump(2262, 90, 0.2, 0.2)
whoosh(2405, 0.5, 0.18); whoosh(2425, 0.6, 0.12)
boom(2444, 0.95); crackle(2452, 2694, 0.08)
whoosh(2700, 0.8, 0.12); whoosh(2830, 0.8, 0.1)
for f in range(2990, 3070, 15): scrape(f, 0.12, 0.06, 2000, 9000)   # nail scratching tally marks
engine(2964, 3324, 0.14)
splash(3180, 0.5, 0.15)
# ---------------- normalise: SFX peak at -15 dBFS (~12 dB under a VO peaking near -3 dBFS)
mix = mix[: t2s(END + 1)]
mix *= 10 ** (-15 / 20) / np.max(np.abs(mix))
st = np.stack([mix, mix], 1); st = (st * 32767).astype(np.int16)
w = wave.open(out, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes()); w.close()
print("SFX", out, len(mix) / SR, "s")
