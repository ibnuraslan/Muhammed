"""VenomMan v002 SFX bed: every sound is SYNTHESISED here with numpy (our own work, CC0), placed on the event frames
that 02_animate.py exports (<blend>_events.json). Subtle, under the VO: peaks are normalised to -20 dBFS
(about 12+ dB under a VO peaking near -6 dBFS) and the bed is ducked further while the VO speaks (when a VO is given).
python3 sfx.py <events.json> <out.wav> [vo.wav]"""
import sys, json, wave
import numpy as np
SR = 48000; FPS = 60
ev = json.load(open(sys.argv[1])); OUT = sys.argv[2]; VO = sys.argv[3] if len(sys.argv) > 3 else None
N = int((ev["end"] + 60) / FPS * SR)
bed = np.zeros(N)
rng = np.random.default_rng(13)
def t(f): return int((f - 1) / FPS * SR)
def env(n, a=0.005, r=0.1):
    e = np.ones(n); na = max(1, int(a * SR)); nr = max(1, min(n - na, int(r * SR)))
    e[:na] = np.linspace(0, 1, na); e[-nr:] *= np.linspace(1, 0, nr) ** 2; return e
def lp(x, k):                       # one-pole low-pass, k in (0,1): smaller = darker
    y = np.empty_like(x); acc = 0.0
    for i in range(len(x)): acc += k * (x[i] - acc); y[i] = acc
    return y
def hp(x, k): return x - lp(x, k)
def put(x, f, g=1.0):
    i = t(f) if f > 0 else 0
    if i >= N: return
    x = x[:N - i]; bed[i:i + len(x)] += x * g
def noise(sec): return rng.standard_normal(int(sec * SR))
# --- sound designs
def hiss(sec=0.9, g=1.0):
    x = hp(noise(sec), 0.35); return x * env(len(x), 0.08, sec * 0.6) * g
def whoosh(sec=0.45, up=True):
    n = int(sec * SR); x = noise(sec); y = np.zeros(n); acc = 0.0
    for i in range(n):
        u = i / n; k = 0.02 + 0.25 * (u if up else 1 - u); acc += k * (x[i] - acc); y[i] = acc
    return y * np.sin(np.pi * np.linspace(0, 1, n)) ** 1.5 * 3
def thump(freq=55, sec=0.25):
    tt = np.arange(int(sec * SR)) / SR; f = freq * (1 + 1.5 * np.exp(-tt * 30))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 14)
def plink(freq=1400, sec=0.25):
    tt = np.arange(int(sec * SR)) / SR; f = freq * (1 + 0.6 * np.exp(-tt * 60))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 22) * 0.6
def ping(freq=2400, sec=0.6):
    tt = np.arange(int(sec * SR)) / SR
    return (np.sin(2 * np.pi * freq * tt) + 0.4 * np.sin(2 * np.pi * freq * 2.76 * tt)) * np.exp(-tt * 8) * 0.25
def tick(sec=0.012):
    x = hp(noise(sec), 0.5); return x * np.exp(-np.arange(len(x)) / (0.002 * SR))
def page(sec=0.22):
    x = hp(noise(sec), 0.2); return x * env(len(x), 0.01, 0.15) * (0.5 + 0.5 * np.sin(np.linspace(0, 9, len(x))) ** 2)
def rattle(sec):
    n = int(sec * SR); tt = np.arange(n) / SR
    am = (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 48 * tt))) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.7 * tt))
    return hp(noise(sec), 0.45) * am * env(n, 0.15, 0.4) * 0.6
def chirp(f0=3200):
    sec = 0.09; tt = np.arange(int(sec * SR)) / SR
    return np.sin(2 * np.pi * (f0 * tt + 9000 * tt * tt)) * np.sin(np.pi * tt / sec) * 0.25
def squelch(sec=0.18):
    x = lp(noise(sec), 0.08); return x * env(len(x), 0.01, 0.12) * 4
# --- placement
put(hiss(1.1, 1.4), 1); put(whoosh(0.25), 1, 0.8)                  # the cobra lunges
for f in ev["membrane"]: put(thump(140, 0.15), f, 0.9); put(squelch(0.12), f, 0.6)
for f in ev["drops"]: put(plink(1250 + 90 * (f % 5)), f, 0.7)
for f in ev["cobra_hiss"]: put(hiss(0.8, 0.6), f)
for f in ev["flash"]: put(whoosh(0.55, up=True), f - 28, 0.9)
for f in ev["inject"]: put(squelch(0.25), f, 0.5)
for f in ev["draw"]: put(squelch(0.3), f, 0.35)
for a, b in ev["vessel"]:                                           # heartbeat lub-dub + the flow
    f = a + 5
    while f < b - 10:
        put(thump(48, 0.35), f, 1.0); put(thump(42, 0.3), f + 14, 0.7); f += 52
    flow = lp(noise((b - a) / FPS), 0.01); flow *= np.abs(np.sin(np.linspace(0, np.pi * (b - a) / 52, len(flow)))) * 6
    put(flow, a, 0.5)
for f in ev["catch"]: put(ping(2000 + 300 * (f % 4)), f, 0.8)
for f in ev["pages"]: put(page(), f, 0.7)
n0, n1 = ev["counter"]; f = n0
while f < n1:
    put(tick(), f, 0.5); f += max(2, int(9 * (1 - (f - n0) / (n1 - n0)) + 2))
ya, yb = ev["yard"]
for f in range(ya + 20, yb, 37):                                    # birds, sparse
    if rng.random() < 0.6:
        for k in range(rng.integers(2, 4)): put(chirp(2800 + rng.integers(0, 900)), f + 5 * k, 0.5)
ra, rb = ev["rattle"]; put(rattle((rb - ra) / FPS), ra, 0.35)
bt = ev["bites"]
for f in bt[:-1]: put(hiss(0.4, 0.8), f - 14, 0.6); put(thump(140, 0.08), f, 0.45)          # the montage bites: implied
f = bt[-1]; put(hiss(0.7, 0.8), f - 40); put(whoosh(0.14), f - 6, 1.2); put(thump(95, 0.16), f, 1.0)   # the rattlesnake strike
for f in ev.get("glides", [b - 72 for b in bt]):     # bodies sliding through the sand
    x = lp(noise(0.95), 0.12) * 5; x *= env(len(x), 0.2, 0.4) * (0.6 + 0.4 * np.sin(np.linspace(0, 18, len(x))) ** 2); put(x, f, 0.5)
put(whoosh(0.4, up=False), ev["shrug"], 0.3)
g0, g1 = ev["shield"]                                                # the shield: a soft rising shimmer of pings
for k, f in enumerate(range(g0, g1, 14)):
    put(ping(1600 * 2 ** ((k % 8) / 12.0), 0.8), f, 0.45)
la, lb = ev["lab"]; put(ping(3000, 0.9), la + 2, 0.6)
# --- level: peaks at -20 dBFS; duck under the VO if given
bed /= max(1e-9, np.abs(bed).max()); bed *= 10 ** (-20 / 20)
if VO:
    with wave.open(VO) as w:
        v = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(float) / 32768.0
        ch = w.getnchannels(); sr = w.getframerate()
    v = v.reshape(-1, ch).mean(1)
    if sr != SR: v = np.interp(np.arange(int(len(v) * SR / sr)) * sr / SR, np.arange(len(v)), v)
    e = np.abs(v); k = int(0.05 * SR); e = np.convolve(e, np.ones(k) / k, mode="same")
    duck = 1 - 0.45 * np.clip(e / max(1e-6, e.max()) * 4, 0, 1)
    duck = np.pad(duck, (0, max(0, N - len(duck))), constant_values=1)[:N]; bed *= duck
out = (np.clip(bed, -1, 1) * 32767).astype(np.int16)
with wave.open(OUT, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(out.tobytes())
print("SFX_OK", OUT, round(N / SR, 2), "s")
