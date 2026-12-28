"""(from C32) SFX for every visible action (LESSONS Dec 16), CC0 Freesound clips, mixed under the VO (or, until the client's VO
lands, under silence for the scratch preview). python3 mix_sfx.py SFX_DIR [VO.mp3|-] OUT.wav   (cue frames = film frames at 60 fps)
Only sources visible on screen at that moment: the sea lapping, the drain, the rubber mat slap, the hatch, the wall grinding up,
the button, footsteps, the boat, pats, the panel/pool pops, camera whooshes. No narration-illustrating sounds."""
import sys, subprocess, numpy as np, wave
SR = 48000
SFX, VO, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
import json, os
ANC = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'anchors.json')
CFG = json.load(open(ANC)) if len(sys.argv) > 4 and sys.argv[4] == '--vo-timing' else None
FEND = CFG['end'] if CFG else 5916
def warp(x):
    # cue frames are written in the plan's (scratch) timeline; map them onto the VO timeline with the same anchors as the .blend
    if not CFG: return x
    AN = [(a, b) for a, b, _ in CFG['anchors']]
    if x <= AN[0][0]: return AN[0][1] + (x - AN[0][0])
    for (a0, b0), (a1, b1) in zip(AN, AN[1:]):
        if x <= a1: return b0 + (x - a0) * (b1 - b0) / (a1 - a0)
    return AN[-1][1] + (x - AN[-1][0])
VO_START = (CFG['pre'] - 1) / 60.0 if CFG else 0.0
def dec(p, start=0.0, dur=None):
    cmd = ['ffmpeg', '-v', 'error', '-ss', str(start)] + (['-t', str(dur)] if dur else []) + ['-i', p, '-f', 's16le', '-ac', '2', '-ar', str(SR), '-']
    return np.frombuffer(subprocess.run(cmd, check=True, capture_output=True).stdout, np.int16).reshape(-1, 2).astype(np.float64) / 32768
def norm(x):
    pk = np.abs(x).max(); return x / pk if pk > 0 else x
N = int((FEND / 60 + 2.0) * SR)          # + the 2 s end card
mix = np.zeros((N, 2))
if VO != '-':
    vo = dec(VO); i0 = int(VO_START * SR); mix[i0:min(N, i0 + len(vo))] += vo[:N - i0]
def fade(x, fi=0.004, fo=0.06):
    n = len(x); a = np.ones(n); i = min(n, int(fi * SR)); o = min(n, int(fo * SR))
    if i: a[:i] = np.linspace(0, 1, i)
    if o: a[n - o:] = np.linspace(1, 0, o)
    return x * a[:, None]
CLIP = {}
def clip(name, start=0.0, dur=None):
    k = (name, start, dur)
    if k not in CLIP: CLIP[k] = fade(norm(dec(f'{SFX}/{name}.mp3', start, dur)))
    return CLIP[k]
def cue(frame, name, db, start=0.0, dur=None, pan=0.0):
    x = clip(name, start, dur) * 10 ** (db / 20)
    if pan: x = x * np.array([1 - max(0, pan), 1 + min(0, pan)])
    i = int((warp(frame) - 1) / 60 * SR); j = min(N, i + len(x))
    if i < N: mix[i:j] += x[:j - i]
C = []
WH = lambda *fs: [(f, 'whoosh', -20) for f in fs]
# S0/S1 hook on the roof: ripple lap, slide flick; rewind dive whoosh + the sea draining away below
C += [(1, 'trickle', -19, 0.0, 4.5), (1, 'wash', -28, 0.0, 4.5), (150, 'trickle', -24, 1.0, 2.5)] + WH(109, 230)     # v205: the crowd's streams on the shore
C += [(360, 'flipflop', -25, 1.0, 0.6)]
# S2 trickle into the drain, gurgle, whip to the subway
C += [(443, 'trickle', -24, 0.0, 2.5), (520, 'gurgle', -20, 8.0, 2.0), (440, 'flipflop', -24, 2.0, 0.8)] + WH(600, 700)
# S3 kneel, rubber mat SLAP, press, hatch clang, rise; the seal pops across the city
C += [(858, 'cloth', -20), (880, 'rubber_slap', -10), (896, 'cloth', -24), (960, 'hatch', -15, 0.0, 1.6)] + WH(1160) + [(1000, 'cloth', -24), (1044, 'cloth', -24), (1104, 'cloth', -23)]
# S4 the wall grinds up; push to the walkway; palms on the parapet
C += [(1200, 'grind', -17, 0.0, 2.2)] + WH(1180, 1290) + [(1560, 'cloth', -22), (1300, 'wind', -28, 0.0, 6.0)]
# S5 START button + the pill click
C += [(1668, 'button', -9), (1671, 'click', -22)] + WH(1742, 1776)
# S6 the sea spreads across the street; shuffle on the stoop, the foot lift
C += [(1780, 'wash', -24, 0.0, 5.0), (1900, 'step_stone', -24, 0.0, 0.8), (2030, 'flipflop', -22, 3.0, 0.6), (2030, 'lap', -22, 1.0, 1.5)]
# S7 cars go under, the boat bumps the stoop, creak
C += [(2110, 'wash', -24, 5.0, 5.0), (2250, 'splash_small', -24), (2300, 'boat_bump', -15, 0.0, 2.5), (2312, 'creak', -28, 0.0, 1.2)]
# S8 boat bob, the bus roof goes under, the signal, the lower floors
C += [(2600, 'creak', -30, 0.0, 1.0), (2700, 'creak', -30, 1.0, 1.0), (2760, 'splash_small', -22), (2850, 'click', -24), (2920, 'lap', -22, 3.0, 1.5)]
# S9 the long rise
C += [(2995, 'wash', -22, 0.0, 7.0)]
# S10 pocket pats, the phone panel pops
C += [(f, 'cloth', -21) for f in (3470, 3482, 3494, 3506)] + [(3516, 'pop', -24)]
# S11 the dive panel pops, the diver whooshes down / up, the timer stops
C += [(3748, 'cloth', -20), (3764, 'cloth', -22), (3800, 'whoosh', -24), (3812, 'splash_small', -15), (3820, 'gurgle', -24, 2.0, 2.5), (4052, 'click', -24), (4150, 'whoosh', -26), (4262, 'splash_small', -15)]
# S12 the pools pop in and fill
C += [(4500, 'trickle', -20, 0.0, 4.0), (4500, 'wash', -27, 2.0, 4.0), (4872, 'pour', -19, 0.0, 2.6)]     # v205: the wall crowd, the pools filling
# S13 the long rise to the crown; boat creaks
C += [(5018, 'wash', -22, 2.0, 8.0), (5200, 'creak', -30, 0.0, 1.0), (5470, 'boat_bump', -18, 3.0, 2.0)] + WH(5506, 5530)
# S14/S15 slides on the roof deck, the ripple, the pull-out
C += [(5600, 'flipflop', -22, 1.5, 0.5), (5620, 'flipflop', -23, 2.2, 0.5), (5650, 'lap', -22, 0.0, 2.0), (5715, 'lap', -20, 2.0, 2.0),
      (5720, 'flipflop', -22, 0.4, 0.5), (5525, 'wind', -26, 0.0, 6.0)] + WH(5730)
for c in C: cue(*c)
# lapping bed only while the sea is on screen
bed = norm(dec(f'{SFX}/lap.mp3')); reps = int(np.ceil(N / len(bed))) + 1; bed = np.tile(bed, (reps, 1))[:N]
env = np.zeros(N)
for (fa, fb, db) in ((1, 330, -32), (1780, 5916, -32)):
    i0 = int((warp(fa) - 1) / 60 * SR); i1 = min(N, int((warp(fb) - 1) / 60 * SR)); r_ = int(0.3 * SR)
    seg = np.ones(i1 - i0) * 10 ** (db / 20); seg[:r_] *= np.linspace(0, 1, r_); seg[-r_:] *= np.linspace(1, 0, r_); env[i0:i1] = np.maximum(env[i0:i1], seg)
mix += bed * env[:, None]
pk = np.abs(mix).max()
LIM = 10 ** (-6.2 / 20)                 # director: peak <= -6 dBFS
if pk > LIM: mix *= LIM / pk
with wave.open(OUT, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).round().astype(np.int16).tobytes())
print('MIX', OUT, len(C), 'cues, peak in', round(float(pk), 3), 'out', round(float(np.abs(mix).max()), 3), '= %.2f dBFS' % (20 * np.log10(np.abs(mix).max())))
