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
N = max(len(vo) + SR, int(37.6 * SR))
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
W = lambda *fs: [(f, 'whoosh', -24) for f in fs]
# B1 boy turns his head under the blanket, MAIN leans in, camera pulls up
C += [(4, 'sheets', -25, 0.0, 1.2), (40, 'cloth', -28), (80, 'sheets', -28, 0.3, 1.0)] + W(95)
# B2 couch motor (visible slide f178-292), gantry ring lights up, couch stops
C += [(178, 'servo', -20, 0.0, 1.9), (205, 'hum', -25, 0.0, 1.6), (292, 'click', -22)]
# whip to the monitor wall; scan image appears; the second skeleton lights
C += [(298, 'whoosh2', -21), (318, 'blip', -22), (381, 'beep', -19)]
# B4 abdomen view, MAIN points, 14 cm bar, mass ring, mass lifts out, intestines ring, hand lowers
C += [(506, 'blip', -25), (548, 'cloth', -25), (574, 'blip', -27), (633, 'pop', -24), (642, 'roll', -31, 0.0, 0.8), (693, 'pop', -24), (705, 'cloth', -28)]
# B5 camera arc over the tray ; B6 rings on limbs, hair, nails, spine
C += W(765) + [(887, 'pop', -23), (939, 'pop', -23), (973, 'pop', -23), (1059, 'pop', -22)]
# B7 MAIN turns to the screen, womb graphic, womb ring ; B8 twin ring, trapped ring, nods
C += [(1125, 'cloth', -27), (1131, 'blip', -24), (1297, 'beep', -24), (1344, 'pop', -24), (1398, 'pop', -22), (1440, 'cloth', -29)]
# B9 MAIN turns, palm press on the console (f1588), screen changes to the DNA
C += [(1505, 'cloth', -27), (1572, 'cloth', -26), (1588, 'click', -15), (1592, 'blip', -23)]
# B10 tumour ring ; B11 icon pops, whip to the boy, blanket breathing / head turn
C += [(1767, 'beep', -21), (1878, 'pop', -21), (1926, 'pop', -21), (1967, 'pop', -21), (2024, 'pop', -20), (2040, 'whoosh2', -21),
      (2060, 'sheets', -27, 0.0, 1.0), (2082, 'sheets', -28, 0.4, 0.9), (2150, 'sheets', -30, 0.2, 1.0)]
for c in C: cue(*c)
# no room-tone bed (director rule: no constant hiss)
pk = np.abs(mix).max()
mix *= 0.5 / pk   # peak exactly -6 dBFS (director rule)
mix = mix[:int(37.25 * SR)]   # v202: film 37.17 s incl. the 2 s end card
with wave.open(OUT, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).round().astype(np.int16).tobytes())
print('PEAK_DBFS', round(20*np.log10(np.abs(mix).max()+1e-9),2)); print('MIX', OUT, len(C), 'cues, peak', round(float(pk), 3))
