"""FIC-003 SFX mix (CC0 Freesound clips, sfx/credits.json) + optional VO. Visible-source sounds only (plan SFX policy):
suit breath/creaks while his helmet is on screen, cuff beeps, glove-on-door/glass contacts, door hinge/latch, interior room
tone and TV hum, porch footsteps, whooshes on fast camera moves. Exterior vacuum events (houses, station dissolve) are silent.
python3 mix_fic.py SFX_DIR OUT.wav [VO.mp3]     (cue frames = film frames at 60 fps)"""
import sys, subprocess, numpy as np, wave, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import timemap as TM
SR = 48000; FEND = TM.END
W_ = lambda f: TM.warp(f)   # cue frames below are plan frames; mapped onto the VO timeline
SFX, OUT = sys.argv[1], sys.argv[2]; VO = sys.argv[3] if len(sys.argv) > 3 else None
def dec(p, start=0.0, dur=None):
    cmd = ['ffmpeg', '-v', 'error', '-ss', str(start)] + (['-t', str(dur)] if dur else []) + ['-i', p, '-f', 's16le', '-ac', '2', '-ar', str(SR), '-']
    return np.frombuffer(subprocess.run(cmd, check=True, capture_output=True).stdout, np.int16).reshape(-1, 2).astype(np.float64) / 32768
def norm(x):
    pk = np.abs(x).max(); return x / pk if pk > 0 else x
N = int((FEND / 60.0 + 1.0) * SR)
mix = np.zeros((N, 2))
if VO and os.path.exists(VO):
    vo = dec(VO); mix[:min(N, len(vo))] += vo[:N]
def fade(x, fi=0.004, fo=0.05):
    n = len(x); a = np.ones(n); i = min(n, int(fi * SR)); o = min(n, int(fo * SR))
    if i: a[:i] = np.linspace(0, 1, i)
    if o: a[n - o:] = np.linspace(1, 0, o)
    return x * a[:, None]
CLIP = {}
def clip(name, start=0.0, dur=None, fi=0.004, fo=0.05):
    k = (name, start, dur, fi, fo)
    if k not in CLIP: CLIP[k] = fade(norm(dec(f'{SFX}/{name}.mp3', start, dur)), fi, fo)
    return CLIP[k]
def put(i, x):
    j = min(N, i + len(x));
    if j > i: mix[i:j] += x[:j - i]
SFX_GAIN = 2.0   # measured: SFX events ~8 dB under VO speech (p90 RMS) -> ~6 dB under (director rule)
def cue(frame, name, db, start=0.0, dur=None, fi=0.004, fo=0.05):
    put(int((W_(frame) - 1) / 60 * SR), clip(name, start, dur, fi, fo) * 10 ** ((db + SFX_GAIN) / 20))
def bed(f0, f1, name, db, fi=0.3, fo=0.4, seg=None):
    """loop a clip under [f0, f1]"""
    f0, f1 = W_(f0), W_(f1)
    src = norm(dec(f'{SFX}/{name}.mp3', 0.0, seg)); n = int((f1 - f0) / 60 * SR)
    reps = int(np.ceil(n / len(src))) + 1; x = np.concatenate([src] * reps)[:n]
    put(int((f0 - 1) / 60 * SR), fade(x, fi, fo) * 10 ** ((db + SFX_GAIN) / 20))
def roomtone(f0, f1, db):
    """synthetic room tone: low brown noise, gently filtered (no source clip needed)."""
    f0, f1 = W_(f0), W_(f1)
    n = int((f1 - f0) / 60 * SR); rng = np.random.default_rng(int(f0))
    w = rng.standard_normal((n, 2)); b = np.cumsum(w, axis=0); b -= np.convolve(b[:, 0], np.ones(4800) / 4800, 'same')[:, None]
    b = norm(b); put(int((f0 - 1) / 60 * SR), fade(b, 0.4, 0.4) * 10 ** (db / 20))

# suit-interior breath bed while MAIN's helmet is on screen
for a, b in ((1, 600), (847, 2532), (2840, 2900)): bed(a, b, 'breath', -33)
# suit creaks on his visible moves
for f in (40, 228, 300, 462, 520, 878, 905, 1012, 1100, 1345, 1565, 1700, 1912, 1990, 2050, 2148, 2300, 2380):
    cue(f, ('cloth1', 'cloth2', 'cloth3')[f % 3], -27)
# cuff display beeps (the display visibly brightens)
cue(120, 'beep', -24); cue(1915, 'beep', -23)
# whooshes on fast camera moves (whip, crane, glide, rush, cut to the porch, pull-out)
for f, db in ((262, -22), (356, -27), (514, -25), (601, -24), (700, -28), (745, -26), (786, -27), (816, -26), (1980, -21), (2533, -24), (3160, -25)):
    cue(f, 'whoosh' if f % 2 else 'whoosh2', db)
# the mint door: glove-on-wood contact, hinge creak as it swings in
cue(878, 'knock', -20, 0.0, 0.22); cue(884, 'creak', -24, 0.5, 1.6)
# interior: room tone + the CRT's hum (TV on screen f1075-1500), glove on the window glass
roomtone(961, 2532, -42); roomtone(2840, 2900, -42)
bed(1075, 1500, 'tvhum', -31, seg=12.0)
cue(2147, 'glass', -21)
# the porch: knob latch, hinge, two footsteps on the boards, cardigan rustle
cue(2638, 'latch', -18, 0.0, 0.6); cue(2650, 'creak', -21, 2.0, 1.8)
cue(2762, 'steps', -19, 0.35, 0.45); cue(2792, 'steps', -20, 1.05, 0.45); cue(2770, 'cloth2', -26)
pk = np.abs(mix).max()
mix *= (10 ** (-7.0 / 20) / pk) if not os.environ.get("NO_NORM") else 1.0      # director rule: true peak <= -6 dBFS (target -7)
with wave.open(OUT, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
print('MIX', OUT, round(N / SR, 2), 's', 'VO' if VO else 'no VO (pending)')
