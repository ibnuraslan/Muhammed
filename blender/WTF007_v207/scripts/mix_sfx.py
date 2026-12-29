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
# v206: cues only for visible actions (no outline pops: outlines are gone; no ring/disc cues: removed); story-order re-timing
# S1 flinch (cloth rustle on the shoulder jerk), her hand rises to her eye (sleeve), lowers
C += [(4, 'cloth', -24), (50, 'cloth2', -27), (170, 'cloth', -29)]
# S2 she leans to the mirror (cloth), the camera swings round her (soft whoosh)
C += [(200, 'cloth', -27), (210, 'whoosh2', -27)]
# S2/S3 into her reflected eye: the worm moves under the membrane (low wet slither x3)
C += [(320, 'slither', -31), (350, 'slither', -30), (385, 'slither', -31)]
# S4 the doctor leans in (cloth) on 'Doctors'
C += [(492, 'cloth2', -29)]
# S5 push into the macro, needle touch, forceps close on the worm, the worm slides out (slither), held up
C += [(520, 'whoosh', -22), (534, 'tick', -27, 0.0, 0.5), (603, 'cloth2', -30), (656, 'whoosh2', -28), (667, 'click', -22), (672, 'slither', -26),
      (690, 'slither', -27), (706, 'slither', -28), (738, 'chair', -32, 0.0, 0.6)]
# S6 the dish: ruler glow appears (pop), the doctor's nod (cloth), push down
C += [(806, 'pop', -25), (840, 'cloth', -29), (872, 'whoosh2', -27)]
# S7 cutaway: the fly buzzes in on 'through the bite', lands (tap), bite, larvae slip in (slither), lifts off (buzz), glide, whip
C += [(906, 'whoosh', -24), (930, 'slither', -32), (1036, 'buzz', -26, 0.0, 1.0), (1075, 'tap', -28),
      (1081, 'tick', -30, 0.0, 0.4), (1088, 'slither', -29), (1118, 'buzz', -26, 0.0, 0.8), (1140, 'chair', -32, 0.0, 0.6),
      (1175, 'slither', -30), (1205, 'slither', -31), (1236, 'whoosh', -20)]
# S8 globe: spin settles, fingertip tap, the arc travels (whoosh)
C += [(1238, 'spin', -27), (1262, 'tap', -22), (1298, 'whoosh2', -27)]
# S9 two-shot: his palm toward her (cloth), she recoils in the armchair (creak), head shakes (cloth)
C += [(1476, 'cloth2', -27), (1500, 'chair', -31, 0.0, 0.8), (1590, 'cloth', -31), (1620, 'cloth', -32)]
# S10 the final mirror shot: the worm on her eye (slither), the pull-back, she flinches
C += [(1690, 'slither', -30), (1724, 'slither', -31), (1750, 'whoosh2', -29), (1784, 'cloth', -25)]
for c in C: cue(*c)
def bed(name, f0, f1, db):
    x = norm(dec(f'{SFX}/{name}.mp3')); i = int((f0 - 1) / 60 * SR); j = min(N, int((f1 - 1) / 60 * SR))
    n = j - i; reps = int(np.ceil(n / len(x))) + 1; y = np.tile(x, (reps, 1))[:n]
    mix[i:j] += fade(y, 0.3, 0.3) * 10 ** (db / 20)
# v205: no looping room-tone bed (MASTER_CHECKLIST Dec 28)
pk = np.abs(mix).max()
PEAK = 10 ** (-6.8 / 20)          # v202: limit the mix to -6 dBFS (director), -6.8 dB sample peak leaves room for AAC overshoot
if pk > 0.0: mix *= PEAK / pk
mix = mix[:len(vo) + SR // 2]
with wave.open(OUT, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).round().astype(np.int16).tobytes())
print('MIX', OUT, len(C), 'cues, peak', round(float(pk), 3))
