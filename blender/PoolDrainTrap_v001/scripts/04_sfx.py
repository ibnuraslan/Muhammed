"""PoolDrainTrap v001: the SFX bed (no music). Every sound is synthesised here with numpy (original work, CC0), so no
third-party samples are used. Events are placed on the film's beat frames (60 fps, frame 1 = t 0).
python3 04_sfx.py <out.wav> [end_frame] [retime.json]
retime.json (optional): [[old_frame, new_frame], ...] anchors, so the bed follows a per-beat VO retime.
Levels: peaks around -20 dBFS, so the bed sits 12+ dB under a VO normalised to about -6 dBFS peak."""
import sys, json, wave
import numpy as np
SR = 48000
out = sys.argv[1]; END = int(sys.argv[2]) if len(sys.argv) > 2 else 2600
anch = json.load(open(sys.argv[3])) if len(sys.argv) > 3 else None
def F(f):
    if anch:
        xs = [a[0] for a in anch]; ys = [a[1] for a in anch]; f = float(np.interp(f, xs, ys))
    return (f - 1) / 60.0
N = int(F(END) * SR) + SR
mix = np.zeros((N, 2))
rng = np.random.default_rng(10)
def env(n, a=0.01, r=0.2):
    t = np.arange(n) / SR; e = np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / max(r, 1e-4)); return e
def lp(x, cut):
    """one-pole low-pass"""
    a = np.exp(-2 * np.pi * cut / SR); y = np.zeros_like(x); s = 0.0
    for i in range(len(x)): s = (1 - a) * x[i] + a * s; y[i] = s
    return y
def lp_fast(x, cut):
    # cascaded moving averages approximate a low-pass cheaply
    w = max(1, int(SR / cut / 2)); k = np.ones(w) / w
    return np.convolve(np.convolve(x, k, 'same'), k, 'same')
def hp_fast(x, cut): return x - lp_fast(x, cut)
def place(sig, t, gain=1.0, pan=0.0):
    i = int(t * SR); sig = sig[: max(0, N - i)]
    l = np.cos((pan + 1) * np.pi / 4); r = np.sin((pan + 1) * np.pi / 4)
    mix[i:i + len(sig), 0] += sig * gain * l * 1.41; mix[i:i + len(sig), 1] += sig * gain * r * 1.41
def bubble(f0=None, dur=0.06):
    """a single bubble: a rising sine chirp with a fast decay (the classic Minnaert 'bloop')"""
    f0 = f0 or rng.uniform(500, 1400); n = int(dur * SR); t = np.arange(n) / SR
    ph = 2 * np.pi * np.cumsum(f0 * (1 + 2.5 * t / dur)) / SR
    return np.sin(ph) * np.exp(-t / (dur * 0.35))
def bubbles(dur, rate, gain, lowpass=3000, size=1.0):
    n = int(dur * SR); x = np.zeros(n)
    for _ in range(int(dur * rate)):
        i = rng.integers(0, max(1, n - 4000)); b = bubble(rng.uniform(380, 1300) / size, rng.uniform(0.03, 0.09) * size)
        x[i:i + len(b)] += b * rng.uniform(0.3, 1.0)
    x *= np.minimum(1, np.linspace(0, dur, n) / 0.05) * np.minimum(1, (dur - np.linspace(0, dur, n)) / (dur * 0.6))
    return lp_fast(x, lowpass) * gain
def splash(dur=0.7, big=1.0):
    n = int(dur * SR); noise = rng.standard_normal(n)
    body = lp_fast(noise, 2500 * big) * env(n, 0.005, 0.18 * big)
    hiss = hp_fast(noise, 3000) * env(n, 0.002, 0.08) * 0.4
    drops = np.zeros(n)
    for _ in range(int(25 * big)):
        i = rng.integers(int(0.05 * SR), n - 3000); b = bubble(rng.uniform(1200, 3000), 0.02); drops[i:i + len(b)] += b * 0.2
    return body + hiss + drops
def thud(freq=70, dur=0.35):
    n = int(dur * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * freq * t * (1 - 0.3 * t / dur)) * env(n, 0.003, 0.09) + lp_fast(rng.standard_normal(n), 400) * env(n, 0.002, 0.05) * 0.5
def clank(dur=0.5):
    """the plastic/metal grate tapping the floor, muffled underwater"""
    n = int(dur * SR); t = np.arange(n) / SR; x = np.zeros(n)
    for fq, a in ((410, 1.0), (1030, 0.5), (1890, 0.3)): x += a * np.sin(2 * np.pi * fq * t) * np.exp(-t / 0.07)
    return lp_fast(x + 0.3 * rng.standard_normal(n) * np.exp(-t / 0.01), 1800)
def whoosh(dur=0.8, up=True, cut=1200):
    n = int(dur * SR); x = rng.standard_normal(n); u = np.linspace(0, 1, n)
    shape = np.sin(np.pi * u) ** 2
    lo = lp_fast(x, cut * 0.4); hi = lp_fast(x, cut * 1.6)
    mixv = (hi * (u if up else 1 - u) + lo * (1 - u if up else u))
    return mixv * shape
def suction(dur=2.0):
    """a low drain gurgle: filtered noise with a slow wobble plus sub rumble"""
    n = int(dur * SR); t = np.arange(n) / SR
    x = lp_fast(rng.standard_normal(n), 260) * (0.6 + 0.4 * np.sin(2 * np.pi * 3.1 * t))
    sub = np.sin(2 * np.pi * 42 * t) * 0.5
    fade = np.minimum(1, t / 0.15) * np.minimum(1, (dur - t) / 0.4)
    return (x * 2.5 + sub) * fade
def heartbeat(dur, bpm=62, gain=1.0):
    n = int(dur * SR); x = np.zeros(n); per = 60.0 / bpm
    k = 0.0
    while k < dur - 0.4:
        for off, a in ((0.0, 1.0), (0.24, 0.65)):
            b = thud(52, 0.25) * a; i = int((k + off) * SR); x[i:i + len(b)] += b[: max(0, n - i)]
        k += per
    return lp_fast(x, 180) * gain
def tick(dur=0.04):
    n = int(dur * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 2600 * t) * 0.6 + rng.standard_normal(n) * 0.4) * np.exp(-t / 0.006)
def siren(dur, gain=1.0):
    """a distant two-tone siren (hi-lo), band-limited so it reads far away"""
    n = int(dur * SR); t = np.arange(n) / SR
    fq = np.where((t % 1.2) < 0.6, 960.0, 720.0)
    x = np.sin(2 * np.pi * np.cumsum(fq) / SR) + 0.3 * np.sin(4 * np.pi * np.cumsum(fq) / SR)
    fade = np.minimum(1, t / 0.6) * np.minimum(1, (dur - t) / 0.5)
    return lp_fast(x, 1800) * fade * gain
def door_slide(dur=0.9):
    n = int(dur * SR); t = np.arange(n) / SR
    x = lp_fast(rng.standard_normal(n), 700) * np.sin(np.pi * t / dur) ** 1.5
    return x + np.concatenate([np.zeros(n - int(0.2 * SR)), clank(0.2) * 0.2])[:n]
def bird(dur=0.35):
    n = int(dur * SR); t = np.arange(n) / SR; f0 = rng.uniform(2800, 4200)
    fq = f0 * (1 + 0.25 * np.sin(2 * np.pi * rng.uniform(14, 22) * t))
    return np.sin(2 * np.pi * np.cumsum(fq) / SR) * np.sin(np.pi * t / dur) ** 2
def ambience(dur, kind):
    n = int(dur * SR); t = np.arange(n) / SR
    if kind == "under":     # muffled pool room tone: very low, filtered
        x = lp_fast(rng.standard_normal(n), 220) * 1.2
    elif kind == "pool":    # light outdoor air + far water lapping
        x = lp_fast(rng.standard_normal(n), 900) * 0.25 + lp_fast(rng.standard_normal(n), 300) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.4 * t)) * 0.4
    else:                   # morning street air
        x = lp_fast(rng.standard_normal(n), 1200) * 0.18
    fade = np.minimum(1, t / 0.2) * np.minimum(1, (dur - t) / 0.2)
    return x * fade

# ------------------------------------------------------------------ the cue sheet (frames from the BEAT blocks in 02_animate.py)
UW = [(1, 124), (300, 1300), (1395, 1680), (1832, 1948)]      # camera underwater ranges (from 02c_camera.py keys)
for a, b in UW: place(ambience(F(b) - F(a), "under"), F(a), 0.05)
for a, b in ((124, 300), (1300, 1395), (1680, 1832), (1948, 2332)): place(ambience(F(b) - F(a), "pool"), F(a), 0.06)
place(ambience(F(2600) - F(2440), "street"), F(2440), 0.06)
# B1: leg yanked (thud + suction + bubble burst), panic bubbles, the rewind whoosh (reversed bubbles)
place(thud(60, 0.5), F(1), 0.20); place(suction(1.6), F(1), 0.07); place(bubbles(1.2, 70, 0.08), F(1), 1.0, -0.2)
place(bubbles(1.4, 50, 0.07, size=0.8), F(4), 1.0)
rew = bubbles(0.6, 90, 0.08)[::-1]; place(rew, F(100))
place(whoosh(0.55, True, 1600), F(108), 0.10)
# B2: paddle splashes, laughter is not synthesised (the VO carries it); the dunk and the goggles' plop
for f in (160, 196): place(splash(0.4, 0.5), F(f), 0.07, 0.3)
place(splash(0.7, 1.0), F(242), 0.10); place(splash(0.3, 0.4) * 0.8, F(284), 0.08, 0.2)
place(bubbles(1.0, 25, 0.06), F(286), 1.0)
# B3: the goggles tap the grate and slip through
place(clank(0.25) * 0.5, F(420), 0.10); place(clank(0.2) * 0.4, F(448), 0.08)
# B4: the dive (bubble trail), the grate lifted and dropped (clank + sand puff)
place(splash(0.6, 0.8), F(598), 0.08); place(bubbles(1.2, 45, 0.07), F(600), 1.0)
place(clank(0.4), F(690), 0.08); place(clank(0.6), F(754), 0.14); place(lp_fast(rng.standard_normal(int(0.8 * SR)), 300) * env(int(0.8 * SR), 0.01, 0.3), F(754), 0.10)
# B5: the leg sucked in (thud + suction swell), struggle bubbles, muffled heartbeat starts
place(thud(55, 0.6), F(1019), 0.22); place(suction(3.0), F(1019), 0.09); place(bubbles(1.4, 80, 0.09), F(1019), 1.0)
for f in (1030, 1080, 1130): place(bubbles(1.0, 45, 0.07, size=0.8), F(f), 1.0, 0.1)
place(heartbeat(F(1640) - F(1040), 96, 0.10), F(1040))
# B6: the adults plunge in (two splashes + bubble curtains), the heaves (low strains of water), the heartbeat slows
place(splash(0.9, 1.4), F(1204), 0.12, -0.4); place(splash(0.9, 1.4), F(1212), 0.12, 0.4)
place(bubbles(1.6, 110, 0.08), F(1208), 1.0, -0.3); place(bubbles(1.6, 110, 0.08), F(1216), 1.0, 0.3)
for fa in (1270, 1325, 1380, 1435, 1495, 1555): place(whoosh(0.6, False, 300) * 0.8, F(fa), 0.10)
place(suction(F(1640) - F(1390)), F(1390), 0.06)
place(heartbeat(F(1650) - F(1560), 50, 0.10), F(1560))
# B7: the clock ticking fast (9 minutes compressed), the final heave, breaking the surface
for k in range(60): place(tick(), F(1700) + k * (F(1800) - F(1700)) / 60.0, 0.06, -0.3)
place(thud(48, 0.7), F(1915), 0.18); place(bubbles(1.2, 90, 0.09), F(1915), 1.0)
place(splash(1.2, 1.8), F(1948), 0.14)
# B8: the whip to the deck, the stretcher wheels, the siren in the distance, the push into the light
place(whoosh(0.5, True, 1400), F(1992), 0.09)
n_ = int((F(2240) - F(2000)) * SR); wheels = lp_fast(rng.standard_normal(n_), 500) * (0.7 + 0.3 * np.sin(2 * np.pi * 9 * np.arange(n_) / SR))
place(wheels, F(2000), 0.05)
place(siren(F(2340) - F(2060), 1.0), F(2060), 0.035)
place(whoosh(0.7, True, 2200), F(2290), 0.10)
# B9: the time-lapse (soft day/night whooshes), the doors slide, birds and morning air, a gentle warm swell
for i in range(11): place(whoosh(0.18, i % 2 == 0, 900) * 0.6, F(2345) + i * (F(2436) - F(2345)) / 11.0, 0.05)
place(door_slide(0.9), F(2432), 0.08)
for k in range(7): place(bird(), F(2450) + rng.uniform(0, F(2600) - F(2450) - 0.4), 0.025, rng.uniform(-0.6, 0.6))

# ------------------------------------------------------------------ normalise to -20 dBFS peak and write
mix = mix[: int(F(END) * SR) + int(0.5 * SR)]
pk = np.max(np.abs(mix)); mix *= (10 ** (-20 / 20)) / max(pk, 1e-9)
pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
w = wave.open(out, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes()); w.close()
print("SFX_OK", out, "%.1f s" % (len(mix) / SR), "peak -20 dBFS")
