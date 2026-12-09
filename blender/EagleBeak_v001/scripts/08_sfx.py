"""Synthesised SFX bed for C21 (no samples, so no licences). numpy only.
python3 08_sfx.py out.wav [anchors.json]
Events are keyed to film frames (60 fps). If an anchors json {"src_frames": [...], "dst_frames": [...]} is given,
event frames are remapped piecewise-linearly (VO retime). Peak is normalised to -14 dBFS (about 12 dB under a VO peaking at -2)."""
import sys, json, wave
import numpy as np
SR = 48000; FPS = 60; DUR_F = 2400
rng = np.random.default_rng(21)
out = sys.argv[1]
remap = lambda f: f
if len(sys.argv) > 2:
    A = json.load(open(sys.argv[2])); remap = lambda f: float(np.interp(f, A["src_frames"], A["dst_frames"])); DUR_F = int(A["dst_frames"][-1])
N = int(DUR_F / FPS * SR) + SR
mix = np.zeros(N)

def t0(f): return int((remap(f) - 1) / FPS * SR)
def band(x, lo, hi, tilt=0.0):
    X = np.fft.rfft(x); fr = np.fft.rfftfreq(len(x), 1 / SR)
    m = ((fr >= lo) & (fr <= hi)).astype(float)
    m = np.convolve(m, np.ones(31) / 31, mode="same")            # soft edges
    if tilt: m *= (np.maximum(fr, 20) / 1000.0) ** tilt
    return np.fft.irfft(X * m, len(x))
def env(n, a, d, shape=2.0):
    e = np.ones(n); na = max(1, int(a * SR)); nd = max(1, int(d * SR))
    e[:na] = np.linspace(0, 1, na); e[-nd:] *= np.linspace(1, 0, nd) ** shape
    return e
def norm(x): return x / (np.abs(x).max() + 1e-9)
def put(f, x, gain_db):
    i = t0(f); x = norm(x) * 10 ** (gain_db / 20)
    j = min(N, i + len(x)); mix[i:j] += x[: j - i]
def noise(sec): return rng.normal(size=int(sec * SR))

# ---------------- sounds
def wind(sec, lo=150, hi=1400):
    x = band(noise(sec), lo, hi, -0.8); lfo = 0.6 + 0.4 * np.sin(np.linspace(0, sec * 1.3, len(x)) + 1.0)
    return x * lfo * env(len(x), 0.8, 0.8, 1)
def whoosh(sec=0.7, lo=200, hi=3000):
    x = band(noise(sec), lo, hi, -0.5); n = len(x); e = np.sin(np.linspace(0, np.pi, n)) ** 2
    return x * e
def slowmo_bullet(sec):   # deep rising drone + air
    n = int(sec * SR); t = np.arange(n) / SR
    f = 45 + 120 * (t / sec) ** 2; ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) * 0.8 + band(noise(sec), 80, 600, -1) * 0.5) * env(n, 0.5, 0.2, 1) * (0.3 + 0.7 * t / sec)
def crack():
    n = int(0.35 * SR); t = np.arange(n) / SR
    click = band(noise(0.35), 1800, 9000) * np.exp(-t * 60)
    thump = np.sin(2 * np.pi * 70 * t) * np.exp(-t * 12)
    return click * 1.0 + thump * 0.9
def tick(hi=8000, dec=200, sec=0.05):
    n = int(sec * SR); t = np.arange(n) / SR
    return band(noise(sec), 2500, hi) * np.exp(-t * dec)
def flap(sec=0.22):
    n = int(sec * SR); t = np.arange(n) / SR
    return band(noise(sec), 60, 900, -1.2) * np.sin(np.pi * np.minimum(t / sec, 1)) ** 1.5
def thud(sec=0.25, f0=60):
    n = int(sec * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * f0 * t) * np.exp(-t * 18) + band(noise(sec), 100, 800) * np.exp(-t * 40) * 0.5
def slap():
    n = int(0.18 * SR); t = np.arange(n) / SR
    return band(noise(0.18), 300, 2500) * np.exp(-t * 35) + np.sin(2 * np.pi * 110 * t) * np.exp(-t * 30) * 0.6
def river(sec):
    x = band(noise(sec), 120, 2200, -0.6) + band(noise(sec), 2000, 6000, -1) * 0.3
    return x * env(len(x), 1.2, 1.2, 1)
def squish(sec=0.3):
    n = int(sec * SR); t = np.arange(n) / SR
    f = 180 + 120 * np.sin(np.pi * t / sec); ph = 2 * np.pi * np.cumsum(f) / SR
    return (band(noise(sec), 150, 900) * 0.6 + np.sin(ph) * 0.15) * np.sin(np.pi * t / sec)
def beep(sec=0.12, f0=1200):
    n = int(sec * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * f0 * t) * env(n, 0.005, 0.04)
def hum(sec, f0=120):
    n = int(sec * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * f0 * t) + 0.3 * np.sin(2 * np.pi * 2 * f0 * t)) * env(n, 0.15, 0.2, 1)
def stepper(sec):
    n = int(sec * SR); t = np.arange(n) / SR
    f = 330 + 90 * np.sign(np.sin(2 * np.pi * 1.7 * t)); ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sign(np.sin(ph)) * 0.25 + np.sin(ph) * 0.5) * env(n, 0.1, 0.1, 1) * (0.7 + 0.3 * np.sin(2 * np.pi * 3.1 * t))
def scrape(sec=0.6):
    x = band(noise(sec), 1500, 6000) ; n = len(x); return x * np.sin(np.linspace(0, np.pi, n)) * 0.6
def hiss(sec):
    x = band(noise(sec), 3000, 9000); return x * env(len(x), 0.05, 0.1, 1)
def rustle(sec=0.5):
    x = band(noise(sec), 400, 5000, -0.5); n = len(x)
    am = np.abs(band(noise(sec), 5, 40)); am /= am.max() + 1e-9
    return x * am * env(n, 0.05, 0.15)

# ---------------- timeline (film frames; levels in dB relative to the loudest event before normalisation)
put(1, wind(4.0), -14)
put(1, slowmo_bullet(70 / 60), -8)
put(70, crack(), 0)
for f in (72, 77, 83, 90, 98, 108): put(f, tick(9000, 120, 0.08), -16)
for f in (140, 165): put(f, flap(0.35), -12)
put(170, whoosh(1.0, 150, 2000), -12)
put(244, river(5.9), -20)
for f in (262, 276): put(f, flap(0.3), -10)
put(292, thud(0.3, 55), -12)
for f in (360, 458): put(f, tick(5000, 300, 0.04), -14)          # beak closes on the fish
for f in (404, 494): put(f, slap(), -6)
for f in (406, 496): put(f, tick(9000, 400, 0.03), -18)          # drops
put(522, rustle(0.7), -14)
put(600, whoosh(1.2, 150, 2500), -12)                             # rise and fly to the window
put(658, whoosh(0.6, 300, 3500), -11)                             # through the window
for f in (712, 752, 795): put(f, squish(0.35), -14)
put(843, squish(0.5), -12)                                        # peel
put(906, beep(0.1, 1400), -18); put(906, hum(1.3, 240), -24)      # laser scan
for f in (1066, 1095): put(f, beep(0.05, 2200), -20)              # CAD clicks
put(1128, whoosh(0.5, 250, 3500), -12)                            # whip to the printer
put(1150, stepper(1.9), -20)
put(1150, tick(7000, 250, 0.04), -16)                             # tweezers picked up (off screen)
put(1280, whoosh(0.7, 200, 2500), -14)
put(1385, tick(9000, 350, 0.05), -12)                             # pin seats
put(1565, scrape(0.8), -16); put(1612, tick(6000, 300, 0.05), -10)  # tip slides on, clicks home
put(1690, hiss(1.3), -22)                                         # glue
put(1795, hum(0.8, 120), -20); put(1795, beep(0.08, 900), -22)    # UV cure
put(1880, rustle(0.8), -12)                                       # towel slides, she stands
put(1925, rustle(0.6), -12)                                       # rouse
for f in (1990, 2004, 2018, 2032, 2046, 2060): put(f, flap(0.3), -9)
put(2020, whoosh(0.8, 200, 3000), -11)                            # out of the window
put(2085, river(5.4), -20)
put(2092, flap(0.35), -9); put(2110, flap(0.3), -10); put(2118, thud(0.3, 60), -12)
put(2176, tick(5000, 300, 0.04), -12); put(2180, slap(), -14)     # takes the fish
for f in (2270, 2290): put(f, flap(0.45), -7)                     # mantle
put(2295, rustle(1.0), -16)

mix = mix[: int((DUR_F + 30) / FPS * SR)]
mix = mix / (np.abs(mix).max() + 1e-9) * 10 ** (-14 / 20)
# fade the tail
k = int(0.5 * SR); mix[-k:] *= np.linspace(1, 0, k)
pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
st = np.stack([pcm, pcm], 1).reshape(-1)
with wave.open(out, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes())
print("SFX", out, round(len(pcm) / SR, 2), "s, peak -14 dBFS")
