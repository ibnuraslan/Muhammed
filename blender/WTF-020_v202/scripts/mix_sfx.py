"""SFX for every visible action (LESSONS Dec 16; visible source only), CC0 Freesound clips, mixed under the VO.
python3 mix_sfx.py SFX_DIR VO.mp3|none OUT.wav [FEND]   (cue frames are film frames at 60 fps; plan timing until the VO lands)"""
import sys, os, subprocess, numpy as np, wave
SR = 48000
SFX, VO, OUT = sys.argv[1], sys.argv[2], sys.argv[3]; FEND = int(sys.argv[4]) if len(sys.argv) > 4 else 1980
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
# WTF-020 v202 (VO-timed film frames). Visible sources only: the sea (deck shots, one clip per shot, never looped), the knife going
# through the sponge, the halves landing, the worms wriggling, a few camera moves (soft air), the 3D counter rising out of the sponge,
# MAIN's clothes, the stolons snapping off + bubbles, the stolons swimming past the camera.
DECK = [(1, 200), (300, 350), (395, 440), (545, 585), (640, 690), (800, 850), (961, 1026), (1120, 1160), (1251, 1300), (1361, 1525), (1590, 1625), (1851, 1980)]
for a, b in DECK:
    C.append((a, 'sea', -33, 0.0, min(9.5, (b - a) / 60)))
C += [(1, 'whoosh', -30), (18, 'squish', -25), (34, 'squish', -27), (68, 'squish', -27), (104, 'squish', -21), (110, 'squish', -23), (60, 'cloth', -31)]
C += [(201, 'whoosh', -29), (212, 'wriggle', -28), (262, 'wriggle', -30), (300, 'cloth', -31), (395, 'cloth', -32)]
C += [(450, 'wriggle', -31), (554, 'whoosh', -30), (600, 'wriggle', -31), (720, 'wriggle', -31), (800, 'cloth', -32)]
C += [(901, 'whoosh', -30), (961, 'cloth', -30), (1027, 'whoosh', -30), (1120, 'cloth', -32)]
C += [(1191, 'whoosh', -30)] + [(1196 + 11 * i, 'tick', -27) for i in range(5)] + [(1251, 'cloth', -31), (1303, 'tick', -20), (1301, 'whoosh', -31)]
C += [(1361, 'cloth', -30), (1440, 'cloth', -32), (1526, 'whoosh', -30), (1590, 'cloth', -32), (1631, 'tick', -28), (1645, 'tick', -28), (1659, 'tick', -28)]
C += [(1731, 'squish', -22), (1735, 'bubbles', -27), (1746, 'squish', -23), (1750, 'bubbles', -28), (1761, 'squish', -23), (1765, 'bubbles', -28)]
C += [(1811, 'swish', -24), (1830, 'swish', -26), (1851, 'whoosh', -30), (1880, 'cloth', -30)]
for c in C: cue(*c)
pk = np.abs(mix).max()
mix *= (10 ** (-6.5 / 20)) / pk     # director rule: peak at most -6 dB
with wave.open(OUT, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).round().astype(np.int16).tobytes())
print('MIX', OUT, len(C), 'cues, peak', round(float(pk), 3))
