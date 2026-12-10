"""BulletHitTwice v002: the SFX bed, fully synthesised here (numpy), so every sound is CC0 by construction.
python3 sfx.py <out.wav> [anchors.json]
Events are written on the blocking timeline below. With the VO anchors (review/C09.anchors.json, the same
piecewise-linear warp pipeline/retime_to_vo.py applied to the .blend) every frame f is warped first, so each
sound lands on the retimed picture (t = (warp(f) - 1) / 60 s). Peaks: the blast at about -15.5 dBFS (12 dB under the VO peak),
everything else -18 to -30 dBFS, so the bed sits ~12 dB or more under a normal VO. No music, no constant noise."""
import sys, json, wave, numpy as np
OUT = sys.argv[1]
SR = 48000
B = dict(b1=1, b2=194, b3=519, b4=719, b5=1044, b6=1269, b7=1544, b8=1994, b9=2219, b10=2344, b11=2719, end=3024)
E = dict(GRAZE=110, IMPACT=375, CUT_ON=428, CUT_OFF=552, TL0=740, TL1=960, BACK=930, BLAST=1645, OUT=1795, BLACK=2196,
         BLACK_END=2208, WHITE=2356, NEWS=2362)
AN = [(1, 1), (B["end"], B["end"])]
if len(sys.argv) > 2:
    AN = [(o, n) for o, n, _ in json.load(open(sys.argv[2]))["anchors"]]
def warp(x):
    if x <= AN[0][0]: return AN[0][1] + (x - AN[0][0])
    for (a0, b0), (a1, b1) in zip(AN, AN[1:]):
        if x <= a1: return b0 + (x - a0) * (b1 - b0) / (a1 - a0)
    return AN[-1][1] + (x - AN[-1][0])
N = int((warp(B["end"]) + 30) / 60 * SR)
L = np.zeros(N); R = np.zeros(N)
rng = np.random.default_rng(9)
def t_(f): return (warp(f) - 1) / 60.0
def db(x): return 10 ** (x / 20.0)
def noise(n): return rng.standard_normal(n)
def shape(x, lo=None, hi=None, tilt=0.0):
    """spectral band-pass (FFT) with an optional tilt (dB/octave above 1 kHz)"""
    X = np.fft.rfft(x); fr = np.fft.rfftfreq(len(x), 1 / SR); g = np.ones_like(fr)
    if lo: g *= 1 / np.sqrt(1 + (lo / np.maximum(fr, 1)) ** 4)
    if hi: g *= 1 / np.sqrt(1 + (fr / hi) ** 4)
    if tilt: g *= (np.maximum(fr, 1000) / 1000) ** (tilt / 6.02)
    return np.fft.irfft(X * g, len(x))
def env(n, a, d, kind="exp"):
    t = np.arange(n) / SR; e = np.minimum(1, t / max(a, 1e-4))
    return e * (np.exp(-np.maximum(0, t - a) / d) if kind == "exp" else np.clip(1 - np.maximum(0, t - a) / d, 0, 1))
def norm(x, peak_db):
    m = np.max(np.abs(x)) or 1.0; return x / m * db(peak_db)
def add(x, f, pan=0.0):
    i = int(t_(f) * SR)
    if i < 0: x = x[-i:]; i = 0                          # v002: content before the new frame 1 is cut
    x = x[: max(0, N - i)]
    L[i:i + len(x)] += x * np.sqrt(0.5 * (1 - pan)) * np.sqrt(2); R[i:i + len(x)] += x * np.sqrt(0.5 * (1 + pan)) * np.sqrt(2)
def sweep_noise(dur, f0, f1, q=0.35):
    """noise through a moving band (frame-wise FFT, 1024 hop): a whoosh whose centre goes f0 -> f1"""
    n = int(dur * SR); x = noise(n); out = np.zeros(n); hop = 1024; w = np.hanning(2 * hop)
    for k in range(0, n - 2 * hop, hop):
        c = f0 * (f1 / f0) ** (k / n); seg = x[k:k + 2 * hop] * w
        out[k:k + 2 * hop] += shape(seg, lo=c * (1 - q), hi=c * (1 + q))
    return out
def thump(dur, f0, f1, d):
    n = int(dur * SR); t = np.arange(n) / SR; ph = 2 * np.pi * np.cumsum(f0 * (f1 / f0) ** (t / dur)) / SR
    return np.sin(ph) * env(n, 0.003, d)
def crack(dur, lo, hi, d): n = int(dur * SR); return shape(noise(n), lo, hi) * env(n, 0.001, d)
def steps(f0, f1, every, peak=-30, pan=0.0):
    for f in range(f0, f1, every):
        add(norm(crack(0.18, 150, 2500, 0.05) + 0.6 * thump(0.18, 90, 60, 0.04), peak + rng.uniform(-2, 1)), f, pan)
def chirp_bird(f, peak=-31, pan=0.4):
    for k in range(rng.integers(2, 4)):
        n = int(0.09 * SR); t = np.arange(n) / SR
        fr = 3200 + 1400 * np.sin(np.pi * t / 0.09) + rng.uniform(-200, 200)
        add(norm(np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.hanning(n), peak), f + k * 9, pan)
# ---- b1: bullet time: a deep, slowed whoosh swelling past his temple
w = sweep_noise(3.2, 140, 420, q=0.45) * np.hanning(int(3.2 * SR)) ** 0.8
add(norm(w, -21), 1, pan=-0.2)
add(norm(thump(1.6, 55, 40, 0.6) * np.hanning(int(1.6 * SR)), -26), E["GRAZE"] - 30)
# ---- b2: speed ramp to the tree, impact in the bark
n = int(t_(E["IMPACT"]) * SR) - int(t_(194) * SR)
w = sweep_noise(n / SR, 500, 3500, q=0.3) * np.linspace(0.2, 1.0, n) ** 2
add(norm(w, -22), 194, pan=0.3)
add(norm(thump(0.5, 160, 70, 0.08) + 0.8 * crack(0.5, 900, 6000, 0.05), -16), E["IMPACT"])
for k in range(6): add(norm(crack(0.05, 1500, 7000, 0.01), -30), E["IMPACT"] + 8 + int(rng.uniform(0, 40)), pan=rng.uniform(-0.6, 0.6))
add(norm(sweep_noise(0.6, 300, 120, q=0.5) * np.hanning(int(0.6 * SR)), -28), E["CUT_ON"] - 10)
add(norm(sweep_noise(0.5, 200, 600, q=0.5) * np.hanning(int(0.5 * SR)), -29), E["CUT_OFF"] - 15)
# ---- b3: he walks away (grass)
steps(604, 724, 26, pan=-0.2); chirp_bird(560)
# ---- b4: time-lapse gusts, birds in spring, he comes back
for k in range(2):
    a0 = E["TL0"] + k * 110
    add(norm(sweep_noise(1.6, 200, 900, q=0.6) * np.hanning(int(1.6 * SR)), -25), a0, pan=-0.4 + 0.8 * k)
    add(norm(sweep_noise(1.2, 700, 250, q=0.6) * np.hanning(int(1.2 * SR)), -27), a0 + 45, pan=0.4 - 0.8 * k)
    chirp_bird(a0 + 85, pan=0.5 - k)
steps(E["BACK"], 1030, 26, pan=0.2)
# ---- b5: palm on bark, the stuck axe (creak + strain), he steps back
add(norm(crack(0.12, 200, 2500, 0.04), -30), 1058)
for f in (1140, 1168):
    n = int(0.5 * SR); cr = np.sin(2 * np.pi * np.cumsum(180 + 60 * np.sin(np.arange(n) / SR * 37)) / SR) * shape(noise(n), 100, 900) * env(n, 0.05, 0.25)
    add(norm(cr, -24), f - 10); add(norm(thump(0.3, 110, 70, 0.07), -24), f)
steps(1200, 1222, 11); steps(1272, 1300, 13)
# ---- b6: hands on the bundle, steps, the match pick / strike / flare, the fuse sizzle, the run
for f in (1392, 1414): add(norm(thump(0.2, 140, 90, 0.05) + crack(0.2, 300, 2000, 0.03), -28), f)
steps(1426, 1446, 10); add(norm(crack(0.03, 2000, 8000, 0.006), -30), 1452)
n = int(0.16 * SR); add(norm(shape(noise(n), 1800, 9000) * env(n, 0.01, 0.08), -19), 1457)
add(norm(sweep_noise(0.7, 400, 1800, q=0.5) * env(int(0.7 * SR), 0.02, 0.25), -22), 1462)
steps(1470, 1488, 9)
n = int(t_(E["BLAST"]) * SR) - int(t_(1500) * SR)
sz = shape(noise(n), 2500, 11000) * (0.4 + 0.6 * (rng.random(n) > 0.995).astype(float)) * np.linspace(0.6, 1.0, n)
add(norm(sz, -24), 1500, pan=0.2)
steps(1506, 1612, 17, peak=-27, pan=-0.3)
# ---- b7: the BLAST (the loudest moment, ~ -12 dBFS), a long slowed rumble, debris patter; the bullet's slowed whoosh
n = int(4.5 * SR)
boom = thump(4.5, 70, 32, 1.2) + 0.7 * shape(noise(n), 30, 700) * env(n, 0.01, 1.1) + 0.5 * shape(noise(n), 800, 7000) * env(n, 0.002, 0.25)
add(norm(boom, -12), E["BLAST"])
for k in range(28): add(norm(crack(0.06, 400, 5000, 0.02), -31 + rng.uniform(-3, 2)), E["BLAST"] + 30 + int(rng.uniform(0, 300)), pan=rng.uniform(-0.8, 0.8))
add(norm(crack(1.2, 60, 900, 0.5) * 0.8, -22), E["BLAST"] + 200)          # the crown cracking as it goes
n = int((t_(E["BLACK"]) - t_(E["OUT"])) * SR)
wb = sweep_noise(n / SR, 120, 360, q=0.5) * np.linspace(0.15, 1.0, n) ** 1.6
add(norm(wb, -20), E["OUT"])
for f in range(E["OUT"] + 40, E["BLACK"], 52):             # a slow heartbeat under the approach
    add(norm(thump(0.18, 60, 45, 0.06), -27), f); add(norm(thump(0.15, 55, 42, 0.05), -30), f + 13)
# ---- the smash to black: everything cut dead at E["BLACK"] (silence through the black frames)
i0 = int(t_(E["BLACK"]) * SR); i1 = int(t_(E["BLACK_END"]) * SR); fade = int(0.004 * SR)
for ch in (L, R):
    ch[i0 - fade:i0] *= np.linspace(1, 0, fade); ch[i0:i1] = 0
# ---- b9: aftermath: embers crackling softly, a last wood creak, a distant bird
n = int((t_(B["b10"]) - t_(E["BLACK_END"])) * SR)
emb = shape(noise(n), 1500, 8000) * (rng.random(n) > 0.998).astype(float) * 3
add(norm(emb * np.linspace(1, 0.3, n), -30), E["BLACK_END"] + 6)
add(norm(crack(0.9, 80, 600, 0.4), -28), E["BLACK_END"] + 40); chirp_bird(2300, peak=-34, pan=-0.5)
add(norm(sweep_noise(0.5, 300, 1500, q=0.5) * np.hanning(int(0.5 * SR)), -27), E["WHITE"] - 20)
# ---- b10-11: the newspaper room: paper rustles as the pages lift in the breeze
for f in (E["NEWS"] + 4, 2470, 2600, 2760, 2900):
    n = int(0.45 * SR); add(norm(shape(noise(n), 1200, 9000) * env(n, 0.06, 0.14) * (1 + 0.5 * np.sin(np.arange(n) / SR * 60)), -30), f, pan=rng.uniform(-0.4, 0.4))
mx = max(np.max(np.abs(L)), np.max(np.abs(R)))
if mx > db(-15.5): L *= db(-15.5) / mx; R *= db(-15.5) / mx   # 12 dB under the client VO peak (-3.3 dBFS)
st = np.stack([L, R], 1); st = (np.clip(st, -1, 1) * 32767).astype(np.int16)
w = wave.open(OUT, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes()); w.close()
print("SFX_OK", OUT, round(N / SR, 2), "s, peak dBFS", round(20 * np.log10(max(np.max(np.abs(L)), np.max(np.abs(R)), 1e-9)), 1))
