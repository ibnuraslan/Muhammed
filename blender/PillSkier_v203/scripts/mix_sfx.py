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
END_T = 2820 / 60 + 2.1                 # v202: 2.1 s end card after the last film frame
N = max(len(vo), int(END_T * SR)) + SR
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
SFX_BUS_DB = -6.0   # director rule (v202): the whole SFX bus sits 6 dB lower under the VO
def cue(frame, name, db, start=0.0, dur=None, pan=0.0):
    x = clip(name, start, dur) * 10 ** ((db + SFX_BUS_DB) / 20)
    if pan: x = x * np.array([1 - max(0, pan), 1 + min(0, pan)])
    i = int((frame - 1) / 60 * SR)
    j = min(N, i + len(x)); mix[i:j] += x[:j - i]
C = []
CUTS = [160, 211, 279, 368, 466, 699, 750, 866, 909, 987, 1043, 1115, 1201, 1287, 1353, 1485, 1586, 1690, 1812, 1991, 2103, 2157, 2327, 2430, 2517, 2623, 2679, 2718]
# camp: tin lid flicked open, hand taps the tin, boots stamp, crate creak, tablets shift, pinch, tablets settle on the palm
C += [(6, 'tin_lid', -15, 0.0, 1.0), (86, 'cloth', -24), (188, 'pills_rattle', -21, 0.2, 1.2)]
C += [(f, 'stamp', -15, 0.0, 0.6) for f in (286, 300, 314, 328)] + [(350, 'crate', -27, 0.0, 1.2)]
C += [(405, 'pill_click', -21, 0.0, 0.8), (440, 'pill_click', -23, 0.3, 0.8), (530, 'pill_click', -24, 0.6, 0.5), (590, 'pills_rattle', -25, 0.8, 0.8), (620, 'pill_click', -22, 0.2, 0.8)]
C += [(642 + 6 * k, 'tick', -31, 0.0, 0.15) for k in range(10)] + [(642, 'pop', -22)]
C += [(779, 'cloth', -21), (797, 'gulp', -13), (850, 'breath', -26, 1.0, 1.2), (872, 'shimmer', -25, 0.0, 1.4)]
# whips on the camera reframes (visible fast camera moves)
C += [(f - 3, 'whoosh', -21, 0.1, 0.6) for f in CUTS if f not in (2157,)]
# forest: pole plants every stroke, enemy rifle flashes + snow puffs, ghosts dissolving, dashes, counter, rings
C += [(f, 'stamp', -27, 0.0, 0.35) for f in range(909, 1811, 40)] + [(f, 'stamp', -27, 0.0, 0.35) for f in range(1812, 2150, 44)]
C += [(f, 'shot', -21, 0.0, 0.7) for f in (995, 1003, 1010, 1025, 1030)] + [(f, 'thud_snow', -25, 0.0, 0.6) for f in (1000, 1015, 1028)]
C += [(f, 'shimmer', -22, 0.3, 1.6) for f in (1401, 1430, 1460)]
C += [(1502 + 9 * k, 'pop', -31) for k in range(9)]
C += [(1602 + 6 * k, 'tick', -32, 0.0, 0.15) for k in range(15)] + [(1908 + 6 * k, 'tick', -32, 0.0, 0.15) for k in range(13)] + [(1986, 'pop', -18)]
C += [(1236, 'zap' if False else 'shimmer', -27, 0.0, 1.0), (1707, 'pop', -22), (2140, 'pop', -21)]
# field: mine click, blast, falling snow, body lands, tin settles, plane, touchdown, glove grip
C += [(2194, 'click', -14), (2209, 'blast', -7), (2232, 'debris', -21, 0.0, 2.5), (2242, 'thud_snow', -15, 0.0, 0.8), (2335, 'pill_click', -27, 0.0, 0.5)]
C += [(2600, 'plane', -13, 0.0, 9.0), (2724, 'thud_snow', -18, 0.0, 0.8), (2752, 'glove', -17), (2768, 'cloth', -22)]
C += [(2330, 'breath', -27, 0.0, 6.0)]
# skiing glide beds (visible skis on snow)
for f0, f1 in ((909, 2156), (2157, 2200)):
    f = f0
    while f < f1:
        C.append((f, 'ski', -19, 0.0, min(6.0, (f1 - f) / 60))); f += 355
for c in C: cue(*c)
bed = norm(dec(f'{SFX}/wind.mp3')); reps = int(np.ceil(N / len(bed))) + 1; bed = np.tile(bed, (reps, 1))[:N]
mix += fade(bed, 1.0, 1.5) * 10 ** ((-32 + SFX_BUS_DB) / 20)
pk = np.abs(mix).max()
if pk > 0.501: mix *= 0.501 / pk          # master peak <= -6 dBFS (v202 rule)
mix = mix[:max(len(vo) + SR // 2, int(END_T * SR) + SR // 10)]
with wave.open(OUT, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).round().astype(np.int16).tobytes())
print('MIX', OUT, len(C), 'cues, peak', round(float(pk), 3))
