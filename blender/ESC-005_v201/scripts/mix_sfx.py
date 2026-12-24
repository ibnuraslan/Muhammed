"""ESC-005 SFX mix: one clean synced SFX per VISIBLE action (client rules: visible source only, no decorative sounds),
CC0 Freesound clips under the VO. Until the VO lands, VO = silence (or a guide track if given).
python3 mix_sfx.py SFX_DIR CUES.json OUT.wav [VO.mp3]       (cue frames are film frames at 60 fps; CUES.json from dump_cues.py)"""
import sys, json, subprocess, numpy as np, wave
SR = 48000; FPS = 60; FEND = 3647
SFX, CJ, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
VO = sys.argv[4] if len(sys.argv) > 4 else None
cj = json.load(open(CJ))
# every cue below is written in the script-timed (pre-retime) frames; map them through the VO retime anchors
import os
AJ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'ESC-005_v201.anchors.json')
AN = [(a, b) for a, b, _ in json.load(open(AJ))['anchors']]
def warp(x):
    if x <= AN[0][0]: return AN[0][1] + (x - AN[0][0])
    for (a0, b0), (a1, b1) in zip(AN, AN[1:]):
        if x <= a1: return b0 + (x - a0) * (b1 - b0) / (a1 - a0)
    return AN[-1][1] + (x - AN[-1][0])
def dec(p, start=0.0, dur=None):
    cmd = ['ffmpeg', '-v', 'error', '-ss', str(start)] + (['-t', str(dur)] if dur else []) + ['-i', p, '-f', 's16le', '-ac', '2', '-ar', str(SR), '-']
    return np.frombuffer(subprocess.run(cmd, check=True, capture_output=True).stdout, np.int16).reshape(-1, 2).astype(np.float64) / 32768
def norm(x):
    pk = np.abs(x).max(); return x / pk if pk > 0 else x
N = int((FEND / FPS + 2.2) * SR)   # covers the 2 s end card (credit line)
mix = np.zeros((N, 2))
if VO:
    vo = dec(VO); mix[:min(N, len(vo))] += vo[:N]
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
    i = int((warp(frame) - 1) / FPS * SR); j = min(N, i + len(x))
    if 0 <= i < N: mix[i:j] += x[:j - i]
STEP = [(3.59, 0.42), (4.97, 0.42), (8.74, 0.42)]
def steps(frames, db, ranges):
    for n, f in enumerate(frames):
        if any(a <= f <= b for a, b in ranges):
            s, d = STEP[n % 3]; cue(f, 'steps_tile', db + (n % 2) * -1.5, s, d)
# MAIN's footsteps (hall, concourse, globe: his feet are on screen in those ranges), walkers' footsteps lower
steps(cj['STEPS_MAIN'], -21, [(1, 948), (1070, 2429), (3165, 3948), (3949, 4270)])
for t in 'GSOBR':
    steps(cj['STEPS_' + t], -29, [(1100, 1700), (2430, 2724), (3949, 4270)])
# camera whips / fly-throughs (each on a visible fast move)
for f in (361, 846, 940, 1062, 1070, 2420, 2430, 2716, 2725, 2850, 2858, 3160, 3166, 3944, 3950):
    cue(f, 'whoosh' if f % 2 else 'whoosh2', -20)
# the jet climbing past the window (hook)
cue(1, 'jet', -21, 2.0, 7.0)
# counter tower flap spins (visible) + landings, odometer, tail board
for a, b in ((118, 132), (400, 452), (1452, 1640), (950, 1040), (3010, 3030), (4206, 4212)):
    for f in range(a, b + 1, 6): cue(f, 'flap', -27, 0.40, 0.25)
for f in (132, 452, 1640, 1040, 3030): cue(f, 'clunk2', -22)
# arch: power-on hum at the tilt-up, a beep for every passenger crossing, the green pass ding for the last passenger
cue(300, 'hum', -26, 0.0, 1.6)
for f in cj['CROSS']: cue(f, 'beep', -20)
cue(cj['G_CROSS'], 'ding', -17)
# button presses, flap barriers
for f in (1132, 2458): cue(f, 'button', -16)
for f in (1138,): cue(f, 'turnstile', -22, 1.9, 0.9)
# pictogram stands lock up as they rise
for f in (1800, 1930, 2060, 2110, 2160, 2200): cue(f + 12, 'clunk', -22)
# 100 gates rise: hydraulic + cascading clunks getting quieter into the distance
cue(2465, 'hydraulic', -19, 0.3, 2.4)
for k in range(0, 100, 6):
    f = 2465 + int(105 * (k / 99.0) ** 0.6) + 12; cue(f, 'clunk2', -20 - k * 0.18)
# crowd shuffle on the reveal of the queue; cloth on MAIN's big gestures
cue(400, 'shuffle', -27, 1.1, 2.4); cue(2600, 'shuffle', -29, 3.0, 2.0)
for f in (262, 700, 1100, 1700, 2350, 2440, 3080, 4186): cue(f, 'cloth', -26)
# globe tokens pass the lens
cue(3360, 'bike', -22, 4.1, 1.6); cue(3500, 'water', -20); cue(3530, 'water', -22, 0.3); cue(3640, 'jetpass', -19, 0.6, 2.4); cue(3730, 'jetpass', -21, 0.6, 2.4)
# beds: terminal ambience in the halls, wind outside (both are what the frame shows)
def bed(name, ranges, db):
    b = norm(dec(f'{SFX}/{name}.mp3')); reps = int(np.ceil(N / len(b))) + 1; b = np.tile(b, (reps, 1))[:N]
    env = np.zeros(N)
    for fa, fb in ranges:
        i0 = int((warp(fa) - 1) / FPS * SR); i1 = min(N, int((warp(fb) - 1) / FPS * SR)); r_ = int(0.2 * SR)
        seg = np.ones(i1 - i0) * 10 ** (db / 20); seg[:r_] *= np.linspace(0, 1, r_); seg[-r_:] *= np.linspace(1, 0, r_)
        env[i0:i1] = np.maximum(env[i0:i1], seg)
    return b * env[:, None]
mix += bed('terminal', [(1, 940), (1070, 2724), (3949, 4270)], -30)
mix += bed('wind', [(2725, 3164)], -27)
pk = np.abs(mix).max()
PEAK = 10 ** (-6.5 / 20)          # director rule: master peak <= -6 dB
if pk > 0: mix *= PEAK / pk
with wave.open(OUT, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
print('MIX', OUT, round(N / SR, 2), 's, raw peak', round(pk, 3), '-> normalised to -6.5 dBFS')
