"""PenguinReturns v001: the SFX bed (cue frames are blocking frames, warped through the VO anchors when given), fully synthesised (no samples, so no licence issues; numpy only).
python3 04_sfx.py <beats_blocking.json> <out.wav> <end_frame_after_retime> [anchors.json]
Story-matched, subtle, no music: surf + wind bed, rock spray, flutters, sand footsteps, tub sloshing, the fish snap,
splashes, the dives and the breach, an underwater rumble with bubbles between the two surface crossings.
Peaks are normalised to -18 dBFS so they sit about 12 dB under a VO mixed at -6 dBFS (ducked under speech in the mix)."""
import sys, json, wave
import numpy as np
SR = 48000
beats = {int(b["beat"]): b["frame"] for b in json.load(open(sys.argv[1]))}
OUT = sys.argv[2]; END = int(sys.argv[3]) if len(sys.argv) > 3 else 2525
N = int(END / 60 * SR) + SR // 10
rng = np.random.default_rng(6)
L = np.zeros(N); R = np.zeros(N)
ANCH = json.load(open(sys.argv[4]))["anchors"] if len(sys.argv) > 4 else None
def warp(x):
    if not ANCH: return x
    AN = [(o, n) for o, n, _ in ANCH]
    for (a0, b0), (a1, b1) in zip(AN, AN[1:]):
        if x <= a1: return b0 + (x - a0) * (b1 - b0) / (a1 - a0)
    return AN[-1][1] + (x - AN[-1][0])
def t(f): return (warp(f) - 1) / 60.0
def bf(n, k=0): return beats[n] + k

def band(x, lo, hi):
    X = np.fft.rfft(x); fr = np.fft.rfftfreq(len(x), 1 / SR)
    w = np.clip((fr - lo * 0.7) / (lo * 0.3 + 1e-9), 0, 1) * np.clip((hi * 1.4 - fr) / (hi * 0.4), 0, 1)
    return np.fft.irfft(X * w, len(x))
def env(n, a, d, shape=3.0):
    e = np.ones(n); na = max(1, int(a * SR)); e[:na] = np.linspace(0, 1, na)
    tail = np.arange(n - na) / SR; e[na:] = np.exp(-shape * tail / max(d, 1e-3)); return e
def add(sig, at_s, gain=1.0, pan=0.0):
    i = int(at_s * SR); j = min(N, i + len(sig))
    if i >= N or j <= 0: return
    s = sig[: j - i] * gain
    L[i:j] += s * (1 - pan) * 0.5 + s * 0.5 * (1 - abs(pan)); R[i:j] += s * (1 + pan) * 0.5 + s * 0.5 * (1 - abs(pan))
def noise(sec): return rng.standard_normal(int(sec * SR))

def splash(size=1.0):
    d = 0.9 * size; x = band(noise(d), 250, 5000) * env(int(d * SR), 0.01, d * 0.6)
    x += band(noise(d), 60, 400) * env(int(d * SR), 0.02, d * 0.5) * 0.6
    return x
def flutter(sec, rate=18):
    n = int(sec * SR); tt = np.arange(n) / SR
    return band(noise(sec), 400, 3000) * (0.5 + 0.5 * np.sin(2 * np.pi * rate * tt)) ** 4 * env(n, 0.05, sec, 1.0)
def step():
    return band(noise(0.12), 200, 2500) * env(int(0.12 * SR), 0.005, 0.06)
def whoosh(sec):
    n = int(sec * SR); x = noise(sec); out = np.zeros(n); k = 6
    for i in range(k):
        seg = slice(i * n // k, (i + 1) * n // k); lo = 200 + 300 * i; out[seg] = band(x, lo, lo * 3)[seg]
    return out * np.sin(np.pi * np.arange(n) / n) ** 2
def bubble(f0):
    d = 0.06; tt = np.arange(int(d * SR)) / SR
    return np.sin(2 * np.pi * (f0 + 2500 * tt) * tt) * env(len(tt), 0.002, 0.03)

UW0, UW1 = t(bf(8, 140)), t(bf(10, 34))          # camera under water (between the two crossings)
# ---- beds: surf (slow swell) + light wind above water; a low rumble under water
tt = np.arange(N) / SR
surf = band(rng.standard_normal(N), 80, 1400) * (0.55 + 0.45 * np.sin(2 * np.pi * tt / 7.0) ** 2)
uw = (tt >= UW0) & (tt <= UW1)
fade = np.clip(np.minimum(np.abs(tt - UW0), np.abs(tt - UW1)) / 0.15, 0, 1)
above = np.where(uw, 0.0, 1.0) + np.where(uw, 0.0, 0.0)
above = np.where(uw, 1 - fade, 1.0) * np.where(uw, 0, 1) + np.where(~uw, 1.0, 0) * 0
surf *= np.where(uw, 0.0, 1.0)
rumble = band(rng.standard_normal(N), 30, 220) * np.where(uw, 1.0, 0.0)
wind = band(rng.standard_normal(N), 300, 1800) * (0.3 + 0.2 * np.sin(2 * np.pi * tt / 11.0)) * np.where(uw, 0.0, 1.0)
sunset = (tt > t(bf(6))) & (tt < t(bf(7)))
wind *= np.where(sunset, 1.8, 1.0)
L += surf * 0.06 + rumble * 0.10 + wind * 0.015; R += surf * 0.06 + rumble * 0.10 + wind * 0.018

# ---- beat 1: spray on the rocks, the stuck flippers, his steps on the sand, the lift
for f in (6, 95, 175): add(splash(1.6), t(f), 0.9, -0.4)
for f in (25, 70, 120): add(flutter(0.35), t(f), 0.25)
for f in range(4, 112, 22): add(step(), t(f), 0.35, 0.3)
add(whoosh(0.35), t(238), 0.25)
# ---- beat 2: tub sloshing + foam fizz
TS, TE = bf(2, 6), bf(3) - 20
n = int((t(TE) - t(TS)) * SR); tt2 = np.arange(n) / SR
slosh = band(noise(n / SR), 150, 2200) * (0.5 + 0.5 * np.sin(2 * np.pi * 2.6 * tt2)) ** 2
fizz = band(noise(n / SR), 3000, 9000) * 0.25
e = np.minimum(1, np.minimum(tt2 / 0.3, (tt2[-1] - tt2) / 0.4))
add((slosh + fizz) * e, t(TS), 0.25)
# ---- beat 3: the cooler, the snap, the flapping
add(band(noise(0.15), 150, 1200) * env(int(0.15 * SR), 0.005, 0.08), t(bf(3, 40)), 0.3)
add(band(noise(0.05), 1500, 6000) * env(int(0.05 * SR), 0.002, 0.02), t(bf(3, 140)), 0.5)
add(flutter(1.6, 20), t(bf(3, 190)), 0.35)
add(whoosh(0.5), t(bf(3, 262)), 0.2)
# ---- beat 4: release, steps of man and penguin
for f in range(bf(4, 150), bf(4, 262), 22): add(step(), t(f), 0.3, 0.2)
for f in range(bf(4, 160), bf(4, 300), 9): add(step() * 0.5, t(f), 0.2, -0.1)
# ---- beat 5: whip, the waddle, the dive
add(whoosh(0.4), t(bf(5)), 0.22)
for f in range(bf(5, 4), bf(5, 92), 9): add(step() * 0.5, t(f), 0.2)
add(splash(1.0), t(bf(5, 106)), 0.7)
# ---- beat 6: his slow steps away
for f in range(bf(6, 140), bf(6, 205), 26): add(step(), t(f), 0.25, 0.2)
# ---- beat 7: the burst out of the surf, the waddle up the beach
add(splash(1.3), t(bf(7, 6)), 0.8)
for f in range(bf(7, 22), bf(7, 196), 9): add(step() * 0.5, t(f), 0.2)
add(flutter(0.5, 22), t(bf(7, 200)), 0.25)
# ---- beat 8: back into the sea, the dive, through the surface
for f in range(bf(8, 6), bf(8, 100), 9): add(step() * 0.5, t(f), 0.2)
add(splash(1.0), t(bf(8, 112)), 0.7)
add(whoosh(0.45), UW0 - 0.2, 0.3)
# ---- beat 9: bubbles along the swim
for s_ in np.arange(UW0, UW1, 0.09):
    if rng.random() < 0.6: add(bubble(rng.uniform(300, 900)), s_ + rng.uniform(0, 0.05), 0.12, rng.uniform(-0.6, 0.6))
add(whoosh(0.8), t(bf(9, 120)), 0.18); add(whoosh(0.8), t(bf(9, 280)), 0.18)
# ---- beat 10: the breach, steps to him
add(whoosh(0.35), UW1 - 0.25, 0.25)
add(splash(1.3), t(bf(10, 30)), 0.8)
for f in range(bf(10, 56), bf(10, 200), 9): add(step() * 0.5, t(f), 0.2)

mx = max(np.abs(L).max(), np.abs(R).max())
g = 10 ** (-18 / 20) / mx
st = np.stack([L * g, R * g], 1)
pcm = (np.clip(st, -1, 1) * 32767).astype("<i2")
with wave.open(OUT, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("SFX", OUT, round(N / SR, 2), "s, peak -18 dBFS")
