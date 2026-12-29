"""WTF-011 v201 SFX: CC0 clips from the studio sfx_library (sfx_pick.txt), a cue only for an action visible on screen, under the VO.
python3 mix_wtf.py CLIPS_DIR OUT.wav VO.mp3   (cue frames = film frames at 60 fps, built to the VO: no warp)"""
import sys, subprocess, numpy as np
SR = 48000; FEND = 2172   # v205: no end card (client rule)
CL, OUT, VO = sys.argv[1], sys.argv[2], sys.argv[3]
def dec(p, start=0.0, dur=None):
    cmd = ['ffmpeg', '-v', 'error', '-ss', str(start)] + (['-t', str(dur)] if dur else []) + ['-i', p, '-f', 's16le', '-ac', '2', '-ar', str(SR), '-']
    return np.frombuffer(subprocess.run(cmd, check=True, capture_output=True).stdout, np.int16).reshape(-1, 2).astype(np.float64) / 32768
def norm(x):
    pk = np.abs(x).max(); return x / pk if pk > 0 else x
def fade(x, fi=0.004, fo=0.05):
    n = len(x); a = np.ones(n); i = min(n, int(fi * SR)); o = min(n, int(fo * SR))
    if i: a[:i] = np.linspace(0, 1, i)
    if o: a[n - o:] = np.linspace(1, 0, o)
    return x * a[:, None]
N = int(FEND / 60 * SR) + SR; mix = np.zeros((N, 2))
v = dec(VO); mix[:len(v)] += v
def cue(frame, name, db, dur=None):
    x = fade(norm(dec(f'{CL}/{name}.mp3', 0, dur))) * 10 ** (db / 20)
    i = int((frame - 1) / 60 * SR); j = min(N, i + len(x)); mix[i:j] += x[:j - i]
def bed(name, f0, f1, db):
    x = fade(norm(dec(f'{CL}/{name}.mp3', 0, (f1 - f0) / 60 + 0.1)), 0.8, 1.2) * 10 ** (db / 20)
    i = int((f0 - 1) / 60 * SR); j = min(N, i + len(x)); mix[i:j] += x[:j - i]
bed('bed_out', 1, 470, -22)                       # birds in the yard (exterior shots)
bed('bed_in', 430, FEND, -30)                     # house room tone (den + living room)
for k, f in enumerate((60, 80, 98)): cue(f, 'step%d' % (k % 3 + 1), -17)          # MAIN's sneaking steps
cue(58, 'swish1', -18)                            # whip-pan to the house
cue(104, 'door_open', -11, 1.2)                   # he pushes the hatch in
cue(205, 'beep', -16)                             # OLDER's thumb on the phone
cue(344, 'torch', -15)                            # the flashlight beams snap on at the hatch
cue(358, 'thud1', -8); cue(367, 'thud3', -8)      # the hatch shudders
cue(378, 'thud2', -4); cue(380, 'door_open2', -9) # it bursts open
cue(384, 'step2', -18); cue(395, 'step3', -18)    # MAIN turns to the hatch
cue(705, 'step1', -19); cue(722, 'step2', -19)    # turns to the TVs
cue(715, 'swish2', -19)                           # whip to the TV stack
for f in (757, 771, 785): cue(f, 'tvclick', -17)   # v203: the 4 kHz click tamed by 6 dB  # the TVs click on
cue(830, 'codebeep', -16, 0.6); cue(838, 'beep', -16)   # console LEDs
cue(955, 'bulb', -18)                             # the bulbs
cue(1083, 'elec', -15)                            # pulses run along the cable
cue(1232, 'paper', -12)                           # her bill
for k, f in enumerate(range(1336, 1426, 30)): cue(f, 'step%d' % (k % 3 + 1), -15)   # her steps on the boards above him
cue(1651, 'thud2', -5); cue(1653, 'door_open2', -10)   # the hatch bursts again
cue(1656, 'step1', -18); cue(1668, 'step3', -18)   # he spins round
pk = np.abs(mix).max()
mix *= 0.5 / pk          # director rule: true peak <= -6 dBFS
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', str(SR), '-ac', '2', '-i', '-', OUT], input=(mix * 32767).astype(np.int16).tobytes(), check=True)
print('MIX', OUT, round(N / SR, 2), 's')
