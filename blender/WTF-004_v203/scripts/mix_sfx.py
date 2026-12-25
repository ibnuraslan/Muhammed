"""(from C27 via C25, cues re-written for WTF-004) SFX for every visible action (LESSONS Dec 16), CC0 Freesound clips, mixed under the client's VO.
python3 mix_sfx.py SFX_DIR VO.mp3 OUT.wav     (cue frames are film frames at 60 fps)"""
import sys, subprocess, numpy as np, wave
SR = 48000
SFX, VO, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
def dec(p, start=0.0, dur=None):
    cmd = ['ffmpeg', '-v', 'error', '-ss', str(start)] + (['-t', str(dur)] if dur else []) + ['-i', p, '-f', 's16le', '-ac', '2', '-ar', str(SR), '-']
    return np.frombuffer(subprocess.run(cmd, check=True, capture_output=True).stdout, np.int16).reshape(-1, 2).astype(np.float64) / 32768
def norm(x):
    pk = np.abs(x).max(); return x / pk if pk > 0 else x
vo = dec(VO)
N = len(vo) + SR
mix = np.zeros((N, 2))
mix[:len(vo)] += vo
def fade(x, fi=0.004, fo=0.05):
    n = len(x); a = np.ones(n); i = min(n, int(fi * SR)); o = min(n, int(fo * SR))
    a[:i] = np.linspace(0, 1, i) if i else 1; a[n - o:] = np.linspace(1, 0, o) if o else 1; return x * a[:, None]
CLIP = {}
def synth(name):
    t = np.arange(int(SR * {'plop': 0.12, 'drip': 0.09, 'click': 0.02, 'tick': 0.05}[name])) / SR
    if name in ('plop', 'drip'):
        f0, f1 = (700, 160) if name == 'plop' else (1500, 500)
        ph = 2 * np.pi * np.cumsum(f0 * (f1 / f0) ** (t / t[-1])) / SR; x = np.sin(ph) * np.exp(-t * (30 if name == 'plop' else 45))
    elif name == 'click':
        x = np.random.RandomState(4).randn(len(t)) * np.exp(-t * 400)
    else:
        x = np.sin(2 * np.pi * 3200 * t) * np.exp(-t * 90) + 0.3 * np.random.RandomState(5).randn(len(t)) * np.exp(-t * 300)
    x = norm(x); return np.stack([x, x], 1)
def clip(name, start=0.0, dur=None):
    k = (name, start, dur)
    if k not in CLIP: CLIP[k] = fade(synth(name), 0.001, 0.01) if name in ('plop', 'drip', 'click', 'tick') else fade(norm(dec(f'{SFX}/{name}.mp3', start, dur)))
    return CLIP[k]
def cue(frame, name, db, start=0.0, dur=None, pan=0.0):
    x = clip(name, start, dur) * 10 ** (db / 20)
    if pan: x = x * np.array([1 - max(0, pan), 1 + min(0, pan)])
    i = int((frame - 1) / 60 * SR)
    j = min(N, i + len(x)); mix[i:j] += x[:j - i]
C = []
def T(s): return 1 + round(s * 60)
# S1 river: the branch swings in and hits (swish + leaves), he flinches (cloth)
C += [(30, 'swish', -24), (40, 'leaves', -21, 0.0, 0.8), (44, 'cloth', -27, 0.0, 0.6)]
# S3 the pour onto his eye (bottle visible), splash on the face
C += [(145, 'cloth', -28, 0.0, 0.5), (182, 'pour', -21, 0.0, 0.95), (188, 'drip', -30), (205, 'drip', -31), (224, 'drip', -31)]
# S4 macro: rinse drops land, the bark sliver washes off and drops
C += [(273 + 7 * i, 'drip', -29 - (i % 2)) for i in range(7)] + [(336, 'tick', -34)]
# S5 flick, shrug, recast (rod swish), the bobber plops in
C += [(384, 'cloth', -27, 0.0, 0.4), (396, 'cloth', -29, 0.3, 0.5), (442, 'swish', -23), (470, 'plop', -22)]
# S6 calendar pages tear over; S7 sheets as he stirs, his hand comes up
C += [(T(8.30), 'page', -20), (T(8.62), 'page', -21), (T(8.94), 'page', -20), (626, 'sheets', -23, 0.0, 1.2), (650, 'sheets', -27, 1.0, 0.8)]
# S10 penlight click on; S12 the tear film wells (drip); S13 needle tip contacts (tick), lifts the seed
C += [(1030, 'click', -26), (1365, 'drip', -31), (1640, 'tick', -27), (1656, 'drip', -32)]
for c in C: cue(*c)
def bed(name, f0, f1, db):
    x = norm(dec(f'{SFX}/{name}.mp3')); i = int((f0 - 1) / 60 * SR); j = min(N, int((f1 - 1) / 60 * SR))
    n = j - i; reps = int(np.ceil(n / len(x))) + 1; y = np.tile(x, (reps, 1))[:n]
    mix[i:j] += fade(y, 0.15, 0.15) * 10 ** (db / 20)
bed('river', 1, 262, -33); bed('river', 364, 474, -33)
bed('room', 727, 1149, -34); bed('room', 475, 726, -37)
pk = np.abs(mix).max()
if pk > 0.98: mix *= 0.98 / pk
mix = mix[:int(2010 / 60 * SR)]
with wave.open(OUT, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).round().astype(np.int16).tobytes())
print('MIX', OUT, len(C), 'cues, peak', round(float(pk), 3))
