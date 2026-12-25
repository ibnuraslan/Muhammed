"""SFX for visible actions (CC0 Freesound), mixed under the VO. python3 mix_sfx.py SFX_DIR VO_OR_SILENCE.(mp3|wav) OUT.wav
Cue frames are film frames at 60 fps. Every cue has its source on screen at that moment (client rule)."""
import sys, subprocess, numpy as np, wave
SR = 48000
SFX, VO, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
def dec(p, start=0.0, dur=None):
    cmd = ['ffmpeg', '-v', 'error', '-ss', str(start)] + (['-t', str(dur)] if dur else []) + ['-i', p, '-f', 's16le', '-ac', '2', '-ar', str(SR), '-']
    return np.frombuffer(subprocess.run(cmd, check=True, capture_output=True).stdout, np.int16).reshape(-1, 2).astype(np.float64) / 32768
def norm(x): pk = np.abs(x).max(); return x / pk if pk > 0 else x
vo = dec(VO); N = max(len(vo), int(56.3 * SR)) + SR + 2 * SR; mix = np.zeros((N, 2))   # SFX bus; the VO is added after levelling
def fade(x, fi=0.004, fo=0.06):
    n = len(x); a = np.ones(n); i = min(n, int(fi * SR)); o = min(n, int(fo * SR))
    if i: a[:i] = np.linspace(0, 1, i)
    if o: a[n - o:] = np.linspace(1, 0, o)
    return x * a[:, None]
CL = {}
def cue(frame, name, db, start=0.0, dur=None):
    k = (name, start, dur)
    if k not in CL: CL[k] = fade(norm(dec(f'{SFX}/{name}.mp3', start, dur)))
    x = CL[k] * 10 ** (db / 20); i = int((frame - 1) / 60 * SR); j = min(N, i + len(x)); mix[i:j] += x[:j - i]
C = []
C += [(2, 'tap', -24, 0, 0.25)] + [(31 + 6 * k, 'ledclick', -21, 0, 0.3) for k in range(4)] + [(40, 'error', -20)]          # B01
C += [(114, 'whoosh', -23), (150, 'flutter', -27, 0, 2.5), (205, 'flutter', -28, 3, 2.0), (247, 'calendar', -21, 0, 0.35)]   # B02
C += [(336, 'printer', -18, 0, 1.6), (446, 'reamslide', -22, 0, 0.8), (472, 'boxthump', -27, 0, 0.35)]                     # B03
C += [(515, 'whoosh', -21), (522, 'riffle', -22, 0, 1.4), (612, 'digits', -25, 0, 1.2)]                                     # B04
C += [(696, 'steps', -22, 0, 0.6), (716, 'steps', -22, 1.0, 0.6), (726, 'clunk', -20, 0, 0.6), (738, 'ratchet', -22, 0, 1.0)]  # B05
C += [(823, 'whoosh', -19), (852, 'conveyor', -24, 0, 2.0), (906, 'rolldoor', -20, 0, 1.4), (926, 'pat', -18, 0, 0.25), (935, 'pat', -19, 0, 0.25)]  # B06
C += [(1005, 'whoosh', -21), (1010, 'engine', -30, 0, 2.5)]                                                                 # B07
C += [(1158, 'whoosh', -20), (1200, 'button', -18, 0, 0.5), (1214, 'engine', -22, 0, 1.4), (1238, 'truckpass', -18, 0, 2.4)]  # B08
C += [(1316, 'whoosh', -20), (1322, 'engine', -27, 3, 1.8)]                                                                 # B09
C += [(1430, 'whoosh', -22), (1470, 'scuff', -24), (1488, 'pop', -22, 0, 0.2), (1500, 'pop', -23, 0, 0.2)]                  # B10
C += [(1650, 'whoosh', -26)] + [(1680 + 18 * k, 'steps', -24, (k % 4) * 0.7, 0.5) for k in range(6)] + [(1784, 'pop', -22, 0, 0.2), (1792, 'pop', -23, 0, 0.2)]  # B11
C += [(1860, 'cloth', -24, 0, 0.5), (1950, 'digits', -25, 0, 0.6)] + [(1990 + 10 * k, 'error', -26) for k in range(5)]       # B12
C += [(2041, 'whoosh', -20), (2070, 'chair', -24, 0, 0.8)] + [(f - 10, 'feeder', -28, 0, 0.9) for f in (2053, 2110, 2160, 2300, 2350, 2400, 2445, 2490, 2535, 2580, 2625)]  # B13-16
C += [(2290, 'beep', -24, 0, 0.3), (2368, 'clockspin', -27, 0, 1.0), (2410, 'chair', -22, 2, 0.4), (2440, 'digits', -27, 0, 2.0), (2566, 'ledclick', -22)]
C += [(2655, 'chair', -22, 0, 0.6), (2700, 'motor', -20, 0, 1.6), (2722, 'whoosh', -22), (2830, 'pageflips', -30, 0, 3.0)]  # B17
C += [(2856, 'pageflips', -26, 0, 2.6), (3020, 'calendar', -28, 0, 2.2), (3155, 'clunk', -27, 0, 0.3)]                       # B18-19
C += [(3283, 'button', -18, 0, 0.5), (3290, 'ledclick', -20)]                                                                 # B20
C += [(3445, 'whoosh', -20), (3450, 'motor', -20, 0, 1.5), (3505, 'digits', -24, 0, 1.4)] + [(3488 + 16 * k, 'steps', -23, (k % 3) * 0.7, 0.5) for k in range(4)]
C += [(3556, 'avalanche', -18, 0, 2.0)]                                                                                         # B22
C += [(3773, 'whoosh', -20), (3820, 'chair', -24, 0, 0.5), (3878, 'tap', -24, 0, 0.25)] + [(3934 + 4 * k, 'ledclick', -22, 0, 0.3) for k in range(4)]
import json as _j, os as _o
_AJ = _o.path.join(_o.path.dirname(_o.path.abspath(__file__)), '..', 'ESC001_VO.anchors.json')
_A = [(o, 1 + round(t * 60)) for o, n, t in _j.load(open(_AJ))['anchors']]
def warp(x):
    for (a0, b0), (a1, b1) in zip(_A, _A[1:]):
        if x <= a1: return b0 + (x - a0) * (b1 - b0) / (a1 - a0)
    return _A[-1][1] + (x - _A[-1][0])
for c in C: cue(round(warp(c[0])), *c[1:])      # cue frames were authored on the script timeline; warp onto the VO
# director rule (Dec 24): no constant bed/hiss; SFX peaks ~6 dB under the VO peak; final peak <= -6 dBFS
vp = np.abs(vo).max(); sp = np.abs(mix).max()
if sp > 0: mix *= (vp * 0.5) / sp
mix[:len(vo)] += vo
pk = np.abs(mix).max(); mix *= 0.5 / pk
mix = mix[:int(58.3 * SR)]
with wave.open(OUT, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).round().astype(np.int16).tobytes())
print('MIX', OUT, len(C), 'cues, peak', round(float(pk), 3))
