"""C22 SFX bed, fully synthesised (no third-party samples, so CC0-clean). python3 sfx.py OUT.wav [beats.json]
Event frames are the same beat-relative frames as 02_animate.py, so it regenerates after a VO retime.
Peaks are normalised to -18 dBFS (about 12 dB under a -6 dBFS voice). No music, no constant bed."""
import sys, os, json, wave
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); PKG = os.path.dirname(HERE)
OUT = sys.argv[1]; BJ = sys.argv[2] if len(sys.argv) > 2 else os.path.join(PKG, "beats.json")
BEATS = json.load(open(BJ)); B = {b["beat"]: (b["f0"], b["f1"]) for b in BEATS["beats"]}; FEND = BEATS["frame_end"]
SR = 48000; N = int((FEND - 1) / 60 * SR) + SR // 2
rng = np.random.default_rng(22)
L = np.zeros(N); R = np.zeros(N)
def t_(f): return int((f - 1) / 60 * SR)
def shaped(n, lo, hi, tilt=0.0):
    """band-limited noise via FFT shaping (lo..hi Hz, soft edges, tilt dB/oct)"""
    x = rng.standard_normal(n); X = np.fft.rfft(x); fr = np.fft.rfftfreq(n, 1 / SR) + 1
    g = 1 / (1 + (lo / fr) ** 4) / (1 + (fr / hi) ** 4) * (fr / 1000.0) ** (tilt / 6.02)
    y = np.fft.irfft(X * g, n); return y / (np.abs(y).max() + 1e-9)
def env(n, a=0.01, r=0.1, curve=None):
    e = np.ones(n); na = max(1, int(a * SR)); nr = max(1, int(r * SR))
    e[:na] = np.linspace(0, 1, na); e[-nr:] *= np.linspace(1, 0, nr)
    if curve is not None: e *= np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(curve)), curve)
    return e
def put(sig, f, gain=1.0, pan=0.0):
    i = t_(f); j = min(N, i + len(sig)); s = sig[: j - i] * gain
    L[i:j] += s * (1 - max(0, pan)); R[i:j] += s * (1 + min(0, pan))
def lfo(n, hz, depth, phase=0.0):
    return 1 - depth + depth * (0.5 + 0.5 * np.sin(2 * np.pi * hz * np.arange(n) / SR + phase))
def tone_saw(n, hz, vib=0.0, vib_hz=6.0):
    ph = np.cumsum(hz * (1 + vib * np.sin(2 * np.pi * vib_hz * np.arange(n) / SR)) / SR)
    return 2 * (ph % 1.0) - 1

# ---- beat 1: thick concrete glugging off the barrow (f1-250), slurry rushing in the pipe, settling thud
n = t_(262) - t_(1); g = shaped(n, 70, 420) * lfo(n, 5.5, 0.7) * lfo(n, 1.3, 0.5, 1.0)
put(g * env(n, 0.02, 0.4), 1, 0.8)
for k in range(9):                                   # wet plops into the drain
    m = int(0.18 * SR); put(shaped(m, 90, 900) * env(m, 0.003, 0.15) * np.exp(-np.arange(m) / (0.05 * SR)), 12 + k * 26 + rng.integers(0, 10), 0.45, rng.uniform(-.3, .3))
n = t_(300) - t_(150); put(shaped(n, 300, 5000) * env(n, 0.5, 0.6, [0, .4, 1, .6]), 150, 0.35)            # the dive whoosh
n = t_(440) - t_(250); put(shaped(n, 50, 260) * lfo(n, 3.0, 0.4) * env(n, 0.3, 0.5), 250, 0.75)            # slurry rushing down the pipe
m = int(0.6 * SR); put(shaped(m, 40, 200) * np.exp(-np.arange(m) / (0.12 * SR)), 430, 0.9)                # it fills and stops
# ---- beat 2: rise whoosh, the sinkhole crumbling, clods
n = t_(560) - t_(450); put(shaped(n, 250, 4000) * env(n, 0.4, 0.5, [0, 1, .3]), 450, 0.25)
S0 = B[2][0] + 110
n = t_(S0 + 140) - t_(S0); put(shaped(n, 200, 2500, -3) * env(n, 0.3, 0.6) * lfo(n, 9, 0.5), S0, 0.22)
for k in range(12):
    m = int(0.12 * SR); put(shaped(m, 120, 1500) * np.exp(-np.arange(m) / (0.03 * SR)), S0 + 10 + k * 10 + rng.integers(0, 8), 0.35, rng.uniform(-.4, .4))
# ---- beat 3: the drop back to the cut face
n = t_(1100) - t_(980); put(shaped(n, 250, 4000) * env(n, 0.4, 0.4, [0, 1, .2]), 980, 0.25)
# ---- beats 3-5: water running in the pipes (soft), the outfall splashing into the pond
n = t_(B[5][1]) - t_(B[3][0] + 60); put(shaped(n, 300, 3500, -2) * lfo(n, 0.7, 0.3) * env(n, 1.0, 0.8), B[3][0] + 60, 0.16)
n = t_(1600) - t_(1420); put(shaped(n, 400, 6000) * env(n, 0.6, 0.5) * lfo(n, 11, 0.3), 1420, 0.22, 0.4)
# ---- beat 5: whip, water slamming into the plug and churning, bubbles rising
n = t_(1640) - t_(1596); put(shaped(n, 300, 5000) * env(n, 0.15, 0.3, [0, 1, .2]), 1596, 0.3)
G0 = B[5][0] + 60
m = int(0.8 * SR); put(shaped(m, 60, 1200) * np.exp(-np.arange(m) / (0.2 * SR)), G0, 0.8)
n = t_(B[5][1]) - t_(G0); put(shaped(n, 150, 1800) * lfo(n, 4, 0.6) * env(n, 0.1, 0.5), G0, 0.35)
for k in range(28):
    m = int(0.05 * SR); fr = rng.uniform(300, 900); tt = np.arange(m) / SR
    put(np.sin(2 * np.pi * fr * (1 + 2.5 * tt) * tt) * np.exp(-tt / 0.012), G0 + 60 + k * 5 + rng.integers(0, 4), 0.18, rng.uniform(-.5, .5))
# ---- beat 6: rain rolls in (pink-ish), one far thunder, geysers, wading sloshes, mosquito, the swarm, swats
R0, R1 = B[5][1] - 40, B[7][0] + 60
n = t_(R1) - t_(R0); put(shaped(n, 500, 9000, -1.5) * env(n, 1.5, 1.6) * lfo(n, 0.15, 0.15), R0, 0.22)
m = int(3.5 * SR); put(shaped(m, 25, 140) * env(m, 0.3, 2.5) * lfo(m, 2.0, 0.5), B[6][0] + 40, 0.5)
n = t_(B[6][0] + 190) - t_(B[6][0] - 20); put(shaped(n, 200, 3000) * lfo(n, 7, 0.5) * env(n, 0.2, 0.6), B[6][0] - 20, 0.35, -0.2)
WD0, WD1 = B[6][0] + 70, B[6][0] + 300
for f in range(WD0 + 10, WD1, 34):
    m = int(0.35 * SR); put(shaped(m, 150, 2500) * env(m, 0.04, 0.25), f, 0.28, -0.3)
FM0 = B[6][0] + 330
n = t_(FM0 + 10) - t_(FM0 - 40); put(tone_saw(n, 560, 0.04, 23) * 0.5 * env(n, 0.3, 0.2), FM0 - 40, 0.12, 0.2)
n = t_(FM0 + 100) - t_(FM0 + 70); put(tone_saw(n, 560, 0.04, 23) * 0.5 * env(n, 0.05, 0.3), FM0 + 70, 0.12)
n = t_(B[6][1] + 50) - t_(FM0 + 30); sw = sum(tone_saw(n, hz, 0.03, 17 + i) for i, hz in enumerate((480, 515, 560, 610, 655)))
put(sw / 5 * env(n, 0.8, 0.8) * lfo(n, 0.5, 0.3), FM0 + 30, 0.13)
for f in range(FM0 + 60, B[6][1] + 40, 16):
    m = int(0.15 * SR); put(shaped(m, 300, 3000) * env(m, 0.03, 0.1, [0, 1, 0]), f, 0.2, 0.3)
# ---- beat 7: paper hand-over rustles, LED counter ticks
F7 = B[7][0]
for f, gn in ((F7 + 62, 0.25), (F7 + 75, 0.2), (F7 + 108, 0.22)):
    m = int(0.25 * SR); put(shaped(m, 1500, 9000) * env(m, 0.01, 0.15) * lfo(m, 30, 0.7), f, gn)
T0 = F7 + 330
for k in range(6):
    m = int(0.07 * SR); tt = np.arange(m) / SR; put(np.sin(2 * np.pi * 1320 * tt) * env(m, 0.003, 0.05), T0 + k * 36, 0.09)

# ---- normalise peaks to -18 dBFS, write 24-bit stereo
pk = max(np.abs(L).max(), np.abs(R).max()); s = 10 ** (-18 / 20) / pk
st = (np.stack([L, R], 1) * s * (2 ** 23 - 1)).astype(np.int32)
b = np.zeros((len(st), 2, 3), np.uint8)
for i in range(3): b[..., i] = (st >> (8 * i)) & 0xFF
with wave.open(OUT, "wb") as w:
    w.setnchannels(2); w.setsampwidth(3); w.setframerate(SR); w.writeframes(b.tobytes())
print("SFX", OUT, "%.2f s" % (N / SR), "peak -18 dBFS")
