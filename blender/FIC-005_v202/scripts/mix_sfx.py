"""FIC-005 SFX mix: one cue per visible on-screen action (CC0 Freesound previews, see CREDITS.md), under the VO when it exists.
python3 mix_sfx.py SFX_DIR OUT.wav [VO.mp3]       (cue frames are film frames at 60 fps; film = 3570 frames = 59.5 s)"""
import sys, subprocess, numpy as np, wave
SR = 48000; FEND = 3570
SFX, OUT = sys.argv[1], sys.argv[2]; VO = sys.argv[3] if len(sys.argv) > 3 else None
SFX_AF = 'lowpass=f=2800,lowpass=f=2800,treble=g=-6:f=5000'     # director: SFX highs down (4 kHz HP mean < -40 dB)
VO_AF = 'treble=g=-4:f=6000:width_type=o:width=1'                  # gentle VO high shelf (sibilance only)
def dec(p, start=0.0, dur=None, af=None):
    cmd = ['ffmpeg', '-v', 'error', '-ss', str(start)] + (['-t', str(dur)] if dur else []) + ['-i', p] + (['-af', af] if af else []) + ['-f', 's16le', '-ac', '2', '-ar', str(SR), '-']
    return np.frombuffer(subprocess.run(cmd, check=True, capture_output=True).stdout, np.int16).reshape(-1, 2).astype(np.float64) / 32768
def norm(x):
    pk = np.abs(x).max(); return x / pk if pk > 0 else x
def fade(x, fi=0.006, fo=0.12):
    n = len(x); a = np.ones(n); i = min(n, int(fi * SR)); o = min(n, int(fo * SR))
    if i: a[:i] = np.linspace(0, 1, i)
    if o: a[n - o:] = np.linspace(1, 0, o)
    return x * a[:, None]
import json as _j, os as _o
ANCH = None
_ap = _o.path.join(_o.path.dirname(_o.path.abspath(__file__)), '..', 'anchors_vo.json')
if VO and _o.path.exists(_ap):
    _c = _j.load(open(_ap)); ANCH = [(o, n) for o, n, t in _c['anchors']]; FEND = _c['end']
def warp(x):
    if not ANCH: return x
    if x <= ANCH[0][0]: return ANCH[0][1] + (x - ANCH[0][0])
    for (a0, b0), (a1, b1) in zip(ANCH, ANCH[1:]):
        if x <= a1: return b0 + (x - a0) * (b1 - b0) / (a1 - a0)
    return ANCH[-1][1] + (x - ANCH[-1][0])
def cue(frame, name, db, start=0.0, dur=None, loop=False):
    frame = max(1, warp(frame))
    x = norm(dec(f'{SFX}/{name}.mp3', start, af=SFX_AF))
    if dur:
        n = int(dur * SR)
        if loop and len(x) < n: x = np.concatenate([x] * (n // len(x) + 1))
        x = x[:n]
    x = fade(x) * 10 ** ((min(db, -12) + 4) / 20)   # director rule: SFX about 6 dB under the VO
    i = int((frame - 1) / 60 * SR); j = min(N, i + len(x)); mix[i:j] += x[:j - i]
N = int(FEND / 60 * SR) + SR
mix = np.zeros((N, 2))
if VO:
    vo = dec(VO, af=VO_AF); mix[:min(N, len(vo))] += vo[:N]
import json
JOINS = json.load(open(sys.argv[4])) if len(sys.argv) > 4 else []
for k, j in enumerate(JOINS[:-1]): cue(j - 3, 'whoosh' if k % 2 else 'whoosh2', -28)
# hall ambience: visitors on screen (S1, S4-S5, S6-S8 hall part)
for f, d in ((1, 5.1), (858, 9.0), (1397, 1.9), (1510, 5.8)): cue(f, 'crowd_museum', -28, start=(f % 7), dur=d)
# devices + exhibits: holo shimmer, phone wakes, highlight pops, trophy turntable
cue(120, 'shimmer', -27); cue(336, 'shimmer', -21)
for f in (336, 470, 760, 1560, 1640): cue(f, 'ui_pop', -24)
cue(640, 'turntable', -31, dur=3.2)
# walk, label lights word by word, day screen blinks
cue(1038, 'footsteps_walk', -25, dur=1.1); cue(1125, 'footsteps_walk', -26, start=2.0, dur=0.7)
for f in (1214, 1262, 1300): cue(f, 'glitch', -29)
for f in (1346, 1358): cue(f, 'ui_pop', -26)
# elbow strike + shatter, scoop, run, tee into the barrel, lighter, flame burst
cue(1459, 'elbow_hit', -15); cue(1460, 'glass_shatter', -9); cue(1465, 'glass_big', -17)   # v202: fist impact, crack, shards fall
cue(1800, 'cloth', -22); cue(1832, 'cloth', -24)
cue(1842, 'footsteps_run', -22, dur=0.4); cue(1862, 'footsteps_run', -20, start=0.5, dur=0.65)
cue(1918, 'drop_cloth', -18); cue(1934, 'lighter', -16)
cue(1953, 'fire_loop', -11, dur=0.9); cue(1960, 'fire_loop', -19, start=2.0, dur=0.75)
# alarm bell (on the wall by the door / inside), runners, fire re-ignites and climbs
cue(2309, 'alarm_bell', -22, dur=11.4, loop=True)
cue(2400, 'gasp_crowd', -27, dur=1.2); cue(2731, 'gasp_crowd', -27, start=4.0, dur=1.7)
cue(2486, 'fire_loop', -12, start=1.0, dur=1.0); cue(2500, 'fire_loop', -18, start=3.0, dur=8.2)
cue(2690, 'footsteps_run', -20, dur=0.65); cue(2731, 'footsteps_run', -20, start=1.0, dur=0.85)
# the tower: swing, crash, shatter, knee down
cue(2880, 'whoosh2', -23); cue(2926, 'glass_big', -8); cue(2926, 'metal_crash', -15); cue(2950, 'thud_body', -18)
# paramedic cuts the tee off and hands it away, the curator walks, slides the board, closes the door
for f_ in (3000, 3011, 3022, 3032): cue(f_, 'cloth', -25, dur=0.3)   # v202: shears through the tee
cue(3046, 'cloth', -22); cue(3064, 'cloth', -25); cue(3116, 'footsteps_walk', -29, start=4.0, dur=1.3)
cue(3262, 'cloth', -27); cue(3334, 'ui_pop', -24)
# the label refreshes by itself, EXHIBIT ACQUIRED
for f in (3372, 3390, 3420, 3440): cue(f, 'glitch', -22)
cue(3451, 'shimmer', -17); cue(3452, 'ui_pop', -20)
pk = np.abs(mix).max()
if pk > 0: mix *= 0.5 / pk   # director rule: peak at -6 dBFS
w = wave.open(OUT, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((mix * 32767).astype(np.int16).tobytes()); w.close()
print('MIX', OUT, len(mix) / SR, 's')
