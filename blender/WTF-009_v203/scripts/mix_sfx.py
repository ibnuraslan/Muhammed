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
# WTF-009 v202 (VO-timed film frames). Visible sources only: microscope knob, clothes, the flow streaming past the lens, the needle +
# robot release, the patient's clothes as he clutches his chest, the gap dots, the dial, the ring magnet's motor/coil, the robot flips,
# medicine reaching/dissolving the clot, the spinning bar magnet, the 6x / 1x signs, MAIN's laugh.
C += [(1, 'cloth', -27), (8, 'knob', -22), (30, 'knob', -23), (40, 'cloth', -27), (140, 'knob', -23)]
C += [(158, 'flow', -21), (160, 'needle', -27), (168, 'puff', -21), (246, 'puff', -21), (252, 'puff', -23), (258, 'puff', -23), (300, 'flow', -22)]
C += [(340, 'cloth', -25), (392, 'cloth', -24), (452, 'cloth', -27)]
C += [(494, 'flow', -21), (500, 'fizz', -31, 0.0, 1.5)] + [(640 + 8 * k, 'tick', -25) for k in range(5)]
C += [(705, 'cloth', -25), (777, 'flow', -24)]
C += [(868, 'cloth', -26), (882, 'hum', -27), (890, 'dial', -19), (902, 'dial', -21), (912, 'tick', -21), (942, 'hum', -24), (1000, 'hum', -24)]
C += [(1019, 'hum', -28), (1079, 'hum', -28), (1139, 'hum', -28), (1199, 'hum', -28), (1259, 'hum', -28), (1319, 'hum', -28), (1379, 'hum', -28), (1439, 'hum', -28)]
C += [(f, 'tick', -24) for f in (1166, 1193)] + [(1298, 'flow', -20), (1330, 'flow', -23), (1340, 'tick', -25), (1370, 'tick', -25), (1462, 'fizz', -26, 0.0, 0.9), (1466, 'squish', -24)]   # v203: no artery cues over the clinic cutaways CA/CB
C += [(1203, 'cloth', -28), (1404, 'cloth', -27)]
C += [(1511, 'hum', -30), (1560, 'cloth', -27), (1681, 'fizz', -23, 0.0, 2.0), (1737, 'ding', -19), (1750, 'cloth', -27), (1760, 'laugh_m', -24),
      (1846, 'tick', -20), (1880, 'cloth', -27), (1905, 'cloth', -28), (1913, 'cloth', -25), (1933, 'cloth', -26), (1953, 'cloth', -26), (1930, 'hum', -31)]
for c in C: cue(*c)
pk = np.abs(mix).max()
if pk > 0.48: mix *= 0.48 / pk          # director rule: peak <= -6 dBFS
with wave.open(OUT, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).round().astype(np.int16).tobytes())
print('MIX', OUT, len(C), 'cues, peak', round(float(pk), 3))
