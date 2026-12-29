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
# WTF-005 v203 (VO-timed film frames). Visible sources only: the knob, MAIN's clothes, camera moves at cuts (soft air), the gel colony
# (growth bloop, cell divisions, bulge squish, tear pop, bubbles, babies swishing out). No tag/ring ticks (v202 has no tags or rings).
C += [(1, 'whoosh2', -26), (8, 'knob', -22, 0.0, 0.5), (30, 'knob', -23, 0.0, 0.5), (40, 'cloth', -27)]
C += [(122, 'whoosh2', -23), (200, 'bloop', -22)]
C += [(229, 'whoosh2', -26), (262, 'knob', -23, 0.0, 0.5), (305, 'knob', -23, 0.0, 0.5)]
C += [(317, 'whoosh2', -25), (439, 'whoosh2', -26), (462, 'cloth', -26), (529, 'whoosh2', -25)]
C += [(560, 'bloop', -24), (585, 'bloop', -24), (605, 'bloop', -24)]
C += [(647, 'whoosh2', -25), (668, 'knob', -23, 0.0, 0.5), (706, 'knob', -23, 0.0, 0.5), (722, 'cloth', -25), (760, 'cloth', -27)]
C += [(792, 'whoosh2', -23), (1028, 'cloth', -25)]
C += [(1150, 'squish', -20), (1188, 'tear', -16), (1192, 'whoosh2', -22), (1194, 'bubbles', -22), (1212, 'bubbles2', -24)]
C += [(f, 'swish', -25) for f in (1205, 1223, 1241, 1259)] + [(1300, 'whoosh2', -25)]
C += [(906, 'whoosh2', -26), (930, 'cloth', -26), (967, 'whoosh2', -26), (1336, 'whoosh2', -26), (1372, 'cloth', -26), (1401, 'whoosh2', -26)]
C += [(1462, 'whoosh2', -24), (1578, 'cloth', -27), (1574, 'laugh_m', -25), (1662, 'cloth', -26), (1690, 'knob', -23, 0.0, 0.5), (1718, 'cloth', -27)]
for c in C: cue(*c)
pk = np.abs(mix).max()
if pk > 0.98: mix *= 0.98 / pk
with wave.open(OUT, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).round().astype(np.int16).tobytes())
print('MIX', OUT, len(C), 'cues, peak', round(float(pk), 3))
