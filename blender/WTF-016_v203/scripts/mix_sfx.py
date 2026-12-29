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
# WTF-016 v203 (VO-timed film frames). Visible sources only: footsteps at each foot plant of the arriving family (frames measured
# from the walk IK targets), the two trolleys' wheels while they roll, clothes on turns/leans/the phone lift, soft air on the
# push-throughs into the print, the sea under the live beach shots, the drone while it is on screen, the drone camera's
# shutter on the RC-screen flash. No ring/tick sounds (no rings in v203).
PL = {'M': ([45, 114, 175], [79, 149, 194]), 'S': ([26, 65, 104, 142], [46, 84, 122, 159]), 'W': ([53, 115, 177], [84, 146, 205]),
      'D': ([60, 115, 171], [87, 143, 194])}
for who, (r_, l_) in PL.items():
    for k, f in enumerate(sorted(r_ + l_)):
        C.append((f, 'steps', (-27 if who == 'M' else -31 if who == 'S' else -29) - (k % 2), 0.62, 0.30, -0.15 if who in 'MS' else 0.15))
C += [(4, 'wheels', -31, 0.9, 3.1, -0.2), (16, 'wheels', -33, 1.1, 3.1, 0.2)]
C += [(212, 'cloth', -27), (300, 'whoosh2', -30)]
C += [(432, 'whoosh2', -27), (501, 'waves2', -31, 0.0, 1.6), (524, 'cloth', -27), (570, 'cloth', -27)]
C += [(659, 'whoosh2', -29), (700, 'cloth', -27), (740, 'cloth', -28), (791, 'whoosh2', -29), (827, 'waves2', -32, 2.0, 0.75)]
C += [(869, 'cloth', -29), (937, 'waves2', -31, 4.0, 1.1), (1010, 'cloth', -28)]
C += [(1080, 'cloth', -24), (1205, 'cloth', -28)]
C += [(1263, 'waves2', -28, 0.0, 2.5), (1268, 'drone', -25, 0.0, 2.4), (1341, 'whoosh2', -28), (1440, 'cloth', -29)]
C += [(1520, 'cloth', -29), (1586, 'shutter', -16), (1631, 'waves2', -29, 2.5, 2.6), (1631, 'drone', -30, 1.0, 2.6)]
C += [(1787, 'whoosh2', -26), (1961, 'cloth', -27), (2005, 'cloth', -27), (2060, 'cloth', -28), (2110, 'cloth', -28)]
for c in C: cue(*c)
pk = np.abs(mix).max()
if pk > 0.47: mix *= 0.47 / pk          # director rule: audio peak <= -6 dBFS (0.47 = -6.6 dBFS)
with wave.open(OUT, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).round().astype(np.int16).tobytes())
print('MIX', OUT, len(C), 'cues, peak', round(float(pk), 3))
