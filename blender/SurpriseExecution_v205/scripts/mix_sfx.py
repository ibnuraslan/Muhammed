"""SFX for every visible action (LESSONS Dec 16), CC0 Freesound clips, mixed under the client's VO.
python3 mix_sfx.py SFX_DIR VO.mp3 OUT.wav WHIPS.json     (cue frames are film frames at 60 fps)"""
import sys, subprocess, numpy as np, wave
SR = 48000
SFX, VO, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
import json as _j
WHIPS = _j.load(open(sys.argv[4])) if len(sys.argv) > 4 else []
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
# visible-source cues only (LESSONS: no decorative SFX). Frames are film frames at 60 fps.
G = lambda f, db=-9: (f, 'gavel', db, 0.0, 0.45)
# COURT: gavel slams (hook f8, #2 f490, tap f2888), table taps, chair creak, card pops on the week strip, card flips
C += [G(8, -7), G(490, -7), (2888, 'gavel', -14, 0.0, 0.35)]
C += [(f, 'tap', -20, 1.2 + 0.4 * k, 0.25) for k, f in enumerate((288, 300, 312, 324))]
C += [(440, 'creak', -20, 0.0, 1.0)]
C += [(141 + 3 * i, 'flick', -24) for i in range(5)] + [(388 + 6 * i, 'flick', -21) for i in range(5)]
# CELL: he drops onto the cot, cards ignite (zap per card), card trembles, FRI shatter + shards land, THU/WED/TUE/MON burn,
# he lies back, foot wiggle (slide), wakes + sits up (springs), guards' boots, cell door clang, sleeve grabs, footsteps
C += [(530, 'springs', -16, 0.0, 1.2), (545, 'cloth', -22)]
C += [(590 + 6 * i, 'fizz', -26) for i in range(5)]
C += [(732, 'fizz', -27), (1397, 'fizz', -27), (796, 'shimmer', -26, 0.0, 1.0), (1448, 'shimmer', -26, 0.0, 1.0)]
C += [(990, 'rattle', -22, 0.5, 1.4), (895, 'springs', -18, 1.0, 1.0), (900, 'cloth', -22)]
C += [(1133, 'shatter', -11), (1150, 'tinkle', -20, 1.0, 1.2), (1162, 'tinkle', -24, 2.0, 0.8)]
C += [(1127, 'cloth', -24), (1165, 'cloth', -22), (1560, 'cloth', -24), (1725, 'cloth', -24), (1937, 'cloth', -22)]
for f in (1618, 1814, 1848, 1902):
    C += [(f, 'fire', -18, 0.3, 1.2), (f + 8, 'crackle', -20, 0.0, 1.6)]
C += [(1670, 'crackle', -26, 2.0, 1.4)]
C += [(2024, 'springs', -18, 0.3, 1.2), (2048, 'pillow', -22), (2085, 'cloth', -26)]
C += [(2240, 'slide', -24, 0.2, 0.35), (2256, 'slide', -24, 1.0, 0.35)]
C += [(2427 + 9 * k, 'steps', -15 - (k % 2), 0.2 * (k % 4), 0.35) for k in range(4)]
C += [(2466, 'clang', -9, 0.0, 2.5)]
C += [(2476 + 12 * k, 'steps', -16, 0.25 * (k % 4), 0.35) for k in range(7)]
C += [(2507, 'springs', -15, 0.0, 1.2), (2512, 'cloth', -20), (2572, 'grab', -14), (2576, 'grab', -15), (2582, 'springs', -18, 2.0, 1.0)]
# escort footsteps (both walks), on the plants of the walk cycle (~1.7-1.8 steps/s)
f = 2606
while f < 3155:
    if not (2796 <= f <= 2950 or 3041 <= f <= 3080 or 3116 <= f <= 3152):    # only while the walk is on screen
        C.append((f, 'steps', -17, 0.25 * ((f // 17) % 4), 0.3))
    f += 34 if f < 2725 else 33
C += [(3155, 'steps', -15, 0.5, 0.35)]
# re-form shimmer, sparks converging, stamp slam + card rattle
C += [(2900, 'twinkle', -22), (3041, 'shimmer', -20, 0.0, 1.6), (3060, 'twinkle', -24)]
C += [(3189, 'stamp', -6), (3190, 'gavel', -16, 0.0, 0.3), (3195, 'rattle', -22, 0.8, 0.6), (3240, 'twinkle', -28)]
# whips at the joins (the camera move itself is visible)
for wf in WHIPS: C.append((wf, 'whoosh' if wf % 2 else 'whoosh2', -19))
for c in C: cue(*c)
bed = norm(dec(f'{SFX}/bed.mp3')); reps = int(np.ceil(N / len(bed))) + 1; bed = np.tile(bed, (reps, 1))[:N]
mix += fade(bed, 1.0, 1.5) * 10 ** (-34 / 20)
pk = np.abs(mix).max()
TARGET = 10 ** (-6.5 / 20)      # director: peak at most -6 dB
mix *= TARGET / pk
mix = mix[:len(vo) + SR // 2]
with wave.open(OUT, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).round().astype(np.int16).tobytes())
print('MIX', OUT, len(C), 'cues, raw peak', round(float(pk), 3), '-> peak dBFS', round(20 * np.log10(np.abs(mix).max()), 2))
