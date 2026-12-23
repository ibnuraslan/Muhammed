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
# S01 knife strokes in the bark, S02 leaves as the camera passes
C += [(f, 'knife', -14) for f in (3, 14, 25, 36)] + [(f, 'knife', -15) for f in (45, 52, 59, 65)] + [(100, 'rustle', -24)]
# S03 the bud slides in, whip to the peach tree; S04 whip, pointing gesture
C += [(186, 'knife', -22), (210, 'knife', -23), (228, 'pat', -24), (252, 'whoosh', -17), (333, 'whoosh', -17), (402, 'cloth', -22)]
# S05 tape stretched round the branch, the bud flushes green; S06 veins fuse
C += [(463, 'tape', -17, 0.3, 1.9), (521, 'pop', -16), (596, 'shimmer', -21, 0.0, 2.6), (626, 'pop2', -18)]
# S07 the bud cracks, leaves unfurl, blossoms pop
C += [(746, 'pop', -18), (770, 'rustle', -26), (830, 'pop2', -22), (838, 'pop2', -23), (846, 'pop2', -22)]
# S08 whips + two more cuts; S09 whip, insert, growth, cherries
C += [(884, 'whoosh', -17), (938, 'whoosh', -17), (944, 'knife', -14), (952, 'knife', -15), (963, 'whoosh', -17), (969, 'knife', -14), (977, 'knife', -15)]
C += [(1004, 'whoosh', -17), (1015, 'knife', -23), (1050, 'rustle', -25), (1066, 'pop2', -22), (1072, 'pop2', -22), (1086, 'pop', -19), (1093, 'pop', -19)]
# S10 three whip-lands; S11 staggered blossom bursts in the canopy
C += [(1144, 'whoosh', -17), (1185, 'whoosh', -17), (1224, 'whoosh', -17), (1232, 'rustle', -26)]
C += [(f, 'pop2', -22) for f in (1276, 1286, 1296, 1306, 1316)] + [(1300, 'rustle', -25)]
# S12 sap pulses glow down the trunk; S13 soil edge + roots light up; S14 leaf wipe
C += [(1372, 'shimmer', -22, 0.0, 3.0), (1400, 'creak', -26, 0.5, 1.6), (1530, 'crumble', -19), (1545, 'shimmer', -20, 0.0, 3.5), (1600, 'shimmer', -24, 1.0, 2.0)]
C += [(182, 'whoosh', -17), (459, 'whoosh', -17), (1256, 'whoosh', -17)]
# S15 lateral fruit track with whips; S16 whip, cupping the peach rustles the branch
C += [(1786, 'whoosh', -17), (1816, 'whoosh', -18), (1846, 'whoosh', -18), (1876, 'whoosh', -18), (1908, 'whoosh', -17), (1958, 'rustle', -24), (1985, 'creak', -27, 2.0, 1.2)]
# S17 tape band, leaves falling; S18 whip, present gesture, counter glow, palm on the trunk
C += [(2010, 'whoosh', -17), (2026, 'tape', -18, 0.3, 1.8), (2055, 'rustle', -27), (2158, 'whoosh', -17), (2232, 'cloth', -20), (2236, 'shimmer', -24, 0.0, 1.6)]
for c in C: cue(*c)
bed = norm(dec(f'{SFX}/bed.mp3')); reps = int(np.ceil(N / len(bed))) + 1; bed = np.tile(bed, (reps, 1))[:N]
mix += fade(bed, 1.0, 1.5) * 10 ** (-31 / 20)
pk = np.abs(mix).max()
if pk > 0.98: mix *= 0.98 / pk
mix = mix[:len(vo) + SR // 2]
with wave.open(OUT, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).round().astype(np.int16).tobytes())
print('MIX', OUT, len(C), 'cues, peak', round(float(pk), 3))
