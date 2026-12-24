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
W = lambda *fs: [(f, 'whoosh', -24, 0.0, 0.9) for f in fs]
# B1-B2 forest: rifle crack, wings, falling snow, the cub's paws and sniff
C += [(8, 'rifle', -9), (11, 'wings', -15), (24, 'wings', -19), (30, 'snowthump', -24, 0.0, 1.2), (186, 'snowcrunch', -22, 0.0, 0.6), (230, 'snuffle', -20)]
C += W(80, 390)
# B3 kneel, rise, walk off; cub follows; steam
C += [(245, 'snowcrunch', -21, 1.0, 0.8), (340, 'cloth', -20), (366, 'snowcrunch', -19, 2.0, 2.4), (372, 'snowcrunch', -26, 4.0, 1.5), (398, 'steamhiss', -17, 0.0, 1.5)]
# B3b-B5 platform: loco chuff, note crinkle, cub snuffle + lick, laugh breath, crate creak
C += [(418, 'chuff', -16), (450, 'chuff', -21), (440, 'cloth', -22), (552, 'paper', -17, 0.0, 0.8), (575, 'paper', -22, 1.0, 0.5), (600, 'cloth', -23),
      (652, 'creak', -22), (658, 'snuffle', -18), (672, 'lick', -20, 1.0, 1.2)]
# B6 camp road: marching boots, flag, paws
C += [(744, 'march', -18, 0.0, 2.6), (780, 'flag', -24, 0.0, 2.0), (846, 'march', -15, 3.0, 0.8), (850, 'gravel', -24)] + W(830)
# B7-B8 dock: water bed, gangway creaks, ship horn on "fight", rope creak, whine, boot scrape
C += [(895, 'water', -26, 0.0, 4.2), (920, 'creak', -21), (950, 'creak', -23), (1005, 'horn', -14), (1048, 'water', -28, 4.0, 1.8),
      (1070, 'rope', -20), (1090, 'whine', -21, 0.0, 1.5), (1115, 'gravel', -22)] + W(1000, 1132)
# B9-B11 zoo: hinge squeak, latch, paws, footfalls, huff
C += [(1150, 'paws', -22), (1170, 'paws', -24), (1178, 'hinge', -18, 0.0, 1.6), (1200, 'latch', -18, 1.6, 1.2), (1290, 'footfall', -24),
      (1374, 'sniff2', -18), (1395, 'cloth', -24), (1620, 'footfall', -22), (1660, 'footfall', -23), (1700, 'footfall', -23), (1790, 'huff', -22)] + W(1302)
# B12 bedroom: bed creak, hug squeeze; B13-B14 desk: chair, nib scratch, page flutter, pen tap
C += [(1900, 'bedcreak', -24, 0.0, 1.2), (2080, 'cloth', -22), (2165, 'chair', -24, 0.0, 1.0), (2216, 'scratch', -20), (2290, 'scratch', -21), (2340, 'scratch', -22),
      (2280, 'pages', -24), (2395, 'flutter', -17, 0.0, 1.0), (2425, 'pages', -22)]   # the pen tap cue dropped: the ending is now the bedroom hug
for c in C: cue(*c)
# beds: winter forest birds (S1), dock water (S4), light park birds (S5)
def bedseg(name, fa, fb, db):
    b_ = norm(dec(f'{SFX}/{name}.mp3')); reps = int(np.ceil(N / len(b_))) + 1; b_ = np.tile(b_, (reps, 1))[:N]
    i0 = int((fa - 1) / 60 * SR); i1 = min(N, int((fb - 1) / 60 * SR)); r_ = int(0.25 * SR)
    env = np.zeros(N); seg = np.ones(i1 - i0) * 10 ** (db / 20); seg[:r_] *= np.linspace(0, 1, r_); seg[-r_:] *= np.linspace(1, 0, r_); env[i0:i1] = seg
    mix[:] += b_ * env[:, None]
bedseg('birds', 1, 414, -36); bedseg('water', 895, 1149, -38); bedseg('birds', 1150, 1845, -42)   # director audio rule: beds low, no constant hiss
pk = np.abs(mix).max()
TARGET = 10 ** (-6.5 / 20)   # director audio rule: peak <= -6 dBFS (SFX cues sit >= 6 dB under the VO peak)
if pk > 0: mix *= TARGET / pk
mix = mix[:len(vo) + SR // 2]
with wave.open(OUT, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).round().astype(np.int16).tobytes())
print('MIX', OUT, len(C), 'cues, peak', round(float(pk), 3))
