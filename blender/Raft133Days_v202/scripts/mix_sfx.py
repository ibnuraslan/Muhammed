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
SW, SW2, SPL, SPA, SPH = 'swish_swosh_001', 'swish_qubodup-megaswosh_001', 'splash_big_001', 'splash_arm_001', 'splash_armhit_001'
KN1, KN2, TH1, TH2 = 'kitchen_knife_001', 'kitchen_knife_002', 'thud_hits-hit-mp_003', 'thud_hits-hit-mp_005'
ROPE1, ROPE2, CLOTH, WING1, WING2 = 'rope_clip_005', 'rope_clip_006', 'cloth_rustle-rustle_009', 'wings_flight-bird_001', 'wings_flight-bird_003'
# S01-S05 the spring drawn out of the torch (metal scrape), pops free, the bend, the hook presented, the torch set down
C += [(2, 'accent_squeakyclick_001', -20), (20, 'accent_squeakyclick_001', -22), (47, 'spring', -18, 0.0, 0.7), (86, SW, -19), (127, SW, -20),
      (150, 'accent_squeakyclick_001', -21), (170, 'clunk', -27), (190, 'clunk', -28), (222, 'clunk', -24)]
# S06-S12 cast, plop, the bite, the yank, the bait drop, the strike, the haul, the landing + flop
C += [(236, SW, -20), (250, SW2, -19), (268, SPA, -20), (296, SPA, -24), (309, SPH, -16), (340, 'flop', -22, 0.0, 1.0),
      (442, SPA, -21), (492, SPL, -16), (510, SPL, -15), (518, ROPE1, -20), (530, 'flop', -16, 0.0, 1.6), (530, TH1, -19)]
# S13-S17 three knife strokes, strips slap on the plank, whip, the drape on the line, the time-lapse whooshes, creak
C += [(545, KN1, -16), (562, KN2, -16), (577, KN1, -16), (558, TH2, -27), (590, TH2, -27), (643, SW, -20), (660, ROPE2, -22),
      (670, SW, -24), (682, SW, -24), (694, SW, -24), (705, SW, -21), (751, 'creak', -27, 0.0, 1.5)]
# S18-S21 the gull glides in (wings + one call when in frame), lands, the grab (wings flap), held
C += [(814, WING1, -18), (840, 'gullcall', -20), (856, WING2, -20), (880, CLOTH, -24), (905, SW, -20), (912, WING2, -15), (916, CLOTH, -20), (940, CLOTH, -26)]
# S22-S28 bait drop, the fin, the strike, the haul (rope + thrash), the slide, thrash, snap, he falls back
C += [(980, SW, -20), (1010, SPA, -21), (1060, SPA, -26), (1078, 'bigsplash', -14), (1112, SPL, -18), (1120, ROPE1, -20), (1138, SPL, -19),
      (1150, ROPE2, -21), (1160, SPL, -18), (1186, 'bigsplash', -16), (1200, TH1, -17), (1222, 'flop', -17, 0.0, 1.0), (1232, 'snap', -16, 0.0, 0.6),
      (1244, 'flop', -19, 1.0, 1.0), (1250, TH2, -15)]
# S29-S32 grabbing the tin, slosh, overhead swing, two blows (thud + clunk + spray), chewing
C += [(1332, 'metal_tin-can_001', -18), (1362, SW2, -18), (1385, 'metal_tin-can_001', -24), (1400, SW2, -16), (1405, TH1, -12), (1405, 'clunk', -18),
      (1405, SPA, -22), (1425, SW2, -16), (1430, TH1, -12), (1430, 'clunk', -18), (1430, SPA, -22), (1460, 'chew', -22, 0.3, 2.5)]
# S33-S38 flashback: the whip to the past, the wake hiss, the explosion + splash, the ship going down, raft creak
C += [(1565, SPA, -24), (1599, 'explosion_far-away_001', -9), (1600, 'bigsplash', -13), (1646, SW, -20), (1665, 'bigsplash', -20),
      (1720, 'creak', -24, 0.0, 1.8), (1753, SW, -22)]
# S39-S43 the chain (rope), the time-lapse whooshes, the counter lock (no sting: the tick is the GN digits, silent)
C += [(1914, ROPE2, -26), (1990, ROPE1, -27)] + [(f, SW, -25) for f in range(2025, 2079, 13)] + [(2078, SW, -20)]
# S44-S47 the boat engine once the bow is in frame, the whip, the grab, the rope tightening, raft creak
# v202 S44-S47: the boat's engine while it comes in, the fisherman's underarm throw, the ring hits the water, the grab (small
# splash), the rope going taut, each pull on the rope, the raft creaking as it is drawn in
C += [(2134, 'engine_steamboat_001', -20, 0.0, 4.4), (2228, SW, -21), (2268, SPA, -17), (2284, SPH, -22), (2288, ROPE2, -18),
      (2290, ROPE1, -22), (2302, ROPE1, -22), (2314, ROPE1, -23), (2326, ROPE1, -24), (2300, 'creak', -24, 0.0, 1.6)]
for c in C: cue(*c)
# v202 (MASTER_CHECKLIST audio): no looping sea bed, peak at most -6 dBFS
pk = np.abs(mix).max()
if pk > 0.5: mix *= 0.5 / pk
mix = mix[:len(vo) + SR // 2]
with wave.open(OUT, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).round().astype(np.int16).tobytes())
print('MIX', OUT, len(C), 'cues, peak', round(float(pk), 3))
