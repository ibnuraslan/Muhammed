"""SFX for every visible action (LESSONS Dec 16; visible source only), CC0 Freesound clips, mixed under the VO.
python3 mix_sfx.py SFX_DIR VO.mp3|none OUT.wav [FEND]   (cue frames are film frames at 60 fps; plan timing until the VO lands)"""
import sys, os, subprocess, numpy as np, wave
SR = 48000
SFX, VO, OUT = sys.argv[1], sys.argv[2], sys.argv[3]; FEND = int(sys.argv[4]) if len(sys.argv) > 4 else 1765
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
# WTF-018 v203 (VO-timed film frames). Visible sources only: MAIN's sleeve, the bubble wipes, the dolphin's strokes, turns and lunges,
# the school scattering, the panicking fish's gill bubbles, the burst + the food cloud, the gulps, the pen strokes in the notebook,
# the notebook lift, MAIN's laugh in the ending.
C += [(14, 'cloth', -28), (72, 'bubbles2', -20), (82, 'whoosh2', -25)]
C += [(100, 'whoosh2', -23), (150, 'swish', -24), (200, 'swish', -22), (240, 'whoosh2', -23), (262, 'swish', -22), (288, 'whoosh2', -23), (312, 'swish', -22), (336, 'whoosh2', -23)]
C += [(384, 'bloop', -27), (404, 'swish', -26), (420, 'bloop', -27), (440, 'swish', -26), (458, 'bloop', -25), (476, 'swish', -26), (496, 'bloop', -25)]
C += [(524, 'squish', -16), (527, 'bubbles', -20), (548, 'bubbles2', -25), (680, 'swish', -22), (720, 'whoosh2', -25), (790, 'swish', -26)]
C += [(892, 'bloop', -18), (925, 'bloop', -18), (958, 'bloop', -18), (986, 'bubbles2', -20), (1002, 'swish', -26)]
C += [(f - 7, 'tick', -26) for f in (1036, 1052, 1068, 1084, 1102, 1120, 1136, 1150, 1164, 1182)] + [(1195, 'tick', -21), (1210, 'cloth', -24)]
C += [(1292, 'bubbles2', -20), (1302, 'whoosh2', -25), (1340, 'whoosh2', -23), (1380, 'swish', -23), (1420, 'whoosh2', -24), (1460, 'swish', -24)]
C += [(1500, 'whoosh2', -25), (1560, 'swish', -26), (1610, 'whoosh2', -25)]
C += [(1633, 'bubbles2', -20), (1648, 'whoosh2', -27), (1680, 'laugh_m', -20), (1724, 'laugh_m', -24, 0.6)]
for c in C: cue(*c)
pk = np.abs(mix).max()
if pk > 0.48: mix *= 0.48 / pk        # director rule: master peak <= -6 dBFS (0.48 = -6.4 dBFS)
with wave.open(OUT, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).round().astype(np.int16).tobytes())
print('MIX', OUT, len(C), 'cues, peak', round(float(pk), 3))
