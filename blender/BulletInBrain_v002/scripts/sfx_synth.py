"""SFX bed for BulletInBrain v001, fully synthesised (no samples, so no licence questions; CC0 by construction).
python3 sfx_synth.py <out.wav> [end_frame=2550] [anchors.json]  (events are authored on the blocking timeline and warped to the VO)
Every event is placed at its film frame (t = (frame-1)/60). Peaks normalised to -18 dBFS so the bed sits about
12 dB under a voice mixed at about -6 dBFS. No music, no constant noise bed louder than -40 dBFS."""
import sys, wave, numpy as np
SR = 48000
out = sys.argv[1]; END = int(sys.argv[2]) if len(sys.argv) > 2 else 2550
import json
AN = None
if len(sys.argv) > 3:      # the VO retime: warp every event frame through the same anchors as the film
    cfg = json.load(open(sys.argv[3])); AN = [(o, n if n is not None else 1 + round(t * 60)) for o, n, t in cfg["anchors"]]
def warp(x):
    if AN is None: return x
    for (a0, b0), (a1, b1) in zip(AN, AN[1:]):
        if x <= a1: return b0 + (x - a0) * (b1 - b0) / (a1 - a0)
    return AN[-1][1] + (x - AN[-1][0])
rng = np.random.default_rng(11)
def T(f): return (warp(f) - 1) / 60.0
N = int(warp(END) / 60 * SR) + SR // 2
mix = np.zeros((N, 2), np.float32)
def band(x, lo, hi):
    X = np.fft.rfft(x); fr = np.fft.rfftfreq(len(x), 1 / SR)
    X[(fr < lo) | (fr > hi)] = 0; return np.fft.irfft(X, len(x)).astype(np.float32)
def env(n, a, d, shape=3.0):
    t = np.arange(n) / SR; e = np.minimum(1, t / max(a, 1e-4)) * np.exp(-np.maximum(0, t - a) / max(d, 1e-4) * shape / 3)
    return e.astype(np.float32)
def add(sig, t0, gain=1.0, pan=0.0):
    i = int(t0 * SR); n = min(len(sig), N - i)
    if n <= 0: return
    l = np.sqrt(0.5 * (1 - pan)); r = np.sqrt(0.5 * (1 + pan))
    mix[i:i + n, 0] += sig[:n] * gain * l; mix[i:i + n, 1] += sig[:n] * gain * r
def noise(sec): return rng.standard_normal(int(sec * SR)).astype(np.float32)
def boom(sec=2.5, lo=25, hi=180, a=0.01, d=0.9):
    x = band(noise(sec), lo, hi); return x / (np.abs(x).max() + 1e-9) * env(len(x), a, d)
def crack(sec=0.12, lo=1500, hi=9000):
    x = band(noise(sec), lo, hi); return x / (np.abs(x).max() + 1e-9) * env(len(x), 0.001, 0.03)
def thud(sec=0.25, f0=70):
    t = np.arange(int(sec * SR)) / SR; return (np.sin(2 * np.pi * f0 * t * (1 - 0.4 * t)) * env(len(t), 0.003, 0.08)).astype(np.float32)
def whoosh(sec=0.6, lo=300, hi=3000):
    x = band(noise(sec), lo, hi); n = len(x); e = np.sin(np.pi * np.arange(n) / n) ** 2
    return (x / (np.abs(x).max() + 1e-9) * e).astype(np.float32)
def tick(f0=2400):
    t = np.arange(int(0.03 * SR)) / SR; return (np.sin(2 * np.pi * f0 * t) * np.exp(-t / 0.004)).astype(np.float32)
def tone(sec, f0, amp=1.0):
    t = np.arange(int(sec * SR)) / SR; return (amp * np.sin(2 * np.pi * f0 * t)).astype(np.float32)

# 1-170: the bullet whine (a Doppler-rising whistle + air hiss), then the hit
n = int(T(170) * SR); t = np.arange(n) / SR
whine = np.sin(2 * np.pi * np.cumsum(900 + 600 * (t / t[-1]) ** 2) / SR) * (0.15 + 0.85 * (t / t[-1]) ** 3)
add((whine * 0.35 + band(noise(len(t) / SR), 2000, 7000) * 0.25 * (t / t[-1]) ** 2).astype(np.float32), 0.0, 0.6)
add(crack(), T(170), 1.0); add(thud(0.35, 55), T(170), 1.0); add(band(noise(0.4), 400, 3000) * env(int(0.4 * SR), 0.002, 0.1), T(171), 0.6)
# bone chips tinkle as they fall (172-260)
for k in range(10): add(tick(1800 + 300 * k) * 0.5, T(178 + 8 * k), 0.4, pan=-0.4)
# the eye is punched out (344-372): a soft pop and a whoosh as it tumbles away
add(thud(0.15, 180) * 0.6, T(350), 0.6); add(whoosh(0.8, 500, 2500), T(355), 0.35, pan=-0.3)
# the bullet ploughs the channel (538-600): a low sizzle and a heavy stop
add(band(noise(1.1), 80, 900) * np.linspace(0.2, 1.0, int(1.1 * SR)).astype(np.float32), T(538), 0.45)
add(thud(0.4, 45), T(600), 0.9)
# flash into the forest (664-672): whoosh into the first explosion
add(whoosh(0.5, 200, 4000), T(660), 0.5)
# forest night: low wind (under -40 dB), crickets, distant explosions, the near blast + dirt, footsteps
w = band(noise(T(1145) - T(669)), 60, 400); w = w / np.abs(w).max() * 0.04
add(w, T(669), 1.0)
for k in range(40):
    f = rng.uniform(669, 1140); add(tone(0.05, 4200, 0.15) * env(int(0.05 * SR), 0.005, 0.02), T(f), 0.3, pan=rng.uniform(-0.8, 0.8))
for f, g in ((690, 0.8), (820, 0.7), (960, 0.75), (1075, 0.7)):
    add(boom(3.0), T(f), g, pan=rng.uniform(-0.3, 0.3))
add(boom(2.0, 30, 400, d=0.6), T(731), 0.9, pan=0.5)
for k in range(24): add(thud(0.08, 140) * 0.5, T(760 + rng.uniform(0, 60)), 0.25, pan=0.4)
for f in range(700, 1138, 29): add(thud(0.12, 90) * 0.6 + band(noise(0.12), 800, 3000) * env(int(0.12 * SR), 0.002, 0.03) * 0.3, T(f), 0.35)
for f in range(700, 1100, 90): add(band(noise(0.7), 120, 900) * env(int(0.7 * SR), 0.15, 0.3), T(f), 0.18)     # ragged breaths
# through the door (1120-1145): canvas flap whoosh
add(whoosh(0.7, 150, 1500), T(1118), 0.45)
# tent: a quiet room tone, the lantern creak, the shell outside at 1460 (boom, canvas thump, chain rattle)
rt = band(noise(T(1780) - T(1140)), 80, 300); add(rt / np.abs(rt).max() * 0.03, T(1140), 1.0)
add(boom(2.5, 25, 250, d=0.8), T(1460), 0.9); add(band(noise(0.5), 100, 600) * env(int(0.5 * SR), 0.003, 0.2), T(1462), 0.5)
for k in range(12): add(tick(3200 + 200 * (k % 3)) * 0.4, T(1462 + 6 * k), 0.4 * 0.85 ** k, pan=0.2)
add(band(noise(1.5), 2000, 7000) * env(int(1.5 * SR), 0.2, 0.8) * 0.3, T(1470), 0.3)                                 # dust sifting
# survived (1700-1760): a long relieved exhale
add(band(noise(1.2), 150, 1200) * env(int(1.2 * SR), 0.3, 0.6), T(1700), 0.25)
# flash into the x-ray (1776-1784): whoosh; the time-lapse: a clock that speeds up, metal flakes tinkling
add(whoosh(0.5, 300, 5000), T(1774), 0.45)
t_ = T(1870)
while t_ < T(2125):
    add(tick(2600), t_, 0.35); t_ += max(0.08, 0.5 - (t_ - T(1870)) * 0.12)
for k in range(9): add(tick(5200 + 300 * k) * 0.6, T(1890 + 24 * k), 0.3, pan=0.3)
# into the home (2126-2134): whoosh; birdsong outside the window, a calm clock, the chair creak, the touch
add(whoosh(0.5, 300, 4000), T(2124), 0.4)
for f in range(2140, END, 60): add(tick(1900), T(f), 0.22)
for k in range(10):
    f = rng.uniform(2140, 2520); n_ = int(0.18 * SR); t = np.arange(n_) / SR
    add((np.sin(2 * np.pi * (3200 + 900 * np.sin(2 * np.pi * 9 * t)) * t) * env(n_, 0.01, 0.08)).astype(np.float32), T(f), 0.08, pan=-0.6)
add(band(noise(0.6), 150, 900) * env(int(0.6 * SR), 0.1, 0.3), T(2335), 0.2)
# normalise: peak -18 dBFS
pk = np.abs(mix).max(); mix *= (10 ** (-18 / 20)) / pk
with wave.open(out, "wb") as wv:
    wv.setnchannels(2); wv.setsampwidth(2); wv.setframerate(SR)
    wv.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
print("SFX", out, round(N / SR, 2), "s, peak -18 dBFS")
