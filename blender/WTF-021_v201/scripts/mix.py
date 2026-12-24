"""python3 mix.py SFX_DIR VO.mp3 OUT.wav [STEM.wav]
VO + CC0 SFX for visible on-screen sources only (typing, one key press, the rail motor, the carriage stop, cloth on two big
gestures). No hum (40 kHz is inaudible), no camera whooshes. Master scaled so the sample peak is -7.0 dBFS (client: <= -6 dB)."""
import sys, subprocess, numpy as np, wave
SR = 48000
SFX, VO, OUT = sys.argv[1:4]; STEM = sys.argv[4] if len(sys.argv) > 4 else None
FEND = 2070
def dec(p, start=0.0, dur=None):
    cmd = ['ffmpeg', '-v', 'error', '-ss', str(start)] + (['-t', str(dur)] if dur else []) + ['-i', p, '-f', 's16le', '-ac', '2', '-ar', str(SR), '-']
    return np.frombuffer(subprocess.run(cmd, check=True, capture_output=True).stdout, np.int16).reshape(-1, 2).astype(np.float64) / 32768
def fade(x, fi=0.006, fo=0.08):
    n = len(x); a = np.ones(n); i = min(n, int(fi * SR)); o = min(n, int(fo * SR))
    if i: a[:i] = np.linspace(0, 1, i)
    if o: a[n - o:] = np.linspace(1, 0, o)
    return x * a[:, None]
N = int(FEND / 60 * SR) + SR
vo = dec(VO); mix = np.zeros((N, 2)); sfx = np.zeros((N, 2))
mix[:len(vo)] += vo
def cue(t, name, db, start=0.0, dur=None):
    x = dec(f'{SFX}/{name}.mp3', start, dur); pk = np.abs(x).max(); x = fade(x / pk if pk else x) * 10 ** (db / 20)
    i = int(t * SR); j = min(N, i + len(x)); sfx[i:j] += x[:j - i]
cue(3.35, 'typing', -26, 1.0, 1.85)          # typing 3.35-5.15 (lid towards camera, hands visible)
cue(16.75, 'typing', -27, 4.0, 2.7)          # typing 16.75-19.45 (logo shot)
cue(23.88, 'key', -22)                       # the key press that starts the rail
cue(24.1, 'actuator', -25, 0.6, 1.85)        # the rail motor carries the block in
cue(25.88, 'clunk', -21)                     # carriage stops
cue(5.45, 'cloth', -30, 0.0, 0.7)            # palms-up shrug
cue(30.9, 'cloth', -30, 0.9, 0.9)            # fist pump
out = mix + sfx
pk = np.abs(out).max(); g = 10 ** (-7.0 / 20) / pk; out *= g
print(f'peak before {20*np.log10(pk):.1f} dBFS, gain {20*np.log10(g):.1f} dB -> -7.0 dBFS')
def wr(p, x):
    w = wave.open(p, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
wr(OUT, out)
if STEM: wr(STEM, sfx * g)
