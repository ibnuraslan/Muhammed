"""FIC-004 SFX mix: one synced clip per VISIBLE action (no decorative sounds), under the VO when it exists.
python3 mix_sfx.py SFX_DIR VO.mp3|none OUT.wav [joins.json] [anchors.json]   (joins already in the final timeline; cues are warped)      (cue frames are film frames at 60 fps; CC0 clips, see CREDITS.md)"""
import sys, subprocess, json, numpy as np
SR = 48000; DUR = 53.6
SFX, VO, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
def dec(p, start=0.0, dur=None):
    cmd = ['ffmpeg', '-v', 'error', '-ss', str(start)] + (['-t', str(dur)] if dur else []) + ['-i', p, '-f', 's16le', '-ac', '2', '-ar', str(SR), '-']
    return np.frombuffer(subprocess.run(cmd, check=True, capture_output=True).stdout, np.int16).reshape(-1, 2).astype(np.float64) / 32768
def norm(x):
    pk = np.abs(x).max(); return x / pk if pk > 0 else x
N = int(DUR * SR) + SR
mix = np.zeros((N, 2))          # SFX bus (VO bus added at the end)
vob = np.zeros((N, 2))
if VO != 'none':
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
AN = [(o, n) for o, n, t in json.load(open(sys.argv[5]))['anchors']] if len(sys.argv) > 5 else None
def warp(x):
    if not AN: return x
    if x <= AN[0][0]: return AN[0][1] + (x - AN[0][0])
    for (a0, b0), (a1, b1) in zip(AN, AN[1:]):
        if x <= a1: return b0 + (x - a0) * (b1 - b0) / (a1 - a0)
    return AN[-1][1] + (x - AN[-1][0])
def cue(frame, name, db, start=0.0, dur=None, raw=False):
    frame = frame if raw else warp(frame)
    x = clip(name, start, dur) * 10 ** (db / 20); i = int((frame - 1) / 60 * SR); j = min(N, i + len(x)); mix[i:j] += x[:j - i]
C = []
JOINS = json.load(open(sys.argv[4])) if len(sys.argv) > 4 else []
JC = [(j - 3, 'whoosh' if k % 2 else 'whoosh2', -24) for k, j in enumerate(JOINS[:-1])]          # camera whips (visible moves)
# S1-S4 clinic: ad text animates, cards flip, servo arm, meter drain, unit pulse, delete tap/error, cable zip, label beep
C += [(60, 'ui_pop', -20), (195, 'switch', -20), (250, 'card', -18), (290, 'card', -18), (335, 'card', -17), (345, 'servo', -16, 0.0, 0.7), (360, 'servo', -18, 0.0, 0.7)]
C += [(f, 'ui_tick', -24) for f in (405, 420, 435, 450, 465)] + [(440, 'whoomp', -20), (556, 'switch', -16), (575, 'error', -14), (650, 'passby2', -18), (700, 'confirm', -16)]
C += [(489, 'hum', -32, 2.0, 2.6)]
# S5-S6 lobby: ticket pulled, steps, counter roll ticks, sign, paper press, signature, confirm chime, panel pop
C += [(796, 'card', -17), (830, 'step', -24), (880, 'ui_tick', -22), (888, 'ui_tick', -22), (896, 'ui_tick', -22), (905, 'confirm', -17), (970, 'ui_pop', -21)]
C += [(1014, 'paper', -18), (1033, 'leather', -24), (1050, 'signature', -15, 0.2, 1.0), (1110, 'chime', -16), (1185, 'ui_pop', -16), (1200, 'keys', -22)]
# S7 transfer chair: servo lift, complete chime, leather grip, ghosts rise
C += [(1278, 'servo', -16, 0.0, 0.7), (1285, 'chime', -16), (1330, 'leather', -18), (1418, 'riser', -26, 0.0, 1.6)]
# S8-S9 hospital + dream: chair creak, bloom, glass tinkle + banknotes on the panels, panel slide + lock
C += [(1540, 'creak', -20), (1603, 'whoomp', -17), (1650, 'tinkle', -22), (1675, 'money', -21), (1705, 'passby', -18), (1730, 'whoomp', -20), (1792, 'ui_pop', -20)]
# S10 memory street: car interior, phone buzz (visible), brakes, flare, keychain on the asphalt
C += [(1835, 'carint', -20, 5.0, 1.6), (1850, 'ui_pop', -21), (1995, 'keys', -21)]
# v202: the girl on the crossing (final-timeline frames): two light steps, tyres as she freezes, the flare whoosh at the cut
RAWC = [(1815, 'step', -27), (1827, 'step2', -27), (1868, 'brakes', -12, 0.0, 1.0), (1900, 'passby', -15)]
# S11 card flip + typing ticks
C += [(2168, 'card', -16), (2172, 'whoosh2', -22)] + [(f, 'ui_tick', -24) for f in range(2280, 2332, 7)] + [(2366, 'whoomp', -18)]
# S12-S13 hospital: chair creak (jolt), keychain as his palm meets the star, panel pop, stamp, chair scrape as he stands
C += [(2380, 'creak', -16), (2485, 'keys', -20), (2620, 'keys', -21), (2602, 'ui_pop', -18), (2650, 'paper', -18), (2660, 'creak', -17)]
# S14 walk/run, door
C += [(f, 'step' if k % 2 else 'step2', -19) for k, f in enumerate(range(2913, 2952, 14))] + [(f, 'step' if k % 2 else 'step2', -17) for k, f in enumerate(range(2964, 3037, 11))]
C += [(3044, 'passby2', -17)]
# S15-S17 penthouse: steps in, stop, chair swivel, display chimes, ring power-up, aura riser
C += [(f, 'step2', -18) for f in range(3068, 3092, 11)] + [(3094, 'leather', -20), (3172, 'creak', -19)]
C += [(3300, 'chime', -16), (3312, 'confirm', -18), (3360, 'riser', -16, 0.0, 2.2), (3380, 'step', -20), (3430, 'ui_pop', -18), (3520, 'confirm', -14), (3528, 'riser', -17, 0.0, 2.2)]
C += [(3360, 'hum', -30, 5.0, 5.8)]
for c in C: cue(*c)
for j, n, db in JC: cue(j, n, db, raw=True)
for c in RAWC: cue(*c, raw=True) if len(c) == 3 else cue(c[0], c[1], c[2], c[3], c[4], raw=True)
# director rule (Dec 24): SFX about 6 dB under the VO, final peak <= -6 dBFS, no limiter/saturation
def arms(x):
    a = np.abs(x).max(axis=1); v = x[a > 0.01]
    return np.sqrt(np.mean(v ** 2)) if len(v) else 0.0
if VO != 'none' and arms(mix) > 0:
    mix *= (arms(vob) * 10 ** (-6 / 20)) / arms(mix)
    pv = np.abs(vob).max(); ps = np.abs(mix).max()
    if ps > pv * 10 ** (-6 / 20): mix *= pv * 10 ** (-6 / 20) / ps      # no SFX transient louder than VO peak -6 dB
mix = mix + vob
pk = np.abs(mix).max(); mix = mix / pk * 10 ** (-6.2 / 20)
print('LEVELS vo_rms_dB', round(20 * np.log10(arms(vob) + 1e-9), 1), 'final_peak_dB', round(20 * np.log10(np.abs(mix).max()), 1))
pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
import wave
w = wave.open(OUT, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes()); w.close()
print('MIX', OUT, len(C), 'cues')
