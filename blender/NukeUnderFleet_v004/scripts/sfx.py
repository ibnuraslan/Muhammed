"""NukeUnderFleet v004: the SFX bed, synthesised from scratch with numpy (no samples, so it is CC0 by construction).
python3 sfx.py <pkg_dir>   -> <pkg>/review/sfx_mix.wav (SFX only, full film length, frame 1 = 0 s)
                              <pkg>/review/vo_sfx_mix.wav (the VO plus the SFX, for the preview)
Events come from beats.json (the same frames the animation is keyed to). Peaks sit ~12 dB under the voice and the bed
ducks a further 7 dB under speech. No music, no constant noise floor."""
import sys, os, json, subprocess, wave
import numpy as np
PKG = sys.argv[1]
SR = 48000
BJ = json.load(open(os.path.join(PKG, "beats.json")))
B = BJ["beats"]; EV = BJ["events"]; END = BJ["end"]
N = int(SR * END / 60.0) + SR // 2
rng = np.random.default_rng(1946)
def t(frame): return (frame - 1) / 60.0
def idx(sec): return int(max(0, sec) * SR)
out = np.zeros(N)

def noise(n): return rng.standard_normal(n)
def fft_filter(x, lo=None, hi=None):
    X = np.fft.rfft(x); fr = np.fft.rfftfreq(len(x), 1 / SR); g = np.ones_like(fr)
    if lo: g *= 1 / (1 + (lo / np.maximum(fr, 1e-3)) ** 4)
    if hi: g *= 1 / (1 + (fr / hi) ** 4)
    return np.fft.irfft(X * g, len(x))
def env(n, a, d, sustain=1.0, rel=None):
    e = np.ones(n) * sustain
    na = max(1, int(a * SR)); e[:na] = np.linspace(0, 1, na)
    if rel is None:
        nd = n - na; e[na:] = np.exp(-np.arange(nd) / (d * SR))
    else:
        nr = min(n, int(rel * SR)); e[-nr:] *= np.linspace(1, 0, nr)
    return e
def add(sig, sec, gain):
    i = idx(sec); j = min(N, i + len(sig))
    out[i:j] += gain * sig[:j - i]
def norm(x): return x / (np.max(np.abs(x)) + 1e-9)

# ---- B1 under water: a deep pressure rumble, bubble blips, the cable creak as the winch brakes
uw_end = t(B[1] + 80)
n = idx(uw_end); rum = norm(fft_filter(noise(n), 25, 140)) * env(n, 0.3, 0, rel=0.8)
add(rum, 0.0, 0.30)
for k in range(60):
    st = rng.uniform(0.0, uw_end - 0.3); L = int(rng.uniform(0.03, 0.09) * SR); tt = np.arange(L) / SR
    f0 = rng.uniform(380, 900); blip = np.sin(2 * np.pi * (f0 * tt + 2500 * tt * tt)) * np.exp(-tt / 0.02)
    add(blip, st, 0.05)
def creak(dur, f0, gain_mod=4.0):
    L = idx(dur); tt = np.arange(L) / SR
    fm = f0 * (1 + 0.08 * np.sin(2 * np.pi * 1.7 * tt) + 0.04 * noise(L).cumsum() / np.sqrt(L))
    ph = 2 * np.pi * np.cumsum(fm) / SR
    saw = 2 * ((ph / (2 * np.pi)) % 1.0) - 1
    am = 0.5 + 0.5 * np.abs(np.sin(2 * np.pi * gain_mod * tt + rng.uniform(0, 6)))
    sig = fft_filter(saw * am, 120, 1800)
    return norm(sig) * env(L, 0.15, 0, rel=0.4)
add(creak(1.6, 62), t(150), 0.16)
add(creak(1.0, 88), t(B[1] - 5), 0.12)
# breaking the surface: a short water rush
L = idx(0.7); add(norm(fft_filter(noise(L), 600, 5000)) * env(L, 0.05, 0.18), t(B[1] + 84), 0.20)

# ---- B2-B3 on deck: water lapping the hull, footsteps, the whaleboat's engine putter
def lapping(dur, gain):
    L = idx(dur); tt = np.arange(L) / SR
    sig = fft_filter(noise(L), 150, 900) * (0.4 + 0.6 * np.clip(np.sin(2 * np.pi * 0.45 * tt) + 0.3 * np.sin(2 * np.pi * 1.1 * tt), 0, None))
    return norm(sig) * env(L, 0.6, 0, rel=0.8) * gain
add(lapping(t(B[3] + 60) - t(B[1] + 84), 1.0), t(B[1] + 84), 0.10)
walk0, walk1 = t(B[1] + 60), t(B[2] + 190)
s_ = walk0
while s_ < walk1:
    L = idx(0.08); tt = np.arange(L) / SR
    thud = fft_filter(noise(L), 60, 400) * np.exp(-tt / 0.018)
    add(norm(thud), s_ + rng.uniform(-0.02, 0.02), 0.06)
    s_ += 0.42 / 3.0                                   # three sailors, interleaved steps
board = t(B[2] + 210)
L = idx(t(B[3] + 200) - board); tt = np.arange(L) / SR
put = (np.sin(2 * np.pi * 55 * tt) + 0.5 * np.sin(2 * np.pi * 110 * tt)) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 11 * tt)))
add(norm(fft_filter(put, 40, 500)) * env(L, 0.8, 0, rel=2.5), board, 0.07)

# ---- B4 the detonation: a sub-bass boom with a crack, then the pressure rumble
det = t(EV["det"])
L = idx(4.5); tt = np.arange(L) / SR
boom = np.sin(2 * np.pi * (48 * tt - 6 * tt * tt)) * np.exp(-tt / 1.1) + 0.8 * fft_filter(noise(L), 20, 180) * np.exp(-tt / 0.9)
crack = fft_filter(noise(L), 800, 7000) * np.exp(-tt / 0.06)
add(norm(boom) * 0.9 + norm(crack) * 0.25, det, 1.0)
# ---- B5 the dome swelling to the column: a rising water roar, the hull tearing, debris
lsm, pulv = t(EV["lsm"]), t(EV["pulv"])
L = idx(t(B[6]) - det); tt = np.arange(L) / SR
sw = np.clip((tt - 0.4) / max(0.1, lsm - det), 0, 1) ** 1.5
roar = fft_filter(noise(L), 60, 1400) * (0.25 + 0.75 * sw) * env(L, 0.3, 0, rel=2.5)
add(norm(roar), det + 0.2, 0.55)
L = idx(1.2); tt = np.arange(L) / SR
tear = creak(1.2, 140, 9.0) * 0.6 + norm(fft_filter(noise(L), 1500, 8000)) * np.exp(-tt / 0.15) * 0.5
add(tear, lsm, 0.55)
for k in range(10):
    st = lsm + rng.uniform(2.0, 6.0); L = idx(0.5); tt = np.arange(L) / SR
    add(norm(fft_filter(noise(L), 200, 2500)) * np.exp(-tt / 0.12), st, rng.uniform(0.08, 0.16))
# ---- B6-B8 ships going down: groaning hulls, rushing water; the surge hiss
for st, f0, g in ((t(B[5]) + 0.3, 55, 0.22), (t(B[5]) + 1.6, 72, 0.18), (t(B[6]) + 0.5, 48, 0.16), (t(EV["destr"]) - 0.4, 60, 0.20),
                  (t(B[7]) + 0.8, 66, 0.16), (t(B[7]) + 2.6, 52, 0.14)):
    add(creak(2.2, f0, 2.5), st, g)
L = idx(t(B[7]) - t(B[6])); tt = np.arange(L) / SR
add(norm(fft_filter(noise(L), 1500, 6000)) * env(L, 1.5, 0, rel=2.0) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.2 * tt)), t(B[6]), 0.08)
L = idx(t(B[7]) - t(B[5])); add(norm(fft_filter(noise(L), 80, 700)) * env(L, 0.5, 0, rel=3.0), t(B[5]), 0.18)
# ---- B9 settling water, a soft wind, the last fragment slipping under
add(lapping(t(END) - t(B[7]), 1.0), t(B[7]), 0.09)
L = idx(t(END) - t(B[8])); add(norm(fft_filter(noise(L), 200, 1200)) * env(L, 2.0, 0, rel=1.5), t(B[8]), 0.05)
er = t(EV["erase"])
for k in range(8):
    Lb = int(0.07 * SR); tt = np.arange(Lb) / SR
    add(np.sin(2 * np.pi * (rng.uniform(180, 320) * tt + 900 * tt * tt)) * np.exp(-tt / 0.03), er - 0.4 + k * 0.09, 0.08)

# ---- level: peaks ~12 dB under the voice, ducked under speech
vo = np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", os.path.join(PKG, "NukeUnderFleet_v004_VO.mp3"),
                                            "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]), np.float32).astype(np.float64)
vo = np.pad(vo, (0, max(0, N - len(vo))))[:N]
win = int(0.05 * SR); rms = np.sqrt(np.convolve(vo ** 2, np.ones(win) / win, mode="same"))
speech = rms > 0.02
duck = np.convolve(speech.astype(float), np.ones(int(0.25 * SR)) / int(0.25 * SR), mode="same")
gain = 1.0 - (1.0 - 10 ** (-7 / 20)) * np.clip(duck * 1.5, 0, 1)
sfx = out * gain
vo_peak = np.max(np.abs(vo)); sfx = sfx / (np.max(np.abs(sfx)) + 1e-9) * vo_peak * 10 ** (-12 / 20)
mix = vo + sfx
mix = mix / max(1.0, np.max(np.abs(mix)) / 0.98)
def wav(path, x):
    x16 = (np.clip(x, -1, 1) * 32767).astype(np.int16)
    with wave.open(path, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(x16.tobytes())
os.makedirs(os.path.join(PKG, "review"), exist_ok=True)
wav(os.path.join(PKG, "review", "sfx_mix.wav"), sfx); wav(os.path.join(PKG, "review", "vo_sfx_mix.wav"), mix)
print("SFX OK", N / SR, "s; sfx peak dBFS %.1f, vo peak dBFS %.1f" % (20 * np.log10(np.max(np.abs(sfx))), 20 * np.log10(vo_peak)))
