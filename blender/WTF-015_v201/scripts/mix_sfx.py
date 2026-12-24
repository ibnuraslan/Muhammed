"""WTF-015 mix: VO + SFX for visible actions only (CC0 Freesound clips reused from ESC-003 / WTF-006, plus a synthesised car pass).
python3 mix_sfx.py SFX_DIR VO.mp3 OUT.wav [END_S]. Peak normalised to -7 dBFS (director rule: at most -6 dB)."""
import sys, subprocess, numpy as np, wave
SR = 48000
SFX, VO, OUT = sys.argv[1], sys.argv[2], sys.argv[3]; END = float(sys.argv[4]) if len(sys.argv) > 4 else 46.5
def dec(p, start=0.0, dur=None):
    cmd = ['ffmpeg', '-v', 'error', '-ss', str(start)] + (['-t', str(dur)] if dur else []) + ['-i', p, '-f', 's16le', '-ac', '2', '-ar', str(SR), '-']
    return np.frombuffer(subprocess.run(cmd, check=True, capture_output=True).stdout, np.int16).reshape(-1, 2).astype(np.float64) / 32768
def norm(x):
    pk = np.abs(x).max(); return x / pk if pk > 0 else x
def fade(x, fi=0.005, fo=0.08):
    n = len(x); a = np.ones(n); i = min(n, int(fi * SR)); o = min(n, int(fo * SR))
    if i: a[:i] = np.linspace(0, 1, i)
    if o: a[n - o:] = np.linspace(1, 0, o)
    return x * a[:, None]
N = int(END * SR) + SR // 4
mix = np.zeros((N, 2)); vo = dec(VO); mix[:min(N, len(vo))] += vo[:N]
def put(t, x, db):
    x = x * 10 ** (db / 20); i = int(t * SR); j = min(N, i + len(x))
    if i < N: mix[i:j] += x[:j - i]
def clip(name, start=0.0, dur=None, fi=0.005, fo=0.08): return fade(norm(dec(f'{SFX}/{name}.mp3', start, dur)), fi, fo)
# cloth on visible body moves: her startle, OLDER's point and arm down, MAIN leans back (hologram), MAIN leans in (bedside)
for t in (1.55, 8.25, 9.85, 26.15, 37.15): put(t, clip('cloth'), -25)
# blanket: she stirs as she wakes, lifts her arm to wave
for t in (36.05, 43.30): put(t, clip('cloth2'), -23)
# sea below the balcony (visible): wash bed, faded in/out at the cuts
put(11.70, clip('wash', 2.0, 8.2, 0.4, 0.5), -27)
# camera cuts between sets: soft swish
for t in (6.30, 11.70, 19.90, 21.90, 28.00, 34.90): put(t - 0.18, clip('whoosh'), -24)
# MRI table slides into the bore (29.0-30.4), scanner hum while it scans (30.4-34.9)
put(29.0, clip('roll', 0.3, 1.5, 0.05, 0.3), -25)
hum = clip('hum', 0.2, 2.0, 0.2, 0.2); put(30.4, hum, -31); put(32.2, hum, -31); put(33.9, clip('hum', 0.2, 1.0, 0.2, 0.3), -31)
# car pass (synth): engine harmonics with a falling pitch as it slows to park, tyre noise, short brake squeal-free stop
t = np.arange(int(2.0 * SR)) / SR
spd = np.interp(t, [0, 1.1, 1.7, 2.0], [1.0, 0.75, 0.25, 0.0])
f0 = 38 + 32 * spd; ph = 2 * np.pi * np.cumsum(f0) / SR
eng = sum(np.sin(ph * k) / k for k in (1, 2, 3, 4)) * (0.35 + 0.65 * spd)
rng = np.random.default_rng(3); nz = rng.standard_normal(len(t))
tyre = np.convolve(nz, np.ones(40) / 40, 'same') * spd * 1.2
env = np.interp(t, [0, 0.25, 1.6, 2.0], [0.0, 1.0, 0.8, 0.0])
car = norm((eng * 0.8 + tyre) * env)
pan = np.interp(t, [0, 2.0], [-0.5, 0.2])
put(19.90, fade(np.stack([car * (1 - np.clip(pan, 0, 1)), car * (1 + np.clip(pan, -1, 0))], -1), 0.05, 0.2), -17)
pk = np.abs(mix).max(); target = 10 ** (-7 / 20); mix *= target / pk
with wave.open(OUT, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).round().astype(np.int16).tobytes())
print('MIX', OUT, 'peak -7.0 dBFS (scaled', round(float(target / pk), 3), ')')
