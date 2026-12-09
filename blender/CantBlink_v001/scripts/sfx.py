"""C25 SFX bed, fully synthesised with numpy (our own sounds = CC0, no third-party samples).

python3 sfx.py beats.json out.wav [vo.wav]
Events are placed in film frames relative to the beat table, so a VO retime only needs a new beats.json.
Subtle by design: peaks ~-12 dB under the voice (or -18 dBFS when no VO is given), no music, no constant bed.
"""
import sys, json, wave
import numpy as np

SR = 48000
rng = np.random.default_rng(25)
beats = json.load(open(sys.argv[1]))
B = [b['frame'] for b in beats] if isinstance(beats, list) else beats['beats']
END = (beats['end'] if isinstance(beats, dict) else B[-1] + 420)
b1, b2, b3, b4, b5, b6, b7, b8, b9 = B[:9]
N = int((END + 60) / 60 * SR)
out = np.zeros((N, 2))

def t(n): return np.arange(n) / SR
def env(n, a=0.01, r=0.2):
    e = np.ones(n); na = max(1, int(a * SR)); nr = max(1, min(n - na, int(r * SR)))
    e[:na] = np.linspace(0, 1, na); e[-nr:] *= np.linspace(1, 0, nr) ** 2
    return e
def bandnoise(n, lo, hi):
    x = rng.standard_normal(n); X = np.fft.rfft(x); f = np.fft.rfftfreq(n, 1 / SR)
    X[(f < lo) | (f > hi)] = 0; y = np.fft.irfft(X, n); return y / (np.abs(y).max() + 1e-9)
def sweepnoise(n, f0, f1, q=0.35):
    """noise through a moving band (whoosh): process in blocks"""
    y = np.zeros(n); blk = 2048
    base = rng.standard_normal(n + blk)
    for i in range(0, n, blk):
        k = i / max(1, n - 1); fc = f0 * (f1 / f0) ** k
        seg = base[i:i + blk * 2]; S = np.fft.rfft(seg); f = np.fft.rfftfreq(len(seg), 1 / SR)
        S *= np.exp(-((np.log(f + 1) - np.log(fc)) ** 2) / (2 * q * q))
        y[i:i + blk] = np.fft.irfft(S, len(seg))[:min(blk, n - i)]
    return y / (np.abs(y).max() + 1e-9)
def place(sig, frame, gain=1.0, pan=0.0):
    i = int((frame - 1) / 60 * SR); n = min(len(sig), N - i)
    if n <= 0: return
    l = np.cos((pan + 1) * np.pi / 4); r = np.sin((pan + 1) * np.pi / 4)
    out[i:i + n, 0] += sig[:n] * gain * l * 1.414; out[i:i + n, 1] += sig[:n] * gain * r * 1.414
def tone(freq, dur, a=0.005, r=None, harm=(1.0,), vib=0.0):
    n = int(dur * SR); tt = t(n); y = np.zeros(n)
    for k, h in enumerate(harm): y += h * np.sin(2 * np.pi * freq * (k + 1) * tt + vib * np.sin(2 * np.pi * 5 * tt))
    return y * env(n, a, r if r is not None else dur * 0.8)
def whoosh(dur, f0, f1): n = int(dur * SR); return sweepnoise(n, f0, f1) * np.sin(np.linspace(0, np.pi, n)) ** 1.5
def thud(dur=0.35, f=70):
    n = int(dur * SR); tt = t(n); fr = f * (1 + 1.5 * np.exp(-tt * 30))
    return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-tt * 12) + 0.3 * bandnoise(n, 100, 1500) * np.exp(-tt * 40)

# B1: soft low heartbeat under the opening macro (sad, intimate), lid-strain tremor ticks, cutaway reveal shimmer
for f in range(1, b2 - 30, 62):
    place(thud(0.25, 55), f, 0.35); place(thud(0.22, 50), f + 16, 0.22)
place(whoosh(1.4, 300, 2500) * 0.6 + tone(880, 1.4, 0.4, 1.0, (0.3, 0.15)), b1 + 95, 0.35)
for f in range(b1 + 165, b2, 30):  # empty-slot pulse
    place(tone(196, 0.35, 0.01, 0.3, (1, 0.3)), f, 0.12)
place(whoosh(1.0, 2500, 400), b2 - 12, 0.22)  # cutaway closes
# B2 -> B3: whip up into the light, the OR lamp clunks and hums on
place(whoosh(0.5, 400, 4000), b3 - 22, 0.45)
place(thud(0.3, 90), b3 + 24, 0.45)
hum = tone(100, 3.2, 0.05, 2.0, (0.5, 0.25, 0.12)) + 0.2 * bandnoise(int(3.2 * SR), 2000, 6000) * env(int(3.2 * SR), 0.05, 2.0)
place(hum, b3 + 26, 0.10)
# OR monitor beeps (soft), b3 .. b5
for f in range(b3 + 30, b5 - 20, 52):
    place(tone(1046, 0.09, 0.003, 0.05, (1, 0.2)), f, 0.10, 0.4)
# B4: cutaway opens, the needle threads (fine zip), the sling hooks into the brow muscle (soft click + glow chime)
place(whoosh(1.2, 300, 2400), b4 + 25, 0.3)
n = int(((b5 - 60) - (b4 + 110)) / 60 * SR)
zip_ = bandnoise(n, 3000, 9000) * (0.4 + 0.6 * (np.sin(2 * np.pi * 9 * t(n)) > 0)) * env(n, 0.2, 0.5)
place(zip_, b4 + 110, 0.05)
place(thud(0.12, 400) * 0.6, b5 - 62, 0.22); place(tone(1318, 0.8, 0.005, 0.7, (1, 0.3)), b5 - 62, 0.22)
# B5/B6: brow lift = soft rising tone, relax = falling tone (sling tug)
def glide(f0, f1, dur):
    n = int(dur * SR); fr = np.linspace(f0, f1, n); return np.sin(2 * np.pi * np.cumsum(fr) / SR) * env(n, 0.15, 0.4)
place(whoosh(0.8, 300, 2000), b5 - 5, 0.25)
place(glide(330, 495, 1.2), b5 + 40, 0.12)
place(glide(495, 330, 1.2), b6 + 10, 0.12)
place(glide(330, 495, 0.3), b6 + 130, 0.09); place(glide(495, 330, 0.3), b6 + 164, 0.09)
# B7: three brow-blinks (tiny soft ticks), then the push into the iris
for f in (b7 + 40, b7 + 120, b7 + 190):
    place(tone(660, 0.12, 0.003, 0.1, (1, 0.4)), f + 12, 0.07)
place(whoosh(0.7, 500, 5000), b8 - 40, 0.4)
# B8: school corridor: distant bell, murmur bed (only this beat), a locker door bang, kids' snickers (filtered bursts)
dur8 = (b9 - b8) / 60; n8 = int(dur8 * SR)
mur = bandnoise(n8, 250, 1800) * (0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 0.7 * t(n8)))) * env(n8, 0.4, 0.6)
place(mur, b8, 0.05)
place(tone(1400, 1.6, 0.01, 1.4, (1, 0.5, 0.2), vib=0.4), b8 + 10, 0.05, -0.6)
place(thud(0.35, 120) + 0.4 * bandnoise(int(0.35 * SR), 800, 4000) * np.exp(-t(int(0.35 * SR)) * 25), b8 + 100, 0.25, -0.5)
for k, f in enumerate(range(b8 + 175, b8 + 290, 23)):
    n = int(0.14 * SR); s = bandnoise(n, 900, 3200) * np.exp(-t(n) * 25) * (1 + np.sin(2 * np.pi * 7 * t(n)))
    place(s, f, 0.07, 0.5)
place(whoosh(0.7, 500, 5000), b9 - 40, 0.35)
# B9: night bedroom: notification pops as the hearts appear (soft, varied pitch), a warm swell at the smile
for i in range(26):
    f0 = b9 + 150 + i * 9
    if i % 2: continue
    place(tone([1568, 1760, 2093, 1976][i % 4], 0.18, 0.002, 0.15, (1, 0.3)), f0 + 10, 0.06, 0.6 * ((i % 3) - 1))
place(glide(262, 392, 2.5) * 0.7, b9 + 220, 0.06)

# normalise: SFX peak = voice peak - 12 dB (or -18 dBFS without a VO)
peak = np.abs(out).max() + 1e-9
target = 10 ** (-18 / 20)
if len(sys.argv) > 3:
    w = wave.open(sys.argv[3]); v = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16) / 32768.0
    target = np.abs(v).max() * 10 ** (-12 / 20)
out *= target / peak
w = wave.open(sys.argv[2], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((np.clip(out, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
print('SFX', sys.argv[2], '%.2fs' % (N / SR), 'peak dBFS %.1f' % (20 * np.log10(np.abs(out).max())))
