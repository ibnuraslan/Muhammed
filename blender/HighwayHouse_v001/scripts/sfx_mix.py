"""Per-action SFX layer + ambience beds for C32 (CC0 Freesound clips in assets/sfx).
python3 sfx_mix.py OUT_DIR  ->  OUT_DIR/C32_SFX.wav (SFX only) and OUT_DIR/C32_VO_SFX.wav (VO + SFX, for previews)
Rule: only sounds whose source is visible on screen (LESSONS: no decorative SFX)."""
import sys, os, subprocess, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
SFX = os.path.join(ROOT, "assets", "sfx")
VO = os.path.normpath(os.path.join(ROOT, "..", "briefs", "batch3", "vo", "C32_VO.mp3"))
SR = 48000; FEND = 2543; DUR = 42.4
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "audio")
os.makedirs(OUT, exist_ok=True)

def load(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()

CL = {}
def clip(k):
    if k not in CL:
        x = load(os.path.join(SFX, k + ".mp3"))
        CL[k] = x / (np.max(np.abs(x)) + 1e-6)
    return CL[k]

N = int(DUR * SR)
mix = np.zeros(N, np.float32)
def t(f):
    return (f - 1) / 60.0

def lowpass(x, k=12):
    return np.convolve(x, np.ones(k) / k, mode="same").astype(np.float32)

def reverb(x):
    y = x.copy()
    for d, g in ((0.043, 0.5), (0.071, 0.35), (0.113, 0.25), (0.167, 0.15)):
        n = int(d * SR); y[n:] += g * x[:-n]
    return y

def put(k, f, db, maxlen=None, fx=None):
    x = clip(k)
    if maxlen:
        x = x[: int(maxlen * SR)]
        fl = min(len(x), int(0.05 * SR)); x = x.copy(); x[-fl:] *= np.linspace(1, 0, fl)
    if fx:
        x = fx(x)
    a = int(t(f) * SR); b = min(N, a + len(x))
    if a < N:
        mix[a:b] += x[: b - a] * 10 ** (db / 20)

def bed(k, f0, f1, db, fade=0.4, fx=None, offset=0.0):
    x = clip(k)
    n = int((t(f1) - t(f0)) * SR)
    o = int(offset * SR) % max(1, len(x))
    reps = int(np.ceil((n + o) / len(x))) + 1
    y = np.tile(x, reps)[o:o + n].copy()
    if fx:
        y = fx(y)
    fl = int(fade * SR)
    if fl and len(y) > 2 * fl:
        y[:fl] *= np.linspace(0, 1, fl); y[-fl:] *= np.linspace(1, 0, fl)
    a = int(t(f0) * SR); b = min(N, a + len(y))
    mix[a:b] += y[: b - a] * 10 ** (db / 20)

# ---------------- beds (continuous ambience)
bed("bed_highway", 1, 215, -16)
bed("bed_rural", 200, 650, -22)
bed("bed_construction", 640, 795, -18)
bed("bed_highway", 785, 905, -24, offset=30)
bed("bed_tunnel", 900, 1110, -20, fx=reverb)
bed("bed_highway", 1100, 1495, -19, offset=60)
bed("bed_room", 1485, 2250, -20)
bed("bed_highway", 1485, 2250, -26, fx=lowpass, offset=90)
bed("bed_highway", 2245, FEND, -17, offset=120)
# ---------------- S1 hook
put("truck_pass", 30, -7)
for f in (45, 95, 150):
    put("car_pass", f, -15)
put("cups_rattle", 110, -24, maxlen=1.5)
# ---------------- S2 offer
for f in range(230, 331, 26):
    put("step_gravel", f, -15)
for f in (292, 312, 334):
    put("step_concrete", f, -17)
put("cloth", 342, -18)
put("paper_rustle", 338, -18, maxlen=0.8)
put("paper_fold", 352, -12)
for f in (312, 352, 374):
    put("hen_cluck", f, -16, maxlen=0.7)
# ---------------- S3 refusal
put("paper_rustle", 452, -15, maxlen=0.6)
put("cloth", 474, -18)
put("paper_rustle", 476, -18, maxlen=0.5)
put("hen_cluck", 492, -15, maxlen=0.6)
put("paper_fold", 506, -14)
for f in (518, 538, 556):
    put("step_concrete", f, -17)
# ---------------- S4 shim
put("table_knock", 563, -13, maxlen=0.25); put("table_knock", 571, -17, maxlen=0.25)
put("paper_fold", 590, -12); put("paper_fold", 600, -12)
for f in (608, 620):
    put("step_concrete", f, -18)
put("paper_rustle", 640, -15, maxlen=0.6)
put("hen_cluck", 618, -24, maxlen=0.6)
# ---------------- S5 build
put("hydraulic", 648, -12)
put("clank", 663, -12)
put("hen_cluck", 668, -13, maxlen=0.8)
for k in range(5):
    put("demolish", 678 + 14 * k, -17, maxlen=1.2)
# ---------------- S6
for f in (815, 868):
    put("car_pass", f, -15)
# ---------------- S7 tunnel
for f in range(905, 1100, 28):
    put("step_concrete", f, -19, fx=reverb)
put("bag_rustle", 930, -20, fx=reverb); put("bag_rustle", 1000, -20, fx=reverb)
put("head_bump", 1009, -8, fx=reverb)
put("cloth", 1016, -18)
put("hen_cluck", 1060, -20, maxlen=0.6, fx=reverb)
for f in (1120, 1150, 1180):
    put("step_gravel", f, -16)
# ---------------- S8 roof
for f in (1220, 1243, 1265):
    put("step_concrete", f, -17)
put("truck_pass", 1245, -9)
put("cloth", 1300, -16)
put("wing_flap", 1310, -14, maxlen=0.8)
put("hen_cluck", 1324, -15, maxlen=0.7)
# ---------------- S9 lamps + traffic
for f in (1380, 1391, 1402, 1413, 1424):
    put("lamp_click", f, -22)
for f in (1400, 1440, 1470):
    put("car_pass", f, -13)
# ---------------- S10 shake
for f in (1490, 1525, 1565, 1605, 1640):
    put("chopsticks", f, -22, maxlen=0.25)
put("truck_pass", 1640, -7, fx=lowpass)
put("air_horn", 1652, -15, fx=lowpass)
put("cups_rattle", 1668, -10, maxlen=4.0)
put("egg_roll", 1690, -20, maxlen=0.4)
put("catch_pat", 1717, -16)
put("cloth", 1740, -18)
put("frame_fall", 1765, -11)
# ---------------- S11
put("bed_creak", 1900, -16); put("pillow", 1925, -16); put("bed_creak", 1965, -18); put("pillow", 1985, -16)
put("truck_pass", 1975, -10, fx=lowpass)
put("table_knock", 2020, -12, maxlen=0.25)
put("paper_rustle", 2028, -16, maxlen=0.5)
put("cardboard", 2058, -13); put("cardboard", 2080, -15)
put("wing_flap", 2086, -13, maxlen=0.7)
put("hen_cluck", 2098, -15, maxlen=0.6)
put("cardboard", 2112, -15)
# ---------------- S12
put("step_concrete", 2172, -18); put("step_concrete", 2186, -18)
put("paper_rustle", 2204, -15, maxlen=0.6)
put("paper_fold", 2382, -12); put("paper_fold", 2396, -13)
put("hen_cluck", 2468, -15, maxlen=0.7)
put("truck_pass", 2425, -9)

mix = np.clip(mix, -1, 1)
def write(path, x):
    p = subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", path], input=x.astype(np.float32).tobytes())
write(os.path.join(OUT, "C32_SFX.wav"), mix * 0.9)
vo = load(VO); v = np.zeros(N, np.float32); v[: min(N, len(vo))] = vo[:N]
both = v + mix * 0.85
both /= max(1.0, np.max(np.abs(both)) / 0.98)
write(os.path.join(OUT, "C32_VO_SFX.wav"), both)
print("SFX_MIX_DONE", OUT)
