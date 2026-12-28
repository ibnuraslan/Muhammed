"""(from ESC-001 v201, WTF-002 cues) SFX for visible actions (CC0 Freesound), mixed under the VO. python3 mix_sfx.py SFX_DIR VO_OR_SILENCE.(mp3|wav) OUT.wav
Cue frames are film frames at 60 fps. Every cue has its source on screen at that moment (client rule)."""
import sys, subprocess, numpy as np, wave
SR = 48000
SFX, VO, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
def dec(p, start=0.0, dur=None):
    cmd = ['ffmpeg', '-v', 'error', '-ss', str(start)] + (['-t', str(dur)] if dur else []) + ['-i', p, '-f', 's16le', '-ac', '2', '-ar', str(SR), '-']
    return np.frombuffer(subprocess.run(cmd, check=True, capture_output=True).stdout, np.int16).reshape(-1, 2).astype(np.float64) / 32768
def norm(x): pk = np.abs(x).max(); return x / pk if pk > 0 else x
vo = dec(VO); N = max(len(vo), int(45.3 * SR)) + SR; mix = np.zeros((N, 2)); mix[:len(vo)] += vo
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
# earthquake: rumble under the shaking camera + falling pebbles (visible, f14/30/48/60/96 drops land ~30 frames later)
C += [(1, 'rumble', -19, 0, 3.2)] + [(f, 'pebble' if k % 2 == 0 else 'pebble2', -22, 0, 0.8) for k, f in enumerate((44, 60, 78, 90, 126))]
C += [(130, 'cloth', -25, 0, 0.6), (448, 'cloth', -26, 0, 0.5)]                                  # arms drop; he pulls his hand in
SK = [(300, 482), (1120, 1232), (1300, 1502), (1745, 1960)]                                         # roach legs moving on screen
for a, b in SK:
    f = a
    while f < b:
        C.append((f, 'skitter', -27, 0, min(2.5, (b - f) / 60.0))); f += 150
C += [(483, 'whoosh2', -25), (775, 'swish', -23), (1110, 'swish', -23), (1292, 'whoosh', -22), (1745, 'swish', -23), (2212, 'whoosh2', -25)]  # camera moves
C += [(f, 'beep', -31, 0, 0.35) for f in (610, 650, 1240, 1258, 2500)]                                # LED blinks (LED in frame)
C += [(f, 'click', -24, 0, 0.3) for f in (1000, 1030, 1060, 2040, 2095)]                              # thumb on the stick
C += [(1530, 'torch', -21), (1590, 'snap', -19, 0, 0.35), (2010, 'torch', -23), (2040, 'snap', -21, 0, 0.35)]  # injector cock + fire
C += [(f, 'click', -26, 0, 0.25) for f in (1860, 1885, 1905, 1915)]                                   # checkpoint LEDs turn green
C += [(1705, 'cloth', -24, 0, 0.7), (2440, 'cloth', -28, 0, 0.5)]                                      # he relaxes; head turn
for c in C: cue(*c)
# no room-tone bed (director rule: no constant hiss)
pk = np.abs(mix).max()
mix *= 0.42 / pk                     # peak -7.5 dBFS (director rule: peak <= -6 dB)
mix = mix[:int(43.17 * SR)]          # film only (no end card, client Dec 28)
with wave.open(OUT, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).round().astype(np.int16).tobytes())
print('MIX', OUT, len(C), 'cues, peak', round(float(pk), 3))
