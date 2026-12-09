"""CaveWrongTurn v001: synthesised SFX bed (all sounds generated here, no samples, so no licence issues).
python3 05_sfx.py <beats.json> <VO.mp3> <out_sfx.wav> <out_vo_plus_sfx.wav>
Events are taken from the same beat frames and offsets as 02_animate.py. SFX peaks sit ~12 dB under the VO peak and are
ducked a further ~6 dB while the voice speaks. No music, no constant bed."""
import sys, json, subprocess, wave
import numpy as np
beats_p, vo_p, out_sfx, out_mix = sys.argv[1:5]
B = json.load(open(beats_p)); SR = 48000; FPS = 60
N = int((B["END"] / FPS + 0.3) * SR)
L = np.zeros(N); Rr = np.zeros(N)
rng = np.random.default_rng(3)
def t_of(frame): return (frame - 1) / FPS
def bp_noise(n, lo, hi):
    x = rng.standard_normal(n); X = np.fft.rfft(x); f = np.fft.rfftfreq(n, 1 / SR)
    X[(f < lo) | (f > hi)] = 0; y = np.fft.irfft(X, n); return y / (np.abs(y).max() + 1e-9)
def env(n, a, r, shape=2.0):
    e = np.ones(n); na = max(1, int(a * SR)); nr = max(1, int(r * SR))
    e[:na] = np.linspace(0, 1, na) ** shape; e[-nr:] *= np.linspace(1, 0, nr) ** shape; return e
def add(sig, t, gain, pan=0.0):
    i = int(t * SR)
    if i >= N: return
    sig = sig[: N - i]; l = gain * np.sqrt(0.5 * (1 - pan)); r = gain * np.sqrt(0.5 * (1 + pan))
    L[i:i + len(sig)] += sig * l; Rr[i:i + len(sig)] += sig * r
def scrape(dur=0.35, lo=500, hi=3500):
    n = int(dur * SR); y = bp_noise(n, lo, hi) * env(n, 0.04, dur * 0.6)
    y *= 0.6 + 0.4 * np.abs(np.sin(np.linspace(0, 40 * dur, n)))          # grainy grit
    return y
def breath(dur=0.9, inhale=True):
    n = int(dur * SR); y = bp_noise(n, 250, 1800) * env(n, dur * (0.55 if inhale else 0.15), dur * 0.4, 1.5); return y
def drip():
    n = int(0.45 * SR); t = np.arange(n) / SR
    f = 1400 * np.exp(-t * 9) + 500; ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t * 28)
def thud(dur=0.4, f0=70):
    n = int(dur * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * f0 * t * (1 - 0.3 * t)) * np.exp(-t * 11) + 0.3 * bp_noise(n, 80, 600) * np.exp(-t * 25))
def creak(dur=0.7, f0=320):
    n = int(dur * SR); t = np.arange(n) / SR
    jitter = np.cumsum(rng.standard_normal(n)) / SR * 40
    f = f0 * (1 + 0.25 * np.sin(2 * np.pi * 1.3 * t)) + jitter
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = np.sign(np.sin(ph)) * 0.4 + np.sin(ph * 2) * 0.3
    pulses = (np.sin(2 * np.pi * 34 * t) > 0.6).astype(float)               # stick-slip friction
    y = y * (0.4 + 0.6 * pulses); y = np.convolve(y, np.ones(24) / 24, 'same')
    return y * env(n, 0.08, 0.25)
def click():
    n = int(0.05 * SR); return bp_noise(n, 2000, 9000) * np.exp(-np.arange(n) / SR * 120)
def snap():
    n = int(0.35 * SR); t = np.arange(n) / SR
    return bp_noise(n, 900, 9000) * np.exp(-t * 35) + 0.6 * np.sin(2 * np.pi * 2300 * t) * np.exp(-t * 18)
def clatter():
    out = np.zeros(int(0.6 * SR))
    for k in range(5):
        s = int((0.03 + k * 0.09 + rng.uniform(0, 0.03)) * SR); n = int(0.12 * SR); t = np.arange(n) / SR
        tone = sum(np.sin(2 * np.pi * f * t) for f in (1900, 2870, 4100)) / 3 * np.exp(-t * 40) * (0.8 ** k)
        out[s:s + n] += tone[: len(out) - s]
    return out
def whoosh(dur=0.7, lo=200, hi=2500):
    n = int(dur * SR); y = bp_noise(n, lo, hi); return y * np.sin(np.linspace(0, np.pi, n)) ** 2
def rumble(dur, lo=40, hi=380):
    n = int(dur * SR); y = bp_noise(n, lo, hi)
    mod = 0.6 + 0.4 * np.sin(2 * np.pi * np.linspace(0, dur * 1.7, n)) ; return y * mod * env(n, 0.4, 0.6, 1.0)

# ------------------------------------------------------------------ events (frames as in 02_animate.py)
F_SLIDE = B["B7"] + 15; F_TIP = F_SLIDE + 40; F_STUCK = F_SLIDE + 95
F_OPEN = B["B3"] + 14; F_FAIL = B["B9"] + 18; CYC = 84
# crawl: a scrape on every hand plant + a softer body drag in between (B1..slide)
for off, pan in ((0, 0.25), (CYC // 2, -0.25)):
    for fp in range(off, F_SLIDE - 40, CYC):
        if fp < 1: continue
        add(scrape(0.32), t_of(fp), 0.55, pan)
        add(scrape(0.5, 200, 1500), t_of(fp + 30), 0.35, 0)
# breathing: strained, faster in the squeeze; stops at death (B10)
f = 10; k = 0
while f < B["B10"]:
    per = 82 if f < B["B6"] else (58 if f < B["B8"] else 95)
    add(breath(0.7 if k % 2 == 0 else 0.5, k % 2 == 0), t_of(f), 0.32 if f < B["B7"] else 0.22, -0.1)
    f += per // 2; k += 1
# cave drips (sparse, varied pitch, left/right)
for t in np.arange(1.3, B["END"] / FPS, 2.7):
    tt = t + rng.uniform(-0.6, 0.6); d = drip() if rng.random() > 0.3 else drip()[::-1][::-1] * 0.8
    add(d, tt, 0.22, rng.uniform(-0.8, 0.8))
# the front rock grinds away (cutaway) + whoosh as the camera pulls out to the map
add(rumble(0.6, 50, 500) * 0.9 + 0.5 * scrape(0.6, 150, 900), t_of(F_OPEN - 2), 0.7, -0.3)
add(whoosh(0.9, 250, 2200), t_of(F_OPEN + 25), 0.45, 0.0)
# wrong-turn ring: a low tick-hit on the fork
add(thud(0.5, 55), t_of(B["B4"] - 10), 0.45, 0.0)
# lamp flicker clicks in the squeeze
for d in (64, 133, 146):
    add(click(), t_of(B["B6"] + d), 0.35, 0.1)
# the slide head-first into the crack: long scrape, whoosh on the whip, wedging thud
add(scrape(1.4, 180, 2200), t_of(F_SLIDE), 0.7, 0.0)
add(whoosh(0.6, 300, 3000), t_of(F_TIP - 5), 0.35, 0.0)
add(thud(0.5, 65), t_of(F_STUCK), 0.9, 0.0)
# boots kicking/scuffing while stuck (until the rescuers arrive)
for fk in range(F_STUCK + 10, B["B8"] - 50, 17):
    add(scrape(0.18, 300, 2500), t_of(fk), 0.32, 0.2 if (fk // 17) % 2 else -0.2)
# the haul: rope creak on every pull, pulley squeak
for fpull in range(B["B8"] - 10, F_FAIL - 10, 35):
    add(creak(0.6, 300 + 40 * ((fpull // 35) % 3)), t_of(fpull), 0.35, 0.3)
    add(creak(0.3, 900), t_of(fpull + 12), 0.12, 0.35)
# the bolt rips out, the pulley clatters on the floor, both rescuers fall back
add(snap(), t_of(F_FAIL), 0.9, 0.3)
add(clatter(), t_of(F_FAIL + 18), 0.55, 0.2)
add(thud(0.45, 80), t_of(F_FAIL + 22), 0.6, -0.2); add(thud(0.45, 70), t_of(F_FAIL + 28), 0.5, -0.35)
add(scrape(0.6, 150, 1200), t_of(B["B9"] + 40), 0.4, 0.1)           # his boots slip deeper
# sealing: the mixer drum turning + the concrete pour (low, liquid)
F_C0, F_C1 = B["B10"] + 50, B["B11"] - 10
add(rumble((F_C1 - F_C0) / FPS + 0.8, 35, 260), t_of(F_C0 - 20), 0.8, -0.2)
n = int(((F_C1 - F_C0) / FPS) * SR); slosh = bp_noise(n, 300, 1600) * (0.5 + 0.5 * np.abs(np.sin(np.linspace(0, 30, n)))) * env(n, 0.3, 0.5)
add(slosh, t_of(F_C0), 0.3, -0.1)

# ------------------------------------------------------------------ cave room: short synthetic reverb (noise IR)
ir_n = int(0.9 * SR); ir = rng.standard_normal(ir_n) * np.exp(-np.arange(ir_n) / SR * 5.5); ir[0] = 3.0; ir /= np.abs(ir).sum() / 6
def conv(x): return np.fft.irfft(np.fft.rfft(x, len(x) + ir_n) * np.fft.rfft(ir, len(x) + ir_n))[: len(x)]
L, Rr = conv(L), conv(Rr)
# ------------------------------------------------------------------ levels: VO peak, SFX peaks -12 dB, ducked -6 dB under speech
vo = np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", vo_p, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]), np.float32).astype(float)
vo = np.pad(vo, (0, max(0, N - len(vo))))[:N]
vo_peak = np.abs(vo).max()
w = int(0.05 * SR); ve = np.sqrt(np.convolve(vo ** 2, np.ones(w) / w, 'same'))
speech = np.convolve((ve > 0.05 * vo_peak).astype(float), np.ones(int(0.25 * SR)) / int(0.25 * SR), 'same')
duck = 1.0 - 0.5 * np.clip(speech, 0, 1)                                  # -6 dB while talking
peak = max(np.abs(L).max(), np.abs(Rr).max())
g = (vo_peak * 10 ** (-12 / 20)) / peak
L *= g * duck; Rr *= g * duck
def write(path, l, r):
    s = np.stack([l, r], 1); s = np.clip(s, -1, 1)
    with wave.open(path, "wb") as wv:
        wv.setnchannels(2); wv.setsampwidth(2); wv.setframerate(SR); wv.writeframes((s * 32767).astype(np.int16).tobytes())
write(out_sfx, L, Rr)
write(out_mix, vo + L, vo + Rr)
def db(x): return 20 * np.log10(max(1e-9, np.abs(x).max()))
print("SFX written", out_sfx, "len %.2f s" % (N / SR), "VO peak %.1f dBFS" % db(vo), "SFX peak %.1f dBFS" % db(np.maximum(np.abs(L), np.abs(Rr))))
