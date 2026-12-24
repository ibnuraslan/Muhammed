"""ConcreteDrain v201: SFX for every visible action (LESSONS Dec 16), CC0 Freesound clips (sfx/credits.json), under the client's VO.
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
W = lambda *fs: [(f, 'whoosh', -21) for f in fs]
# B1-B3 the pour: barrow creak, concrete slurps and glugs into the box
C += [(4, 'creak', -20, 3.0, 1.4), (14, 'slurp', -14, 0.0, 1.6), (30, 'pour', -19, 2.0, 2.2), (75, 'glug', -14, 0.0, 1.1), (95, 'thud', -26, 0.0, 0.4),
      (110, 'glug', -15, 3.0, 1.1), (140, 'glug', -14, 6.0, 1.2), (170, 'pour', -22, 8.0, 1.5), (180, 'creak', -24, 9.0, 1.0), (215, 'glug', -18, 9.0, 1.2)]
# B4 the dive and the pipe chase
C += W(247, 280) + [(262, 'glug', -14, 1.5, 1.0), (292, 'slurp', -15, 1.0, 1.4), (318, 'slurp', -17, 2.5, 1.2), (342, 'thud', -18, 0.0, 0.6)]
# B5 the trickle and the crumbs, his point; B6 the sinkhole crumble
C += W(393, 442, 502) + [(400, 'trickle', -24, 2.0, 2.2), (442, 'trickle', -19, 5.0, 1.0), (448, 'cloth', -26, 1.0, 0.5), (545, 'sand', -20, 2.0, 1.2), (566, 'pebble', -21, 0.4, 0.8)]
# B7 the plug, whip to his face, thumbs-up
C += W(611, 662) + [(690, 'cloth', -25, 3.0, 0.5)]
# B8-B12 the section: flows, the outfall, the plug, the back-up
C += W(780, 1001, 1112, 1337, 1453) + [(800, 'flowbed', -27, 0.0, 9.0), (1250, 'water_flow', -21, 0.0, 1.5), (1386, 'thud', -16, 1.0, 0.7), (1440, 'gurgle', -20, 3.0, 1.4), (1470, 'gurgle', -22, 6.0, 0.8)]
# B13-B14 rain, his steps back in the water, wading
C += W(1520, 1594, 1669) + [(1520, 'rain', -20, 0.0, 4.9), (1600, 'splash', -21, 1.0, 0.5), (1613, 'splash', -22, 4.0, 0.5), (1626, 'splash', -22, 7.0, 0.5), (1690, 'wade', -22, 0.0, 2.0)]
# B15 the mosquito lands, the swarm, the swats
C += W(1893, 1963) + [(1812, 'buzz', -20, 2.0, 1.4), (1893, 'swarm', -18, 0.0, 2.5), (1960, 'swarm', -21, 3.0, 1.5), (1975, 'cloth', -22, 5.0, 0.4), (1995, 'cloth', -23, 6.0, 0.4), (2015, 'cloth', -23, 7.0, 0.4)]
# B16 the county truck pulls up, door, the notice flutters
C += W(2106, 2168) + [(2048, 'truck', -17, 9.0, 1.3), (2100, 'door', -18, 0.0, 1.0), (2125, 'paper', -24, 1.0, 0.8)]
# B17 the counter ticks (visible), whips
C += W(2265, 2303, 2379, 2411) + [(2267, 'pop', -16, 0.0, 0.4), (2351, 'tick', -12), (2380, 'tick', -12), (2411, 'tick', -12), (2272, 'pop', -22, 1.0, 0.3)]
for c in C: cue(*c)
pk = np.abs(mix).max()
if pk > 0.98: mix *= 0.98 / pk
mix = mix[:len(vo) + SR // 2]
with wave.open(OUT, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).round().astype(np.int16).tobytes())
print('MIX', OUT, len(C), 'cues, peak', round(float(pk), 3))
