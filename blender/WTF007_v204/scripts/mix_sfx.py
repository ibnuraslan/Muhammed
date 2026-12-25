"""(from C27/C25, cues re-written for WTF-007) SFX for every visible action (LESSONS Dec 16), CC0 Freesound clips, mixed under the client's VO.
python3 mix_sfx.py SFX_DIR VO.mp3 OUT.wav     (cue frames are film frames at 60 fps)"""
import sys, subprocess, numpy as np, wave
SR = 48000
SFX, VO, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
def dec(p, start=0.0, dur=None):
    cmd = ['ffmpeg', '-v', 'error', '-ss', str(start)] + (['-t', str(dur)] if dur else []) + ['-i', p, '-f', 's16le', '-ac', '2', '-ar', str(SR), '-']
    return np.frombuffer(subprocess.run(cmd, check=True, capture_output=True).stdout, np.int16).reshape(-1, 2).astype(np.float64) / 32768
def norm(x):
    pk = np.abs(x).max(); return x / pk if pk > 0 else x
vo = dec(VO)
N = len(vo) + SR
mix = np.zeros((N, 2))
mix[:len(vo)] += vo
def fade(x, fi=0.004, fo=0.05):
    n = len(x); a = np.ones(n); i = min(n, int(fi * SR)); o = min(n, int(fo * SR))
    a[:i] = np.linspace(0, 1, i) if i else 1; a[n - o:] = np.linspace(1, 0, o) if o else 1; return x * a[:, None]
CLIP = {}
def clip(name, start=0.0, dur=None):
    k = (name, start, dur)
    if k not in CLIP: CLIP[k] = fade(norm(dec(f'{SFX}/{name}.mp3', start, dur)))
    return CLIP[k]
def cue(frame, name, db, start=0.0, dur=None, pan=0.0):
    x = clip(name, start, dur) * 10 ** (db / 20)
    if pan: x = x * np.array([1 - max(0, pan), 1 + min(0, pan)])
    i = int((frame - 1) / 60 * SR)
    j = min(N, i + len(x)); mix[i:j] += x[:j - i]
C = []
# S1 flinch (cloth rustle on the shoulder jerk), the eye outline pops, the second jerk
C += [(4, 'cloth', -24), (74, 'cloth2', -27), (150, 'pop', -26)]
# S2 she leans to the mirror (cloth), the camera swings round her (soft whoosh), the mirror outline
C += [(200, 'cloth', -27), (210, 'whoosh2', -27), (246, 'pop', -27)]
# S3 macro: the worm moves under the membrane (low wet slither x3), outline chime, the blink
C += [(338, 'slither', -30), (350, 'chime', -29), (366, 'slither', -31), (390, 'slither', -31), (404, 'whoosh2', -27)]
# S4 pull back in the clinic, the doctor leans in (cloth)
C += [(425, 'whoosh', -24), (440, 'cloth2', -29)]
# S5 push into the macro, needle touch, forceps close on the worm, the worm slides out (slither), held up
C += [(500, 'whoosh', -22), (514, 'tick', -27, 0.0, 0.5), (640, 'whoosh2', -28), (667, 'click', -22), (672, 'slither', -26),
      (690, 'slither', -27), (706, 'slither', -28), (720, 'chime', -29), (735, 'slither', -32)]
# S6 the dish: ruler glow (pop), the doctor's nod (cloth), push down
C += [(806, 'pop', -25), (840, 'cloth', -29), (872, 'whoosh2', -27)]
# S7 cutaway: worm outline, the fly buzzes in, lands (tap), bite, larvae slip in (slither), lifts off (buzz), glide, skin outline, whip
C += [(906, 'whoosh', -24), (931, 'chime', -29), (940, 'buzz', -27, 0.0, 1.6), (1000, 'buzz', -25, 0.0, 1.0), (1040, 'tap', -28),
      (1046, 'tick', -30, 0.0, 0.4), (1064, 'slither', -29), (1080, 'pop', -27), (1100, 'buzz', -26, 0.0, 1.2),
      (1132, 'slither', -30), (1170, 'slither', -31), (1196, 'pop', -27), (1236, 'whoosh', -20)]
# S8 globe: spin settles, fingertip tap, Nigeria glows, the arc travels (whoosh), four ring pops
C += [(1238, 'spin', -27), (1262, 'tap', -22), (1272, 'chime', -28), (1298, 'whoosh2', -27)] + [(f, 'pop', -25) for f in (1336, 1356, 1376, 1396)]
# S9 two-shot: his palm toward her (cloth), she recoils in the armchair (creak), head shakes (cloth)
C += [(1476, 'cloth2', -27), (1500, 'chair', -31, 0.0, 0.8), (1590, 'cloth', -31), (1620, 'cloth', -32)]
# S10-S12 macro push, the blink, the worm again (slither), back in the bathroom: the flinch
C += [(1672, 'whoosh', -24), (1706, 'whoosh2', -27), (1724, 'slither', -30), (1748, 'slither', -31), (1766, 'whoosh2', -27), (1784, 'cloth', -25)]
for c in C: cue(*c)
def bed(name, f0, f1, db):
    x = norm(dec(f'{SFX}/{name}.mp3')); i = int((f0 - 1) / 60 * SR); j = min(N, int((f1 - 1) / 60 * SR))
    n = j - i; reps = int(np.ceil(n / len(x))) + 1; y = np.tile(x, (reps, 1))[:n]
    mix[i:j] += fade(y, 0.3, 0.3) * 10 ** (db / 20)
for f0, f1 in ((1, 335), (413, 499), (758, 905), (1254, 1671), (1766, 1800)): bed('room', f0, f1, -36)
pk = np.abs(mix).max()
PEAK = 10 ** (-6.8 / 20)          # v202: limit the mix to -6 dBFS (director), -6.8 dB sample peak leaves room for AAC overshoot
if pk > 0.0: mix *= PEAK / pk
mix = mix[:len(vo) + SR // 2]
with wave.open(OUT, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).round().astype(np.int16).tobytes())
print('MIX', OUT, len(C), 'cues, peak', round(float(pk), 3))
