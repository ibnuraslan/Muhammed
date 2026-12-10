"""WorldWalker v001: the SFX bed (no music), fully synthesised here (numpy), so it is CC0 by construction.
python3 06_sfx.py <anim_log.json or schedule.json> <out.wav>
Every event sits on the frame of the action it belongs to (the schedule printed by 03_animate.py).
Peaks are normalised to -18 dBFS so the bed sits about 12 dB under a voice peaking near -6 dBFS; ducking under the
words is applied when the VO is mixed (06_sfx.py --duck vo.wav)."""
import sys, json, re, wave
import numpy as np
SR = 48000; FPS = 60
args = sys.argv[1:]
log = json.load(open(args[0])); OUT = args[1]
sched = next(l for l in log if l.startswith("schedule"))
nums = [int(x) for x in re.findall(r"(?<=\s)-?\d+\b", sched)]
J0, J1, CH1, CH2, TAKEOFF, LAND, GRAB, LEAD0, LEAD1, C_IN0, C_STEP, C_OFF, S0, E0, E_STEP = nums
END = int(args[2]) if len(args) > 2 else 3249
BJ = json.load(open(args[3])) if len(args) > 3 else None
BB = {b['beat']: (b['frame'], b['end_frame']) for b in BJ['beats']} if BJ else None
B1E = BB[1][1] if BB else 444; B8S = BB[8][0] if BB else 2494
N = int(END / FPS * SR) + SR
mix = np.zeros(N)
rng = np.random.default_rng(20)
def t(f): return int((f - 1) / FPS * SR)
def env(n, a=0.005, r=0.2):
    e = np.ones(n); na = max(1, int(a * SR)); nr = max(1, min(n - na, int(r * SR)))
    e[:na] = np.linspace(0, 1, na); e[-nr:] *= np.exp(-np.linspace(0, 6, nr)); return e
def lp(x, k):
    """one-pole low-pass, k in (0,1): smaller = darker"""
    y = np.zeros_like(x); a = 0.0
    for i in range(len(x)): a += k * (x[i] - a); y[i] = a
    return y
def lp_fast(x, width):
    w = np.ones(int(width)) / int(width); return np.convolve(x, w, mode='same')
def noise(sec): return rng.standard_normal(int(sec * SR))
def add(sig, f, gain=1.0):
    i = t(f); j = min(N, i + len(sig))
    if i < 0 or i >= N: return
    mix[i:j] += sig[:j - i] * gain
def thud(freq=60, dur=0.5, click=0.3):
    n = int(dur * SR); tt = np.arange(n) / SR
    s = np.sin(2 * np.pi * freq * tt * (1 + 0.6 * np.exp(-tt * 18))) * np.exp(-tt * 9)
    s += click * lp_fast(noise(dur), 6) * np.exp(-tt * 60)
    return s
def whoosh(dur=1.0, rise=True, bright=40):
    n = int(dur * SR); x = noise(dur)
    lo = lp_fast(x, bright); hi = x - lp_fast(x, 4)
    tt = np.linspace(0, 1, n); shape = np.sin(np.pi * tt) ** 2
    mixf = tt if rise else 1 - tt
    return (lo * (1 - mixf) * 3 + hi * mixf * 0.4) * shape
def crunch(dur=0.12, bright=3):
    n = int(dur * SR); x = noise(dur) * (rng.random(n) < 0.25)
    return lp_fast(x, bright) * env(n, 0.002, dur * 0.8) * 1.5
def splash(dur=0.6, size=1.0):
    n = int(dur * SR); x = noise(dur); tt = np.arange(n) / SR
    s = (x - lp_fast(x, 3)) * np.exp(-tt * 7) * 0.6 + lp_fast(x, 30) * np.exp(-tt * 12) * 2.0
    return s * size
def chirp(f0, f1, dur, amp=1.0):
    n = int(dur * SR); tt = np.arange(n) / SR; fr = np.linspace(f0, f1, n)
    return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.sin(np.pi * tt / dur) * amp
def bed(f0, f1, kind, gain):
    dur = (f1 - f0) / FPS; n = int(dur * SR)
    if n <= 0: return
    x = noise(dur)
    if kind == "wind":
        s = lp_fast(x, 200) * (0.6 + 0.4 * np.sin(np.linspace(0, dur * 0.9, n)) ** 2) * 6
    elif kind == "blizzard":
        s = (lp_fast(x, 25) * 1.2 + lp_fast(x, 300) * 6) * (0.7 + 0.3 * np.sin(np.linspace(0, dur * 2.3, n)))
    elif kind == "sea":
        s = lp_fast(x, 120) * 5 * (0.55 + 0.45 * np.sin(np.linspace(0, dur * 2 * np.pi / 3.2, n)) ** 2)
    elif kind == "motor":
        tt = np.arange(n) / SR; s = (np.sin(2 * np.pi * 52 * tt) + 0.5 * np.sin(2 * np.pi * 104 * tt)) * 0.25 + lp_fast(x, 60) * 0.8
    elif kind == "space":
        tt = np.arange(n) / SR; s = (np.sin(2 * np.pi * 110 * tt) + np.sin(2 * np.pi * 165.5 * tt) * 0.6) * 0.15 + lp_fast(x, 400) * 2
    elif kind == "jungle":
        s = lp_fast(x, 80) * 1.5
        for k in range(int(dur * 3)):
            p = int(rng.uniform(0, max(1, n - SR // 3))); c = chirp(rng.uniform(2200, 3600), rng.uniform(2600, 4200), rng.uniform(0.06, 0.18), 0.5)
            s[p:p + len(c)] += c[:len(s[p:p + len(c)])]
        for k in range(int(dur * 9)):     # insects
            p = int(rng.uniform(0, max(1, n - SR // 10))); c = chirp(5200, 5300, 0.04, 0.12); s[p:p + len(c)] += c[:len(s[p:p + len(c)])]
    elif kind == "meadow":
        s = lp_fast(x, 160) * 2.5
        for k in range(int(dur * 1.5)):
            p = int(rng.uniform(0, max(1, n - SR // 2))); c = chirp(rng.uniform(2500, 3200), rng.uniform(3400, 4400), rng.uniform(0.08, 0.15), 0.45)
            s[p:p + len(c)] += c[:len(s[p:p + len(c)])]
    fade = min(n // 3, int(0.5 * SR)); e = np.ones(n); e[:fade] = np.linspace(0, 1, fade); e[-fade:] = np.linspace(1, 0, fade)
    add(s * e, f0, gain)
def steps(f0, f1, every, kind="gravel", gain=0.5):
    f = f0
    while f < f1:
        s = crunch(0.10, 3 if kind == "gravel" else 8) if kind != "grass" else crunch(0.08, 14) * 0.6
        add(s, f, gain * rng.uniform(0.8, 1.1)); f += every
# ---- B1 Chile
bed(1, B1E - 60, "wind", 0.18)
add(thud(48, 0.9, 0.6), 14, 1.0); add(crunch(0.35, 2), 14, 0.9); add(whoosh(0.6, False, 20), 12, 0.25)
steps(44, 255, 26, "gravel", 0.35)
add(whoosh(1.3, True), 180, 0.55)
bed(220, B1E - 20, "space", 0.25)
add(chirp(600, 1800, 1.4, 0.08), 211)                    # the ghost route racing round the globe (a soft shimmer)
add(whoosh(1.2, False), B1E - 75, 0.5)
# ---- B2 jungle
bed(J0 - 10, J1 + 10, "jungle", 0.20)
steps(J0, J1, 22, "grass", 0.35)
for c in (CH1, CH2):
    add(whoosh(0.25, True, 6), c - 6, 0.6); add(thud(140, 0.18, 1.0), c + 1, 0.7); add(lp_fast(noise(0.5), 4) * env(int(0.5 * SR), 0.01, 0.4), c + 2, 0.5)
add(whoosh(1.0, True), J1 - 4, 0.5)
# ---- B3/B4 Bering
bed(J1 + 20, GRAB + 90, "blizzard", 0.22)
steps(J1 + 50, TAKEOFF, 16, "snow", 0.45)
add(thud(90, 0.25, 1.2), TAKEOFF, 0.6); add(crunch(0.5, 1), TAKEOFF + 2, 0.9)      # the floe edge cracks
add(splash(0.9, 1.0), TAKEOFF + 14, 0.6)
add(thud(55, 0.5, 0.8), LAND, 0.8); add(crunch(0.25, 8), LAND, 0.7)
steps(LAND + 20, GRAB - 8, 24, "snow", 0.4)
steps(GRAB - 80, GRAB - 4, 15, "snow", 0.35)                   # guards running in
bm = int(GRAB - 54)
add(thud(220, 0.35, 1.5) + np.concatenate([np.zeros(int(0.03 * SR)), thud(330, 0.32, 1.0)])[:int(0.35 * SR)], bm, 0.45)   # the boom clanks down
add(lp_fast(noise(0.3), 10) * env(int(0.3 * SR), 0.01, 0.25), GRAB, 0.5)      # cloth grab
# ---- B5 the stop
steps(LEAD0, LEAD1, 22, "snow", 0.3)
hg_land = LEAD0 + 102
add(thud(70, 0.7, 0.5), hg_land, 0.7); add(chirp(1800, 1700, 0.4, 0.15), hg_land)
tick = np.zeros(int(0.03 * SR)); tick[:200] = np.sin(np.arange(200) * 0.9) * np.exp(-np.arange(200) / 40)
for f in range(hg_land + 20, C_IN0 - 10, 30): add(tick, f, 0.35)
bed(hg_land, C_IN0 + 40, "wind", 0.14)
# ---- B6 the return
steps(C_IN0, C_STEP - 22, 24, "snow", 0.4)
add(crunch(0.2, 6), C_STEP, 0.7); add(chirp(220, 880, 0.9, 0.22), C_STEP + 2); add(whoosh(0.8, True, 15), C_STEP + 4, 0.35)
steps(C_STEP + 20, C_OFF + 110, 23, "snow", 0.4)
add(whoosh(1.2, True), C_OFF + 100, 0.5)
# ---- B7 the swim
bed(S0 - 40, B8S + 260, "sea", 0.30)
bed(S0 - 20, B8S + 220, "motor", 0.10)
for k in range(30):
    f = S0 + int(84 * k / 2)
    if f > B8S + 200: break
    add(splash(0.35, 0.6), f, 0.35)
D0 = S0 + 150
add(splash(1.0, 1.4), D0 + 10, 0.6)
add(lp_fast(noise(1.4), 60) * 4 * env(int(1.4 * SR), 0.05, 0.5), D0 + 18, 0.35)   # muffled underwater rumble
add(splash(0.8, 1.2), D0 + 85, 0.55)
# ---- B8 the pull-back, the dive to Europe
add(whoosh(2.5, True), B8S + 80, 0.5)
bed(B8S + 200, E0 - 40, "space", 0.25)
add(whoosh(1.4, False), E0 - 80, 0.5)
# ---- B9 Europe
bed(E0 - 30, END, "meadow", 0.2)
steps(E_STEP, END, 25, "grass", 0.4)
# normalise peaks to -18 dBFS, soft-limit
mix = np.tanh(mix / (np.max(np.abs(mix)) + 1e-9) * 1.5) / np.tanh(1.5)
mix *= 10 ** (-18 / 20)
mix = mix[:int(END / FPS * SR)]
pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
with wave.open(OUT, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("SFX", OUT, round(len(mix) / SR, 2), "s, peak dBFS", round(20 * np.log10(np.max(np.abs(mix)) + 1e-9), 1))
