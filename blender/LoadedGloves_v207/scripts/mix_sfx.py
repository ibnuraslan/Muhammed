"""SFX for every visible action (LESSONS Dec 16), CC0 Freesound clips, mixed under the client's VO.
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
W = lambda *fs: [(f, 'whoosh', -21) for f in fs]
# S01 the hook (slow motion): impact on the face, slowed swish; whip to SECOND; jab, jab (glove on glove), hook on the cheek
C += [(1, 'thud', -9), (1, 'punch', -12), (2, 'slomo', -18)] + W(67) + [(122, 'punch2', -16), (140, 'punch2', -15), (162, 'punch', -12)]
# S02 the heavy hook in slow motion
C += [(181, 'slomo', -17), (196, 'thud', -7), (196, 'punch3', -11)]
# S03-S04 father at the apron: whip in; the fight seen over his shoulder (610); he lifts his arm to point (742)
C += W(343, 431, 606, 650, 721) + [(610, 'punch2', -19), (742, 'cloth2', -22)]
# S05 the winner celebrates, the crowd cheers (visible, arms up); the father runs along the ringside
C += W(785) + [(790, 'cheer', -16), (891, 'steps', -20, 0.0, 1.0)]
# S06-S07 SECOND leans on the rope, the grab, the squeeze (leather), whip up to his face
C += [(978, 'rope', -20, 0.0, 1.2), (990, 'leather', -12), (1064, 'creak', -17, 0.0, 0.8), (1078, 'leather', -14)] + W(1101)
# S08 nowhere stage; S09 the lamp switches on, push to the magnifier, the holes
C += W(1146, 1205, 1265, 1413, 1437, 1465, 1490) + [(1322, 'click', -14), (1160, 'leather', -15), (1190, 'leather', -16), (1302, 'creak', -20, 0.0, 0.6)]   # v206: MAIN squeezes the glove
# S10-S11 the stool creaks as the son sits slumped; POV; S12 the cell, BANNED stamp; S13 padding slides out, plaster cracks, the glove flies
C += [(1600, 'creak', -24, 0.0, 0.6)] + W(1694, 1890, 2005, 2115, 2160, 2272, 2447) + [(2272, 'thud', -15), (2520, 'cloth', -20), (2552, 'cloth2', -22),
      (2652, 'crackle', -16), (2684, 'crackle', -18)] + W(2332, 2447, 2507, 2567, 2627, 2687)   # v206: trainer beat, plaster, father-and-son ending (no glove flight)
for c in C: cue(*c)
bed = norm(dec(f'{SFX}/crowd_bed.mp3')); reps = int(np.ceil(N / len(bed))) + 1; bed = np.tile(bed, (reps, 1))[:N]
env = np.zeros(N)
for (fa, fb, db) in ((1, 1145, -27), (1146, 1204, -31), (1265, 1594, -31), (1595, 2114, -33), (2447, 2825, -34)):        # the arena crowd is in frame in these shots
    i0 = int((fa - 1) / 60 * SR); i1 = min(N, int((fb - 1) / 60 * SR)); r_ = int(0.25 * SR)
    seg = np.ones(i1 - i0) * 10 ** (db / 20); seg[:r_] *= np.linspace(0, 1, r_); seg[-r_:] *= np.linspace(1, 0, r_); env[i0:i1] = np.maximum(env[i0:i1], seg)
mix += bed * env[:, None]
pk = np.abs(mix).max()
if pk > 0.98: mix *= 0.98 / pk
mix = mix[:len(vo) + SR // 2]
with wave.open(OUT, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).round().astype(np.int16).tobytes())
print('MIX', OUT, len(C), 'cues, peak', round(float(pk), 3))
