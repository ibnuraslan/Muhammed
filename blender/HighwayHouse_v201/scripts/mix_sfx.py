"""python3 mix_sfx.py SFX_DIR VO.mp3 OUT.wav [SFX_STEM.wav] [audiofix]
   audiofix (client, Dec 24): the repeated Glitch-Whoosh swish (heard as a scissors-like loop start to end) is removed
   and every other SFX is lowered 6 dB; the VO is untouched.
SFX for every visible action (LESSONS Dec 16), CC0 Freesound clips, mixed under the client's VO.
python3 mix_sfx.py SFX_DIR VO.mp3 OUT.wav     (cue frames are film frames at 60 fps)"""
import sys, subprocess, numpy as np, wave
SR = 48000
SFX, VO, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
STEM = sys.argv[4] if len(sys.argv) > 4 else None
AUDIOFIX = 'audiofix' in sys.argv[5:]
SFX_GAIN = 10 ** (-6 / 20) if AUDIOFIX else 1.0
def dec(p, start=0.0, dur=None):
    cmd = ['ffmpeg', '-v', 'error', '-ss', str(start)] + (['-t', str(dur)] if dur else []) + ['-i', p, '-f', 's16le', '-ac', '2', '-ar', str(SR), '-']
    return np.frombuffer(subprocess.run(cmd, check=True, capture_output=True).stdout, np.int16).reshape(-1, 2).astype(np.float64) / 32768
def norm(x):
    pk = np.abs(x).max(); return x / pk if pk > 0 else x
vo = dec(VO)
N = len(vo) + SR
mix = np.zeros((N, 2))   # SFX bus; the VO is added after the SFX gain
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
W = lambda *fs: [(f, 'whoosh', -19) for f in fs]
# S1 hook: drone dive, the logo truck roars past, cars, the mug trembles
C += W(2, 108) + [(18, 'truckpass', -15, 2.0, 5.0), (40, 'carpass', -22, 3.0, 2.5), (70, 'carpass', -23, 3.0, 2.5), (86, 'mug', -24)]
# S2 offer: survey dashes, the cheque slides, counter ticks, pickup
C += W(122, 176, 232, 262) + [(182, 'paper_slide', -15), (276, 'paper_slide', -20)] + [(f, 'tick', -33) for f in range(262, 301, 6)]
# S3 refusal: no-palm swish, the tear, pieces flutter
C += W(343, 395, 430, 470, 510) + [(432, 'cloth', -24, 2.0, 0.6), (480, 'paper_tear', -11, 0.0, 1.2), (498, 'paper_tear', -13, 2.0, 1.0), (515, 'paper_flutter', -24, 0.0, 1.0)]
# S4 construction: loader pushes dirt, excavator, roller laying the road
C += W(560, 600, 640, 690, 745) + [(521, 'loader', -17, 0.0, 2.6), (545, 'dirt', -17, 0.0, 1.0), (620, 'hydraulic', -21, 0.0, 1.5), (690, 'roller', -19, 0.0, 2.0)]
# S5 the empty road, the walk to the pipe
C += W(789, 830) + [(790, 'wind', -26, 0.0, 2.0), (880, 'steps_gravel', -20, 4.0, 1.0)]
# S6 the pipe: palm on the rim, steps inside, out into the yard
C += W(937, 965, 1010, 1101, 1158) + [(975, 'pat', -18), (1012, 'steps_concrete', -20, 2.0, 1.5), (1103, 'steps_concrete', -21, 6.0, 0.9), (1172, 'cloth', -24, 4.0, 0.6)]
# S7 pats the rail, thumbs-up
C += W(1260, 1315) + [(1230, 'pat', -18), (1270, 'pat', -19), (1297, 'pat', -16), (1318, 'cloth', -24, 6.0, 0.5)]
# S8 traffic starts; S9 wheels at the parapet
C += W(1371, 1381, 1438, 1485, 1520) + [(1395, 'carpass', -18, 3.0, 2.5), (1415, 'carpass', -19, 3.0, 2.5), (1432, 'carpass', -20, 3.0, 2.5),
      (1488, 'carpass', -15, 3.0, 2.5), (1500, 'truckpass', -17, 4.0, 3.0), (1560, 'carpass', -24, 3.0, 2.5)]
# S10 kitchen: the truck outside, dishes rattle, the frame falls
C += W(1647, 1690, 1736, 1790, 1847) + [(1680, 'truckpass', -11, 1.0, 6.0), (1738, 'dishes', -12, 0.0, 2.2), (1806, 'pat', -24), (1838, 'frame_fall', -10)]
# S11 picks up the frame, hands on head; S12 box, carry
C += W(1890, 1940, 1990, 2070, 2099) + [(1900, 'cloth', -23, 8.0, 0.6), (1906, 'pat', -25), (2003, 'cloth', -24, 10.0, 0.5), (2078, 'box', -19, 2.0, 1.5), (2102, 'steps_gravel', -22, 8.0, 1.0)]
# S13 car: engine start, crane over the traffic; S14 drive away, ghost cheque
C += W(2163, 2200, 2262, 2334, 2367, 2441, 2492) + [(2205, 'car_start', -17), (2370, 'car_drive', -18), (2423, 'shimmer', -15), (2462, 'shimmer', -18), (2480, 'shimmer', -20), (2505, 'truckpass', -22, 2.0, 3.0)]
if AUDIOFIX: C = [c for c in C if c[1] != 'whoosh']
for c in C: cue(*c)
bed = norm(dec(f'{SFX}/traffic_bed.mp3')); reps = int(np.ceil(N / len(bed))) + 1; bed = np.tile(bed, (reps, 1))[:N]
env = np.zeros(N)
for (fa, fb, db) in ((1, 121, -24), (1381, 1646, -26), (1647, 1889, -36), (2163, 2543, -27)):
    i0 = int((fa - 1) / 60 * SR); i1 = min(N, int((fb - 1) / 60 * SR)); r_ = int(0.25 * SR)
    seg = np.ones(i1 - i0) * 10 ** (db / 20); seg[:r_] *= np.linspace(0, 1, r_); seg[-r_:] *= np.linspace(1, 0, r_); env[i0:i1] = np.maximum(env[i0:i1], seg)
mix += bed * env[:, None]
mix *= SFX_GAIN
print('SFX_BUS_PEAK_DBFS', round(20 * np.log10(np.abs(mix).max() + 1e-12), 2), 'RMS_DBFS', round(20 * np.log10(np.sqrt((mix ** 2).mean()) + 1e-12), 2))
if STEM:
    with wave.open(STEM, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix, -1, 1) * 32767).round().astype(np.int16).tobytes())
mix[:len(vo)] += vo
pk = np.abs(mix).max()
if pk > 0.98: mix *= 0.98 / pk
mix = mix[:len(vo) + SR // 2]
with wave.open(OUT, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).round().astype(np.int16).tobytes())
print('MIX', OUT, len(C), 'cues, peak', round(float(pk), 3))
