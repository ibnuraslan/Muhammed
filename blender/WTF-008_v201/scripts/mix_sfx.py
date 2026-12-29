"""SFX for every visible action (LESSONS Dec 16; visible source only), CC0 Freesound clips, mixed under the VO.
python3 mix_sfx.py SFX_DIR VO.mp3|none OUT.wav [FEND]   (cue frames are film frames at 60 fps; plan timing until the VO lands)"""
import sys, os, subprocess, numpy as np, wave
SR = 48000
SFX, VO, OUT = sys.argv[1], sys.argv[2], sys.argv[3]; FEND = int(sys.argv[4]) if len(sys.argv) > 4 else 2300
ANCH = sys.argv[5] if len(sys.argv) > 5 else None          # retime anchors: cue frames are warped like the keyframes
import json
if ANCH:
    _an = [(o, n if n is not None else 1 + round(t * 60)) for o, n, t in json.load(open(ANCH))['anchors']]
def warp(x):
    if not ANCH: return x
    for (a0, b0), (a1, b1) in zip(_an, _an[1:]):
        if x <= a1: return b0 + (x - a0) * (b1 - b0) / (a1 - a0)
    return _an[-1][1] + (x - _an[-1][0])
def dec(p, start=0.0, dur=None):
    cmd = ['ffmpeg', '-v', 'error', '-ss', str(start)] + (['-t', str(dur)] if dur else []) + ['-i', p, '-f', 's16le', '-ac', '2', '-ar', str(SR), '-']
    return np.frombuffer(subprocess.run(cmd, check=True, capture_output=True).stdout, np.int16).reshape(-1, 2).astype(np.float64) / 32768
def norm(x):
    pk = np.abs(x).max(); return x / pk if pk > 0 else x
N = int(FEND / 60 * SR) + SR // 2
mix = np.zeros((N, 2))
if VO != 'none' and os.path.exists(VO):
    vo = dec(VO); mix[:min(N, len(vo))] += vo[:N]
def fade(x, fi=0.004, fo=0.05):
    n = len(x); a = np.ones(n); i = min(n, int(fi * SR)); o = min(n, int(fo * SR))
    if i: a[:i] = np.linspace(0, 1, i)
    if o: a[n - o:] = np.linspace(1, 0, o)
    return x * a[:, None]
CLIP = {}
def clip(name, start=0.0, dur=None):
    k = (name, start, dur)
    if k not in CLIP: CLIP[k] = fade(norm(dec(f'{SFX}/{name}.mp3', start, dur)))
    return CLIP[k]
def cue(frame, name, db, start=0.0, dur=None, pan=0.0):
    x = clip(name, start, dur) * 10 ** (db / 20)
    if pan: x = x * np.array([1 - max(0, pan), 1 + min(0, pan)])
    i = int((warp(frame) - 1) / 60 * SR); j = min(N, i + len(x))
    if i < N: mix[i:j] += x[:j - i]
C = []
# WTF-008 cues (film frames @60 fps, built to the client VO, no retime). Visible source only (client rule).
C += [(f, 'beep', -32) for f in list(range(1060, 1180, 50)) + list(range(1340, 1499, 50))]      # vitals monitor in frame (OR shots)
C += [(91, 'pop', -24), (401, 'pop', -24), (439, 'pop', -23), (1125, 'pop', -25), (1503, 'pop', -23), (1540, 'pop', -23),
      (1625, 'pop', -21)]                                                    # on-screen graphics appearing
C += [(14, 'cloth', -26), (600, 'cloth', -28), (648, 'cloth2', -28), (680, 'cloth', -30), (770, 'cloth2', -26), (830, 'cloth', -28), (846, 'pop', -24),
      (1276, 'cloth', -27), (2160, 'cloth2', -28)]                                               # body moves (lean, nods, roll, head shake)
C += [(694, 'click', -34)]                                                                       # needle lands on the cushion
C += [(265, 'roll', -24, 1.0, 1.9), (268, 'hum', -29, 0.0, 1.9), (1400, 'roll', -24, 1.0, 1.5), (1402, 'hum', -29, 0.0, 1.6)]   # gantry rolls
C += [(1055, 'click', -24), (1075, 'metal', -32, 0.0, 0.8)]                                     # trocar / scope slides in
C += [(900, 'metal', -30, 0.0, 1.0), (1930, 'click', -22), (1965, 'metal', -26, 0.0, 0.9), (2005, 'metal', -29, 0.2, 0.7)]   # needle / grasper
C += [(1641, 'whoosh2', -24), (882, 'whoosh2', -25)]
C += [(1566, 'cloth', -27), (2186, 'cloth2', -30)]                                              # v7: pointing arm, she stirs awake                    # camera push-ins on a cut
for c in C: cue(*c)
pk = np.abs(mix).max()
if pk > 0.98: mix *= 0.98 / pk
with wave.open(OUT, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).round().astype(np.int16).tobytes())
print('MIX', OUT, len(C), 'cues, peak', round(float(pk), 3))
