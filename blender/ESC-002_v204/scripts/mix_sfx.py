"""SFX for every visible action (LESSONS Dec 16), CC0 Freesound clips, mixed under the client's VO.
python3 mix_sfx.py SFX_DIR VO.mp3 OUT.wav     (cue frames are film frames at 60 fps)"""
import sys, subprocess, numpy as np, wave
SR = 48000
SFX, VO, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
# cue frames are written in the build (plan) timeline; ANCHORS (optional 4th arg) warps them onto the client VO like the picture
import json
AN = [(a, b) for a, b, _ in json.load(open(sys.argv[4]))["anchors"]] if len(sys.argv) > 4 else None
def WF(x):
    if not AN: return x
    if x <= AN[0][0]: return AN[0][1] + (x - AN[0][0])
    for (a0, b0), (a1, b1) in zip(AN, AN[1:]):
        if x <= a1: return b0 + (x - a0) * (b1 - b0) / (a1 - a0)
    return AN[-1][1] + (x - AN[-1][0])
def dec(p, start=0.0, dur=None):
    cmd = ['ffmpeg', '-v', 'error', '-ss', str(start)] + (['-t', str(dur)] if dur else []) + ['-i', p, '-f', 's16le', '-ac', '2', '-ar', str(SR), '-']
    return np.frombuffer(subprocess.run(cmd, check=True, capture_output=True).stdout, np.int16).reshape(-1, 2).astype(np.float64) / 32768
def norm(x):
    pk = np.abs(x).max(); return x / pk if pk > 0 else x
vo = dec(VO)
N = max(len(vo) + SR, int(46.2 * SR))   # at least the film length (2742 f = 45.7 s) + margin
mix = np.zeros((N, 2))
sfxbus = np.zeros((N, 2))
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
    i = int((WF(frame) - 1) / 60 * SR)
    j = min(N, i + len(x)); sfxbus[i:j] += x[:j - i]
def bed(f0, f1, name, db, fi=0.25, fo=0.4):
    """looped bed under a visible source from film frame f0 to f1"""
    f0, f1 = WF(f0), WF(f1)
    x = norm(dec(f'{SFX}/{name}.mp3')); n = int((f1 - f0) / 60 * SR)
    x = np.tile(x, (int(np.ceil(n / len(x))) + 1, 1))[:n] * 10 ** (db / 20)
    a = np.ones(n); i_ = min(n, int(fi * SR)); o_ = min(n, int(fo * SR)); a[:i_] = np.linspace(0, 1, i_); a[n - o_:] = np.linspace(1, 0, o_)
    i = int((f0 - 1) / 60 * SR); j = min(N, i + n); sfxbus[i:j] += (x * a[:, None])[:j - i]
C = []
W = lambda *fs: [(f, 'whoosh', -20) for f in fs]
WB = lambda *fs: [(f, 'whoosh_big', -18) for f in fs]
# S1 the pour: lever clunk, molten pour (bed), bubbles in the pool
C += [(6, 'lever', -14), (150, 'whoosh_low', -20)] + [(f, 'bubble', -24, 0.0, 1.2) for f in (190, 232)] + [(272, 'bubble', -17, 1.0, 2.0)]
bed(1, 330, 'pour', -17); bed(1, 330, 'sizzle', -27)
# S2 the die rollers + capstan run, the hot wire hisses, the 1 cm device appears
bed(330, 640, 'rollers', -23); C += [(400, 'wirehiss', -26, 0.0, 1.5), (470, 'click', -16)]
# S3 rise through the skylight, into orbit; the band winds (whirr)
C += W(555) + WB(612, 641) + [(690, 'shimmer', -22)]; bed(690, 805, 'capstan', -28)
# S4 the band springs into one line; ticks cut it
C += [(806, 'clink', -14), (806, 'whoosh_big', -16)] + W(815, 980) + [(985 + 8 * k, 'tick', -20) for k in range(1, 12)]
# S5 the pieces fall as sparks; into the clouds; the spool lands on the rack
C += W(1090) + [(1100, 'shimmer', -20)] + WB(1165) + W(1200, 1240) + [(1278, 'thud', -12), (1283, 'rattle', -18, 0.0, 0.8)]
# S6 pats on the spool, thumbs-up, knuckle tap
C += [(1328, 'pat', -16), (1342, 'pat', -17), (1356, 'pat', -16), (1384, 'cloth', -24), (1481, 'knock', -14)]
# S7 crane to the stands + town, dive, at the flag, crane to the aerial, the lap, brake, fist pump
C += W(1560, 1600, 1640) + WB(1694) + W(1745, 1812) + [(1985, 'brake', -17), (1992, 'cloth', -24)]
bed(1836, 1990, 'cartmotor', -19)
# S8 whip down; the snip; the piece drops in the tray; sparks rise and click into one chain
C += W(2050, 2190, 2235) + [(2140, 'snip', -12), (2150, 'tink', -15), (2188, 'shimmer', -21)] + [(f, 'tick', -24) for f in range(2280, 2400, 12)]
# S9 orbit: the chain lays along the equator; loop 1 closes, loop 2 closes
C += WB(2431) + [(2650, 'chime', -18), (2758, 'chime', -15)]; bed(2470, 2760, 'capstan', -29)
# S10 dive back; wave; pats; the counter ticks to 359.99 m
C += WB(2800) + W(2840) + [(2930, 'pat', -16), (2944, 'pat', -17), (2990, 'tick', -18)]
# number counters (visible source: the label itself changes)
C += [(f, 'tick', -28) for f in (690, 700, 710, 720, 730, 740, 750, 770, 2510, 2530, 2550, 2570, 2590, 2610, 2653, 2759)]
for c in C: cue(*c)
def rms(x):
    s = x[np.abs(x).max(axis=1) > 1e-4]
    return float(np.sqrt((s ** 2).mean())) if len(s) else 1e-9
vo_r = rms(vo); sfx_r = rms(sfxbus)
g = (vo_r * 10 ** (-6 / 20)) / sfx_r                 # director rule: SFX ~6 dB under the VO
mix[:len(vo)] += vo; mix += sfxbus * g
pk = np.abs(mix).max(); mix *= 10 ** (-6.5 / 20) / pk  # master peak -6.5 dBFS (rule: <= -6 dB)
print('LEVELS vo_rms', round(20 * np.log10(vo_r), 1), 'sfx_rms_after', round(20 * np.log10(sfx_r * g), 1), 'sfx_gain_db', round(20 * np.log10(g), 1))
mix = mix[:int(2742 / 60 * SR) + SR // 10]
with wave.open(OUT, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).round().astype(np.int16).tobytes())
print('MIX', OUT, len(C), 'cues, peak', round(float(pk), 3))
