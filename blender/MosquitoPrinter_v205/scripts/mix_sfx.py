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
def dec_vo(p):          # mono VO -> both channels at the SAME level (ffmpeg's -ac 2 upmix would drop it 3 dB)
    cmd = ['ffmpeg', '-v', 'error', '-i', p, '-af', 'pan=stereo|c0=c0|c1=c0', '-f', 's16le', '-ar', str(SR), '-']
    return np.frombuffer(subprocess.run(cmd, check=True, capture_output=True).stdout, np.int16).reshape(-1, 2).astype(np.float64) / 32768
vo = dec_vo(VO)
N = int(37.1 * SR)          # v205: film is 37.0 s (no end card)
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
SFX_GAIN_DB = -6.0      # v203: 3 dB lower again (director: 4 kHz hot at 0:02, peak over -6)
_OLD_GAIN = -3.0      # v202 (director): SFX 6 dB down RELATIVE TO THE VO vs v201 (v201 lost 3 dB of VO in the mono upmix, now fixed), VO at its delivered level
def cue(frame, name, db, start=0.0, dur=None, pan=0.0):
    x = clip(name, start, dur) * 10 ** ((db + SFX_GAIN_DB) / 20)
    if pan: x = x * np.array([1 - max(0, pan), 1 + min(0, pan)])
    i = int((frame - 1) / 60 * SR)
    j = min(N, i + len(x)); mix[i:j] += x[:j - i]
C = []
W = lambda *fs: [(f, 'whoosh', -21) for f in fs]
# every cue has its source on screen at that frame (client rule): no decorative sounds
C += [(4, 'buzz', -22, 1.0, 0.25), (12, 'buzz', -24, 2.0, 0.2)] + W(41)                                # wings twitch / pull-back
C += [(98, 'glass_clink', -30), (99, 'tick', -30), (118, 'snick', -27)] + W(120)     # v205 cut to MAIN at 120 (was S2b 111); v203: -6 dB (bright clicks at 0:02)                       # tweezers touch the slide, close, lift
C += [(162, 'cloth', -27), (238, 'cloth', -27)] + W(216, 248, 291)                                          # lifts off the eyepieces, points
C += W(341, 445, 497) + [(413, 'whoosh_air', -20, 0.0, 0.55)]            # v205: bore fly-through (shorter), labels gone
C += W(591, 651) + [(655, 'creak_flex', -30, 0.0, 0.6), (690, 'creak_flex', -30, 0.4, 0.5), (703, 'snick', -15)] + W(701) + [(772, 'cloth', -26)]
C += [(845, 'plip', -20), (850, 'flow', -32, 0.0, 1.0), (910, 'tick', -21)] + W(823, 891)                 # resin bead, coat, probe tap
C += W(946) + [(996, 'slide_metal', -28, 0.3), (1026, 'click_seat', -17, 0.0, 0.4)] + W(996, 1011)                     # luer slides, seats
C += [(f, 'rail_click', -24, 0.0, 0.35) for f in (1076, 1090, 1100, 1114, 1122, 1130)] + W(1066)          # printer pieces click in
C += W(1111) + [(1136, 'stepper_whir', -25, 0.0, 1.55), (1144, 'cloth', -27)]                                    # gantry moves, he presents
C += [(1262, 'motor_tick', -22, 0.0, 0.6), (1301, 'flow', -30, 0.0, 0.6)] + W(1231, 1301, 1341)                # plunger pushed, ink runs
C += [(1385, 'glass_scratch', -30, 0.0, 0.95), (1476, 'glass_scratch', -32, 0.0, 1.0)] + W(1381, 1441, 1476, 1541)    # tip on glass
C += [(1591, 'motor_tick', -27, 0.5, 1.1), (1745, 'servo', -26), (1770, 'squish', -24)] + W(1591, 1661, 1700, 1741, 1811)
C += [(1880, 'buzz', -25, 3.0, 0.2), (1885, 'leaf', -30)] + W(1871, 1941)                               # wings twitch, leaf
C += W(1991) + [(2041, 'stepper_whir', -27, 2.0, 0.55), (2104, 'cloth', -27), (2100, 'stepper_whir', -29, 4.0, 1.5)] + W(2041, 2076, 2100)
for c in C: cue(*c)
pk = np.abs(mix).max()
LIM = 10 ** (-6.5 / 20)
if pk > LIM: mix *= LIM / pk     # v203 (director): peak limited to -6 dBFS (-6.5 sample peak leaves AAC headroom)
mix = mix[:int(37.0 * SR)]
with wave.open(OUT, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).round().astype(np.int16).tobytes())
print('MIX', OUT, len(C), 'cues, peak', round(float(pk), 3))
