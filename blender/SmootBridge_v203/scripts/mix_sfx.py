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
N = max(len(vo) + SR, int(47.6 * SR))   # the film runs to f2820 (47.0 s)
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
    x = clip(name, start, dur) * 10 ** ((db + SFX_TRIM) / 20)
    if pan: x = x * np.array([1 - max(0, pan), 1 + min(0, pan)])
    i = int((frame - 1) / 60 * SR)
    j = min(N, i + len(x)); mix[i:j] += x[:j - i]
C = []
SFX_TRIM = -6.0   # director v2: SFX 6 dB down (peak was -4 dB, 4 kHz hot); final limiter to -6 dBFS in finish_audio()
SL, CL, CL2, BF2, BF4, TH = 'punch_pcm-thwack_003', 'cloth_rustle-rustle_002', 'cloth_rustle-rustle_005', 'bodyfall_body-fall_002', 'bodyfall_body-fall_004', 'thud_bfh-hit_001'
WH, WH2, MEGA, STEP, CAR = 'swish_swosh_003', 'swish_swosh_005', 'swish_qubodup-megaswosh_001', 'step_jumping-on-concrete_001', 'car_cars-passages_001'
# S01 palm slap, a car passes behind, camera arc, A's point, B's fist pump
C += [(4, SL, -11), (18, CAR, -24, 0.0, 2.5), (24, WH, -20), (34, CL2, -22), (66, CL, -21), (90, STEP, -26)]
# S02 whip lands, the lime measure line races off, cars
C += [(119, WH, -17), (128, 'designed_riser_002', -24), (135, CAR, -24, 3.0, 2.5), (178, CAR, -26, 6.0, 2.0)]
# S03 tape blade out (ratchet), buckles (clack), "no" palm, toss, the tape lands
C += [(191, WH2, -18), (205, 'tools_workshop-workshop-ratchet_001', -20, 0.0, 1.1), (257, 'pop_blip-select_001', -15), (272, CL, -22),
      (296, WH2, -18), (312, TH, -20)]
# S04 points, palms pat the pavement, car
C += [(314, WH, -18), (328, CL2, -22), (332, CL, -23), (400, CAR, -25, 1.0, 2.0), (428, SL, -20)]
# S05 knees, palms, chest settles on the pavement
C += [(435, WH2, -19), (480, BF4, -18), (490, SL, -21), (512, BF2, -17), (535, CAR, -25, 4.0, 2.0)]
# S06 chalk line (A), chalk tap
C += [(556, WH, -19), (582, 'writing_chalk-on-bitumen_001', -14, 0.0, 0.75), (628, 'clock_audio-tick_001', -18)]
# S07 push-up, stand, three steps, heels on the line (ring)
C += [(684, WH, -19), (690, CL, -21), (727, CL2, -22), (752, STEP, -19), (768, STEP, -19), (786, STEP, -18)]
# S08 knees, chest settles, the second chalk line
C += [(816, WH, -18), (826, BF4, -18), (848, BF2, -17), (860, 'writing_chalk-on-bitumen_001', -15, 0.2, 0.55)]
# S09 speed ramp: flops land, whips to his face and back, cars
C += [(898, WH, -17), (920, CAR, -25, 2.0, 1.8), (937, WH, -17), (944, BF2, -18), (959, WH, -17), (970, BF2, -19), (988, BF2, -20), (985, CAR, -25, 5.0, 1.5)]
# far end: crane lands; counter ear ring
C += [(1000, MEGA, -16), (1040, 'pop_blip-ui_001', -20)]
# S10 whip to the can, brush dip, paint strokes; S11 whip, stand, dust palms
C += [(1097, WH, -17), (1110, 'metal_tin-can_001', -17), (1136, 'movement_brush-on-concrete_001', -16, 1.0, 1.6), (1181, 'movement_brush-on-concrete_001', -17, 4.0, 0.8),
      (1256, MEGA, -17), (1330, CL, -21), (1349, CL2, -22), (1366, 'cheer_hand-clap_001', -17), (1369, 'cheer_hand-clap_001', -19)]
# S12 laugh (cars behind); S13 repaints year by year
C += [(1371, WH, -18), (1480, CAR, -25, 7.0, 2.0)] + [(f, 'movement_brush-on-concrete_001', -18, 2.0 + i, 0.55) for i, f in enumerate((1545, 1582, 1618, 1652))]
# S14 phone on the railing, whip to his face; S15 taps and the UI responds
C += [(1702, WH2, -19), (1802, WH, -18), (1857, WH2, -19), (1870, 'clock_audio-tick_001', -13), (1874, 'paper_text-scroll_001', -18),
      (1906, 'pop_blip-ui_001', -14), (1956, 'clock_audio-tick_001', -14), (1972, WH, -19)]
# S16 push into the map, tiny smoots flop down, pull back out
C += [(2014, MEGA, -16)] + [(2064 + 15 * i, 'pop_blip-select_001', -27) for i in range(9)] + [(2197, MEGA, -17)]
# S17 tilt to the tower, whip down, he steps aside, copies land
C += [(2253, WH, -18), (2287, WH, -17), (2345, STEP, -20), (2360, STEP, -21), (2357, BF4, -19), (2372, BF4, -19), (2387, BF4, -19)]
# S18 the rise and the copies stacking; S19 the leg lands, whip down, knee, palm slap
C += [(2400, 'designed_riser_002', -16)] + [(f, BF4, -31) for f in range(2410, 2520, 9)]
C += [(2562, WH2, -18), (2565, TH, -15), (2727, MEGA, -16), (2786, BF4, -19), (2797, SL, -11)]
C = [c for c in C if not (c[1] in (WH, WH2) and c[0] in (435, 1702, 1802, 1972, 2253))]   # director v2: those whips are hard cuts now
for c in C: cue(*c)
bed = norm(dec(f'{SFX}/traffic_street-and-roads_001.mp3')); reps = int(np.ceil(N / len(bed))) + 1; bed = np.tile(bed, (reps, 1))[:N]
env = np.ones(N)
def duck(f0, f1, g):
    i0, i1 = int((f0 - 1) / 60 * SR), int((f1 - 1) / 60 * SR); r = int(0.3 * SR)
    env[i0:i1] = np.minimum(env[i0:i1], g)
    env[max(0, i0 - r):i0] = np.minimum(env[max(0, i0 - r):i0], np.linspace(1, g, len(env[max(0, i0 - r):i0])))
    env[i1:i1 + r] = np.minimum(env[i1:i1 + r], np.linspace(g, 1, len(env[i1:i1 + r])))
duck(2017, 2199, 0.15); duck(2403, 2729, 0.35)
mix += fade(bed, 1.0, 1.5) * env[:, None] * 10 ** ((-30 + SFX_TRIM) / 20)
pk = np.abs(mix).max()
if pk > 0.98: mix *= 0.98 / pk
mix = mix[:max(len(vo) + SR // 2, int(47.05 * SR))]
with wave.open(OUT, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).round().astype(np.int16).tobytes())
print('MIX', OUT, len(C), 'cues, peak', round(float(pk), 3))
