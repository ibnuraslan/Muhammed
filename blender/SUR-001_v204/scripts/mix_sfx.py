"""SFX for every visible action (LESSONS Dec 16; visible source only), CC0 Freesound clips, mixed under the VO.
python3 mix_sfx.py SFX_DIR VO.mp3|none OUT.wav [FEND]   (cue frames are film frames at 60 fps; plan timing until the VO lands)"""
import sys, os, subprocess, numpy as np, wave
SR = 48000
SFX, VO, OUT = sys.argv[1], sys.argv[2], sys.argv[3]; FEND = int(sys.argv[4]) if len(sys.argv) > 4 else 5301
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
N = int(FEND / 60 * SR) + 2 * SR                         # + the 2 s end card (silent)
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
# vitals monitor beep (the monitor is on screen in the OR) and the ward monitor beep, every 50 f
C += [(f, 'beep', -30) for f in range(120, 1750, 50)] + [(f, 'beep', -31) for f in range(2540, 3520, 50)]
C += [(f, 'beep', -31) for f in range(3600, 4800, 72)]
# cloth on visible moves: head shift, gesture, nods, arm lift, reach/withdraw, ward head turn, arm lift, feet, thumbs-up
C += [(f, 'cloth', -26) for f in (40, 540, 660, 690, 1610, 1700, 3700, 4200, 4560, 5155)] + [(f, 'cloth2', -27) for f in (560, 760, 815, 4070, 4330, 4605, 4700)]
# UI pops on visible devices: sticker panel in/out, eye ring, brain regions on the ward monitor
C += [(247, 'pop', -21), (366, 'pop', -24), (5113, 'pop', -22), (5137, 'pop', -22), (5161, 'pop', -21)]   # v204: eye-ring pop removed (no rings)
# table back lowers (motor), gantry start button, gantry roll + rotor hum, camera whips and portal push-throughs
C += [(1000, 'motor', -28, 0.5, 1.6), (1110, 'click', -18), (1125, 'roll', -22, 1.0, 1.8), (1140, 'hum', -27, 0.0, 2.2)]
C += [(1278, 'whoosh', -17), (1292, 'hum', -29, 0.5, 1.8), (1588, 'whoosh', -18), (3536, 'whoosh2', -18)]   # v204: no portal fly-through (cross-section on the OR monitor)
# the knife: glove creak on the grip, faint steel slide as it moves, clear of the eye, glove release
C += [(2600, 'glove', -27, 0.0, 0.8), (2650, 'metal', -32, 0.0, 1.2), (2905, 'metal', -30, 0.2, 1.0), (3455, 'metal', -24, 0.0, 1.2), (3505, 'glove', -27, 0.3, 0.6)]
for c in C: cue(*c)
# v204 cues given in FINAL film frames (not warped): ward OLDER glances at the monitor and leans in, MAIN turns his head,
# the ending's arm raises and leg kicks
CF = [(2858, 'cloth2', -28), (2985, 'cloth', -27), (3295, 'cloth2', -29), (3618, 'cloth', -26), (3662, 'cloth2', -27), (3688, 'cloth', -26), (3710, 'cloth2', -27)]
_w = warp
warp = lambda x: x
for c in CF: cue(*c)
warp = _w
pk = np.abs(mix).max()
TARGET = 10 ** (-6.5 / 20)                                 # director rule: peak <= -6 dBFS
if pk > 0: mix *= TARGET / pk
with wave.open(OUT, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).round().astype(np.int16).tobytes())
print('MIX', OUT, len(C), 'cues, peak', round(float(pk), 3))
