"""SpiderBiteShot v002: the SFX bed (SFX only, no music, no constant noise), aligned to frame 1 at 60 fps.
Every sound is synthesised here (numpy), so it is our own CC0 work; no third-party recordings.
Peaks sit about -18 dBFS so they stay ~12 dB under a VO peaking near -6 dBFS.
python3 05_sfx.py <out.wav> [end_frame=2749]"""
import sys, wave
import numpy as np
SR = 48000
END = int(sys.argv[2]) if len(sys.argv) > 2 else 2749
# optional 3rd arg: the VO anchors.json -> every event frame goes through the same piecewise-linear warp as the film
import json
AN = None
if len(sys.argv) > 3:
    cfg = json.load(open(sys.argv[3])); AN = [(o, n if n is not None else 1 + round(t * cfg.get("fps", 60))) for o, n, t in cfg["anchors"]]
def warp(x):
    if AN is None: return x
    if x <= AN[0][0]: return AN[0][1] + (x - AN[0][0])
    for (a0, b0), (a1, b1) in zip(AN, AN[1:]):
        if x <= a1: return b0 + (x - a0) * (b1 - b0) / (a1 - a0)
    return AN[-1][1] + (x - AN[-1][0])
N = int((END / 60.0 + 0.5) * SR)
L = np.zeros(N); R = np.zeros(N)
rng = np.random.default_rng(19)
def t_of(f): return (warp(f) - 1) / 60.0
def add(sig, f, gain=1.0, pan=0.0):
    i = int(t_of(f) * SR); j = min(N, i + len(sig))
    if j <= i: return
    s = sig[:j - i] * gain
    L[i:j] += s * np.sqrt(0.5 * (1 - pan)); R[i:j] += s * np.sqrt(0.5 * (1 + pan))
def env(n, a, d):
    e = np.ones(n); na = max(1, int(a * SR)); e[:na] = np.linspace(0, 1, na)
    e[na:] = np.exp(-np.arange(n - na) / max(1.0, d * SR)); return e
def bandnoise(dur, lo, hi):
    n = int(dur * SR); x = rng.standard_normal(n)
    X = np.fft.rfft(x); fr = np.fft.rfftfreq(n, 1 / SR); X[(fr < lo) | (fr > hi)] = 0
    y = np.fft.irfft(X, n); return y / (np.abs(y).max() + 1e-9)
def whoosh(dur, lo=300, hi=3000, rise=0.5):
    n = int(dur * SR); x = bandnoise(dur, lo, hi)
    t = np.linspace(0, 1, n); e = np.where(t < rise, (t / rise) ** 2, ((1 - t) / (1 - rise)) ** 1.5)
    return x * e
def tick(freq=2400, dur=0.05, decay=0.008):
    n = int(dur * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * freq * t) * 0.6 + bandnoise(dur, 1500, 8000) * 0.4) * np.exp(-t / decay)
def clank(dur=0.6):
    n = int(dur * SR); t = np.arange(n) / SR; y = np.zeros(n)
    for f0, a, d in ((410, 1.0, 0.12), (1130, 0.6, 0.07), (2270, 0.35, 0.04), (3460, 0.2, 0.03)):
        y += a * np.sin(2 * np.pi * f0 * t) * np.exp(-t / d)
    y += bandnoise(dur, 80, 600) * np.exp(-t / 0.03) * 0.8          # the shoe thud
    return y / np.abs(y).max()
def clap():
    dur = 0.18; n = int(dur * SR); t = np.arange(n) / SR
    return bandnoise(dur, 700, 6000) * np.exp(-t / 0.025)
def patter(dur, rate=14):
    n = int(dur * SR); y = np.zeros(n)
    k = 0.0
    while k < dur - 0.03:
        s = tick(freq=rng.uniform(3500, 6000), dur=0.02, decay=0.003) * rng.uniform(0.4, 1.0)
        i = int(k * SR); y[i:i + len(s)] += s[:n - i]; k += rng.uniform(0.6, 1.4) / rate
    return y
def blip(f0, f1, dur=0.12):
    n = int(dur * SR); t = np.arange(n) / SR; fr = np.linspace(f0, f1, n)
    return np.sin(2 * np.pi * np.cumsum(fr) / SR) * env(n, 0.005, dur / 3)
def swish(dur=0.32):
    return whoosh(dur, 2000, 9000, rise=0.35)
# ---- B1: the spider lowering on silk (a faint airy glide), the landing patter
add(whoosh(2.9, 200, 1400, rise=0.2), 1, 0.10)
add(patter(0.5, 18), 176, 0.05)
# ---- B2: eight paint strokes (bristle swish on each)
for f0 in (285, 320, 355, 390, 425, 460, 495, 530):
    add(swish(), f0, 0.10, pan=0.15)
# ---- B3: the spider walks onto the brush; the brush lifted; into the lamp (flash whoosh)
add(patter(1.6, 16), 690, 0.05)
add(whoosh(0.7, 300, 2500, rise=0.5), 870, 0.08)
add(whoosh(0.5, 600, 6000, rise=0.7), 905, 0.12)
# ---- B4: four foot plants on the aluminium ladder, a small creak with each
for f in (985, 1011, 1037, 1063):
    add(clank(), f, 0.12, pan=-0.1)
    add(bandnoise(0.25, 150, 500) * env(int(0.25 * SR), 0.05, 0.08), f + 4, 0.04)
add(whoosh(0.8, 200, 1200, rise=0.5), 1100, 0.06)         # the reach out (cloth)
# ---- B5: three taps on the brush handle, the drop down the silk, the landing, the crawl
for f in (1304, 1342, 1380):
    add(tick(1700, 0.08, 0.012), f, 0.16)
add(whoosh(1.25, 250, 2200, rise=0.6), 1405, 0.12)
add(bandnoise(0.12, 60, 400) * env(int(0.12 * SR), 0.003, 0.02), 1482, 0.10)
add(patter(1.2, 15), 1490, 0.06)
# ---- B6: the fake flinch (a jacket rustle)
add(bandnoise(0.35, 400, 4000) * env(int(0.35 * SR), 0.02, 0.09), 1624, 0.08)
# ---- B7: to the monitor, through the screen (flash whoosh + digital blip), the bite (tick + stab), the wipe (sweep)
add(whoosh(1.3, 200, 1500, rise=0.7), 1725, 0.07)
add(whoosh(0.45, 800, 7000, rise=0.8), 1798, 0.12)
add(blip(900, 1800, 0.10), 1810, 0.07)
add(blip(1200, 1200, 0.06), 1840, 0.04); add(blip(1500, 1500, 0.06), 1848, 0.04)
add(tick(3200, 0.06, 0.006), 1950, 0.14)
add(blip(600, 300, 0.25), 1952, 0.07)
sw = int(1.2 * SR); tt = np.arange(sw) / SR; fr = np.linspace(500, 2600, sw)
add(np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.sin(np.pi * tt / 1.2) * 0.6 + bandnoise(1.2, 3000, 9000) * np.sin(np.pi * tt / 1.2) * 0.3, 2005, 0.06)
add(whoosh(0.45, 800, 7000, rise=0.3), 2084, 0.12)
# ---- B8: the claps, the director and (9 frames later) her assistant, palms meeting on every contact frame
for k, f in enumerate(range(2140, 2580, 40)):
    add(clap(), f, 0.16 * rng.uniform(0.85, 1.0), pan=-0.3)
    add(clap(), f + 9, 0.14 * rng.uniform(0.85, 1.0), pan=0.3)
# ---- master: peak -18 dBFS
pk = max(np.abs(L).max(), np.abs(R).max())
g = 10 ** (-18 / 20) / pk
st = (np.stack([L, R], 1) * g * 32767).astype(np.int16)
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes())
print("SFX_OK", sys.argv[1], round(N / SR, 2), "s")
