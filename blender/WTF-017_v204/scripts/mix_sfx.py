"""(from ESC-001 v201 / WTF-002, WTF-017 cues) SFX for visible actions (CC0 Freesound), mixed under the VO. python3 mix_sfx.py SFX_DIR VO_OR_SILENCE.(mp3|wav) OUT.wav
Cue frames are film frames at 60 fps. Every cue has its source on screen at that moment (client rule)."""
import sys, subprocess, numpy as np, wave
SR = 48000
SFX, VO, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
def dec(p, start=0.0, dur=None):
    cmd = ['ffmpeg', '-v', 'error', '-ss', str(start)] + (['-t', str(dur)] if dur else []) + ['-i', p, '-f', 's16le', '-ac', '2', '-ar', str(SR), '-']
    return np.frombuffer(subprocess.run(cmd, check=True, capture_output=True).stdout, np.int16).reshape(-1, 2).astype(np.float64) / 32768
def norm(x): pk = np.abs(x).max(); return x / pk if pk > 0 else x
vo = dec(VO); N = max(len(vo), int(38.0 * SR)) + SR; mix = np.zeros((N, 2)); mix[:len(vo)] += vo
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
# S1 + loop: the brush strokes on the jar shoulder (bristles in contact, stroke period 30 frames)
C += [(f, 'brush', -25, 0, 0.45) for f in (6, 36, 66, 96, 126, 156, 2118, 2136, 2166, 2196, 2226, 2256)]
# S2: the soil mound around the jar drops away (visible soil moving)
C += [(194, 'soil', -22, 0, 1.6), (214, 'pebble', -27, 0, 1.2)]
# camera whips (fast moves across open space)
C += [(304, 'whoosh', -26), (444, 'whoosh', -26), (978, 'whoosh', -27), (1598, 'whoosh2', -27), (2100, 'whoosh', -26)]
# S4: arm moves, the lid grinds across the rim, lands on the sandbag
C += [(468, 'cloth', -28, 0, 0.6), (482, 'grind', -20, 0, 1.4), (533, 'thump', -19, 0, 0.9), (570, 'cloth', -28, 0, 0.5)]
# S5: pointing arm moves
C += [(842, 'cloth', -29, 0, 0.5), (912, 'cloth', -29, 0, 0.5), (982, 'cloth', -29, 0, 0.5)]
# S6: the ash puff drifting up toward the lens
pass  # v202: no ash puff
# S7-S8: fire crackle on the visible flames (fades with them)
C += [(1232, 'fire', -25, 0, 5.6)]
# S9: soil fill rising, wall courses dropping in, tile rows landing (one cue per row, max 6)
C += [(1606 + 9 * i + 3, 'soil', -25, 0, 0.6) for i in range(4)] + [(f, 'clunk', -24, 0, 0.5) for f in (1654, 1668, 1682)] + [(1653 + 7 * r, 'tile', -27, 0, 0.4) for r in range(6)]
# S11: strata settle (visible layers landing)
C += [(f, 'soil', -25, 0, 0.6) for f in (1860, 1900, 1940)]
for c in C: cue(*c)
# no room-tone bed (director rule: no constant hiss)
pk = np.abs(mix).max()
mix *= 0.47 / pk                     # peak -6.6 dBFS (director rule: peak <= -6 dB)
mix = mix[:int(37.667 * SR)]         # film 35.667 s + 2 s end card (silent)
with wave.open(OUT, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).round().astype(np.int16).tobytes())
print('MIX', OUT, len(C), 'cues, peak', round(float(pk), 3))
