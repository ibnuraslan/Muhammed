"""SFX for every visible action (LESSONS Dec 16; visible source only), CC0 Freesound clips, mixed under the VO.
python3 mix_sfx.py SFX_DIR VO.mp3|none OUT.wav [FEND]   (cue frames are film frames at 60 fps; plan timing until the VO lands)"""
import sys, os, subprocess, numpy as np, wave
SR = 48000
SFX, VO, OUT = sys.argv[1], sys.argv[2], sys.argv[3]; FEND = int(sys.argv[4]) if len(sys.argv) > 4 else 1740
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
# WTF-016 (VO-timed film frames). Visible sources only: MAIN's/her clothes on head turns, leans, the point and the phone lift; the
# camera moves (soft air on whips and the push-throughs); the yellow ring pops; the sea (S7-S8, water on screen); the drone (S7, on
# screen); the drone camera's shutter as the viewfinder brackets flash (S8).
C += [(1, 'whoosh2', -28), (40, 'cloth', -29), (90, 'cloth', -29), (140, 'cloth', -29)]
C += [(212, 'cloth', -25), (216, 'whoosh', -21), (316, 'cloth', -28), (346, 'cloth', -29)]
C += [(432, 'whoosh2', -27), (457, 'tick', -21), (524, 'cloth', -26), (570, 'cloth', -25), (614, 'tick', -21)]
C += [(659, 'whoosh2', -27), (700, 'cloth', -27), (740, 'cloth', -28), (780, 'whoosh2', -29), (803, 'tick', -21)]
C += [(869, 'whoosh2', -28), (917, 'tick', -21), (975, 'whoosh2', -27), (1010, 'cloth', -28)]
C += [(1080, 'cloth', -24), (1250, 'whoosh', -22)]
C += [(1297, 'whoosh2', -20), (1297, 'waves2', -25, 0.0, 1.8), (1300, 'drone', -23, 0.0, 1.75), (1490, 'cloth', -28)]
C += [(1576, 'waves2', -25, 3.0, 1.2), (1580, 'tick', -24), (1626, 'shutter', -15), (1648, 'cloth', -28), (1745, 'cloth', -28)]
C += [(1787, 'whoosh2', -22), (1900, 'cloth', -28), (2003, 'tick', -21), (2025, 'cloth', -26), (2045, 'cloth', -29), (2078, 'cloth', -29)]
for c in C: cue(*c)
pk = np.abs(mix).max()
if pk > 0.47: mix *= 0.47 / pk          # director rule: audio peak <= -6 dBFS (0.47 = -6.6 dBFS)
with wave.open(OUT, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).round().astype(np.int16).tobytes())
print('MIX', OUT, len(C), 'cues, peak', round(float(pk), 3))
