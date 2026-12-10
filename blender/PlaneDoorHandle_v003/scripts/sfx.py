"""C07 SFX bed, synthesised with numpy (all sounds generated here = our own, CC0-equivalent; no samples).
python3 sfx.py beats_used.json out_sfx.wav [vo.mp3]
Event frames come from 02_animate's beats_used.json, so a VO retime re-syncs the bed. Peaks are kept ~12 dB under the VO
(if given, the bed is ducked under speech using the VO envelope); without a VO the bed peaks at -15 dBFS."""
import sys, json, wave, subprocess, numpy as np
SR = 48000
d = json.load(open(sys.argv[1])); E = d["events"]; END = E["END"]
N = int((END / 60.0 + 0.5) * SR); out = np.zeros(N); rng = np.random.default_rng(7)
def t(f): return (f - 1) / 60.0
def idx(sec): return max(0, min(N, int(sec * SR)))
def noise(n): return rng.standard_normal(n)
def lowpass(x, fc):
    a = np.exp(-2 * np.pi * fc / SR); y = np.zeros_like(x); acc = 0.0
    for i in range(len(x)): acc = (1 - a) * x[i] + a * acc; y[i] = acc
    return y
def lp_fast(x, fc, passes=2):
    k = max(1, int(SR / fc / 2)); w = np.ones(k) / k
    for _ in range(passes): x = np.convolve(x, w, mode="same")
    return x
def env(n, a, r, hold=0.0):
    e = np.ones(n); na = max(1, int(a * SR)); nr = max(1, int(r * SR))
    e[:na] = np.linspace(0, 1, na); e[-nr:] *= np.linspace(1, 0, nr); return e
def add(sig, at_sec, gain):
    i0 = idx(at_sec); i1 = min(N, i0 + len(sig)); out[i0:i1] += sig[: i1 - i0] * gain
def span(f0, f1): return t(f0), max(0.05, t(f1) - t(f0))
# 1 cabin hum: a soft low engine drone under the interior (B1..B6 windscreen)
s0, L = span(1, E["WS"]); n = int(L * SR); tt = np.arange(n) / SR
hum = 0.5 * np.sin(2 * np.pi * 92 * tt) + 0.3 * np.sin(2 * np.pi * 138 * tt) + lp_fast(noise(n), 300) * 2.0
add(hum * env(n, 0.5, 0.6), s0, 0.05)
# 2 the seal hiss + creak as he yanks (f1..BLOW), then the decompression BANG and roaring wind (BLOW..REW0)
s0, L = span(1, E["BLOW"]); n = int(L * SR)
add(lp_fast(noise(n), 6000, 1) * np.linspace(0.2, 1.0, n), s0, 0.06)
n = int(0.9 * SR); bang = lp_fast(noise(n), 900) * 6 * np.exp(-np.arange(n) / SR * 5.5) + np.sin(2 * np.pi * 48 * np.arange(n) / SR) * np.exp(-np.arange(n) / SR * 4)
add(bang, t(E["BLOW"]), 0.30)
s0, L = span(E["BLOW"], E["REW0"]); n = int(L * SR); tt = np.arange(n) / SR
wind = lp_fast(noise(n), 1200) * 3 * (0.75 + 0.25 * np.sin(2 * np.pi * 0.7 * tt)) + lp_fast(noise(n), 4000, 1) * 0.4
add(wind * env(n, 0.08, 0.05), s0, 0.12)
for k in range(10):                                        # debris rattles/thuds
    n = int(0.12 * SR); add(lp_fast(noise(n), 2500) * np.exp(-np.arange(n) / SR * 30), t(E["BLOW"]) + 0.4 + k * 0.55 + rng.uniform(0, 0.3), 0.10)
# 3 REWIND: a reversed whoosh with a pitch-down tape sweep (REW0..REW1)
s0, L = span(E["REW0"], E["REW1"]); n = int(L * SR); tt = np.arange(n) / SR
ph = 2 * np.pi * np.cumsum(np.linspace(900, 120, n)) / SR
rew = (lp_fast(noise(n), 2500) * 2 + 0.4 * np.sin(ph)) * np.linspace(0.2, 1.0, n) ** 2
add(rew * env(n, 0.02, 0.06), s0, 0.18)
# 4 reality: low metal clunks/strain on every heave of the lever
for a, b in d.get("pulls", []):
    n = int(0.35 * SR); tt = np.arange(n) / SR
    cl = (np.sin(2 * np.pi * 70 * tt) + 0.6 * lp_fast(noise(n), 1500)) * np.exp(-tt * 9)
    add(cl, t(a) + 0.15, 0.14); add(cl * 0.7, t(b) - 0.2, 0.10)
# 5 cutaway: a soft rising 'pressure' tone while the arrows grow (TOP..DOWN)
s0, L = span(E["TOP"] - 40, E["DOWN"]); n = int(L * SR); tt = np.arange(n) / SR
pr = np.sin(2 * np.pi * (110 + 15 * tt / L) * tt) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.66 * tt))
add(pr * env(n, 0.8, 0.8), s0, 0.05)
# 6 the door alarm chime (two-tone) through B4/B5
f = E["ALARM"]
while f < E["ALARM_END"]:
    n = int(0.22 * SR); tt = np.arange(n) / SR
    add((np.sin(2 * np.pi * 880 * tt) + 0.5 * np.sin(2 * np.pi * 1320 * tt)) * np.exp(-tt * 9), t(f), 0.06)
    f += 48
# 7 FA footsteps on carpet (FA0..GRAB)
f = E["FA0"]
while f < E["GRAB"] - 10:
    n = int(0.09 * SR); add(lp_fast(noise(n), 400) * np.exp(-np.arange(n) / SR * 40), t(f), 0.12); f += 20
# 8 cockpit: radio squelch clicks and crackle under the captain's talk
add(lp_fast(noise(int(0.08 * SR)), 3000), t(E["TALK0"]), 0.08); add(lp_fast(noise(int(0.08 * SR)), 3000), t(E["TALK1"]), 0.08)
s0, L = span(E["TALK0"], E["TALK1"]); n = int(L * SR)
crack = noise(n) * (rng.random(n) > 0.997) * 2 + lp_fast(noise(n), 3500, 1) * 0.15
add(crack, s0, 0.05)
# 9 outside: wind rush through the windscreen exit, then the jet roar (OUT..END), the dive whoosh
n = int(0.7 * SR); add(lp_fast(noise(n), 3000) * 3 * env(n, 0.2, 0.4), t(E["WS"]) - 0.2, 0.10)
OUTSIDE = [(E["OUT"], E.get("IN1", E["END"]))] + ([(E["OUT2"], E["IN2"])] if "OUT2" in E else [])
for a0, a1 in OUTSIDE:                                 # the jet roar only while the camera is outside
    s0, L = span(a0, a1); n = int(L * SR); tt = np.arange(n) / SR
    roar = lp_fast(noise(n), 700) * 3 + 0.3 * np.sin(2 * np.pi * 63 * tt) + lp_fast(noise(n), 5000, 1) * 0.3
    add(roar * env(n, 0.4, 0.3), s0, 0.07)
for k_ in ("IN1", "OUT2", "IN2"):                      # wind rush as the camera crosses the skin
    if k_ in E: n = int(0.6 * SR); add(lp_fast(noise(n), 3000) * 3 * env(n, 0.15, 0.4), t(E[k_]) - 0.2, 0.09)
INSIDE = ([(E["IN1"], E["OUT2"])] if "IN1" in E else []) + ([(E["IN2"], E["END"])] if "IN2" in E else [])
for a0, a1 in INSIDE:                                  # back inside: the muffled cabin drone
    s0, L = span(a0, a1); n = int(L * SR); tt = np.arange(n) / SR
    hum2 = 0.5 * np.sin(2 * np.pi * 92 * tt) + 0.3 * np.sin(2 * np.pi * 138 * tt) + lp_fast(noise(n), 300) * 2.0
    add(hum2 * env(n, 0.3, 0.3), s0, 0.05)
# 10 touchdown: tyre chirps and the gear thump
for k, dt in enumerate((0.0, 0.07, 0.2)):
    n = int(0.25 * SR); tt = np.arange(n) / SR
    add(np.sin(2 * np.pi * (1800 - 900 * tt / 0.25) * tt) * np.exp(-tt * 14) * 0.6 + lp_fast(noise(n), 2500) * np.exp(-tt * 18), t(E["TD"]) + dt, 0.12)
n = int(0.6 * SR); tt = np.arange(n) / SR
add(np.sin(2 * np.pi * 55 * tt) * np.exp(-tt * 7) * 2 + lp_fast(noise(n), 300) * np.exp(-tt * 8), t(E["TD"]) + 0.03, 0.18)
# levels: duck under the VO, peak -15 dBFS (no VO) / 12 dB under the VO peak
target = 10 ** (-15 / 20)
if len(sys.argv) > 3:
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", sys.argv[3], "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"])
    vo = np.frombuffer(raw, np.float32)[:N]; vo = np.pad(vo, (0, N - len(vo)))
    venv = lp_fast(np.abs(vo), 8, 1); venv /= max(1e-6, venv.max())
    out *= 1.0 - 0.6 * np.clip(venv * 3, 0, 1)                 # duck ~8 dB while speaking
    target = np.abs(vo).max() * 10 ** (-12 / 20)
out *= target / max(1e-9, np.abs(out).max())
pcm = (np.clip(out, -1, 1) * 32767).astype(np.int16)
with wave.open(sys.argv[2], "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("SFX", sys.argv[2], round(N / SR, 2), "s, peak dBFS", round(20 * np.log10(np.abs(out).max() + 1e-9), 1))
