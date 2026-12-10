"""C17 SFX bed, fully synthesised (numpy only, no third-party samples -> no licence issue).
python3 06_sfx.py out.wav [fps=60] [frames=3180] [vo_anchors.json]
Story-matched, subtle: gallop thuds, leaf bursts, whooshes on whips, footsteps on dirt, birds, a low heartbeat in the
slow-motion charge, two soft gorilla grunts, cloth/hug thumps. Peak -18 dBFS so it sits ~12 dB under a normalised VO.
Event frames are written on the blocked timeline; with vo_anchors.json they are warped exactly like retime_to_vo.py warps the keys."""
import sys, wave, json, numpy as np
out = sys.argv[1]; FPS = int(sys.argv[2]) if len(sys.argv) > 2 else 60; NF = int(sys.argv[3]) if len(sys.argv) > 3 else 3180
AN = None
if len(sys.argv) > 4:
    cfg = json.load(open(sys.argv[4])); AN = [(o, n if n is not None else 1 + round(t * FPS)) for o, n, t in cfg["anchors"]]
def warp(x):
    if AN is None: return x
    if x <= AN[0][0]: return AN[0][1] + (x - AN[0][0])
    for (a0, b0), (a1, b1) in zip(AN, AN[1:]):
        if x <= a1: return b0 + (x - a0) * (b1 - b0) / (a1 - a0)
    return AN[-1][1] + (x - AN[-1][0])
SR = 48000; N = int(NF / FPS * SR) + SR; mix = np.zeros(N); rng = np.random.default_rng(17)
def t0(f): return int((f - 1) / FPS * SR)
def band(x, lo, hi):
    X = np.fft.rfft(x); fr = np.fft.rfftfreq(len(x), 1 / SR); X[(fr < lo) | (fr > hi)] = 0; return np.fft.irfft(X, len(x))
def env(n, a, d):
    e = np.ones(n); na = max(1, int(a * SR)); e[:na] = np.linspace(0, 1, na); nd = n - na
    e[na:] = np.exp(-np.linspace(0, d, nd)); return e
def add(f, x, g):
    i = t0(warp(f)); j = min(N, i + len(x)); mix[i:j] += g * x[:j - i]
def thud(f, g=1.0, pitch=1.0):          # knuckle / foot plant on dirt
    n = int(0.35 * SR); t = np.arange(n) / SR
    body = np.sin(2 * np.pi * (55 * pitch) * t * (1 - 0.4 * t)) * np.exp(-t * 14)
    grit = band(rng.standard_normal(n), 300, 2500) * np.exp(-t * 40) * 0.25
    add(f, body + grit, g)
def rustle(f, dur, g=1.0, lo=1500, hi=8000):   # leaves
    n = int(dur * SR); x = band(rng.standard_normal(n), lo, hi)
    am = np.abs(band(rng.standard_normal(n), 2, 25)); am /= am.max() + 1e-9
    add(f, x * am * env(n, 0.03, 3.0), g)
def whoosh(f, dur=0.35, g=1.0):
    n = int(dur * SR); x = band(rng.standard_normal(n), 200, 3000); e = np.sin(np.linspace(0, np.pi, n)) ** 2
    add(f, x * e, g)
def step(f, g=1.0):
    n = int(0.12 * SR); t = np.arange(n) / SR
    add(f, band(rng.standard_normal(n), 150, 3000) * np.exp(-t * 45) + 0.4 * np.sin(2 * np.pi * 90 * t) * np.exp(-t * 30), g)
def bird(f, g=1.0):
    n = int(0.18 * SR); t = np.arange(n) / SR; fr = 3200 + 900 * np.sin(2 * np.pi * 9 * t)
    add(f, np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.sin(np.pi * t / t[-1]) ** 2, g)
def heartbeat(f, g=1.0):
    for k, d in ((0, 1.0), (0.22, 0.7)):
        n = int(0.25 * SR); t = np.arange(n) / SR
        add(f + int(k * FPS), np.sin(2 * np.pi * 42 * t) * np.exp(-t * 16) * d, g)
def grunt(f, dur=0.6, g=1.0, base=85):
    n = int(dur * SR); t = np.arange(n) / SR; ph = np.cumsum(base * (1 + 0.08 * np.sin(2 * np.pi * 5 * t))) / SR
    x = sum(np.sin(2 * np.pi * ph * h) / h for h in range(1, 9)) + 0.3 * band(rng.standard_normal(n), 100, 900)
    add(f, band(x, 60, 1200) * env(n, 0.05, 4.0), g)
def soft_thump(f, g=1.0):
    n = int(0.3 * SR); t = np.arange(n) / SR
    add(f, band(rng.standard_normal(n), 60, 600) * np.exp(-t * 18), g)
# cold open: burst + gallop (slows with the speed ramp at 80)
rustle(2, 1.4, 1.0, 900, 7000)
for f in (12, 24, 33, 45, 56, 68, 78, 96, 118): thud(f, 1.0 if f < 80 else 0.8, 1.0 if f < 80 else 0.7)
whoosh(112, 0.4, 0.8)
# porch: birds, a soft wooden creak-free calm
for f in (140, 205, 300, 352, 410): bird(f, 0.25)
whoosh(450, 0.4, 0.5)
# walk to the jungle edge (young keeper), time-lapse wind swell
for f in range(478, 640, 23): step(f, 0.45)
rustle(800, 1.4, 0.7); rustle(830, 1.0, 0.5)              # into / through the leaf wall
n = int(2.2 * SR); add(880, band(rng.standard_normal(n), 150, 900) * np.sin(np.linspace(0, np.pi, n)) ** 2, 0.35)
for f in (960, 1040, 1180): bird(f, 0.2)
for f in range(944, 1100, 22): step(f, 0.45)               # older keeper walks in
# the burst and the charge
rustle(1294, 1.6, 1.0, 700, 7000); whoosh(1296, 0.3, 0.5)
for f in (1308, 1320, 1332, 1344, 1356, 1368, 1380): thud(f, 1.0)
whoosh(1395, 0.45, 0.6)
for f in range(1400, 1900, 95): thud(f, 0.9, 0.55)          # slow-motion plants, pitched down
for f in range(1470, 1900, 48): heartbeat(f, 0.55)
rustle(1960, 0.6, 0.4, 400, 3000); soft_thump(1985, 0.8)  # rises and wraps him
grunt(2045, 0.5, 0.35, 70)                                 # content low rumble in the hug
grunt(2482, 0.7, 0.6, 95)                                  # calls the others
rustle(2470, 2.5, 0.4, 800, 6000)
for f in range(2480, 2660, 18): thud(f, 0.25, 1.3)
for f in range(2800, 2872, 18): step(f, 0.45)
soft_thump(2885, 0.6); grunt(2900, 0.4, 0.4, 80); soft_thump(2990, 0.7)
for f in (2600, 3100): bird(f, 0.18)
mix = mix[:int(NF / FPS * SR)]
mix *= 10 ** (-18 / 20) / (np.abs(mix).max() + 1e-9)
pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
with wave.open(out, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("SFX", out, round(len(pcm) / SR, 2), "s, peak -18 dBFS")
