"""ESC-004 SFX (visible-source only, CC0 Freesound clips), mixed under the VO.
python3 mix_sfx.py SFX_DIR OUT.wav VO.mp3 ANCHORS.json   cue frames are written in script timing (TIMING.md) and warped
through the same anchors as the film (retime_to_vo.py)"""
import sys, subprocess, numpy as np, wave
SR = 48000; FEND = 6889
SFX, OUT = sys.argv[1], sys.argv[2]; VO = sys.argv[3] if len(sys.argv) > 3 else None
import json
AN = [(a[0], a[1]) for a in json.load(open(sys.argv[4]))['anchors']] if len(sys.argv) > 4 else [(1, 1), (6889, 6889)]
FEND = json.load(open(sys.argv[4]))['end'] if len(sys.argv) > 4 else FEND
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
N = int(FEND / 60 * SR) + SR
mix = np.zeros((N, 2))          # SFX only; the VO is added at the end at a fixed relation (director rule: SFX ~6 dB under VO)
vob = np.zeros((N, 2))
if VO:
    vo = dec(VO); vob[:min(N, len(vo))] += vo[:N]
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
def cue(frame, name, db, start=0.0, dur=None):
    x = clip(name, start, dur) * 10 ** (db / 20)
    i = int((warp(frame) - 1) / 60 * SR); j = min(N, i + len(x)); mix[i:j] += x[:j - i]
def loop(f0, f1, name, db, fade_s=0.3):
    src = norm(dec(f'{SFX}/{name}.mp3')); i0 = int((warp(f0) - 1) / 60 * SR); i1 = min(N, int((warp(f1) - 1) / 60 * SR)); n = i1 - i0
    reps = int(np.ceil(n / len(src))) + 1; seg = np.tile(src, (reps, 1))[:n] * 10 ** (db / 20)
    r_ = min(n // 2, int(fade_s * SR)); env = np.ones(n); env[:r_] = np.linspace(0, 1, r_); env[n - r_:] = np.linspace(1, 0, r_)
    mix[i0:i1] += seg * env[:, None]
C = []
# MAIN's shovel bites (lunar soil B01-B02, filters B05-B06, B12, B16): thrust at 24 % of each cycle, toss swish at 82 %
for f0, f1, per, kind in ((512, 1130, 76, 'soil'),   # v207: digging starts on "now start digging"
                          (2066, 2690, 80, 'filters'), (4747, 5095, 80, 'filters'), (5106, 5329, 70, 'filters'), (6560, 6889, 76, 'filters')):   # v202: + B11 Earth dig
    for c0 in range(f0, f1, per):
        fb = c0 + int(per * 0.24); ft = c0 + int(per * 0.82)
        if fb < f1: C.append((fb, 'shovel', -15 if kind == 'soil' else -18))
        if fb < f1 and kind == 'filters': C.append((fb + 2, 'filters', -24, 0.0, 0.5))
        if ft < f1: C.append((ft, 'whoosh', -30))
# the six diggers start (staggered stabs)
C += [(512 + i * 8 + 18, 'shovel', -25) for i in range(6)]
C += [(205, 'pop', -22)]          # v207: the shovels appear on "a shovel"
# glowing boundary line + corner flags
C += [(232, 'beep', -24)] + [(300 + 20 * k, 'pop', -24) for k in range(4)]
# berm grows (soil pouring) and slumps twice
C += [(800, 'pour', -22, 0.0, 3.0), (920, 'pour', -23, 0.5, 3.0), (1010, 'pour', -24, 1.0, 1.4)]
C += [(1226, 'dump', -15, 0.0, 2.2), (1236, 'dump', -18, 1.0, 1.8), (1378, 'dump', -15, 0.0, 2.2), (1392, 'dump', -18, 0.5, 1.8), (1400, 'dump', -19, 1.5, 1.5)]
# holo order card + stamp; iron courses slam in one after another
C += [(1508, 'beep', -20), (1578, 'stamp', -12)] + [(1680 + 20 * c, 'clank', -14 - c * 0.6) for c in range(10)]
# camera whips between the sets
C += [(f, 'whoosh', -19) for f in (2052, 2978, 4352, 4736, 5098, 6450)]   # v203: no space whips at 3718/4198
# Earth: chute pouring into the ship, dial needle, launch
C += [(2723, 'pour', -19, 0.0, 4.4), (2790, 'pour', -21, 0.0, 1.2)] + [(f, 'dial', -24, 0.0, 0.25) for f in range(2560, 2672, 10)]
loop(2878, 2992, 'thruster', -12)
# space: the single shuttle loops (engine texture), counter digits ticking (visible counters)
pass   # no 'energy texture' bed (director rule: no constant hiss)
C += [(f, 'tick', -32, 0.0, 0.12) for r in ((2400, 2550), (4860, 5000)) for f in range(r[0], r[1], 8)]   # v207: only the in-scene board counters remain
# fleet wave launch, swarm
loop(4020, 4362, 'thruster', -14)   # v203: the fleet keeps lifting
# Moon: arrivals + dumping onto the mountain, the pit dumps, the rising pile
loop(4362, 4440, 'thruster', -20); C += [(4446, 'dump', -16, 0.0, 3.0), (4520, 'dump', -19, 0.5, 2.5)]
loop(5106, 5330, 'pour', -20); loop(5345, 5480, 'filters', -24); loop(5848, 6458, 'pour', -21)
# conveyor hum under every Earth shot (belts visible)
pass   # no conveyor hum bed (director rule: no constant hiss)
for c in C: cue(*c)
# levels: SFX event loudness ~6 dB under the VO speech loudness, master peak <= -6 dBFS
def rms_active(x, thr):
    m = np.sqrt((x ** 2).mean(axis=1)); a = m[m > thr]; return float(np.sqrt((a ** 2).mean())) if len(a) else 0.0
win = SR // 20
def env(x): n = len(x) // win; return np.sqrt((x[:n * win] ** 2).reshape(n, win, 2).mean(axis=(1, 2)))
ev, es = env(vob), env(mix)
vo_l = float(np.sqrt((ev[ev > 0.02] ** 2).mean())) if (ev > 0.02).any() else 0.1
sf_l = float(np.sqrt((es[es > 0.005] ** 2).mean())) if (es > 0.005).any() else vo_l
g = (vo_l * 10 ** (-12 / 20)) / sf_l   # v202 (director review): SFX cut a further 6 dB if sf_l > 0 else 1.0
mix = vob + mix * g
pk = np.abs(mix).max(); target = 10 ** (-7.5 / 20)   # v202: 1.5 dB margin so the AAC encode stays <= -6 dBFS
mix *= target / pk
print('LEVELS vo', round(20 * np.log10(vo_l), 1), 'dB sfx', round(20 * np.log10(sf_l * g), 1), 'dB (gain', round(20 * np.log10(g), 1), 'dB) master peak -7.5 dBFS (sample)')

mix = mix[:int(FEND / 60 * SR)]
with wave.open(OUT, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).round().astype(np.int16).tobytes())
print('MIX', OUT, len(C), 'cues, peak', round(float(pk), 3))
