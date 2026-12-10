"""JungleSoldier v001: the SFX bed, fully synthesised here (no third-party audio, so it is our own / CC0).
python3 sfx.py <out.wav> [anchors.json]
Events are placed at film frames (60 fps). With anchors.json ({"anchors": [[old, new], ...], "end": N}) the
frames are remapped beat by beat to the retimed film. The mix peaks at about -18 dBFS so it sits roughly
12 dB under a normalised voice; no music."""
import sys, json, wave, numpy as np
SR = 48000; FPS = 60
rng = np.random.default_rng(18)
args = sys.argv[1:]; OUT = args[0]
END = 3392; AN = None
if len(args) > 1:
    cfg = json.load(open(args[1])); AN = cfg["anchors"]; END = cfg.get("end", END)
def F(f):
    """old frame -> new frame (piecewise linear between beat anchors)"""
    if not AN: return f
    for (a0, b0), (a1, b1) in zip(AN, AN[1:]):
        if f <= a1: return b0 + (f - a0) * (b1 - b0) / max(1, (a1 - a0))
    return AN[-1][1] + (f - AN[-1][0])
N = int((END / FPS + 0.5) * SR)
mix = np.zeros(N)
def t2s(f): return int((F(f) - 1) / FPS * SR)
def band(x, lo, hi):
    X = np.fft.rfft(x); fr = np.fft.rfftfreq(len(x), 1 / SR)
    X[(fr < lo) | (fr > hi)] = 0; return np.fft.irfft(X, len(x))
def env(n, a, r, shape=2.0):
    e = np.ones(n); ka = max(1, int(a * SR)); kr = max(1, int(r * SR))
    e[:ka] = np.linspace(0, 1, ka) ** shape if ka < n else e[:ka]
    e[-kr:] *= np.linspace(1, 0, kr) ** shape
    return e
def put(sig, f, gain):
    i = t2s(f); j = min(N, i + len(sig))
    if i < 0 or i >= N: return
    mix[i:j] += sig[:j - i] * gain
def noise(sec): return rng.standard_normal(int(sec * SR))
def db(x): return 10 ** (x / 20)

# ---- jungle ambience (clearing beats): soft air, insects, sparse birds
amb = band(rng.standard_normal(N), 80, 2500) * 0.05
ins = band(rng.standard_normal(N), 4000, 7000) * (0.5 + 0.5 * np.sin(2 * np.pi * 28 * np.arange(N) / SR)) * 0.025
ambient = amb + ins
gate = np.ones(N)
for a_, b_ in ((1880, 2245),):                      # in the sky: no jungle bed (wind instead)
    i, j = t2s(a_), t2s(b_); gate[i:j] = 0.0
    k = int(0.4 * SR); gate[max(0, i - k):i] *= np.linspace(1, 0, min(k, i)); gate[j:j + k] *= np.linspace(0, 1, len(gate[j:j + k]))
mix += ambient * gate * db(-6)
def bird(f, base=2600, gain=db(-14)):
    n = int(0.22 * SR); t = np.arange(n) / SR
    fq = base * (1 + 0.25 * np.sin(2 * np.pi * 9 * t)) * np.linspace(1.1, 0.85, n)
    s = np.sin(2 * np.pi * np.cumsum(fq) / SR) * env(n, 0.01, 0.12)
    put(s, f, gain)
for f in list(range(250, 1880, 170)) + list(range(2300, 3392, 150)):
    bird(f + rng.integers(0, 60), base=rng.uniform(2200, 3600))
# ---- aircraft
def engine(f0, f1, fpeak, hz, gain, jet=False):
    n = t2s(f1) - t2s(f0); t = np.arange(n) / SR; tp = (t2s(fpeak) - t2s(f0)) / SR
    dop = 1 + 0.10 * np.tanh(-(t - tp) * 1.5)            # pitch drops as it passes
    if jet:
        s = band(rng.standard_normal(n), 60, 6000) * 0.6 + band(rng.standard_normal(n), 30, 300)
        s *= 0.6 + 0.4 * dop
    else:
        ph = np.cumsum(hz * dop) / SR
        s = sum(np.sign(np.sin(2 * np.pi * k * ph)) / k for k in (1, 2, 3)) * 0.3 + band(rng.standard_normal(n), 80, 1500) * 0.3
        s *= 1 + 0.35 * np.sin(2 * np.pi * ph * 0.5)
    loud = 1 / (1 + ((t - tp) / 0.9) ** 2)
    s = band(s * loud * env(n, 0.3, 0.6), 30, 9000)
    put(s, f0, gain)
engine(1, 520, 50, 92, db(-2))                       # the drop plane overhead at the start
engine(1500, 1700, 1585, 140, db(0))                 # the fighter screams over the canopy
engine(1940, 2050, 2000, 150, db(-8))                # the fighter in the sky (chase)
engine(2052, 2310, 2240, 0, db(-1), jet=True)        # the jet
def whoosh(f, dur, gain, lo=200, hi=3000):
    n = int(dur * SR); s = band(rng.standard_normal(n), lo, hi) * np.sin(np.linspace(0, np.pi, n)) ** 2
    put(s, f, gain)
whoosh(2036, 0.45, db(-6), 100, 1500)                # through the cloud
for f in (1890, 2150, 2200):                         # wind in the sky
    whoosh(f, 1.2, db(-12), 100, 900)
whoosh(2169, 2.4, db(-16), 300, 4000)                # the decades race past (time-lapse swell)
# ---- paper: the leaflets falling, the snatch, the crumple
def crackle(f, dur, dens, gain):
    n = int(dur * SR); s = np.zeros(n)
    for _ in range(int(dens * dur)):
        i = rng.integers(0, n - 400); L = rng.integers(60, 400)
        s[i:i + L] += rng.standard_normal(L) * np.linspace(1, 0, L)
    put(band(s, 1500, 9000), f, gain)
crackle(20, 5.5, 40, db(-16))
whoosh(288, 0.2, db(-14), 600, 5000)
crackle(418, 0.5, 260, db(-8))                       # the crumple in his fist
whoosh(456, 0.25, db(-12), 500, 4000)                # the throw
crackle(486, 0.1, 80, db(-16))
# ---- footsteps
def steps(f0, f1, every, gain):
    for f in range(f0, f1, every):
        n = int(0.09 * SR); s = band(noise(0.09), 60, 900) * env(n, 0.003, 0.08) + band(noise(0.09), 1500, 6000) * env(n, 0.003, 0.05) * 0.4
        put(s, f + rng.integers(-2, 3), gain)
steps(655, 880, 24, db(-14)); steps(1588, 1690, 15, db(-10)); steps(2335, 2520, 28, db(-15))
steps(2455, 2575, 26, db(-15)); steps(3240, 3392, 26, db(-15))
# ---- the coconut: the swing, the crack, the splash
whoosh(1300, 0.3, db(-12), 300, 3000)
n = int(0.5 * SR); t = np.arange(n) / SR
crack = (np.sin(2 * np.pi * 620 * t) * 0.6 + np.sin(2 * np.pi * 1180 * t) * 0.4) * np.exp(-t * 30) + band(noise(0.5), 800, 8000) * np.exp(-t * 60)
put(crack, 1318, db(-2))
put(band(noise(0.7), 400, 5000) * np.exp(-np.arange(int(0.7 * SR)) / SR * 6) , 1320, db(-10))
# ---- rifle and cloth
def clack(f, gain):
    n = int(0.18 * SR); t = np.arange(n) / SR
    s = (np.sin(2 * np.pi * 380 * t) + 0.5 * np.sin(2 * np.pi * 1900 * t)) * np.exp(-t * 45) + band(noise(0.18), 2000, 8000) * np.exp(-t * 80) * 0.5
    put(s, f, gain)
clack(2420, db(-10)); clack(3093, db(-8))
for f in (2945, 2990, 3060): whoosh(f, 0.25, db(-20), 800, 5000)   # sleeve rustles
mix = band(mix, 25, 16000)
mix *= db(-18) / (np.max(np.abs(mix)) + 1e-9)          # peak -18 dBFS
pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
with wave.open(OUT, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("SFX_OK", OUT, round(N / SR, 2), "s")
