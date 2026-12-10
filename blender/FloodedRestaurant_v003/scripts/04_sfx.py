"""FloodedRestaurant v003: the SFX bed (SFX only, no music, no voice), every sound synthesised here (CC0 by construction).
python3 04_sfx.py <beats_blocking.json> <out.wav> [frame_end=2700] [anchors.json]
With anchors.json every cue (authored on the 2.4 w/s blocking timeline) is moved through the same piecewise-linear warp
as the animation (retime_to_vo.py), so the bed follows the client VO.
Frame f starts at t = (f - 1) / 60 s, so the wav lines up with frame 1. Peaks are normalised to -14 dBFS (about 12 dB under the client VO, which
peaks at -1.4 dBFS) and the bed is ducked a further 4 dB under the speech span; no layer is constant for the whole film."""
import sys, json, wave, numpy as np
SR = 48000
beats = {b["beat"]: b["frame"] for b in json.load(open(sys.argv[1]))}
OUT = sys.argv[2]; FEND = int(sys.argv[3]) if len(sys.argv) > 3 else 2700
AN = [(o, n) for o, n, _ in json.load(open(sys.argv[4]))["anchors"]] if len(sys.argv) > 4 else [(1, 1), (10 ** 6, 10 ** 6)]
def W(x):
    for (a0, b0), (a1, b1) in zip(AN, AN[1:]):
        if x <= a1: return b0 + (x - a0) * (b1 - b0) / (a1 - a0)
    return AN[-1][1] + (x - AN[-1][0])
N = int(FEND / 60 * SR) + SR // 2
mix = np.zeros((N, 2))
rng = np.random.default_rng(16)
def t(f): return (W(f) - 1) / 60.0
def idx(sec): return max(0, min(N, int(sec * SR)))
def noise(n, color="white"):
    w = rng.standard_normal(n)
    if color == "white": return w
    F = np.fft.rfft(w); fr = np.fft.rfftfreq(n, 1 / SR); fr[0] = fr[1]
    F *= (1 / np.sqrt(fr)) if color == "pink" else (1 / fr)
    x = np.fft.irfft(F, n); return x / (np.abs(x).max() + 1e-9)
def band(x, lo, hi):
    F = np.fft.rfft(x); fr = np.fft.rfftfreq(len(x), 1 / SR)
    g = np.clip((fr - lo * 0.8) / (lo * 0.2 + 1e-9), 0, 1) * np.clip((hi * 1.25 - fr) / (hi * 0.25), 0, 1)
    if lo <= 0: g = np.clip((hi * 1.25 - fr) / (hi * 0.25), 0, 1)
    y = np.fft.irfft(F * g, len(x)); return y / (np.abs(y).max() + 1e-9)
def env(n, a=0.05, r=0.1):
    e = np.ones(n); na, nr = min(n, int(a * SR)), min(n, int(r * SR))
    if na: e[:na] = np.linspace(0, 1, na)
    if nr: e[-nr:] *= np.linspace(1, 0, nr)
    return e
def add(x, f0, gain, pan=0.0):
    i0 = idx(t(f0)); x = x[: max(0, N - i0)]
    l, r = np.sqrt(0.5 * (1 - pan)), np.sqrt(0.5 * (1 + pan))
    mix[i0:i0 + len(x), 0] += x * gain * l; mix[i0:i0 + len(x), 1] += x * gain * r
def seg(f0, f1): return int((t(f1) - t(f0)) * SR)
def decay(n, tau): return np.exp(-np.arange(n) / (tau * SR))
def thump(freq=70, tau=0.18, dur=0.6, click=0.3):
    n = int(dur * SR); tt = np.arange(n) / SR
    s = np.sin(2 * np.pi * freq * tt * (1 + 0.6 * np.exp(-tt / 0.05))) * decay(n, tau)
    return s + click * band(noise(n), 800, 6000) * decay(n, 0.02)
def knock(freq=420, tau=0.06, dur=0.25):
    n = int(dur * SR); tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * freq * tt) + 0.5 * np.sin(2 * np.pi * freq * 2.7 * tt)) * decay(n, tau) + 0.4 * band(noise(n), 1500, 7000) * decay(n, 0.01)
def whoosh(dur=0.5, lo=300, hi=3000):
    n = int(dur * SR); x = noise(n); out = np.zeros(n); k = 8
    for i in range(k):
        a, b = i * n // k, (i + 1) * n // k; c = lo + (hi - lo) * (i / (k - 1))
        out[a:b] = band(x, c * 0.7, c * 1.4)[a:b]
    return out * np.sin(np.linspace(0, np.pi, n)) ** 2
def splash(dur=0.6):
    n = int(dur * SR); return band(noise(n), 400, 5000) * decay(n, 0.15) + 0.5 * band(noise(n), 120, 600) * decay(n, 0.3)
def am(n, rate, depth):
    return 1 - depth + depth * (0.5 + 0.5 * np.sin(2 * np.pi * rate * np.arange(n) / SR + rng.uniform(0, 6)))

b = beats
# -- interior room tone (A and B scenes only, low)
for f0, f1 in ((1, 600), (b["b5"] + 40, b["b6"]), (b["b6"], b["b7"] + 60), (b["b9"], 2600)):
    n = seg(f0, f1); add(band(noise(n, "pink"), 40, 400) * env(n, 0.3, 0.3), f0, 0.05)
# -- the hose: pressurised gush + splashing into the rising water (A, while he fills it)
for f0, f1, g in ((1, 590, 0.32), (590, 640, 0.10), (b["b6"], 1441, 0.30)):
    n = seg(f0, f1); x = band(noise(n), 900, 7000) * am(n, 7.0, 0.25) + 0.6 * band(noise(n), 200, 1200) * am(n, 2.3, 0.4)
    add(x * env(n, 0.04 if f0 == 1 else 0.15, 0.05 if f1 == 1441 else 0.3), f0, g, -0.2)
add(knock(1800, 0.01, 0.08), 1440, 0.25)                         # trigger released
add(splash(0.7), 1475, 0.45)                                     # nozzle dropped into the water
for f0, f1 in ((1, 600), (b["b6"], b["b7"] + 40)):                # lapping / gurgle of the rising water
    n = seg(f0, f1); add(band(noise(n), 150, 600) * am(n, 1.1, 0.6) * env(n, 0.3, 0.4), f0, 0.10, 0.3)
# -- out through the window, the river
add(whoosh(0.6, 400, 3500), 585, 0.30)
n = seg(600, b["b5"] - 4); add((band(noise(n, "brown"), 30, 900) + 0.5 * band(noise(n), 800, 4000) * am(n, 0.4, 0.5)) * env(n, 0.4, 0.05), 600, 0.30)
for f in (655, 742, 801): add(thump(60, 0.25, 0.8, 0.15), f, 0.30, 0.4)      # logs knocking in the current
add(whoosh(0.35, 2500, 300), b["b5"] - 12, 0.30)                              # plunge into the mud water
n = seg(b["b5"] - 6, b["b5"] + 8); add(band(noise(n, "brown"), 30, 300) * env(n, 0.02, 0.05), b["b5"] - 6, 0.35)
# -- the memory: the surge roars in, the doors burst, tables and chairs knock, the lights die
fdoor = b["b5"] + 30
n = seg(b["b5"], b["b6"]); roar = band(noise(n, "brown"), 30, 1200) + 0.7 * band(noise(n, "pink"), 300, 5000) * am(n, 0.7, 0.4)
sw = np.interp(np.arange(n), [0, int(0.5 * SR), int(1.2 * SR), n - int(1.0 * SR), n], [0.5, 1.0, 0.85, 0.6, 0.9])
add(roar * sw * env(n, 0.05, 0.1), b["b5"], 0.42)
add(thump(55, 0.3, 1.0, 0.6), fdoor, 0.75); add(knock(260, 0.12, 0.5), fdoor + 2, 0.4, -0.3); add(knock(310, 0.1, 0.5), fdoor + 4, 0.4, 0.3)
for f, fr, p in ((fdoor + 18, 380, -0.4), (fdoor + 30, 520, 0.3), (fdoor + 44, 300, -0.1), (fdoor + 61, 460, 0.5), (fdoor + 79, 350, -0.5),
                 (fdoor + 101, 600, 0.2), (fdoor + 128, 280, 0.4), (fdoor + 160, 430, -0.3), (fdoor + 205, 330, 0.1), (fdoor + 250, 500, -0.2)):
    add(knock(fr, 0.07, 0.3), f, 0.30, p)
n = seg(fdoor + 18, fdoor + 36); tt = np.arange(n) / SR
add((np.sign(np.sin(2 * np.pi * 120 * tt)) * 0.3 + band(noise(n), 2000, 8000) * 0.3) * (rng.random(n // 480 + 1).repeat(480)[:n] > 0.4), fdoor + 18, 0.08)
add(knock(2500, 0.005, 0.05), fdoor + 35, 0.3)                                # the last bulb pops
add(whoosh(0.3, 2000, 200), b["b6"] - 12, 0.25)
n = seg(b["b6"] - 10, b["b6"] + 4); add(band(noise(n, "brown"), 30, 250) * env(n, 0.03, 0.05), b["b6"] - 10, 0.35)
# -- the cross-section: muffled water body, two soft pressure swells as the arrows push, a low rumble outside
add(whoosh(0.8, 300, 1500), b["b7"] + 5, 0.18)
n = seg(b["b7"] + 40, b["b8"] + 90); add(band(noise(n, "brown"), 25, 250) * env(n, 0.8, 1.5), b["b7"] + 40, 0.16)
for f in (b["b7"] + 225, b["b7"] + 300):
    m = int(1.2 * SR); add(band(noise(m, "pink"), 120, 700) * np.sin(np.linspace(0, np.pi, m)) ** 2, f, 0.16)
# -- the river drops away, the pump starts, runs and stops; the discharge splashes into the river
n = seg(b["b8"], b["b8"] + 100); add(band(noise(n, "brown"), 30, 1000) * np.linspace(0.8, 0.0, n), b["b8"], 0.3, 0.5)
p0, p1 = b["b8"] + 110, b["b9"]
for k in range(3): add(thump(40, 0.08, 0.25, 0.4), p0 - 20 + k * 6, 0.25, 0.5)   # pull-start coughs
n = seg(p0, p1); tt = np.arange(n) / SR; ph = 2 * np.pi * 29 * tt
motor = sum(np.sin(k * ph) / k for k in range(1, 9)) * (0.85 + 0.15 * np.sin(2 * np.pi * 7 * tt)) + 0.4 * band(noise(n), 1000, 5000) * am(n, 29, 0.6)
add(motor / np.abs(motor).max() * env(n, 0.3, 0.25), p0, 0.22, 0.5)
n = seg(p0 + 2, p1); add(band(noise(n), 500, 6000) * am(n, 3, 0.3) * env(n, 0.3, 0.2), p0 + 2, 0.16, 0.6)
# -- back inside through the doorway: the floor dries, the lamps flicker back on
add(whoosh(0.5, 300, 2500), b["b9"] - 10, 0.22)
fon = b["b9"] + 40
for k, f in enumerate((fon, fon + 3, fon + 6, fon + 9)):
    add(knock(3000, 0.004, 0.04), f, 0.22 if k % 2 == 0 else 0.1)
n = seg(fon, fon + 120); tt = np.arange(n) / SR
add((np.sin(2 * np.pi * 120 * tt) + 0.3 * np.sin(2 * np.pi * 240 * tt)) * np.linspace(1, 0, n) ** 2, fon, 0.05)
# -- the end: out on the sunny wet street (distant traffic, a few drips, birds)
add(whoosh(0.6, 300, 2000), b["b10"] + 85, 0.18)
f0 = b["b10"] + 95; n = seg(f0, 2720)
add(band(noise(n, "brown"), 40, 500) * env(n, 0.6, 0.3), f0, 0.08)
for k in range(10):
    m = int(0.09 * SR); tt = np.arange(m) / SR; fr = rng.uniform(2800, 4200)
    add(np.sin(2 * np.pi * (fr + 1800 * tt / 0.09) * tt) * np.sin(np.pi * tt / 0.09), f0 + 6 + k * 9 + int(rng.integers(0, 5)), 0.06, rng.uniform(-0.6, 0.6))
for f in (f0 + 10, f0 + 47, f0 + 81): add(knock(1400, 0.02, 0.1), f, 0.07, 0.4)
# -- master: duck 4 dB under the speech span, normalise peaks to -18 dBFS, short fades
SPK = json.load(open(sys.argv[5]))[-1][1] if len(sys.argv) > 5 else t(2619) + 0.45
spk0, spk1 = idx(0.0), idx(SPK)
g = np.ones(N); g[spk0:spk1] = 10 ** (-4 / 20); g = np.convolve(g, np.ones(2400) / 2400, mode="same")
mix *= g[:, None]
mix *= (10 ** (-14 / 20)) / (np.abs(mix).max() + 1e-9)
mix[: int(0.02 * SR)] *= np.linspace(0, 1, int(0.02 * SR))[:, None]
mix = mix[: int(FEND / 60 * SR)]
pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
with wave.open(OUT, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("SFX_OK", OUT, round(len(pcm) / SR, 2), "s", "peak dBFS", round(20 * np.log10(np.abs(mix).max()), 1))
