"""FloatingCrosswalk v001: synthesised SFX bed (CC0: every sound is generated here from noise and oscillators, no samples).
python3 sfx.py out.wav [beats.json]
Aligned to frame 1 (t = (frame - 1) / 60). Peaks normalised to -16 dBFS so the bed sits about 12 dB under a VO peaking near -4 dBFS;
when the client VO arrives, sfx.py --duck vo.mp3 ducks the bed a further 6 dB under speech."""
import sys, os, json, subprocess, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
_d = open(os.path.join(HERE, "design.py")).read().replace("from mathutils import Vector", "Vector = lambda t: t")
_g = {}
exec(_d.split("# ---- crosswalks")[0], _g)          # timing only
warp, END_S = _g["warp"], _g["END_S"]
from scipy.signal import butter, sosfilt
SR = 48000
DUR = END_S
N = int(DUR * SR)
rng = np.random.default_rng(15)
out = np.zeros((N, 2))
t_all = np.arange(N) / SR

def bp(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, hi], btype='band', fs=SR, output='sos'), x)
def lp(x, hi, order=2): return sosfilt(butter(order, hi, btype='low', fs=SR, output='sos'), x)
def hp(x, lo, order=2): return sosfilt(butter(order, lo, btype='high', fs=SR, output='sos'), x)
def env(n, a, r):
    e = np.ones(n); a = int(a * SR); r = int(r * SR)
    if a: e[:a] = np.linspace(0, 1, a)
    if r: e[-r:] *= np.linspace(1, 0, r)
    return e
def place(sig, t0, gain=1.0, pan=0.0):
    """t0 on the blocking timeline (warped to the VO timeline); the sound is squeezed to the warped length"""
    t1 = t0 + len(sig) / SR
    a, b = warp(t0), warp(t1)
    n_new = max(1, int((b - a) * SR))
    if abs(n_new - len(sig)) > 4:
        sig = np.interp(np.linspace(0, len(sig) - 1, n_new), np.arange(len(sig)), sig)
    t0 = a
    i = int(t0 * SR); j = min(N, i + len(sig))
    if j <= i: return
    s = sig[: j - i] * gain
    out[i:j, 0] += s * (1 - max(0, pan)); out[i:j, 1] += s * (1 + min(0, pan))
def noise(d): return rng.standard_normal(int(d * SR))
def engine(d, f0, f1, rough=0.3):
    n = int(d * SR); f = np.linspace(f0, f1, n); ph = 2 * np.pi * np.cumsum(f) / SR
    s = np.sign(np.sin(ph)) * 0.4 + np.sin(2 * ph) * 0.3 + np.sin(0.5 * ph) * 0.4
    s = lp(s + rough * noise(d)[:n] * 0.3, 900)
    return s
def screech(d, f=1900):
    n = int(d * SR); tt = np.arange(n) / SR
    wob = f * (1 + 0.04 * np.sin(2 * np.pi * 7 * tt) + 0.02 * rng.standard_normal(n).cumsum() / np.sqrt(n))
    tone = np.sin(2 * np.pi * np.cumsum(wob) / SR) * 0.5
    return tone + bp(noise(d)[:n], 1200, 4000) * 0.8
def whoosh(d, f0, f1):
    n = int(d * SR); x = noise(d)[:n]; y = np.zeros(n); seg = 2048
    for k in range(0, n, seg):
        c = f0 + (f1 - f0) * (k / n); y[k:k + seg] = bp(x[max(0, k - 4096):k + seg], max(60, c * 0.6), c * 1.4)[-len(y[k:k + seg]):]
    return y * np.sin(np.pi * np.linspace(0, 1, n)) ** 1.5

# city ambience bed (distant traffic hum + air), very low, whole film
amb = lp(noise(DUR), 400) * 0.25 + bp(noise(DUR), 1500, 5000) * 0.03
out[:len(amb[:N]), 0] += amb[:N] * 0.35; out[:len(amb[:N]), 1] += amb[:N] * 0.35
# 0.0-1.2 the blue car: engine braking down + tyre screech + skid end thump
place(engine(1.4, 95, 40) * env(int(1.4 * SR), 0.0, 0.4), 0.0, 0.5)
place(screech(1.15) * env(int(1.15 * SR), 0.02, 0.25), 0.03, 0.55, pan=-0.1)
thump = lp(noise(0.25), 120) * env(int(0.25 * SR), 0.005, 0.2) * 3
place(thump, 1.10, 0.6)
# 1.3-4.0 the camera flies out and up the street
place(whoosh(2.6, 300, 1800), 1.35, 0.55)
# 4.0-8.4 rollers on asphalt: wet soft strokes at the painters' stroke rates
for rate, t0, t1, g, pan in ((0.9, 3.0, 6.7, 0.30, 0.3), (0.8, 3.0, 8.4, 0.28, -0.3)):
    tt = t0
    while tt < t1:
        d = 0.5 / rate
        st = bp(noise(d), 400, 2500) * np.sin(np.pi * np.linspace(0, 1, int(d * SR))) ** 2
        place(st, tt, g, pan); tt += d
# 8.4-12.8 high up: air; 12.8-18.6 the swoop down
place(bp(noise(4.4), 200, 900) * env(int(4.4 * SR), 0.8, 1.0), 8.4, 0.25)
place(whoosh(5.6, 1600, 250), 12.9, 0.5)
# 24.9-28.5 the red car approaches fast and passes
d = 3.6
place(engine(d, 70, 120) * np.linspace(0.15, 1.0, int(d * SR)) ** 2, 24.9, 0.6, pan=0.2)
place(whoosh(1.2, 500, 1500), 27.6, 0.45, pan=-0.2)
# 28.5-29.7 hard brake: shorter squeal + tyre chirp; then the creep and stop
place(screech(0.9, 2300) * env(int(0.9 * SR), 0.02, 0.3), 28.5, 0.4)
place(engine(3.8, 70, 45) * env(int(3.8 * SR), 0.1, 1.0), 29.5, 0.4)
place(bp(noise(0.5), 2500, 6000) * env(int(0.5 * SR), 0.05, 0.4), 33.2, 0.12)   # brake hiss
# 33.3-42.5 idle
place(engine(9.2, 38, 38, 0.2) * env(int(9.2 * SR), 0.5, 0.5), 33.3, 0.22)
place(whoosh(1.6, 300, 700), 37.9, 0.25)
# 42.5-45.5 pulls away and rolls over the paint
place(engine(3.0, 40, 75) * env(int(3.0 * SR), 0.2, 0.1), 42.5, 0.4)
place(lp(noise(2.6), 700) * env(int(2.6 * SR), 0.4, 0.2), 42.9, 0.35)

# level: SFX peaks 12 dB under the VO peak, and a further 6 dB duck while the voice speaks
vo = sys.argv[2] if len(sys.argv) > 2 else None
target_pk = 10 ** (-16 / 20)
if vo:
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", vo, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"])
    v = np.frombuffer(raw, np.float32)[:N]
    vpk = float(np.max(np.abs(v))); target_pk = vpk * 10 ** (-12 / 20)
    win = int(0.05 * SR); env_ = np.convolve(np.abs(v), np.ones(win) / win, mode="same")
    speech = np.zeros(N); speech[:len(env_)] = (env_ > 0.02 * vpk).astype(float)
    k = int(0.15 * SR); speech = np.convolve(speech, np.ones(k) / k, mode="same")
    duck = 1.0 - 0.5 * np.clip(speech, 0, 1)          # -6 dB under speech
    print("VO peak dBFS %.1f" % (20 * np.log10(vpk)))
else:
    duck = np.ones(N)
pk = np.max(np.abs(out)); out *= target_pk / pk
out[:, 0] *= duck; out[:, 1] *= duck
o = sys.argv[1]
import wave
with wave.open(o, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(out, -1, 1) * 32767).astype(np.int16).tobytes())
print("SFX", o, "dur", round(DUR, 2), "peak dBFS %.1f" % (20 * np.log10(np.max(np.abs(out)) + 1e-9)))
