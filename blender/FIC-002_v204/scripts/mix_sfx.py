"""FIC-002 v201: SFX for every visible action (CC0 clips from the studio sfx_library, list in sfx_pick.txt), beds per location,
under the client's VO when it exists. python3 mix_sfx.py CLIPS_DIR OUT.wav [VO.mp3]   (cue frames are film frames at 60 fps)"""
import sys, subprocess, numpy as np
SR = 48000
import json, os
_AN = json.load(open(os.environ.get('FM_ANCHORS', '/home/user/work/vo/FIC-002.anchors.json')))
AN = [(a, b) for a, b, _ in _AN['anchors']]; FEND = _AN['end']
def warp(x):
    if x <= AN[0][0]: return AN[0][1] + (x - AN[0][0])
    for (a0, b0), (a1, b1) in zip(AN, AN[1:]):
        if x <= a1: return b0 + (x - a0) * (b1 - b0) / (a1 - a0)
    return AN[-1][1] + (x - AN[-1][0])
CL, OUT = sys.argv[1], sys.argv[2]; VO = sys.argv[3] if len(sys.argv) > 3 else None
def dec(p, start=0.0, dur=None):
    cmd = ['ffmpeg', '-v', 'error', '-ss', str(start)] + (['-t', str(dur)] if dur else []) + ['-i', p, '-f', 's16le', '-ac', '2', '-ar', str(SR), '-']
    return np.frombuffer(subprocess.run(cmd, check=True, capture_output=True).stdout, np.int16).reshape(-1, 2).astype(np.float64) / 32768
def norm(x):
    pk = np.abs(x).max(); return x / pk if pk > 0 else x
N = int(FEND / 60 * SR) + SR
mix = np.zeros((N, 2))          # SFX bus (VO is added at the end)
vo_bus = np.zeros((N, 2))
if VO: v = dec(VO); vo_bus[:len(v)] += v[:N]
def fade(x, fi=0.004, fo=0.05):
    n = len(x); a = np.ones(n); i = min(n, int(fi * SR)); o = min(n, int(fo * SR))
    if i: a[:i] = np.linspace(0, 1, i)
    if o: a[n - o:] = np.linspace(1, 0, o)
    return x * a[:, None]
CLIP = {}
def clip(name, start=0.0, dur=None):
    k = (name, start, dur)
    if k not in CLIP: CLIP[k] = fade(norm(dec(f'{CL}/{name}.mp3', start, dur)))
    return CLIP[k]
def cue(frame, name, db, start=0.0, dur=None, pan=0.0):
    x = clip(name, start, dur) * 10 ** (db / 20)
    if pan: x = x * np.array([1 - max(0, pan), 1 + min(0, pan)])
    i = int((warp(frame) - 1) / 60 * SR); j = min(N, i + len(x)); mix[i:j] += x[:j - i]
def bed(name, f0, f1, db, start=0.0):
    f0, f1 = warp(f0), warp(f1)
    x = dec(f'{CL}/{name}.mp3', start, (f1 - f0) / 60 + 0.1)
    x = fade(norm(x), 1.0, 1.5) * 10 ** (db / 20)
    i = int((f0 - 1) / 60 * SR); j = min(N, i + len(x)); mix[i:j] += x[:j - i]
C = []
# beds: restaurant room (quiet), home room tone, night street (from the car), each only while its set is on screen
bed('bed_rest', 1, 1367, -34)   # director rule: no constant hiss -> room-tone and traffic beds removed; quiet restaurant walla only
# B1 menu: leather creak as the cover lifts, the page falls open
C += [(4, 'leather', -22), (98, 'pageflip', -18, 0.0, 0.6)]
# B2 the chef's steps behind the counter (205-335), the two plates set down (410)
C += [(f, 'step%d' % (1 + k % 3), -24) for k, f in enumerate(range(212, 336, 19))]
C += [(408, 'plates', -16, 0.3, 0.5), (412, 'metal1', -24)]
# B3 cloche lift (755) + set down (830)
C += [(756, 'metal2', -18), (830, 'metal1', -20)]
# B4 cloche lift (988) + set down (1070); B5 counter slap (1180); B6 plate scrape (1248)
C += [(989, 'metal2', -18), (1070, 'metal1', -20), (1180, 'slap', -16), (1248, 'plates2', -20, 0.5, 0.6)]
# B7 orbit whoosh; B8 switch (1460), popper (1494), streamers (1500), cheer (1505), his laugh (1560)
C += [(1330, 'whoosh1', -22), (1460, 'switch', -12), (1494, 'cork', -12), (1500, 'rustle', -22), (1505, 'cheer', -22, 0.0, 2.4), (1560, 'laugh_d2', -24, 0.0, 1.6)]
# B9 her steps (1705-1745), plate down (1770), fork on the plate (1770)
C += [(f, 'step%d' % (1 + k % 3), -26) for k, f in enumerate(range(1706, 1746, 14))]
C += [(1770, 'plates', -16, 0.3, 0.5), (1772, 'forkdish', -22)]
# B10 chair scrape back (1925); B11 fork lift from the plate (2022); B12 their laugh (2154); B13 fork laid (2290)
C += [(1922, 'chair', -18, 0.0, 0.7), (2022, 'forkdish2', -20), (2154, 'laugh_d1', -20, 0.0, 1.2), (2190, 'laugh_d3', -26, 0.0, 0.6), (2290, 'forkdish', -18)]
# B14 fork pickup (2350), fork into icing (2384), chew (2425-2470); B15 exhale (2520)
C += [(2350, 'forkhands', -22, 0.0, 0.5), (2384, 'forkdish2', -24), (2426, 'chew', -26, 0.5, 0.7), (2448, 'chew', -28, 2.0, 0.6), (2520, 'sigh', -22, 0.0, 1.6)]
# B16 whip (2575) + car interior engine bed (2583-2897) + indicator ticks (dash lamp visible) ; B17 brake (2680), wheel taps, the skid (2800), impact (2836)
C += [(2574, 'whoosh2', -18)]
for f in range(2600, 2672, 24): C.append((f, 'blinker', -26))
C += [(2680, 'brake', -26, 0.0, 0.8), (2715, 'slap', -34), (2745, 'slap', -34), (2790, 'skid', -20), (2836, 'crash2', -10), (2836, 'crash1', -12),
      (2838, 'glass2', -14), (2842, 'glass', -18, 0.0, 1.5), (2846, 'airbag', -14)]
# B18 the officer's steps on glass grit (2935-3010), torch click (2960); B19-20 receipt flutter (3150, 3320)
C += [(f, 'step%d' % (1 + k % 3), -24) for k, f in enumerate(range(2935, 3011, 18))]
C += [(2940, 'glass', -34, 4.0, 0.4), (2976, 'glass', -34, 4.6, 0.4), (2960, 'torchclick', -18), (3150, 'paper', -28, 0.0, 0.8), (3320, 'paper', -30, 1.0, 0.8)]
# engine bed inside the car while driving and stopped (stops at the impact)
x = dec(f'{CL}/onroad.mp3', 0.0, (warp(2836) - warp(2583)) / 60); x = fade(norm(x), 0.3, 0.05) * 10 ** (-26 / 20)
i = int((warp(2583) - 1) / 60 * SR); mix[i:i + len(x)] += x[:N - i]
for c in C: cue(*c)
# director rule: SFX ~6 dB under the VO, master peak <= -6 dBFS
vo_pk = np.abs(vo_bus).max() if VO else 1.0
sfx_pk = np.abs(mix).max()
if sfx_pk > 0: mix *= (vo_pk * 0.5) / sfx_pk
mix += vo_bus
pk = np.abs(mix).max(); mix *= 0.5 / pk
print('VO peak', round(float(vo_pk), 3), 'SFX bus scaled to', round(float(vo_pk * 0.5), 3), 'master peak -6 dBFS')
import wave
w = wave.open(OUT, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes()); w.close()
print('MIX', OUT, len(C), 'cues, peak', round(float(pk), 3))
