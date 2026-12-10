"""RaisedByDogs v001: the SFX bed, synthesised (no samples, so no licence issues: CC0, our own work).
python3 sfx.py <sfx_events.json> <vo.mp3> <out.wav> <duration_s>
Events: [{"t": seconds, "k": kind, "g": gain(0..1), "d": duration_s(optional), "p": pitch factor(optional)}].
Kinds: bark, growl, pant, whimper, wind, step_snow, paws, door, engine, whoosh, thud, crunch_bowl, sniff, breath.
The bed is ducked under the voice (VO envelope) and limited so SFX peaks sit ~12 dB under the VO peaks."""
import sys, json, subprocess
import numpy as np
SR = 48000
rng = np.random.default_rng(5)

def noise(n): return rng.standard_normal(n)
def env_adsr(n, a, r, sus=1.0):
    e = np.ones(n) * sus; ai = max(1, int(a * SR)); ri = max(1, int(r * SR))
    e[:ai] = np.linspace(0, sus, ai)[:n]
    if ri < n: e[-ri:] *= np.linspace(1, 0, ri)
    return e
def bp(x, lo, hi, order=2):
    """band-pass via FFT mask (fine for short one-shots)"""
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    m = 1 / (1 + (lo / np.maximum(f, 1)) ** (2 * order)) / (1 + (f / hi) ** (2 * order))
    return np.fft.irfft(X * m, len(x))
def formant(src, freqs, bws, gains):
    out = np.zeros_like(src)
    for fq, bw, g in zip(freqs, bws, gains): out += g * bp(src, fq - bw / 2, fq + bw / 2, 3)
    return out
def glottal(f0_curve, rough=0.0):
    ph = np.cumsum(f0_curve / SR) * 2 * np.pi
    s = np.zeros_like(ph)
    for h in range(1, 18): s += np.sin(h * ph) / h ** 1.2
    if rough: s *= 1 + rough * np.sin(np.cumsum((30 + 20 * rng.random()) / SR * np.ones_like(ph)) * 2 * np.pi)
    return s
def norm(x, peak=1.0):
    m = np.max(np.abs(x)) + 1e-9; return x / m * peak

def bark(d=0.22, p=1.0):
    n = int(d * SR); t = np.arange(n) / SR
    f0 = p * (520 * np.exp(-t * 6) + 330)
    v = glottal(f0, rough=0.4) + 0.6 * noise(n)
    v = formant(v, [700 * p, 1300 * p, 2600 * p], [300, 400, 700], [1.0, 0.6, 0.25])
    e = np.minimum(1, t / 0.008) * np.exp(-t * 9)
    return norm(v * e)
def growl(d=1.2, p=1.0):
    n = int(d * SR); t = np.arange(n) / SR
    f0 = p * (95 + 12 * np.sin(2 * np.pi * 3.1 * t))
    v = glottal(f0, rough=0.9) * (1 + 0.6 * np.sin(2 * np.pi * 28 * t)) + 0.5 * noise(n)
    v = formant(v, [380 * p, 900 * p, 2100], [250, 350, 600], [1.0, 0.5, 0.15])
    return norm(v * env_adsr(n, 0.12, 0.25))
def pant(d=1.4, p=1.0):
    n = int(d * SR); t = np.arange(n) / SR
    rate = 3.2
    e = np.clip(np.sin(2 * np.pi * rate * t), 0, 1) ** 2 * (0.6 + 0.4 * np.sign(np.sin(np.pi * rate * t)))
    v = bp(noise(n), 900 * p, 4200 * p) * e
    return norm(v * env_adsr(n, 0.05, 0.2))
def whimper(d=0.6, p=1.0):
    n = int(d * SR); t = np.arange(n) / SR
    f0 = p * (700 + 200 * np.sin(np.pi * t / d))
    v = glottal(f0) * 0.6 + 0.3 * noise(n)
    v = formant(v, [900 * p, 1800 * p], [300, 500], [1, 0.5])
    return norm(v * env_adsr(n, 0.06, 0.25))
def wind(d=4.0, p=1.0):
    n = int(d * SR); t = np.arange(n) / SR
    lfo = 0.55 + 0.45 * np.sin(2 * np.pi * 0.23 * t + 1) * np.sin(2 * np.pi * 0.071 * t)
    v = bp(noise(n), 180 * p, 900 * p, 1) * lfo + 0.3 * bp(noise(n), 1500, 3500, 2) * lfo ** 3
    return norm(v * env_adsr(n, 0.8, 0.8))
def step_snow(d=0.14, p=1.0):
    n = int(d * SR); t = np.arange(n) / SR
    v = bp(noise(n) * (rng.random(n) > 0.55), 600 * p, 5000 * p)
    return norm(v * np.exp(-t * 28) * np.minimum(1, t / 0.004))
def paws(d=1.0, p=1.0):
    out = np.zeros(int(d * SR)); k = 0.0
    while k < d - 0.1:
        s = step_snow(0.09, p * 1.3) * (0.5 + 0.5 * rng.random()); i = int(k * SR); out[i:i + len(s)] += s[:len(out) - i]; k += 0.11 + 0.05 * rng.random()
    return norm(out)
def door(d=0.9, p=1.0):
    n = int(d * SR); t = np.arange(n) / SR
    f0 = p * (180 + 90 * np.sin(2 * np.pi * 1.3 * t))
    stick = (rng.random(n) < 0.03).astype(float)
    v = glottal(f0) * 0.4 + bp(np.convolve(stick, np.exp(-np.arange(200) / 30), 'same'), 300, 2500) * 2
    return norm(v * env_adsr(n, 0.05, 0.3))
def engine(d=3.0, p=1.0):
    n = int(d * SR); t = np.arange(n) / SR
    f0 = p * 38 * (1 + 0.05 * np.sin(2 * np.pi * 0.5 * t))
    v = glottal(f0, rough=0.5) + 0.4 * bp(noise(n), 60, 400)
    v = bp(v, 30, 900)
    return norm(v * env_adsr(n, 0.6, 1.0))
def whoosh(d=0.5, p=1.0):
    n = int(d * SR); t = np.arange(n) / SR
    out = np.zeros(n); seg = 2048
    for i in range(0, n - seg, seg // 2):
        u = i / n; c = 300 + 3500 * np.sin(np.pi * u)
        out[i:i + seg] += bp(noise(seg), c * 0.7, c * 1.3) * np.hanning(seg)
    return norm(out * np.sin(np.pi * t / d) ** 2)
def thud(d=0.25, p=1.0):
    n = int(d * SR); t = np.arange(n) / SR
    v = np.sin(2 * np.pi * 75 * p * t) * np.exp(-t * 22) + 0.4 * bp(noise(n), 300, 2500) * np.exp(-t * 35)
    return norm(v)
def crunch_bowl(d=0.8, p=1.0):
    out = np.zeros(int(d * SR)); k = 0.0
    while k < d - 0.06:
        n = int(0.03 * SR); s = bp(noise(n), 1500, 7000) * np.exp(-np.arange(n) / SR * 120)
        i = int(k * SR); out[i:i + n] += s * (0.4 + 0.6 * rng.random()); k += 0.035 + 0.06 * rng.random()
    tt = np.arange(len(out)) / SR; out += 0.15 * np.sin(2 * np.pi * 2300 * tt) * np.exp(-tt * 8)   # steel bowl ring
    return norm(out)
def sniff(d=0.6, p=1.0):
    out = np.zeros(int(d * SR)); k = 0.0
    while k < d - 0.08:
        n = int(0.07 * SR); s = bp(noise(n), 2000 * p, 6000 * p) * np.sin(np.linspace(0, np.pi, n)) ** 2
        i = int(k * SR); out[i:i + n] += s; k += 0.12
    return norm(out)
def breath(d=0.8, p=1.0):
    n = int(d * SR); return norm(bp(noise(n), 400 * p, 2500 * p) * np.sin(np.linspace(0, np.pi, n)) ** 2)
GEN = dict(bark=bark, growl=growl, pant=pant, whimper=whimper, wind=wind, step_snow=step_snow, paws=paws, door=door, engine=engine,
           whoosh=whoosh, thud=thud, crunch_bowl=crunch_bowl, sniff=sniff, breath=breath)

def load_vo(path, n):
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"])
    v = np.frombuffer(raw, np.float32).astype(np.float64)
    out = np.zeros(n); out[:min(n, len(v))] = v[:n]; return out
def envelope(x, win=0.05):
    k = int(win * SR); e = np.sqrt(np.convolve(x * x, np.ones(k) / k, 'same')); return e

if __name__ == "__main__":
    ev_path, vo_path, out_path, dur = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4])
    EV = json.load(open(ev_path)); N = int(dur * SR)
    L = np.zeros(N); R = np.zeros(N)
    for e in EV:
        g = GEN[e["k"]]; kw = {}
        if "d" in e: kw["d"] = max(0.15, e["d"])
        if "p" in e: kw["p"] = e["p"]
        s = g(**kw) * e.get("g", 0.5); i = int(e["t"] * SR)
        if i >= N: continue
        s = s[:N - i]; pan = e.get("pan", 0.0)
        L[i:i + len(s)] += s * (1 - max(0, pan)); R[i:i + len(s)] += s * (1 + min(0, pan))
    vo = load_vo(vo_path, N); ve = envelope(vo); vpk = np.max(np.abs(vo)) + 1e-9
    # duck under speech: -6 dB while the voice is active (smoothed)
    duck = 1 - 0.5 * np.clip(ve / (0.25 * vpk), 0, 1)
    k = int(0.15 * SR); duck = np.convolve(duck, np.ones(k) / k, 'same')
    L *= duck; R *= duck
    pk = max(np.max(np.abs(L)), np.max(np.abs(R))) + 1e-9
    target = vpk * 10 ** (-12 / 20)          # SFX peaks ~12 dB under the VO peak
    L *= target / pk; R *= target / pk
    st = np.stack([L, R], 1).astype(np.float32)
    import wave
    w = wave.open(out_path, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(st, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
    print("SFX_OK", out_path, len(EV), "events", "%.1f s" % dur, "vo peak %.3f sfx peak %.3f" % (vpk, target))
