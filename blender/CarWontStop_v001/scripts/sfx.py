"""CarWontStop v001: the SFX bed, fully synthesised here (no third-party samples), aligned to frame 1.
python3 sfx.py <vo.mp3> <out_sfx.wav> <out_mix_preview.wav>
Layers: engine roar (rising harmonics + rumble), tyre/road hiss, wind, sparks crackle (exterior), passing-car whooshes,
brake-pedal clunks (B3/B5), a faint phone ringback then line noise (B4/B8, the 911 call), camera whooshes on the
windshield / window passes and the B6/B7 speed ramps, a final rising rush that stops dead at the cut to black.
Interior beats are low-passed (heard through the car body). SFX peaks sit ~12 dB under the voice and duck under speech."""
import sys, os, json, subprocess, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, "timing.py")).read())
VO, OUT, MIX = sys.argv[1], sys.argv[2], sys.argv[3]
SR = 48000
N = int(FRAME_END / 60.0 * SR)
t = np.arange(N) / SR
rng = np.random.default_rng(11)
def fr(f): return (f - 1) / 60.0
def env(points):
    """piecewise-linear envelope from (seconds, value) points"""
    xs, ys = zip(*points); return np.interp(t, xs, ys)
def lowpass(x, fc):
    a = math.exp(-2 * math.pi * fc / SR); y = np.empty_like(x); acc = 0.0
    # vectorised one-pole via lfilter-free recursion in chunks
    from itertools import accumulate
    y = np.zeros_like(x); s = 0.0
    for i in range(0, len(x), 4096):
        seg = x[i:i + 4096]; out = np.empty_like(seg)
        for j, v in enumerate(seg):
            s = (1 - a) * v + a * s; out[j] = s
        y[i:i + 4096] = out
    return y
def lp_fast(x, fc):
    # FFT brick-ish low-pass (fast, fine for beds)
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1.0 / (1.0 + (f / fc) ** 4); return np.fft.irfft(X, len(x))
def hp_fast(x, fc):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= (f / fc) ** 4 / (1.0 + (f / fc) ** 4); return np.fft.irfft(X, len(x))
def bp_fast(x, lo, hi): return hp_fast(lp_fast(x, hi), lo)
noise = rng.standard_normal(N)
# interior / exterior state per frame (camera inside the cabin in B2, B3, B4, early B5, B8, B9)
ins = np.zeros(N)
for b, (a, e) in B.items():
    if b in ("B2", "B3", "B4", "B8", "B9"): ins[int(fr(a) * SR):int(fr(e) * SR)] = 1.0
a5, e5 = B["B5"]; ins[int(fr(a5) * SR):int(fr(T("B5", 58)) * SR)] = 1.0
a2 = B["B2"][0]; ins[int(fr(a2) * SR):int(fr(T("B2", 55)) * SR)] = 0.0          # still outside until the windshield pass
a8 = B["B8"][0]; ins[int(fr(a8) * SR):int(fr(T("B8", 30)) * SR)] = 0.0
k = int(0.25 * SR); ins = np.convolve(ins, np.ones(k) / k, mode="same")
# --- engine: a strained high-revving roar (harmonics of ~95 Hz with slow wobble) + low rumble
f0 = 92 + 6 * np.sin(2 * np.pi * 0.23 * t) + 4 * env([(0, 0), (fr(B["B7"][0]), 0), (fr(END_BLACK), 10)])
ph = 2 * np.pi * np.cumsum(f0) / SR
eng = sum(np.sin(ph * h) / h ** 0.9 for h in range(1, 9)) * 0.25
eng += lp_fast(noise, 160) * 1.5
eng = np.tanh(eng * 1.4) * 0.6
# --- road + tyre hiss and wind
road = bp_fast(rng.standard_normal(N), 300, 4000) * 0.35
wind = lp_fast(rng.standard_normal(N), 700) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.11 * t)) * 0.5
# interior: muffle the outside, keep the engine boom
outside = eng * 0.7 + road + wind
inside = lp_fast(outside, 450) * 0.8 + lp_fast(eng, 220) * 0.4
bed = outside * (1 - ins) + inside * ins
bed *= env([(0, 0.0), (0.05, 1.0), (fr(END_BLACK) - 0.01, 1.0), (fr(END_BLACK), 0.0), (t[-1], 0.0)])
# --- sparks crackle (exterior only, from the brakes)
crk = np.zeros(N); n_ev = int(t[-1] * 140)
for s_ in rng.uniform(0, t[-1], n_ev):
    i = int(s_ * SR); L = int(rng.uniform(0.002, 0.008) * SR)
    if i + L < N: crk[i:i + L] += rng.standard_normal(L) * np.exp(-np.linspace(0, 6, L)) * rng.uniform(0.2, 1.0)
crk = hp_fast(crk, 2500) * 0.35 * (1 - ins) * env([(0, 1.0), (fr(B["B1"][1]), 0.6), (t[-1], 0.6)])
# --- one-shots
fx = np.zeros(N)
def add(x, at_s, gain):
    i = max(0, int(at_s * SR)); j = min(N, i + len(x))
    if j > i: fx[i:j] += x[:j - i] * gain
def whoosh(dur, up=True):
    n = int(dur * SR); x = bp_fast(rng.standard_normal(n + SR), 250, 3000)[:n]
    e = np.sin(np.linspace(0, np.pi, n)) ** 2; return x * e
def clunk():
    n = int(0.18 * SR); tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * 70 * tt) * np.exp(-tt * 30) + 0.4 * rng.standard_normal(n) * np.exp(-tt * 80))
def doppler(dur=1.0):
    n = int(dur * SR); tt = np.arange(n) / SR; fq = 120 * (1.25 - 0.5 / (1 + np.exp(-(tt - dur / 2) * 10)))
    x = np.sin(2 * np.pi * np.cumsum(fq) / SR) * 0.5 + bp_fast(rng.standard_normal(n), 200, 2500)
    return x * np.exp(-((tt - dur / 2) / (dur / 4)) ** 2)
# opening blast-by at ~f14 (B1) and the passing traffic
add(doppler(1.2), fr(T1(14)) - 0.6, 0.9)
for fp in (150, 300, 430, 610, 760, 930, 1060, 1180, 1300, 1410, 1470, 1600, 1660, 2010, 2080, 2230, 2380, 2470):
    f_ = fp * G_RATIO
    add(doppler(0.9), fr(f_) - 0.45, 0.25 if f_ < FRAME_END else 0.0)
# camera moves: windshield / window passes, the B6 dash, the B7 whip and dive, the final rush
for f_, d_, g_ in ((T("B2", 45), 0.6, 0.5), (T("B5", 50), 0.6, 0.45), (T("B6", 40), 1.6, 0.6), (T("B6", 120), 1.4, 0.5),
                   (T("B7", 20), 0.7, 0.55), (T("B7", 60), 1.2, 0.6), (T("B8", 15), 0.6, 0.45), (T("B9", 150), 1.2, 0.6)):
    add(whoosh(d_), fr(f_), g_)
# brake pedal stamps (B3 and B5 pumps) + a creak of the floored pedal
for k_ in (30, 86, 144):
    add(clunk(), fr(T("B3", k_)), 0.7)
for k_ in (32, 86):
    add(clunk(), fr(T("B5", k_)), 0.45)
# the 911 call: a faint ringback (440+480 Hz) then line hiss under the brother-in-law (B4), line hiss again in B8
def ringback(dur):
    n = int(dur * SR); tt = np.arange(n) / SR
    x = (np.sin(2 * np.pi * 440 * tt) + np.sin(2 * np.pi * 480 * tt)) * 0.5
    gate = ((tt % 4.0) < 2.0).astype(float); return bp_fast(x * gate, 300, 3400)
add(ringback(2.0), fr(B["B4"][0]) + 0.1, 0.10)
line = bp_fast(rng.standard_normal(N), 400, 3000) * 0.04
line *= env([(0, 0), (fr(B["B4"][0]) + 2.0, 0), (fr(B["B4"][0]) + 2.3, 1), (fr(B["B4"][1]), 1), (fr(B["B4"][1]) + 0.3, 0),
             (fr(B["B8"][0]) + 0.6, 0), (fr(B["B8"][0]) + 0.9, 1), (fr(END_BLACK) - 0.02, 1), (fr(END_BLACK), 0), (t[-1], 0)])
fx += line
# the final rush: everything swells toward the red lights, then dead silence on the cut
swell = env([(0, 0), (fr(B["B9"][0]), 0), (fr(END_BLACK) - 0.05, 1.0), (fr(END_BLACK), 0), (t[-1], 0)])
fx += bp_fast(rng.standard_normal(N), 150, 2500) * 0.5 * swell
fx[int(fr(END_BLACK) * SR):] = 0
sfx = bed * 0.8 + crk + fx
sfx[int(fr(END_BLACK) * SR):] = 0
# --- voice: load, then duck the SFX under speech and set the SFX peaks ~12 dB under the voice peak
raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", VO, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"])
vo = np.frombuffer(raw, np.float32).astype(np.float64)
vo = np.pad(vo, (0, max(0, N - len(vo))))[:N]
w_ = int(0.05 * SR); ven = np.sqrt(np.convolve(vo ** 2, np.ones(w_) / w_, mode="same"))
speech = np.clip(ven / (ven.max() * 0.15), 0, 1)
k2 = int(0.15 * SR); speech = np.convolve(speech, np.ones(k2) / k2, mode="same")
duck = 1.0 - 0.55 * speech
sfx = sfx * duck
vpk = np.max(np.abs(vo)); spk = np.max(np.abs(sfx))
sfx *= (vpk * 10 ** (-12 / 20)) / max(spk, 1e-9)
sfx = np.clip(sfx, -0.98, 0.98)
def wav(path, x):
    st = np.stack([x, x], 1); pcm = (st * 32767).astype(np.int16)
    import wave
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes(pcm.tobytes())
wav(OUT, sfx)
mix = np.clip(vo + sfx, -0.99, 0.99)
wav(MIX, mix)
print("SFX", OUT, "len %.2f s" % (N / SR), "voice peak %.3f sfx peak %.3f (%.1f dB under)" % (vpk, np.max(np.abs(sfx)), 20 * math.log10(vpk / max(1e-9, np.max(np.abs(sfx))))))
