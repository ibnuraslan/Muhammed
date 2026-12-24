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
SFX_TRIM = -3.0                     # v202: SFX 3 dB down (director), final mix limited to -6 dBFS below
def clip(name, start=0.0, dur=None):
    k = (name, start, dur)
    if k not in CLIP: CLIP[k] = fade(norm(dec(f'{SFX}/{name}.mp3', start, dur)))
    return CLIP[k]
def cue(frame, name, db, start=0.0, dur=None, pan=0.0):
    x = clip(name, start, dur) * 10 ** ((db + SFX_TRIM) / 20)
    if pan: x = x * np.array([1 - max(0, pan), 1 + min(0, pan)])
    i = int((frame - 1) / 60 * SR)
    j = min(N, i + len(x)); mix[i:j] += x[:j - i]
C = []
# S1 taxi idle under the bribe, the note slides out, the palm rises, camera whoosh
C += [(1, 'idle', -27, 0.0, 4.8), (289, 'idle', -27, 4.8, 4.8)]
C += [(2, 'paper', -22, 0.0, 0.9), (30, 'cloth', -25), (61, 'whoosh', -20)]
# S2 the fist closes on the note, whoosh up to his face, the note into the pocket
C += [(140, 'crinkle', -15), (158, 'whoosh', -20), (206, 'cloth', -22), (228, 'crinkle', -20)]
# S3 handbrake off + pull away, whoosh across the street
C += [(282, 'pulloff', -20, 0.0, 2.6), (299, 'whoosh', -19)]
# S4 notes fanned, crane, pins pop over the city, whoosh to the mayor, hands on the parapet, pad macro, jacket rustle
C += [(392, 'paper', -24, 0.0, 0.8), (440, 'whoosh', -20)] + [(445 + k * 4, 'pop', -22) for k in range(14)]
C += [(506, 'whoosh', -19), (512, 'tap', -24), (552, 'whoosh', -20), (609, 'whoosh', -20), (650, 'cloth', -22)]
# S5 the point, whoosh to the cop, cap flap and fling, caps rain (patter + landings), counter ticks, whoosh down to MAIN
C += [(716, 'cloth', -23), (729, 'whoosh', -19), (765, 'capflap', -18), (786, 'whoosh', -18), (791, 'whoosh', -21)]
C += [(f, 'tick', -30) for f in range(768, 831, 5)]
C += [(830, 'patter', -21), (850, 'patter', -23), (875, 'patter', -24), (900, 'patter', -25)]
C += [(f, 'thump', -30) for f in (836, 845, 853, 861, 868, 884, 897, 909)] + [(871, 'whoosh', -20)]
# S6 hand on the parapet, whoosh down to the invisible box
C += [(930, 'tap', -24), (969, 'whoosh', -22), (1021, 'whoosh', -19), (1040, 'cloth', -27), (1070, 'cloth', -27)]
# S7 the point, run steps, landing thump, caps scattered, ta-da
C += [(1093, 'whoosh', -21), (1117, 'whoosh', -19), (1118, 'stomp', -22), (1124, 'stomp', -22), (1158, 'thump', -13), (1160, 'patter', -24), (1166, 'cloth', -22)]
# S8 pad + red X stroke, whoosh, bow rustle, taxi brakes, the light clicks, idle
C += [(1225, 'cardslide', -24), (1234, 'cardslide', -25), (1247, 'whoosh', -20), (1266, 'cloth', -23), (1317, 'whoosh', -20)]
C += [(1322, 'skid', -15), (1340, 'click', -20), (1352, 'idle', -27, 0.0, 3.6)]
# S9 horn slaps, whoosh, whoosh, tiptoe + her steps
C += [(f + 1, 'horn', -17) for f in (1390, 1404, 1418, 1432)] + [(1446, 'whoosh', -19), (1501, 'whoosh', -19)]
C += [(1505, 'tiptoe', -22, 0.0, 2.6), (1505, 'steps', -26, 0.0, 2.6)]
# S10 the beetle brakes, her steps, whoosh to MAIN, glove clap of the knuckles
C += [(1570, 'skid', -16), (1566, 'steps', -27, 0.0, 1.0), (1624, 'whoosh', -19), (1672, 'clap', -26)]
# S11 stomping strut, her steps, whoosh, laughter from the bystanders, door slap
C += [(f, 'stomp', -21) for f in (1698, 1730, 1762)] + [(1688, 'steps', -27, 0.0, 1.9), (1753, 'whoosh', -21), (1803, 'whoosh', -19), (1855, 'whoosh', -22)]
C += [(1897, 'whoosh', -21), (1910, 'laugh', -25), (1945, 'laugh', -27), (1926, 'slap', -21), (1925, 'steps', -27, 0.0, 1.5)]
# S12 whoosh, card slides out of the crate, line rustle, taxi roars in, cards snap up, braking, whooshes
C += [(2066, 'whoosh', -21), (2084, 'cardslide', -17), (2131, 'whoosh', -21), (2199, 'whoosh', -20), (2205, 'roar', -12)]
C += [(2259, 'whoosh', -20), (2299, 'cloth', -19), (2301, 'cloth', -21), (2303, 'cloth', -21), (2329, 'whoosh', -20), (2335, 'skid', -21)]
# S13 the light clicks, bars rise (grind), the last bar sinks (hum), readout ticks, bow rustle, whooshes
C += [(2420, 'click', -21), (2481, 'whoosh', -20), (2478, 'grind', -16), (2490, 'grind', -19), (2548, 'whoosh', -20), (2562, 'hum', -18), (2590, 'hum', -20)]
C += [(f, 'tick', -26) for f in range(2600, 2620, 4)] + [(2641, 'whoosh', -20), (2650, 'cloth', -22)]
for c in C: cue(*c)
bed = norm(dec(f'{SFX}/steps.mp3')); reps = int(np.ceil(N / len(bed))) + 1; bed = np.tile(bed, (reps, 1))[:N]
mix += fade(bed, 1.0, 1.5) * 10 ** ((-34 + SFX_TRIM) / 20)
pk = np.abs(mix).max()
# v202 limiter: ceiling -6.5 dBFS (headroom so the AAC encode stays under -6 dB): look-ahead gain envelope + release
CEIL = 10 ** (-6.5 / 20)
need = np.minimum(1.0, CEIL / np.maximum(np.abs(mix).max(axis=1), 1e-9))
la = int(0.005 * SR); rel = int(0.08 * SR)
from numpy.lib.stride_tricks import sliding_window_view as _sw
g = np.pad(need, (0, la), constant_values=1.0); g = _sw(g, la + 1).min(axis=1)[:len(need)]
out = np.empty_like(g); cur = 1.0; a_rel = 1.0 / rel
for i_ in range(len(g)):
    cur = g[i_] if g[i_] < cur else min(g[i_], cur + a_rel); out[i_] = cur
mix *= out[:, None]
mix = np.clip(mix, -CEIL, CEIL)
mix = mix[:len(vo) + SR // 2]
with wave.open(OUT, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).round().astype(np.int16).tobytes())
print('MIX', OUT, len(C), 'cues, peak', round(float(pk), 3))
