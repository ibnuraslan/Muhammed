"""C26 SFX bed: every sound is synthesised here (numpy only), so it is CC0 by construction (no samples used).
python3 sfx.py <out.wav> [frames=2878]
Events are placed on film frames (60 fps, frame 1 = t 0). Peaks are kept at about -14 dBFS so the bed sits ~12 dB under a
normalised VO; no music, no constant noise."""
import sys, wave, numpy as np

SR = 48000
OUT = sys.argv[1]; FR = int(sys.argv[2]) if len(sys.argv) > 2 else 2878
N = int(FR / 60 * SR) + SR
L = np.zeros(N); R = np.zeros(N)
rng = np.random.default_rng(26)
def t_of(f): return (f - 1) / 60.0
def idx(f): return int(t_of(f) * SR)

def bandnoise(n, lo, hi):
    x = rng.standard_normal(n); X = np.fft.rfft(x); fr = np.fft.rfftfreq(n, 1 / SR)
    X[(fr < lo) | (fr > hi)] = 0; y = np.fft.irfft(X, n); return y / (np.abs(y).max() + 1e-9)

def env(n, a=0.01, r=0.2):
    t = np.arange(n) / SR; e = np.minimum(1, t / max(a, 1e-4)) * np.exp(-np.maximum(0, t - a) / max(r, 1e-4)); return e

def fade(n, fi, fo):
    e = np.ones(n); i = int(fi * SR); o = int(fo * SR)
    if i: e[:i] = np.linspace(0, 1, i)
    if o: e[-o:] *= np.linspace(1, 0, o)
    return e

def put(sig, f, gain, pan=0.0):
    i = idx(f); n = min(len(sig), N - i)
    if n <= 0: return
    L[i:i + n] += sig[:n] * gain * np.sqrt(0.5 * (1 - pan)); R[i:i + n] += sig[:n] * gain * np.sqrt(0.5 * (1 + pan))

def whine(f0, f1, base=560, glide=0.0, gain=0.25, pan=0.0, fi=0.3, fo=0.3):
    """Mosquito: buzzy harmonic tone with wing-beat vibrato."""
    n = idx(f1) - idx(f0); t = np.arange(n) / SR
    fq = base * (1 + glide * t / max(t[-1], 1e-3)) * (1 + 0.025 * np.sin(2 * np.pi * 7.3 * t) + 0.01 * np.sin(2 * np.pi * 2.1 * t))
    ph = 2 * np.pi * np.cumsum(fq) / SR
    s = sum(np.sin(k * ph) / k ** 1.1 for k in range(1, 9))
    s = s / np.abs(s).max() * fade(n, fi, fo)
    put(s, f0, gain, pan)

def whoosh(f0, f1, lo=200, hi=3000, gain=0.3, pan=0.0):
    n = idx(f1) - idx(f0); x = bandnoise(n, lo, hi); t = np.linspace(0, 1, n)
    e = np.sin(np.pi * t) ** 1.5; put(x * e, f0, gain, pan)

def click(f, freq=4200, gain=0.25, dec=0.012, pan=0.0):
    n = int(0.08 * SR); t = np.arange(n) / SR
    s = (np.sin(2 * np.pi * freq * t) + 0.6 * np.sin(2 * np.pi * freq * 1.47 * t)) * np.exp(-t / dec)
    s += bandnoise(n, 2000, 9000) * np.exp(-t / (dec * 0.4)) * 0.6
    put(s / np.abs(s).max(), f, gain, pan)

def thunk(f, freq=90, gain=0.35, dec=0.12, pan=0.0):
    n = int(0.5 * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * freq * t * (1 - 0.3 * t)) * np.exp(-t / dec) + bandnoise(n, 300, 2500) * np.exp(-t / 0.02) * 0.5
    put(s / np.abs(s).max(), f, gain, pan)

def plop(f, f_hi=900, f_lo=250, gain=0.3, dur=0.18):
    n = int(dur * SR); t = np.arange(n) / SR
    fq = f_hi * (f_lo / f_hi) ** (t / dur); s = np.sin(2 * np.pi * np.cumsum(fq) / SR) * env(n, 0.003, dur / 3)
    put(s, f, gain)

def creak(f0, f1, gain=0.18, base=140):
    n = idx(f1) - idx(f0); t = np.arange(n) / SR
    pulses = (np.sin(2 * np.pi * (base + 40 * np.sin(2 * np.pi * 1.3 * t)) * t) > 0.97).astype(float)
    s = np.convolve(pulses, np.exp(-np.arange(200) / 30.0), 'same') + 0.2 * bandnoise(n, 400, 1800)
    put(s / np.abs(s).max() * fade(n, 0.05, 0.08), f0, gain)

def wobble(f0, f1, freq=180, gain=0.16):
    n = idx(f1) - idx(f0); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * freq * t + 3 * np.sin(2 * np.pi * 9 * t)) * np.exp(-t / 0.25)
    put(s, f0, gain)

def motor(f0, f1, base=420, gain=0.12, steps=True, pan=0.0):
    """Stepper whirr: square-ish tone with step ticks, gentle in/out."""
    n = idx(f1) - idx(f0); t = np.arange(n) / SR
    fq = base * (1 + 0.15 * np.sin(2 * np.pi * 0.7 * t)); ph = 2 * np.pi * np.cumsum(fq) / SR
    s = np.tanh(3 * np.sin(ph)) * 0.6 + 0.4 * np.sin(2 * ph)
    if steps: s *= 0.75 + 0.25 * (np.sin(2 * np.pi * 24 * t) > 0)
    s = s / np.abs(s).max() * fade(n, 0.15, 0.2); put(s, f0, gain, pan)

def zap(f0, f1, gain=0.14):
    n = idx(f1) - idx(f0); t = np.arange(n) / SR
    s = np.sign(np.sin(2 * np.pi * 120 * t)) * 0.5 + bandnoise(n, 3000, 8000) * 0.5
    put(s * fade(n, 0.01, 0.25), f0, gain)

def shimmer(f, gain=0.12):
    n = int(1.2 * SR); t = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * fr * t) * np.exp(-t / (0.5 + 0.1 * k)) for k, fr in enumerate((2637, 3520, 4186, 5274)))
    put(s / np.abs(s).max(), f, gain, 0.2)

# ---- B01 the bite, take-off, whip, extraction
whine(1, 98, 560, 0.0, 0.16, -0.1, fi=0.25, fo=0.05)
whine(94, 142, 600, 0.35, 0.24, 0.3, fi=0.05, fo=0.35)
plop(97, 500, 900, 0.08, 0.08)                 # proboscis pulls out
whoosh(126, 146, 300, 4500, 0.28, 0.6)
click(158, 3800, 0.2); click(161, 5200, 0.22)  # tweezers close
creak(166, 212, 0.08, 220)                     # tube slides out of the sheath
# ---- B02 glint, B03 flight through the bore
shimmer(250, 0.1)
whoosh(405, 500, 120, 1800, 0.3, 0.0)
n = idx(500) - idx(410); tt = np.arange(n) / SR
put(bandnoise(n, 60, 400) * (0.5 + 0.5 * np.sin(2 * np.pi * 18 * tt)) * np.sin(np.pi * tt / tt[-1]), 410, 0.2)   # rib flutter
# ---- B04 touch, buckle, wobble, harder press
click(673, 2600, 0.14); creak(674, 706, 0.16, 120); wobble(728, 778, 170, 0.14)
click(808, 2400, 0.14); creak(810, 862, 0.2, 95)
# ---- B05 dip, gloop, drip, UV cure
plop(993, 700, 180, 0.28, 0.25); creak(996, 1042, 0.06, 300)
plop(1084, 1200, 400, 0.16, 0.12); plop(1107, 900, 300, 0.12, 0.1)
zap(1094, 1136, 0.12)
# ---- B06 slide into the needle, glue, release
creak(1234, 1258, 0.08, 260); click(1259, 3000, 0.2); plop(1262, 600, 300, 0.08, 0.15); click(1272, 4800, 0.16); click(1284, 4400, 0.1)
# ---- B07 pull-back, the printer builds itself around the needle
whoosh(1346, 1470, 150, 2500, 0.22, -0.2)
for k, f in enumerate(range(1386, 1462, 7)):
    thunk(f, 80 + 15 * (k % 4), 0.22 + 0.04 * (k % 3), 0.1, -0.5 + k * 0.09); click(f + 1, 2200 + 300 * (k % 3), 0.08)
motor(1456, 1545, 300, 0.1)
# ---- B08 plunger pushes, dive, ink flows
motor(1550, 1700, 220, 0.11, False)
whoosh(1560, 1686, 200, 3500, 0.24, 0.3)
n = idx(1734) - idx(1652); put(bandnoise(n, 150, 900) * fade(n, 0.2, 0.3), 1652, 0.1)   # ink gurgle
plop(1760, 1500, 600, 0.1, 0.1)                                                       # bead appears
# ---- B09 printing the lines, B10 the towers
motor(1772, 1886, 520, 0.11); motor(1902, 2014, 560, 0.11)
motor(2046, 2196, 680, 0.1); motor(2212, 2298, 700, 0.1)
for f in range(2050, 2192, 9): click(f, 6000, 0.035)
for f in range(2214, 2296, 5): click(f, 6200, 0.03)
whoosh(2288, 2368, 150, 2000, 0.12)
# ---- B11 mosquito flies in and lands; B12 takes off, pull-back to the lab
whine(2369, 2470, 520, 0.12, 0.2, -0.4, fi=0.6, fo=0.15)
click(2470, 1800, 0.05); click(2474, 2000, 0.04)
whine(2696, 2780, 600, 0.4, 0.2, 0.4, fi=0.05, fo=0.6)
whoosh(2604, 2760, 120, 2400, 0.2, 0.0)
motor(2604, 2700, 480, 0.07)

mix = np.stack([L, R], 1)[:int(FR / 60 * SR)]
peak = np.abs(mix).max(); mix *= 10 ** (-14 / 20) / peak          # peaks at -14 dBFS
pcm = (mix * 32767).astype(np.int16)
with wave.open(OUT, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('SFX', OUT, round(len(pcm) / SR, 2), 's, peak -14 dBFS')
