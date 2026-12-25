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
SFX_GAIN = 5.0     # director rule: SFX ~6 dB under the VO (they measured 11 dB under)
def cue(frame, name, db, start=0.0, dur=None, pan=0.0):
    x = clip(name, start, dur) * 10 ** ((db + SFX_GAIN) / 20)
    if pan: x = x * np.array([1 - max(0, pan), 1 + min(0, pan)])
    i = int((frame - 1) / 60 * SR)
    j = min(N, i + len(x)); mix[i:j] += x[:j - i]
C = []
W = lambda *fs: [(f, 'whoosh' if k % 2 == 0 else 'whoosh2', -21) for k, f in enumerate(fs)]
# whips at every framing join (low, under the VO)
import json
JOINS = json.load(open(sys.argv[4])) if len(sys.argv) > 4 else []
C += [(j - 3, 'whoosh' if k % 2 else 'whoosh2', -27) for k, j in enumerate(JOINS[:-1])]
# S1 booth: a flash pop + recharge for each visible flash, shutter clicks, stool creak, cloth
FL = [4, 18, 32, 44, 52, 60, 70, 88, 96, 104, 112, 124, 140, 152, 164, 180, 192, 200, 214, 228, 236, 244, 250, 262, 276, 290, 304]
C += [(f, 'flash_pop', -17 if k % 3 == 0 else -21, 0.0, 0.6) for k, f in enumerate(FL)] + [(f + 1, 'shutter', -24) for f in FL[::2]]
C += [(f + 8, 'flash_whine', -34) for f in FL[::4]] + [(140, 'stool_creak', -22), (230, 'cloth', -26), (60, 'shimmer', -30), (180, 'shimmer', -31)]
# S2 deal: chair, tablet turn, UI pops, "+$" pops, counter ticks, fingertip taps, click
C += [(340, 'chair_roll', -24), (365, 'cloth', -27), (430, 'ui_pop', -20), (455, 'ui_pop', -21), (525, 'ui_pop', -17), (550, 'ui_pop', -17), (575, 'ui_pop', -17)]
C += [(f, 'ui_tick', -26) for f in range(565, 600, 5)] + [(f, 'tap_glass', -22) for f in range(611, 661, 7)] + [(676, 'button_click', -20)]
# S3-S7 street: bed, steps, car pass, point cloth, game blips, palm on glass, cup clink, chime, counter, pivot, thief
C += [(704, 'footsteps_street', -21, 0.0, 1.2), (850, 'car_pass', -17), (828, 'cloth', -25), (890, 'game_blips', -27), (950, 'game_blips', -29), (985, 'tap_glass', -16),
      (1030, 'cup_clink', -20), (1095, 'phone_chime', -18), (1125, 'cloth', -25), (1230, 'cloth', -25), (1306, 'cloth', -22), (1350, 'footsteps_street', -24, 0.0, 0.5),
      (1395, 'footsteps_street', -21, 0.0, 1.4), (1430, 'footsteps_street', -23, 1.0, 0.9), (1490, 'cloth', -24), (1595, 'cloth', -22), (1606, 'footsteps_street', -23, 0.0, 0.4)]
C += [(f, 'ui_tick', -25) for f in range(1255, 1300, 5)]
# S8-S10 apartment, bank, rally
C += [(1680, 'typing', -21), (1720, 'trackpad_click', -20), (1770, 'ui_pop', -23), (1870, 'cash_thump', -24), (1880, 'cash_thump', -24), (1890, 'cash_thump', -25), (1900, 'zipper', -24),
      (1912, 'ui_tick', -18), (1958, 'whoosh', -19), (1965, 'crowd_murmur', -21), (2060, 'cloth', -22), (2065, 'ui_tick', -18), (2105, 'ui_pop', -21),
      (2250, 'trackpad_click', -18), (2454, 'palm_slap', -16), (2490, 'laptop_close', -14)]
# S11-S13 office: door push, steps, palm slap, desk rattle, tablet slide, taps + ticks, grab, rattle, chest pat, button, lock beep
C += [(2518, 'door_push', -19, 0.0, 1.2), (2546, 'footsteps_office', -19), (2590, 'footsteps_office', -21, 1.0, 1.4), (2638, 'palm_slap', -12), (2642, 'desk_rattle', -24),
      (2755, 'cloth', -25), (2840, 'ui_pop', -21)]
C += [(f - 2, 'tap_glass', -18) for f in (3014, 3060, 3112, 3202)] + [(f, 'success_tone', -22) for f in (3014, 3060, 3112, 3202)]
C += [(3264, 'cloth', -20), (3300, 'desk_rattle', -26), (3440, 'chest_pat', -24), (3505, 'button_click', -18), (3525, 'beep_lock', -19)]
# S14-S16 guards, scanner, pad, POV cascade
C += [(3535, 'door_glass_slide', -18), (3571, 'shoes_dress', -18), (3600, 'shoes_dress', -20, 1.0, 1.5), (3690, 'power_up', -18), (3710, 'scanner_sweep', -17), (3740, 'scanner_sweep', -19),
      (3800, 'error_buzz', -14), (3880, 'cloth', -25), (3910, 'footsteps_office', -21, 0.0, 1.2), (3950, 'tap_glass', -16), (4000, 'scanner_sweep', -22), (4045, 'error_buzz', -14),
      (4125, 'cloth', -24), (4182, 'cloth', -24), (4205, 'ui_tick', -22), (4236, 'tap_glass', -16), (4295, 'error_buzz', -18), (4335, 'cloth', -25), (4410, 'beep_lock', -18),
      (4440, 'error_buzz', -16), (4545, 'page_flip', -18), (4570, 'page_flip', -19), (4635, 'elevator_ding', -14)]
# S17-S21 elevator, double, verdicts, drag, signature, booth loop
C += [(4706, 'elevator_door', -17), (4755, 'shoes_dress', -18), (4800, 'shoes_dress', -19, 1.5, 1.5), (4830, 'cloth', -24), (4955, 'shimmer', -27), (4960, 'shoes_dress', -22, 0.0, 1.0),
      (5000, 'tap_glass', -16), (5004, 'success_tone', -16), (5096, 'ui_pop', -19), (5140, 'power_up', -20), (5180, 'scanner_sweep', -18), (5262, 'success_tone', -13),
      (5320, 'cloth', -21), (5350, 'footsteps_office', -21), (5420, 'footsteps_office', -21, 1.0, 1.5), (5440, 'cloth', -22), (5500, 'footsteps_office', -22, 0.5, 1.5),
      (5590, 'door_glass_slide', -18), (5600, 'shimmer', -26), (5730, 'chair_roll', -23), (5760, 'cloth', -24), (5780, 'cloth', -26)]
C += [(f, 'tap_glass', -23) for f in range(5836, 5925, 8)] + [(5930, 'button_click', -20), (5970, 'ui_pop', -19), (6040, 'stool_creak', -22), (6035, 'shimmer', -24)]
C += [(f, 'flash_pop', -18) for f in (6080, 6092, 6104, 6111)]
for c in C: cue(*c)
# no office room tone: a constant bed under 60 s of office reads as hiss (director rule)
for bedname, ranges in (('street_bed', ((704, 1630, -27 + SFX_GAIN),)), ('crowd_murmur', ((1956, 2090, -25 + SFX_GAIN),))):
    bed = norm(dec(f'{SFX}/{bedname}.mp3')); reps = int(np.ceil(N / len(bed))) + 1; bed = np.tile(bed, (reps, 1))[:N]
    env = np.zeros(N)
    for (fa, fb, db) in ranges:
        i0 = int((fa - 1) / 60 * SR); i1 = min(N, int((fb - 1) / 60 * SR)); r_ = int(0.25 * SR)
        seg = np.ones(i1 - i0) * 10 ** (db / 20); seg[:r_] *= np.linspace(0, 1, r_); seg[-r_:] *= np.linspace(1, 0, r_); env[i0:i1] = np.maximum(env[i0:i1], seg)
    mix += bed * env[:, None]
pk = np.abs(mix).max()
mix *= 10 ** (-6.5 / 20) / pk      # director rule: peak <= -6 dBFS
mix = mix[:len(vo) + SR // 2]
with wave.open(OUT, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).round().astype(np.int16).tobytes())
print('MIX', OUT, len(C), 'cues, peak', round(float(pk), 3))
