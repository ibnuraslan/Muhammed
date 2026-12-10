"""WarDogCharge v001: the SFX bed, fully synthesised (numpy only, so it is our own CC0 material; no samples).
python3 sfx.py out.wav events.json   (events.json is written by 02_animate.py next to the .blend)
Every event is tied to a film frame (60 fps, frame 1 = t 0). The mix peaks at -18 dBFS so it sits >= 12 dB under a
normalised VO; when a VO is given the bed is also ducked under speech by ffmpeg's sidechain compressor (done outside)."""
import sys, wave, math
import numpy as np
import json
EV = json.load(open(sys.argv[2]))
SR = 48000; FPS = 60; END = EV["end"]
rng = np.random.default_rng(8)
N = int((END / FPS + 0.5) * SR)
mix = np.zeros((N, 2), np.float32)
def t_of(f): return (f - 1) / FPS
def band(x, lo=None, hi=None, soft=0.15):
    """zero-phase FFT band filter with soft edges"""
    n = len(x); X = np.fft.rfft(x); fr = np.fft.rfftfreq(n, 1 / SR); g = np.ones_like(fr)
    if hi: g *= 1 / (1 + (fr / hi) ** 4)
    if lo: g *= 1 / (1 + (lo / np.maximum(fr, 1)) ** 4)
    return np.fft.irfft(X * g, n).astype(np.float32)
def env(n, a=0.002, d=0.1):
    t = np.arange(n) / SR; return (1 - np.exp(-t / max(a, 1e-4))) * np.exp(-t / d)
def put(sig, f, gain=1.0, pan=0.0):
    i = int(t_of(f) * SR)
    if i >= N: return
    sig = sig[:N - i] * gain
    l = math.cos((pan + 1) * math.pi / 4); r = math.sin((pan + 1) * math.pi / 4)
    mix[i:i + len(sig), 0] += sig * l; mix[i:i + len(sig), 1] += sig * r
def noise(sec): return rng.standard_normal(int(sec * SR)).astype(np.float32)
def sine(fq, sec, ph=0.0):
    t = np.arange(int(sec * SR)) / SR
    if callable(fq):
        return np.sin(2 * np.pi * np.cumsum(fq(t)) / SR + ph).astype(np.float32)
    return np.sin(2 * np.pi * fq * t + ph).astype(np.float32)

# ---------------- sound designs
def shot(dist=1.0):
    n = noise(0.25); c = band(n, 200, 3500 / dist) * env(len(n), 0.0005, 0.035)
    th = sine(lambda t: 90 - 40 * t, 0.25) * env(len(n), 0.001, 0.06) * 1.4
    tail = band(noise(0.25), 100, 900) * env(len(n), 0.01, 0.12) * 0.25
    return (c + th + tail) / dist
def whizz():
    n = noise(0.35); t = np.arange(len(n)) / SR
    s = band(n, 1500, 5000) * np.exp(-((t - 0.17) / 0.07) ** 2)
    return s * 0.6
def impact():
    n = noise(0.5); thud = sine(lambda t: 70 - 30 * t, 0.5) * env(len(n), 0.001, 0.08)
    grit = band(n, 400, 4000) * env(len(n), 0.001, 0.05) * 0.6
    rain = band(noise(0.5), 1500, 6000) * env(len(n), 0.08, 0.15) * 0.12      # falling dirt
    return thud * 0.9 + grit + rain
def boom():
    n = noise(2.0); return band(n, 25, 180) * env(len(n), 0.01, 0.6) * 1.2
def paw():
    n = noise(0.12); return (band(n, 60, 600) * env(len(n), 0.001, 0.025) + sine(110, 0.12) * env(len(n), 0.001, 0.02) * 0.6) * 0.5
def bark(f0=420.0, dur=0.22):
    t = np.arange(int(dur * SR)) / SR
    fq = f0 * (1.0 + 0.25 * np.exp(-t / 0.03)) * (1 - 0.25 * t / dur)
    ph = np.cumsum(fq) / SR; pulse = (np.mod(ph, 1.0) < 0.18).astype(np.float32) * 2 - 0.36
    src = pulse + noise(dur)[:len(t)] * 0.35
    v = band(src, 600, 1100) * 1.0 + band(src, 1300, 1900) * 0.7 + band(src, 2500, 3300) * 0.35
    e = np.minimum(1, t / 0.008) * np.exp(-np.maximum(0, t - 0.05) / 0.06)
    return (v * e * 0.9).astype(np.float32)
def growl(dur=1.2, f0=95.0):
    t = np.arange(int(dur * SR)) / SR
    fq = f0 * (1 + 0.08 * np.sin(2 * np.pi * 6 * t)); ph = np.cumsum(fq) / SR
    src = (np.mod(ph, 1.0) < 0.3).astype(np.float32) - 0.3 + noise(dur)[:len(t)] * 0.5
    v = band(src, 150, 700) + band(src, 900, 1400) * 0.4
    am = 0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 3.2 * t))
    e = np.minimum(1, t / 0.08) * np.minimum(1, (dur - t) / 0.15)
    return (v * am * e * 0.55).astype(np.float32)
def snap():
    n = noise(0.3); crack = band(n, 1500, 9000) * env(len(n), 0.0002, 0.012) * 1.6
    whip = band(noise(0.3), 800, 4000); t = np.arange(len(n)) / SR
    return crack + whip * np.exp(-((t - 0.09) / 0.04) ** 2) * 0.4
def whoosh(sec=1.0, lo=150, hi=1200, g=0.5):
    n = noise(sec); t = np.arange(len(n)) / SR
    return band(n, lo, hi) * np.sin(np.pi * t / sec) ** 2 * g
def thud(g=1.0):
    n = noise(0.6); return (sine(lambda t: 60 - 25 * t, 0.6) * env(len(n), 0.002, 0.12) + band(n, 100, 1200) * env(len(n), 0.002, 0.07) * 0.5) * g
def step():
    n = noise(0.15); return band(n, 80, 1500) * env(len(n), 0.001, 0.03) * 0.45
def scrape(sec):
    n = noise(sec); t = np.arange(len(n)) / SR
    am = 0.6 + 0.4 * np.sin(2 * np.pi * 2.0 * t) ** 2
    return band(n, 250, 2200) * am * np.minimum(1, t / 0.2) * np.minimum(1, (sec - t) / 0.3) * 0.28
def clink():
    t = np.arange(int(0.8 * SR)) / SR; s = np.zeros_like(t, dtype=np.float32)
    for fq, a in ((2350, 1.0), (3910, 0.6), (5600, 0.35), (1480, 0.4)):
        s += (a * np.sin(2 * np.pi * fq * t) * np.exp(-t / 0.18)).astype(np.float32)
    return s * 0.25
def pant(sec):
    t = np.arange(int(sec * SR)) / SR; n = noise(sec)[:len(t)]
    am = np.maximum(0, np.sin(2 * np.pi * 2.6 * t)) ** 2
    return band(n, 500, 2500) * am * 0.10

def shout(f0=170.0, dur=0.45, vowel="a"):
    """a synthetic male shout (glottal pulse train through two formants): our own CC0 voice, no words"""
    t = np.arange(int(dur * SR)) / SR
    fq = f0 * (1.15 - 0.25 * t / dur) * (1 + 0.02 * np.sin(2 * np.pi * 5.5 * t)); ph = np.cumsum(fq) / SR
    src = (np.mod(ph, 1.0) < 0.12).astype(np.float32) - 0.12 + noise(dur)[:len(t)] * 0.12
    F = {"a": (750, 1250, 2600), "o": (520, 900, 2400), "e": (500, 1800, 2600)}[vowel]
    v = band(src, F[0] * 0.8, F[0] * 1.25) + band(src, F[1] * 0.85, F[1] * 1.2) * 0.6 + band(src, F[2] * 0.9, F[2] * 1.12) * 0.25
    e = np.minimum(1, t / 0.03) * np.minimum(1, (dur - t) / 0.12)
    return (v * e * 1.3).astype(np.float32)
def clatter():
    t = np.arange(int(0.5 * SR)) / SR; s = np.zeros_like(t, dtype=np.float32)
    for fq, a in ((880, 1.0), (1370, 0.7), (2210, 0.4)):
        s += (a * np.sin(2 * np.pi * fq * t) * np.exp(-t / 0.07)).astype(np.float32)
    return s * 0.25 + thud(0.5)[:len(t)]

# ---------------- events (frames from 02_animate.py's events.json, built to the VO)
LAND, TK, SNAP, TP = EV["land"], EV["takeoff"], EV["snap"], EV["tp"]
R0, R1 = EV["run"]; C0, C1 = EV["chase"]; W0, W1 = EV["walk"]; S0, S1 = EV["spring"]
# B1-B4: the gun hammers (distant on our line, loud when the camera is at the slot and over the nest)
for f in range(1, LAND - 3, 6):
    if (f // 60) % 3 == 2 and f < 290: continue                 # short pauses between bursts
    near = 1.0 if (300 <= f <= 350 or f >= 392) else (2.2 if f > 200 else 3.2)
    put(shot(near), f + rng.integers(0, 2), 0.55, pan=0.15 if near > 2 else -0.1)
for f in range(4, 140, 17):
    put(whizz(), f, 0.35, pan=float(rng.uniform(-0.8, 0.8)))
for f in (40, 160, 350):
    put(boom(), f, 0.35, pan=float(rng.uniform(-0.6, 0.6)))
for f, kind in EV["bursts"]:
    if kind == "bullet": put(impact(), f, 0.45, pan=float(rng.uniform(-0.7, 0.7)))
# the dog: B1 barks, the snap, the gallop
for f in (6, 16): put(bark(460, 0.2), f, 0.55, pan=0.0)
put(snap(), SNAP, 0.8, pan=0.05)
for i, f in enumerate(range(SNAP + 8, TK, 8)): put(paw(), f + (i % 2) * 2, 0.5, pan=-0.1)
put(whoosh(1.1, 120, 900, 0.6), TK, 1.0)                             # B4 slow-motion leap
put(impact(), TK + 18, 0.35, pan=0.2)                                # sand off the rim
put(thud(0.9), LAND, 0.8)
# B5: he wheels on the gunner, springs; the gunner yells and lets go of the gun; snarling and shouting
put(growl(0.9, 100), LAND + 8, 0.9)
put(bark(380, 0.24), S0 + 2, 0.75); put(growl(1.4, 92), S1, 0.9)
put(shout(175, 0.5, "a"), S0 + 3, 0.8, pan=-0.15)                    # the gunner
put(clatter(), S0 + 8, 0.8, pan=-0.1)                                # hands off the gun, the tripod rattles
put(shout(150, 0.45, "o"), S0 + 14, 0.6, pan=-0.35)                  # the loader
put(growl(2.4, 105), S1 + 40, 0.8)
for f in (S1 + 22, S1 + 98, S1 + 136): put(bark(400, 0.2), f, 0.55)
put(shout(190, 0.6, "e"), S1 + 70, 0.55, pan=-0.2)
# B6: snarling at the surrendering crew
put(growl(2.6, 102), 700, 0.7)
for f in (760, 810, 850): put(bark(380, 0.18), f, 0.45)
# B7-B8: the runner bolts, the chase, the dive behind the stack, the dog over him
put(bark(500, 0.18), 878, 0.6)
for i, f in enumerate(range(R0 + 4, R1, 10)): put(step(), f, 0.6, pan=0.3 * (1 if i % 2 else -1))
for i, f in enumerate(range(C0 + 6, C1, 8)): put(paw(), f, 0.55)
put(shout(185, 0.45, "a"), R1 + 2, 0.6, pan=0.1)
put(thud(0.9), R1 + 6, 0.8)
put(impact(), C1 - 4, 0.3)                                           # the dog skids up
put(growl(2.4, 98), C1, 0.8); put(bark(420, 0.2), C1 + 20, 0.55)
put(shout(200, 0.5, "e"), C1 + 8, 0.5, pan=0.15)
# B9: the walk back
for i, f in enumerate(range(W0 + 6, W1, 18)): put(step(), f, 0.4, pan=-0.1)
for i, f in enumerate(range(W0 + 40, W1 + 20, 12)): put(paw(), f, 0.25)
for i, f in enumerate(range(1104, 1206, 18)): put(step(), f, 0.25, pan=0.4)
# B10-B11: a soft whimper at the graze, then guard barks until "gone"
put(growl(0.5, 140) * 0.5, 1285, 0.5)
for f in range(1336, 1470, 36): put(bark(430, 0.2), f, 0.55, pan=0.0)
put(whoosh(0.5, 300, 2500, 0.35), TP - 20, 1.0)                      # the eye match move
# B12: the ceremony
put(pant(4.0), TP + 24, 1.0)
put(clink(), EV["clip"], 1.0, pan=0.1)
for f in (EV["salute_handler"] - 40, EV["salute_handler"] - 25): put(step(), f, 0.3)
mx = float(np.max(np.abs(mix)))
mix *= (10 ** (-18 / 20)) / mx                                       # peak -18 dBFS
pcm = (np.clip(mix, -1, 1) * 32767).astype("<i2")
w = wave.open(sys.argv[1], "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes()); w.close()
print("SFX", sys.argv[1], "seconds", round(N / SR, 2), "peak dBFS -18")
