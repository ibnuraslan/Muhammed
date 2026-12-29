"""(from WTF-002 v202, WTF-013 cues) SFX for visible actions (CC0 Freesound), mixed under the VO. python3 mix_sfx.py SFX_DIR VO_OR_SILENCE.(mp3|wav) OUT.wav
Cue frames are film frames at 60 fps. Every cue has its source on screen at that moment (client rule)."""
import sys, subprocess, numpy as np, wave
SR = 48000
SFX, VO, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
def dec(p, start=0.0, dur=None):
    cmd = ['ffmpeg', '-v', 'error', '-ss', str(start)] + (['-t', str(dur)] if dur else []) + ['-i', p, '-f', 's16le', '-ac', '2', '-ar', str(SR), '-']
    return np.frombuffer(subprocess.run(cmd, check=True, capture_output=True).stdout, np.int16).reshape(-1, 2).astype(np.float64) / 32768
def norm(x): pk = np.abs(x).max(); return x / pk if pk > 0 else x
vo = dec(VO); N = max(len(vo), int(28.5 * SR)) + SR; mix = np.zeros((N, 2)); mix[:len(vo)] += vo
def fade(x, fi=0.004, fo=0.06):
    n = len(x); a = np.ones(n); i = min(n, int(fi * SR)); o = min(n, int(fo * SR))
    if i: a[:i] = np.linspace(0, 1, i)
    if o: a[n - o:] = np.linspace(1, 0, o)
    return x * a[:, None]
CL = {}
def cue(frame, name, db, start=0.0, dur=None):
    k = (name, start, dur)
    if k not in CL: CL[k] = fade(norm(dec(f'{SFX}/{name}.mp3', start, dur)))
    x = CL[k] * 10 ** (db / 20); i = int((frame - 1) / 60 * SR); j = min(N, i + len(x)); mix[i:j] += x[:j - i]
C = []
# caterpillar legs while it crawls (visible), the strand it chews snaps (f193), feeding on the fly
C += [(f, 'tick', -31, 0, 0.6) for f in (8, 58, 108, 205, 245)]
C += [(160, 'chew', -25), (193, 'snap', -19, 0, 0.45), (292, 'nibble', -24), (318, 'chew', -27)]
# spider walks down (S4), camera whip to MAIN, he leans back
C += [(354, 'tick', -27, 0, 0.9), (396, 'tick', -27, 0, 0.9), (453, 'cloth', -27)]   # MAIN jolts back (v204)
# new silk sleeve spun (S5), pick-up bite (f674), the head pressed onto the case (f708)
C += [(522, 'rustle', -31, 0, 1.0), (578, 'rustle', -31, 0.8, 0.9), (672, 'nibble', -27, 0, 0.5), (706, 'stick', -26)]
C += [(816, 'cloth', -30)]   # MAIN leans in to the magnifier (v204)
# spider inspects the case: steps, three taps, steps away
C += [(921, 'chew', -29, 0, 0.5), (920, 'tick', -27, 0, 0.9), (962, 'tick', -27, 0, 0.9)] + [(f, 'tick', -26, 0, 0.18) for f in (995, 1008, 1021)] + [(1038, 'tick', -28, 0, 0.9), (1098, 'cloth', -29), (1168, 'chew', -29, 0, 0.5)]
# the moth flies in and hits the web (bounce), flutters; A crawls over and bites
C += [(1214, 'flutter', -23, 0, 1.0), (1222, 'buzz', -29, 0, 0.8), (1252, 'twang', -21, 0, 0.6), (1260, 'flutter', -30, 0.4, 1.2)]
C += [(1246, 'tick', -30, 0, 0.8), (1303, 'nibble', -25)]
# B crawls in; lunge, scuffle, parts fall, chewing
C += [(1320, 'tick', -29, 0, 0.9), (1382, 'tick', -29, 0, 0.6), (1488, 'nibble', -23), (1492, 'chew', -25), (1515, 'chew', -26), (1531, 'tick', -30, 0, 0.3), (1540, 'nibble', -25)]
# MAIN recoils (grimace), then leans back in to the magnifier (v204)
C += [(1566, 'cloth', -25), (1630, 'cloth', -31)]
for c in C: cue(*c)
# no room-tone bed (director rule: no constant hiss)
pk = np.abs(mix).max()
mix *= 0.45 / pk                     # peak -6.9 dBFS (director rule: peak <= -6 dB)
mix = mix[:int(1700 / 60 * SR)]      # film 28.33 s (one small credit line over the last 2 s)
with wave.open(OUT, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).round().astype(np.int16).tobytes())
print('MIX', OUT, len(C), 'cues, peak', round(float(pk), 3))
