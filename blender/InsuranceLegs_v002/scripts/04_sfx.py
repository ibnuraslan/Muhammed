"""InsuranceLegs v002: the SFX bed, fully SYNTHESISED here with numpy (no samples, so CC0 by construction).
python3 04_sfx.py <out.wav> [anchors.json]   (anchors: the VO retime map [[old_frame, new_frame], ...] -> events move with the picture)
Subtle and story-matched, no music: door burst, gurney rattle, the OR lamp clunk, wind + engine on the ride, whooshes on
the camera flights, the thermometer needle, the roll-up door, dry-ice hiss, the clock whirring, a dream shimmer,
paper flutter, the gust, the cheque slide, the stamp thud. Peaks are normalised to -18 dBFS (about 12 dB under a VO at -6)."""
import sys, json, math
import numpy as np
SR = 48000; FPS = 60; END = 2855
OUT = sys.argv[1]
AN = [(x[0], x[1]) for x in json.load(open(sys.argv[2]))["anchors"]] if len(sys.argv) > 2 else None
def warp(f):
    if not AN: return f
    for (a0, b0), (a1, b1) in zip(AN, AN[1:]):
        if f <= a1: return b0 + (f - a0) * (b1 - b0) / (a1 - a0)
    return AN[-1][1] + (f - AN[-1][0])
end_f = warp(END)
N = int((end_f + 30) / FPS * SR)
L = np.zeros(N); R = np.zeros(N)
rng = np.random.default_rng(14)
def t0(frame): return int((warp(frame) - 1) / FPS * SR)
def env(n, a=0.005, r=0.2):
    t = np.arange(n) / SR; e = np.ones(n)
    na = max(1, int(a * SR)); e[:na] = np.linspace(0, 1, na)
    nr = min(n, int(r * SR)); e[-nr:] *= np.linspace(1, 0, nr) ** 2
    return e
def lp(x, cut):
    a = math.exp(-2 * math.pi * cut / SR); y = np.empty_like(x); acc = 0.0
    for i in range(len(x)): acc = (1 - a) * x[i] + a * acc; y[i] = acc
    return y
def lp_fast(x, cut):      # one-pole low-pass via an FFT-free IIR in chunks (numpy only)
    from numpy.lib.stride_tricks import sliding_window_view
    k = max(1, int(SR / cut / 2)); ker = np.ones(k) / k
    return np.convolve(x, ker, mode="same")
def hp_fast(x, cut): return x - lp_fast(x, cut)
def noise(n): return rng.standard_normal(n)
def add(frame, sig, gain=1.0, pan=0.0):
    i = t0(frame); j = min(N, i + len(sig))
    if i >= N or j <= i: return
    s = sig[: j - i] * gain
    L[i:j] += s * (1 - max(0, pan)); R[i:j] += s * (1 + min(0, pan))
def thump(freq=70, dur=0.35, click=0.3):
    n = int(dur * SR); t = np.arange(n) / SR
    body = np.sin(2 * math.pi * freq * t * (1 - 0.3 * t / dur)) * np.exp(-t * 14)
    c = noise(n) * np.exp(-t * 90) * click
    return (body + lp_fast(c, 2500)) * env(n, 0.001, 0.05)
def whoosh(dur=0.7, cut0=300, cut1=2500):
    n = int(dur * SR); x = noise(n); t = np.linspace(0, 1, n)
    lo = lp_fast(x, cut0); hi = lp_fast(x, cut1)
    s = lo + (hi - lo) * np.sin(math.pi * t) ** 2
    return s * np.sin(math.pi * t) ** 1.5
def rattle(dur, rate=18, cut=1800):
    n = int(dur * SR); t = np.arange(n) / SR
    clicks = (np.sin(2 * math.pi * rate * t) > 0.92).astype(float) * noise(n)
    return lp_fast(clicks, cut) * 1.5 + lp_fast(noise(n), 300) * 0.15
def hiss(dur, cut=5000):
    n = int(dur * SR); return hp_fast(noise(n), 1500) * 0.4 * env(n, 0.3, 0.5)
def tone(freq, dur, decay=3.0):
    n = int(dur * SR); t = np.arange(n) / SR
    return (np.sin(2 * math.pi * freq * t) + 0.3 * np.sin(2 * math.pi * freq * 2.01 * t)) * np.exp(-t * decay) * env(n, 0.002, 0.1)
def flutter(dur):
    n = int(dur * SR); t = np.arange(n) / SR
    am = 0.5 + 0.5 * np.sin(2 * math.pi * (9 + 3 * np.sin(t * 3)) * t)
    return hp_fast(lp_fast(noise(n), 4000), 600) * am * env(n, 0.05, 0.2)

# B1 the ER: doors burst, gurney rattle, footsteps, door swing, the OR doors, the lamp clunk + hum
add(1, thump(85, 0.5, 0.6), 1.0)
add(3, whoosh(0.5, 200, 1800), 0.5)
add(1, rattle(7.8, 16, 1600) * env(int(7.8 * SR), 0.05, 0.8), 0.18)
for f in range(10, 470, 19):
    add(f, thump(140, 0.12, 0.5), 0.12, pan=0.2 if (f // 19) % 2 else -0.2)
add(110, thump(65, 0.4, 0.2), 0.35)        # door A swings back
add(300, thump(75, 0.45, 0.4), 0.5)        # doors B pushed open
add(458, thump(70, 0.4, 0.3), 0.45)        # doors B flap shut
add(470, thump(180, 0.15, 0.8), 0.4)       # the lamp relay clunk
n = int(0.6 * SR); tt = np.arange(n) / SR
add(472, np.sin(2 * math.pi * 100 * tt) * 0.15 * env(n, 0.02, 0.4), 0.5)
# the flight out of the window, the ride: wind + snow hiss + engine drone (rises as the camera meets the bike)
add(490, whoosh(1.0, 300, 3000), 0.7)
n = int((830 - 500) / FPS * SR); tt = np.arange(n) / SR
wind = lp_fast(noise(n), 700) * (0.6 + 0.4 * np.sin(tt * 0.7) ** 2)
eng_f = 48 + 4 * np.sin(tt * 1.3)
ph = np.cumsum(2 * math.pi * eng_f / SR)
engine = (np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.25 * np.sign(np.sin(3 * ph))) * 0.25
engine = lp_fast(engine, 900) * np.clip((tt - 0.6) / 0.8, 0, 1) * np.clip((330 / 60 - 0.4 - tt) / 0.6, 0, 1)
add(500, (wind * 0.5 + engine) * env(n, 0.4, 1.0), 0.45)
add(795, whoosh(0.9, 400, 4000), 0.7)      # racing ahead into town
add(835, whoosh(0.5, 300, 2000), 0.35)     # in through the window
# B3/B4 the scan room: a soft hum from the lightbox, the level line ping, the needle, the head shake
n = int((1215 - 845) / FPS * SR); tt = np.arange(n) / SR
add(845, np.sin(2 * math.pi * 120 * tt) * 0.04 * env(n, 0.3, 0.3), 1.0)
add(1045, tone(1320, 0.5, 6), 0.12); add(1063, tone(1760, 0.6, 5), 0.12)
add(1215, thump(150, 0.1, 0.4), 0.1); add(1245, thump(150, 0.1, 0.4), 0.1); add(1275, thump(150, 0.1, 0.4), 0.1)   # steps
add(1318, whoosh(0.8, 300, 3000), 0.55)    # out of the window
for f in (1345, 1356, 1366, 1378):
    add(f, tone(2400, 0.06, 40), 0.15); add(f, thump(400, 0.05, 0.6), 0.05)                                         # needle ticks
add(1430, whoosh(1.1, 250, 2500), 0.6)     # across the street
# B5 the garage: the roll-up door rattle, dry-ice hiss, the clock whirr, shivers
add(1452, rattle(1.1, 28, 2500) * env(int(1.1 * SR), 0.05, 0.3), 0.35)
add(1512, thump(90, 0.4, 0.5), 0.4)
add(1500, hiss(8.0), 0.18)
n = int((1905 - 1705) / FPS * SR); tt = np.arange(n) / SR
tick_rate = 6 + 26 * np.sin(np.pi * tt / tt[-1])
ph = np.cumsum(2 * math.pi * tick_rate / SR)
ticks = (np.sin(ph) > 0.97).astype(float) * noise(n)
add(1705, hp_fast(ticks, 2000) * env(n, 0.1, 0.3), 0.35)
add(1980, whoosh(1.0, 300, 3500), 0.6)     # up through the skylight, over the roof
add(2030, whoosh(0.6, 300, 2500), 0.4)
# B6 the dream: a warm shimmer (soft bell partials) and paper flutter of the money rain
for k, f in enumerate(range(2040, 2260, 22)):
    add(f, tone(880 * (1.5 ** (k % 4)) / 2, 1.2, 2.5), 0.05, pan=0.3 * math.sin(k))
for f in range(2030, 2270, 12):
    add(f + int(rng.uniform(0, 8)), flutter(0.5), 0.06, pan=float(rng.uniform(-0.6, 0.6)))
# B7/B8 reality: the gust out of the window, the drapes sliding down, the cheque slide, the stamp thud, the drag back
add(2272, whoosh(1.4, 200, 3500), 0.8)
add(2280, lp_fast(noise(int(1.2 * SR)), 400) * env(int(1.2 * SR), 0.1, 0.5), 0.25)
add(2340, hp_fast(lp_fast(noise(int(0.75 * SR)), 3000), 800) * env(int(0.75 * SR), 0.05, 0.2), 0.2)   # paper slide
add(2537, whoosh(0.15, 500, 4000), 0.35)
add(2545, thump(60, 0.6, 0.9), 1.0)        # the stamp slam
add(2549, tone(3000, 0.08, 50), 0.1); add(2549, thump(900, 0.06, 0.8), 0.08)   # pens hop
add(2625, hp_fast(lp_fast(noise(int(1.0 * SR)), 3000), 800) * env(int(1.0 * SR), 0.05, 0.3), 0.22)    # drag back
add(2770, lp_fast(noise(int(1.6 * SR)), 500) * env(int(1.6 * SR), 0.5, 0.8), 0.08)                    # a breath out

mix = np.stack([L, R], 1)
peak = np.abs(mix).max()
mix = mix / peak * (10 ** (-18 / 20))
import wave
with wave.open(OUT, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype(np.int16).tobytes())
print("SFX", OUT, "%.1f s" % (N / SR), "peak -18 dBFS")
