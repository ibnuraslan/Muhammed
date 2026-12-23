"""(from C27, cues re-written for C25) SFX for every visible action (LESSONS Dec 16), CC0 Freesound clips, mixed under the client's VO.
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
# S01-S02 eye macro: lid strain ticks, the window opens, the ghost muscle flickers
C += [(20, 'pop2', -30), (49, 'pop2', -30), (72, 'whoosh2', -23), (94, 'chime', -27)]
# S03-S04 monitor pull-back, MAIN points (cloth), she shifts in the chair, whip to her face
C += [(150, 'whoosh', -25), (162, 'cloth2', -25), (240, 'chair', -30, 2.0, 0.6), (281, 'whoosh', -21)]
# S05 blink falls (tick) + pink alarm ring; S05b-S06 whip round MAIN, the tablet swipe
C += [(343, 'pop2', -26), (344, 'pop', -25), (425, 'whoosh', -22), (460, 'swipe', -17)]
# S07 lime loop draws on the tablet, nod, whip out to the OR
C += [(515, 'zip', -26), (575, 'cloth2', -27), (600, 'whoosh', -19), (606, 'whoosh2', -21)]
# S08-S09 OR: MAIN leans, coil outline, rise to the eye
C += [(625, 'cloth', -28), (686, 'chime', -26), (740, 'whoosh2', -23)]
# S10 the sling grows (thread zip), the frontalis lights, the knot
C += [(760, 'zip', -21), (803, 'zip', -22), (851, 'chime', -25), (862, 'pop', -22)]
# S11 plaster outline, MAIN sits back; S12 chair, palms lift
C += [(888, 'chime', -28), (905, 'cloth', -26), (950, 'chair', -31, 4.0, 0.6), (978, 'cloth2', -24)]
# S13-S16 macro: chevrons climb the sling, the lid opens / closes, the insert blink
C += [(1100, 'zip', -25), (1135, 'whoosh2', -27), (1310, 'whoosh2', -28), (1452, 'whoosh2', -27)]
# S17 rings hop eye -> brow, MAIN offers his palm, whip out
C += [(1514, 'pop', -25), (1532, 'pop', -25), (1575, 'cloth2', -24), (1620, 'whoosh', -19)]
# S18-S19 corridor: her footsteps, pink ring, whips to the kids and back, whisper bubbles pop
C += [(1631, 'steps', -21, 0.4, 1.25), (1704, 'pop', -24), (1776, 'whoosh', -20), (1852, 'whoosh', -20), (1880, 'steps', -24, 0.4, 0.9)]
C += [(f, 'pop', -24) for f in (1817, 1830, 1845, 1860, 1875)]
# S20-S21 bedroom: typing, the Share ring, the trackpad click
C += [(1933, 'whoosh', -22), (1940, 'typing', -23, 0.5, 2.0), (2011, 'pop', -25), (2062, 'click', -17)]
# S22 the tap on the touchscreen, the heart pops out
C += [(2160, 'click', -18), (2163, 'chime', -21)]
# S23-S24 hearts + comments stream out of her screen, the loop glint
C += [(2184, 'whoosh', -22)] + [(2186 + 6 * j, 'pop', -25 - (j % 2)) for j in range(9)] + [(2196 + 9 * j, 'pop2', -26) for j in range(4)]
C += [(2263, 'whoosh2', -24), (2268, 'pop', -24)]
for c in C: cue(*c)
def bed(name, f0, f1, db):
    x = norm(dec(f'{SFX}/{name}.mp3')); i = int((f0 - 1) / 60 * SR); j = min(N, int((f1 - 1) / 60 * SR))
    n = j - i; reps = int(np.ceil(n / len(x))) + 1; y = np.tile(x, (reps, 1))[:n]
    mix[i:j] += fade(y, 0.3, 0.3) * 10 ** (db / 20)
for f0, f1 in ((133, 338), (401, 605), (948, 1079), (1256, 1300), (1341, 1445), (1477, 1630), (2099, 2183)): bed('room', f0, f1, -34)
bed('room', 606, 947, -32)
bed('walla', 1631, 1932, -29)
pk = np.abs(mix).max()
if pk > 0.98: mix *= 0.98 / pk
mix = mix[:len(vo) + SR // 2]
with wave.open(OUT, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).round().astype(np.int16).tobytes())
print('MIX', OUT, len(C), 'cues, peak', round(float(pk), 3))
