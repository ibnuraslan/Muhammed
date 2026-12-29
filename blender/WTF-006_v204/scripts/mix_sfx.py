"""SFX for every visible action (LESSONS Dec 16; visible source only), CC0 Freesound clips, mixed under the VO.
python3 mix_sfx.py SFX_DIR VO.mp3|none OUT.wav [FEND]   (cue frames are film frames at 60 fps; plan timing until the VO lands)"""
import sys, os, subprocess, numpy as np, wave
SR = 48000
SFX, VO, OUT = sys.argv[1], sys.argv[2], sys.argv[3]; FEND = int(sys.argv[4]) if len(sys.argv) > 4 else 1640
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
# OR: monitor beeps (vitals screen in the room shots), the gantry glide in + back, its ring lights up (scan), the X-ray appears
C += [(f, 'beep', -32) for f in list(range(30, 360, 54)) + list(range(1240, 1640, 54))]
C += [(1, 'roll', -20, 0.0, 1.6), (132, 'roll', -22, 0.3, 1.0), (40, 'hum', -27, 0.0, 1.8), (151, 'blip', -19), (197, 'click', -24)]
# MAIN's hand rubbing the swollen belly, OLDER's gesture, OLDER presenting the tray, MAIN's pats + thumbs-up
C += [(f, 'cloth', -30, 0.0, 0.5) for f in (8, 56, 104)] + [(200, 'cloth', -28, 0.2, 0.6), (1300, 'cloth', -28, 0.2, 0.6), (1572, 'cloth', -27, 0.2, 0.5)]
C += [(f, 'pat', -24) for f in (1464, 1488, 1512, 1536)]
# camera pushes / pulls through the portals and the big swings
C += [(330, 'whoosh', -20), (1222, 'whoosh2', -20), (1275, 'whoosh', -22), (1445, 'whoosh2', -23), (785, 'whoosh2', -24)]
# stage: scope slides in (soft), tip touches the pile, forceps open + close on the key, the key scrapes up and clears the mouth
C += [(372, 'servo', -28, 0.0, 1.2), (440, 'servo', -30, 0.0, 1.2), (522, 'clink2', -24), (612, 'clink', -26), (958, 'snip', -24),
      (1019, 'clink', -20), (1021, 'snip', -26), (1060, 'servo', -30, 0.0, 1.0), (1110, 'clink2', -30), (1162, 'clink2', -26)]
# tray: rows ping visually (no sound); keys settle as OLDER's hand passes over? none: no touch. Magnet ring: none.
for c in C: cue(*c)
pk = np.abs(mix).max()
if pk > 0.48: mix *= 0.48 / pk          # director rule: peak <= -6 dBFS
with wave.open(OUT, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).round().astype(np.int16).tobytes())
print('MIX', OUT, len(C), 'cues, peak', round(float(pk), 3))
