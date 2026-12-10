"""SurpriseExecution SFX bed: every sound is SYNTHESISED here with numpy (no samples, so no licence issues: CC0 / own work).
python3 sfx_mix.py <vo_words.json> <out.wav> [end_frame]
Events are placed on the same word frames as the animation (frame = 1 + round(t*60)), so a VO retime moves them too.
Peaks are normalised to -15 dBFS so the bed sits about 12 dB under a normalised voice; no music, no constant noise."""
import sys, json, math, wave, struct
import numpy as np
SR = 48000
W = json.load(open(sys.argv[1])); OUT = sys.argv[2]; END = int(sys.argv[3]) if len(sys.argv) > 3 else 3810
rng = np.random.default_rng(24)
def wf(word, n=1):
    k = 0
    for w in W:
        if w["w"].lower().strip(".,'").startswith(word.lower()):
            k += 1
            if k == n: return w["f"]
    raise KeyError(word)
def t_of(f): return (f - 1) / 60.0
N = int(t_of(END + 1) * SR)
L = np.zeros(N); R = np.zeros(N)

def band(x, lo, hi):
    X = np.fft.rfft(x); fr = np.fft.rfftfreq(len(x), 1 / SR)
    m = ((fr >= lo) & (fr <= hi)).astype(float)
    # soft edges
    m = np.convolve(m, np.ones(31) / 31, mode="same")
    return np.fft.irfft(X * m, len(x))
def env(n, a, d, shape=4.0):
    n = int(n)
    t = np.arange(n) / SR
    e = np.minimum(1.0, t / max(a, 1e-4)) * np.exp(-shape * np.maximum(0, t - a) / max(d, 1e-4))
    return e
def noise(sec): return rng.standard_normal(int(round(sec * SR)))
def sines(freqs, sec, decays, amps):
    t = np.arange(int(sec * SR)) / SR; y = np.zeros_like(t)
    for f, d, a in zip(freqs, decays, amps): y += a * np.sin(2 * np.pi * f * t + rng.uniform(0, 6.28)) * np.exp(-t / d)
    return y
def reverb(x, sec=0.6, wet=0.25, lp=4000):
    ir = band(noise(sec), 100, lp) * np.exp(-np.arange(int(sec * SR)) / SR / (sec / 5)); ir /= np.abs(ir).sum() / 8
    y = np.fft.irfft(np.fft.rfft(x, len(x) + len(ir)) * np.fft.rfft(ir, len(x) + len(ir)), len(x) + len(ir))
    out = np.zeros(len(y)); out[:len(x)] += x * (1 - wet); out += y * wet
    return out
def place(sig, frame, gain=1.0, pan=0.0):
    sig = sig / max(1e-9, np.abs(sig).max())          # every sound peak-normalised: the gain sets its level
    i = int(t_of(frame) * SR)
    if i < 0: sig = sig[-i:]; i = 0
    n = min(len(sig), N - i)
    if n <= 0: return
    l = math.cos((pan + 1) * math.pi / 4); r = math.sin((pan + 1) * math.pi / 4)
    L[i:i + n] += sig[:n] * gain * l * 1.41; R[i:i + n] += sig[:n] * gain * r * 1.41

# ---- sound designs
def gavel():
    s = sines([720, 1450, 2380, 3900], 0.5, [0.05, 0.03, 0.02, 0.012], [1, 0.6, 0.35, 0.2])
    s += 0.8 * band(noise(0.5), 60, 400) * env(int(0.5 * SR), 0.001, 0.06)
    s += 0.5 * band(noise(0.5), 2000, 9000) * env(int(0.5 * SR), 0.0005, 0.01)
    return reverb(s, 1.2, 0.35, 5000)
def whoosh(sec, lo, hi, rise=0.5):
    n = int(sec * SR); x = band(noise(sec), lo, hi)
    t = np.arange(n) / n; e = np.where(t < rise, (t / rise) ** 2, ((1 - t) / (1 - rise)) ** 1.5)
    return x * e
def thud(sec=0.25, lo=40, hi=220):
    return band(noise(sec), lo, hi) * env(int(sec * SR), 0.002, 0.05)
def crackle(sec, density=60):
    n = int(sec * SR); y = np.zeros(n)
    for _ in range(int(density * sec)):
        i = rng.integers(0, n - 400); y[i:i + 400] += rng.uniform(-1, 1) * np.exp(-np.arange(400) / rng.uniform(15, 60))
    return band(y, 900, 9000)
def ignite(sec=1.4):
    w = whoosh(sec, 150, 2500, rise=0.12) * 0.9
    c = crackle(sec, 90) * np.linspace(1, 0.2, int(sec * SR)) * 0.5
    return w + c
def shatter():
    y = np.zeros(int(0.9 * SR))
    for _ in range(40):
        i = rng.integers(0, int(0.35 * SR)); k = int(rng.uniform(0.01, 0.05) * SR); k = len(noise(k / SR))
        y[i:i + k] += band(noise(k / SR), 1500, 8000) * env(k, 0.001, k / SR / 2) * rng.uniform(0.3, 1)
    y += thud(0.9, 60, 500) * 0.6
    return reverb(y, 0.5, 0.2)
def door_bang():
    s = sines([82, 197, 311, 466, 690, 1030], 2.2, [0.6, 0.45, 0.35, 0.25, 0.15, 0.08], [1, 0.7, 0.5, 0.35, 0.25, 0.15])
    s += 1.2 * thud(2.2, 30, 300) + 0.4 * band(noise(2.2), 1500, 7000) * env(int(2.2 * SR), 0.001, 0.02)
    return reverb(s, 1.6, 0.4, 3000)
def step():
    return thud(0.18, 50, 700) * 0.7 + band(noise(0.18), 2000, 6000) * env(int(0.18 * SR), 0.001, 0.008) * 0.15
def rustle(sec=0.5):
    x = band(noise(sec), 1800, 7000); t = np.arange(len(x)) / len(x)
    return x * np.sin(np.pi * t) ** 1.5 * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * t))
def stamp():
    return reverb(thud(0.4, 40, 300) * 1.4 + band(noise(0.4), 300, 3000) * env(int(0.4 * SR), 0.001, 0.02) * 0.6, 0.8, 0.3)
def card_flick():
    x = band(noise(0.06), 1200, 7000) * env(int(0.06 * SR), 0.001, 0.015); return x
def hum(sec, f=110):
    t = np.arange(int(sec * SR)) / SR; e = np.sin(np.pi * t / sec) ** 2
    return (np.sin(2 * np.pi * f * t) * 0.5 + np.sin(2 * np.pi * f * 1.5 * t) * 0.2) * e

# ---- the timeline (frames from the same word table as 02_animate.py)
place(gavel(), -1, 1.0)
place(whoosh(0.35, 200, 3000, 0.8), 118, 0.35, 0.6)                    # whip pan to the prisoner
place(gavel() * 0.5, 205, 0.45)                                          # small tap at "executed"
SP0, SP1 = wf("complete") - 10, wf("surprise") + 4
place(whoosh((SP1 - SP0) / 60 + 0.2, 300, 5000, 0.3), SP0, 0.5)
for k in range(0, SP1 - SP0, 3):
    place(card_flick(), SP0 + k, 0.25, rng.uniform(-0.6, 0.6))
for i in range(5): place(thud(0.2, 80, 900), wf("surprise") + 10 + i, 0.5, -0.6 + 0.3 * i)
place(hum(1.6, 98), wf("Thursday", 1), 0.15, -0.3)                      # THU goes cold blue
place(hum(2.4, 131), wf("Friday", 1) + 4, 0.22, -0.3)                    # FRI blazes
place(ignite(1.5), wf("Friday", 2) + 2, 0.9, -0.4)
place(hum(1.5, 117), wf("Thursday", 2) + 4, 0.2, -0.3)
place(shatter(), wf("Thursday", 3) + 2, 1.0, -0.3)
place(ignite(1.0), wf("Thursday", 3) + 6, 0.5, -0.3)
for word, n, pan in (("worked", 1, -0.4), ("through", 1, -0.5), ("until", 3, -0.6)):
    place(ignite(1.2), wf(word, n), 0.7, pan)
place(rustle(0.8), 2500, 0.25, 0.1)                                      # he leans back
MORN = wf("Wednesday", 2)
place(whoosh(2.0, 100, 1200, 0.5) * 0.5, MORN - 20, 0.25, 0.3)           # dawn swell (soft air)
BANG = wf("entered") - 22
place(door_bang(), BANG + 4, 0.9, 0.7)
for k in range(9):                                                        # boots striding in
    place(step(), BANG + 10 + k * 15, 0.6, 0.6 - 0.12 * k)
place(rustle(0.6), wf("took") - 6, 0.5, 0.2); place(rustle(0.6), wf("took") + 2, 0.5, -0.3)   # the grab
place(thud(0.3, 40, 250), wf("away") + 4, 0.5)                           # hauled up
place(whoosh(0.5, 200, 2500, 0.2), 3044, 0.35)                            # shock push-in
place(rustle(0.7), 3150, 0.35, 0.2)                                       # the guards tighten their grip
place(step(), 3168, 0.35, -0.3)                                           # a shuffled half step
rev = ignite(3.6)[::-1]; place(rev, 3335, 0.45, -0.4)                     # embers re-form WED (reversed fire)
place(stamp(), wf("surprising") + 2, 1.0)

# ---- master: normalise to -15 dBFS peak, gentle fades
mx = max(np.abs(L).max(), np.abs(R).max()); g = 10 ** (-15 / 20) / mx
L *= g; R *= g
fade = int(0.3 * SR); L[-fade:] *= np.linspace(1, 0, fade); R[-fade:] *= np.linspace(1, 0, fade)
with wave.open(OUT, "wb") as wv:
    wv.setnchannels(2); wv.setsampwidth(2); wv.setframerate(SR)
    data = np.empty(2 * N, dtype=np.int16); data[0::2] = np.clip(L * 32767, -32768, 32767); data[1::2] = np.clip(R * 32767, -32768, 32767)
    wv.writeframes(data.tobytes())
print("SFX_OK", OUT, "%.2f s" % (N / SR), "peak dBFS -15")
