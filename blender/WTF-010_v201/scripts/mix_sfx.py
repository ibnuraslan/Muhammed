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
# B1 clap (palms meet f41), robot twitch, whip to the tank
C += [(41, 'clap', -6), (45, 'splash', -26), (96, 'swish', -20)]
# B2 tail flicks, swimming
C += [(177, 'splash', -24), (198, 'waterswish', -20), (225, 'waterswish', -26)]
# B3 over the rim; head shake
C += [(255, 'waterswish', -28), (334, 'cloth', -25)]
# B4 tail strokes (2.2 Hz) on the visible tails, push into the fibres
C += [(f, 'splash', -31) for f in range(372, 540, 27)] + W(530)
# B5 pull out from the dish; he straightens at the microscope
C += W(640) + [(680, 'cloth', -24)]
# B6 frame settles; contraction / stretch squeaks (visible strips)
C += [(731, 'click', -24), (823, 'elastic', -24, 0.0, 0.6), (883, 'rubber', -22), (943, 'elastic', -26, 0.0, 0.6)]
# B7 time-lapse: fast clock ticks (visible hands), page flips (visible pages), fast pumping
C += [(975, 'tickfast', -27, 0.0, 3.9), (1210, 'tickfast', -30, 0.0, 0.7)] + [(990 + 30 * i, 'page', -22, 0.0, 0.6) for i in range(6)]
C += [(f, 'rubber', -32) for f in range(1205, 1250, 16)]
# B8 hands open (cloth)
C += [(1288, 'cloth', -25), (1362, 'cloth', -27)]
# B9 tweezers: release tick, tails flex
C += [(1470, 'click', -22), (1548, 'waterswish', -28)]
# B10 button click, signal zaps at the electrodes (visible glow), robot turns
C += [(1653, 'button', -12), (1702, 'zap', -26), (1714, 'zap', -28), (1741, 'zap', -26), (1730, 'waterswish', -24), (1758, 'waterswish', -24)]
# B11 the race: water swishes, pull-out whoosh, his nod (cloth)
C += [(1800, 'zap', -30), (1832, 'waterswish', -18), (1880, 'waterswish', -22)] + W(1990) + [(2012, 'cloth', -27), (2075, 'cloth', -26)]
for c in C: cue(*c)
bed = norm(dec(f'{SFX}/hum.mp3')); reps = int(np.ceil(N / len(bed))) + 1; bed = np.tile(bed, (reps, 1))[:N]
mix += bed * 10 ** (-38 / 20)
pk = np.abs(mix).max()
if pk > 0.98: mix *= 0.98 / pk
mix = mix[:len(vo) + SR // 2]
with wave.open(OUT, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).round().astype(np.int16).tobytes())
print('MIX', OUT, len(C), 'cues, peak', round(float(pk), 3))
