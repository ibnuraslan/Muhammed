"""WTF-022 SFX: synthesised (our own, no licence needed), one cue per VISIBLE on-screen action, mixed under the client's VO.
Final mix peak normalised to -6 dBFS (director rule). python3 mix_sfx.py VO.mp3 OUT.wav"""
import sys, subprocess, numpy as np, wave
SR = 48000
VO, OUT = sys.argv[1], sys.argv[2]
rng = np.random.default_rng(22)
def dec(p):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 's16le', '-ac', '2', '-ar', str(SR), '-'], check=True, capture_output=True).stdout
    return np.frombuffer(raw, np.int16).reshape(-1, 2).astype(np.float64) / 32768
vo = dec(VO); N = len(vo) + SR * 2; FEND = 2100
N = max(N, int(FEND / 60 * SR) + SR)
mix = np.zeros((N, 2))
t_ = lambda d: np.arange(int(d * SR)) / SR
def env(n, a=0.005, r=0.05):
    e = np.ones(n); ai = min(n, int(a * SR)); ri = min(n, int(r * SR))
    if ai: e[:ai] = np.linspace(0, 1, ai)
    if ri: e[-ri:] *= np.linspace(1, 0, ri)
    return e
def lp(x, a):          # one-pole low-pass, a in (0,1): smaller = darker
    y = np.empty_like(x); s = 0.0
    for i in range(len(x)): s += a * (x[i] - s); y[i] = s
    return y
def lpf(x, cut):       # fast FFT low-pass
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X[f > cut] *= np.exp(-(f[f > cut] - cut) / (cut * 0.3)); return np.fft.irfft(X, len(x))
def hpf(x, cut):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X[f < cut] *= (f[f < cut] / cut) ** 2; return np.fft.irfft(X, len(x))
def norm(x): return x / (np.abs(x).max() + 1e-9)
def put(frame, x, db, pan=0.0):
    x = norm(x) * 10 ** (db / 20); i = int((frame - 1) / 60 * SR); j = min(N, i + len(x))
    mix[i:j, 0] += x[:j - i] * (1 - max(0, pan)); mix[i:j, 1] += x[:j - i] * (1 + min(0, pan))
# ---- sound designs
def click(dur=0.09, f0=1800, body=180):
    t = t_(dur); x = np.sin(2 * np.pi * body * t) * np.exp(-t * 60) + 0.5 * hpf(rng.standard_normal(len(t)), f0) * np.exp(-t * 180)
    return x * env(len(t), 0.0005, 0.02)
def beep(f=1320, dur=0.12, h=0.3):
    t = t_(dur); x = (np.sin(2 * np.pi * f * t) + h * np.sin(4 * np.pi * f * t)) * env(len(t), 0.004, 0.06); return x
def chime(f=880, dur=0.6):
    t = t_(dur); x = sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t * d) for a, m, d in ((1, 1, 6), (0.5, 2.01, 9), (0.25, 3.0, 12)))
    return x * env(len(t), 0.003, 0.1)
def pop(f=600, dur=0.18):
    t = t_(dur); fr = f * (1 + 1.5 * np.exp(-t * 30)); x = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 18); return x * env(len(t), 0.002, 0.05)
def clunk(dur=0.35, f=95):
    t = t_(dur); x = np.sin(2 * np.pi * f * t) * np.exp(-t * 18) + 0.6 * np.sin(2 * np.pi * f * 2.7 * t) * np.exp(-t * 30)
    x += 0.4 * lpf(rng.standard_normal(len(t)), 2500) * np.exp(-t * 60); return x * env(len(t), 0.001, 0.08)
def clack(): return clunk(0.18, 320)
def slide(dur=1.4, f=220):
    t = t_(dur); motor = np.sin(2 * np.pi * (f + 30 * np.sin(2 * np.pi * 3 * t)) * t) * 0.4 + 0.2 * np.sin(2 * np.pi * f * 2 * t)
    fric = lpf(rng.standard_normal(len(t)), 1800) * 0.5; return (motor + fric) * env(len(t), 0.08, 0.2)
def hiss(dur=4.0, cut=6000, a=0.4, r=1.2):
    t = t_(dur); x = hpf(lpf(rng.standard_normal(len(t)), cut), 900) * (1 + 0.25 * np.sin(2 * np.pi * 0.7 * t)); return x * env(len(t), a, r)
def crackle(dur=3.0, rate=40):
    n = int(dur * SR); x = np.zeros(n)
    for _ in range(int(dur * rate)):
        i = rng.integers(0, n - 2000); k = click(0.02, 4000, rng.uniform(2500, 6000)) * rng.uniform(0.2, 1); x[i:i + len(k)] += k
    return x * env(n, 0.3, 0.5)
def motor(dur, f0, f1, a=0.3, r=0.5):
    t = t_(dur); f = np.linspace(f0, f1, len(t)) if f1 != f0 else np.full(len(t), f0)
    ph_ = 2 * np.pi * np.cumsum(f) / SR; x = 0.6 * np.sin(ph_) + 0.3 * np.sin(2 * ph_) + 0.15 * np.sin(3 * ph_)
    x += 0.15 * lpf(rng.standard_normal(len(t)), 900); return x * env(len(t), a, r)
def whine(dur, f0, f1, a=0.3, r=0.4):
    t = t_(dur); f = f0 * (f1 / f0) ** (t / dur); ph_ = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph_) + 0.35 * np.sin(2 * ph_ + 0.3) + 0.12 * np.sin(3 * ph_); return x * env(len(t), a, r)
def zap(dur=0.35):
    t = t_(dur); f = 140 * (1 + 0.5 * np.sin(2 * np.pi * 9 * t)); x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.3
    x = lpf(x, 3000) + 0.3 * hpf(rng.standard_normal(len(t)), 3000) * np.exp(-t * 20); return x * np.exp(-t * 6) * env(len(t), 0.002, 0.08)
def shimmer(dur=1.0, f=1400):
    t = t_(dur); x = sum(np.sin(2 * np.pi * f * m * t + m) * (0.6 ** k) for k, m in enumerate((1, 1.5, 2.0, 2.52)))
    return x * (0.5 + 0.5 * np.sin(2 * np.pi * 7 * t)) * env(len(t), 0.15, 0.4)
def whoosh(dur=0.7):
    t = t_(dur); x = rng.standard_normal(len(t)); c = 400 + 3000 * np.sin(np.pi * t / dur)
    y = np.zeros_like(x); s = 0.0
    for i in range(len(x)):
        a = min(1.0, 2 * np.pi * c[i] / SR); s += a * (x[i] - s); y[i] = s
    return y * np.sin(np.pi * t / dur) ** 2
def pat():
    a = clunk(0.12, 140); b = click(0.06, 1500, 220); a[:len(b)] += 0.4 * b; return a
# ---- cues (film frames, 60 fps) -- every one has its source on screen
put(20, click(0.11, 1500, 150), -14)                          # MAIN slams the green button
put(24, beep(1320, 0.14), -26)                                 # button lights green
put(34, slide(1.45, 210), -22, 0.2)                            # tray slides into the slot
put(118, clunk(0.3, 120), -20, 0.2)                            # tray seats
put(64, pop(700), -26); put(70, chime(1320, 0.5), -30)         # magnifier hologram pops up, glint ring
put(150, chime(990, 0.5), -30)                                 # hair-stage highlight ring
put(170, pop(900, 0.12), -28); put(178, pop(1000, 0.12), -30)  # measure bars
put(262, slide(0.35, 300), -22); put(280, clunk(0.3, 110), -18)  # shutter seals the slot
for k in range(4): put(284 + k * 4 + 6, clack(), -21, (-0.3, 0.3, -0.2, 0.2)[k])   # lid clamps snap
put(282, chime(784, 0.6), -31)                                  # chamber highlight ring
put(300, motor(9.0, 30, 55, 1.2, 1.0), -24, 0.3)                # pump spins up (flywheel)
put(380, hiss(6.0, 7000, 0.6, 2.0), -24); put(380, crackle(3.2, 35), -27)   # vapour + frost creeping
put(405, pop(650), -27)                                         # temp panel
for f in range(425, 528, 3): put(f, beep(2200, 0.025, 0.0), -36)  # counter ticks
put(527, chime(660, 0.8), -24)                                  # -269 locks
put(620, shimmer(1.4, 900), -27)                                # sphere lifts off the disc
put(668, hiss(1.2, 4000, 0.05, 0.6), -30); put(668, chime(1046, 0.6), -30)  # disc rim glows cold
put(770, zap(0.4), -22)                                         # coils energise
for f in range(794, 925, 24):
    for k in range(4): put(f + k * 6, zap(0.12), -33, (-0.5, -0.15, 0.15, 0.5)[k])   # rotating coil chase
put(786, shimmer(1.2, 1600), -28)                               # field rings appear
put(866, whine(4.0, 120, 900, 0.2, 0.1), -24)                   # sphere starts spinning, speeds up
put(925, whine(2.45, 900, 2600, 0.05, 0.15), -26)               # faster still (macro)
put(972, chime(1568, 0.5), -32)                                 # gap highlight
put(1069, motor(4.0, 55, 55, 0.2, 0.4), -28, 0.3)               # lab: pump runs
put(1085, pop(650), -27)
for k, f in enumerate(range(1100, 1256, 3)): put(f, beep(2000 + 6 * k, 0.025, 0.0), -35)
put(1255, chime(880, 0.9), -22)                                 # 138,000,000 locks
put(1304, motor(5.0, 55, 55, 0.2, 0.4), -29, 0.3)
put(1330, pop(650), -27); put(1335, pop(820, 0.14), -28)
put(1500, whine(1.0, 600, 1200, 0.02, 0.1), -30)                # sweep ring fills one second
put(1560, chime(1175, 0.6), -27)
put(1680, pat(), -24, -0.2); put(1684, pat(), -25, 0.2)         # palms land on the desk
put(1712, chime(988, 0.5), -31)                                 # microscope highlight ring
put(1825, whine(3.0, 2600, 2700, 0.1, 0.3), -29)                # spinning sphere (macro)
put(1832, chime(1568, 0.5), -31)
for k in range(6): put(1880 + k * 22, whoosh(0.8), -26)         # sound-wave rings expand
put(1943, pop(700), -26)
put(1991, motor(2.0, 55, 55, 0.2, 0.5), -30, 0.3)
mix[:len(vo)] += vo
pk = np.abs(mix).max(); mix *= 10 ** (-6 / 20) / pk
print('PEAK_DBFS', round(20 * np.log10(np.abs(mix).max()), 2), 'VO_GAIN_DB', round(20 * np.log10(10 ** (-6 / 20) / pk), 2))
mix = mix[:int(FEND / 60 * SR)]
with wave.open(OUT, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix, -1, 1) * 32767).round().astype(np.int16).tobytes())
print('MIX', OUT)
