#!/usr/bin/env python3
"""Synthesise the C32 SFX kit (48 kHz / 16-bit WAV) with numpy + scipy.

All sounds are procedural (filtered noise, modal resonators, granular grains,
physical doppler for pass-bys). Deterministic (fixed seeds). Every file is
peak-normalised to -1 dBFS with short fades; cue gains set the final level.

usage: python3 synth_kit.py [out_dir=kit]
"""
import os, sys
import numpy as np
from scipy import signal
from scipy.io import wavfile

SR = 48000
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "kit")
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(32)


# ---------------------------------------------------------------- helpers
def n(sec):
    return int(round(sec * SR))


def tvec(sec):
    return np.arange(n(sec)) / SR


def white(N):
    return rng.standard_normal(N)


def colored(N, exponent):
    """1/f^exponent noise via FFT shaping (periodic -> loopable)."""
    X = np.fft.rfft(rng.standard_normal(N))
    f = np.fft.rfftfreq(N, 1 / SR)
    f[0] = f[1]
    X *= 1 / f ** (exponent / 2)
    x = np.fft.irfft(X, N)
    return x / (np.std(x) + 1e-12)


def pink(N):
    return colored(N, 1.0)


def brown(N):
    return colored(N, 2.0)


def sos_bp(lo, hi, order=2):
    return signal.butter(order, [lo, hi], btype="bandpass", fs=SR, output="sos")


def bp(x, lo, hi, order=2):
    return signal.sosfilt(sos_bp(lo, hi, order), x, axis=0)


def lp(x, fc, order=2):
    return signal.sosfilt(signal.butter(order, fc, fs=SR, output="sos"), x, axis=0)


def circ(f, x, *a, **k):
    """apply filter f to a loop circularly (no seam)."""
    L = len(x)
    return f(np.concatenate([x, x], axis=0), *a, **k)[L:]


def hp(x, fc, order=2):
    return signal.sosfilt(signal.butter(order, fc, btype="highpass", fs=SR, output="sos"), x, axis=0)


def tv_bandpass(x, fc, q=2.0, block=256):
    """Time-varying band-pass (state-variable filter, per-block coefficients)."""
    y = np.zeros_like(x)
    low = band = 0.0
    for i in range(0, len(x), block):
        f = fc[min(i, len(fc) - 1)]
        F = 2 * np.sin(np.pi * min(f, SR / 6) / SR)
        Q = 1 / q
        for j in range(i, min(i + block, len(x))):
            high = x[j] - low - Q * band
            band += F * high
            low += F * band
            y[j] = band
    return y


def tv_bandpass_fast(x, fc, q=2.0, nb=24):
    """Cheap time-varying band-pass: crossfade between a bank of fixed filters."""
    fc = np.asarray(fc, float)
    lo, hi = max(fc.min(), 40), min(fc.max(), SR / 2.5)
    centers = np.geomspace(lo, hi, nb) if hi > lo * 1.01 else np.array([lo])
    out = np.zeros_like(x)
    lc = np.log(centers)
    pos = np.interp(np.log(np.clip(fc, lo, hi)), lc, np.arange(len(centers)))
    for k, c in enumerate(centers):
        w = np.clip(1 - np.abs(pos - k), 0, 1)
        if not w.any():
            continue
        bw = c / q
        out += w * bp(x, max(c - bw / 2, 20), min(c + bw / 2, SR / 2.1))
    return out


def env_adsr(N, a, d_tau, hold=0.0):
    t = np.arange(N) / SR
    e = np.where(t < a, t / max(a, 1e-6), np.exp(-(t - a - hold).clip(0) / d_tau))
    return e


def modal(N, freqs, decays, amps, jitter=0.0, att=0.0008):
    """Sum of exponentially decaying sines (impact resonator)."""
    t = np.arange(N) / SR
    y = np.zeros(N)
    for f, d, a in zip(freqs, decays, amps):
        f = f * (1 + jitter * rng.uniform(-1, 1))
        y += a * np.sin(2 * np.pi * f * t + rng.uniform(0, 6.28)) * np.exp(-t / d)
    return y * np.clip(t / att, 0, 1)  # 0.8 ms attack: no onset click


def place(buf, x, t0, gain=1.0):
    i = n(t0)
    if i >= len(buf):
        return
    m = min(len(x), len(buf) - i)
    buf[i:i + m] += gain * x[:m]


def reverb_ir(rt60, predelay=0.0, lp_fc=6000, early=(), stereo=True, length=None):
    L = n(length or rt60 * 1.1)
    t = np.arange(L) / SR
    chans = []
    for c in range(2 if stereo else 1):
        e = white(L) * np.exp(-6.91 * t / rt60)
        e = lp(e, lp_fc)
        ir = np.zeros(L)
        ir[n(predelay):] = e[:L - n(predelay)]
        for (dt, g) in early:
            k = n(dt * (1 + 0.03 * c))
            if k < L:
                ir[k] += g * 8
        chans.append(ir / np.sqrt(np.sum(ir ** 2)))
    return np.stack(chans, 1)


def convolve_wet(x, ir, wet=0.3):
    if x.ndim == 1:
        x = np.stack([x, x], 1)
    y = np.stack([signal.fftconvolve(x[:, c], ir[:, c % ir.shape[1]]) for c in range(2)], 1)
    y = y[: len(x) + len(ir) - 1]
    dry = np.zeros_like(y)
    dry[: len(x)] = x
    return (1 - wet) * dry + wet * y * 2.5


def pan_st(x, p):
    """equal-power pan; p in [-1, 1] (scalar or array)."""
    th = (np.asarray(p) + 1) * np.pi / 4
    return np.stack([x * np.cos(th), x * np.sin(th)], 1)


def finish(name, x, fade_in=0.004, fade_out=0.05, peak_db=-1.0, trim=True, loop=False):
    x = np.asarray(x, float)
    if x.ndim == 2 and x.shape[1] == 1:
        x = x[:, 0]
    x = x - np.mean(x, axis=0)  # remove DC
    x = hp(x, 22, order=2) if not loop else x
    if trim and not loop:
        a = np.abs(x) if x.ndim == 1 else np.abs(x).max(1)
        thr = a.max() * 10 ** (-60 / 20)
        idx = np.nonzero(a > thr)[0]
        x = x[max(idx[0] - n(0.002), 0): idx[-1] + n(0.01)]
    N = len(x)
    if not loop:
        fi, fo = n(fade_in), min(n(fade_out), N // 3)
        w = np.ones(N)
        if fi:
            w[:fi] = np.sin(np.linspace(0, np.pi / 2, fi)) ** 2
        if fo:
            w[-fo:] = np.cos(np.linspace(0, np.pi / 2, fo)) ** 2
        x = x * (w if x.ndim == 1 else w[:, None])
    x = x / (np.abs(x).max() + 1e-12) * 10 ** (peak_db / 20)
    wavfile.write(os.path.join(OUT, name), SR, (x * 32767).round().astype(np.int16))
    print(f"{name:32s} {N / SR:6.2f}s {'stereo' if x.ndim == 2 else 'mono'}")


# ---------------------------------------------------------------- vehicles
def engine_tone(N, f0, harm=12, rough=0.15, tilt=1.0, fluct=0.02):
    """Combustion-engine tone: harmonic stack with firing jitter, f0 may be array."""
    f0 = np.broadcast_to(np.asarray(f0, float), (N,)).copy()
    f0 *= 1 + fluct * lp(white(N), 4) * 3
    ph = 2 * np.pi * np.cumsum(f0) / SR
    y = np.zeros(N)
    for h in range(1, harm + 1):
        y += np.sin(h * ph + rng.uniform(0, 6.28)) / h ** tilt * (1 + 0.3 * rng.uniform(-1, 1))
    # per-cycle roughness: amplitude-modulate with filtered noise at firing rate
    y *= 1 + rough * lp(white(N), 200) * 4
    return y


def passby(src, dist=6.0, speed=25.0, c=343.0, t_center=None, air=True):
    """Physically-modelled pass-by: delay-line doppler, 1/r gain, air LP, pan."""
    N = len(src)
    tau = np.arange(N) / SR
    tc = t_center if t_center is not None else tau[-1] / 2
    x = speed * (tau - tc)
    r = np.sqrt(x ** 2 + dist ** 2)
    g = dist / r
    if air:
        dull = lp(src, 900, order=2)
        a = np.clip((r - dist) / 60.0, 0, 1)
        src = (1 - a) * src + a * dull
    s = src * g
    ta = tau + r / c
    t_out = tau
    tau_of_t = np.interp(t_out, ta, tau, left=0, right=tau[-1])
    y = np.interp(tau_of_t * SR, np.arange(N), s)
    xo = np.interp(tau_of_t, tau, x)
    ro = np.interp(tau_of_t, tau, r)
    edge = np.clip((t_out - r[0] / c) * 20, 0, 1)
    return pan_st(y * edge, np.clip(xo / ro, -1, 1) * 0.85)


def car_source(N, rpm_hz=70, tyre=1.0, eng=0.5):
    tyre_n = bp(pink(N), 250, 2800) * 1.0 + 0.35 * bp(pink(N), 2800, 7000)
    tyre_n *= 1 + 0.15 * lp(white(N), 8) * 5
    e = engine_tone(N, rpm_hz, harm=10, rough=0.2)
    e = lp(e, 1200)
    rumble = lp(brown(N), 160) * 0.6
    y = tyre * tyre_n / np.std(tyre_n) + eng * e / np.std(e) + rumble
    return y


def truck_source(N):
    tyre_n = bp(pink(N), 150, 2200) * 1.0 + 0.25 * bp(pink(N), 2200, 6000)
    e = engine_tone(N, 38, harm=24, rough=0.35, tilt=0.8)
    e = lp(e, 1500)
    rumble = lp(brown(N), 90)
    rattle = bp(white(N), 1800, 4500) * (lp(np.abs(white(N)), 15) > 0.9) * 0.4  # trailer rattle
    y = 0.9 * tyre_n / np.std(tyre_n) + 1.0 * e / np.std(e) + 1.4 * rumble / np.std(rumble) + rattle
    return y


# ---------------------------------------------------------------- impacts / foley
def footstep_wood(var):
    N = n(0.6)
    t = np.arange(N) / SR
    out = np.zeros(N)
    for k, (dt, g) in enumerate([(0.0, 1.0), (0.045 + 0.01 * var, 0.55)]):  # heel, toe
        L = N - n(dt)
        body = modal(L, [95, 160 + 15 * var, 240, 410 + 30 * var, 690], [0.07, 0.05, 0.035, 0.025, 0.015],
                     [1.0, 0.8, 0.5, 0.35, 0.2], jitter=0.04)
        click = bp(white(L), 1200, 5000) * np.exp(-np.arange(L) / SR / 0.006) * 0.5
        thud = lp(white(L), 220) * np.exp(-np.arange(L) / SR / 0.02) * 2.0
        place(out, g * (body + click + thud), dt)
    out *= 1  # board creak tail on some variants
    if var == 2:
        creak = friction_creak(0.18, 520, rate=70) * 0.12
        place(out, creak, 0.05)
    return lp(out, 7000)


def footstep_grass(var):
    N = n(0.45)
    out = np.zeros(N)
    # soft heel thud
    thud = lp(white(n(0.1)), 180) * np.exp(-np.arange(n(0.1)) / SR / 0.02)
    place(out, thud * 1.2, 0.0)
    # crunchy swish of blades: many tiny grains
    k = 140 + 30 * var
    for _ in range(k):
        t0 = abs(rng.normal(0.06 + 0.02 * var, 0.05))
        L = n(rng.uniform(0.002, 0.008))
        g = bp(white(L), 1500, 7000) * np.hanning(L) * rng.uniform(0.05, 0.25)
        place(out, g, t0)
    sw = bp(pink(N), 700, 4500) * env_adsr(N, 0.02, 0.07) * 0.18
    out += sw
    return lp(out, 9000)


def footstep_concrete(var):
    N = n(0.4)
    out = np.zeros(N)
    for (dt, g, br) in [(0.0, 1.0, 0.004), (0.05 + 0.012 * var, 0.6, 0.003)]:
        L = n(0.25)
        click = bp(white(L), 900, 6000) * np.exp(-np.arange(L) / SR / br)
        thud = lp(white(L), 260) * np.exp(-np.arange(L) / SR / 0.015) * 1.5
        scuff = bp(white(L), 2000, 8000) * env_adsr(L, 0.01, 0.03) * 0.08
        place(out, g * (click + thud + scuff), dt)
    # slight grit scrape on var 1
    if var == 1:
        place(out, bp(white(n(0.12)), 2500, 9000) * np.hanning(n(0.12)) * 0.05, 0.08)
    return out


def tunnel_echo(x, wet=0.32):
    ir = reverb_ir(0.75, predelay=0.012, lp_fc=4500,
                   early=[(0.018, 0.5), (0.031, 0.35), (0.047, 0.25), (0.069, 0.18)])
    return convolve_wet(x, ir, wet)


def footstep_gravel(var):
    N = n(0.55)
    out = np.zeros(N)
    thud = lp(white(n(0.1)), 200) * np.exp(-np.arange(n(0.1)) / SR / 0.02)
    place(out, thud, 0.0)
    for cluster, (c0, cw, cnt) in enumerate([(0.01, 0.07, 160), (0.09 + 0.015 * var, 0.08, 120)]):
        for _ in range(cnt + 20 * var):
            t0 = c0 + abs(rng.normal(0, cw / 2))
            L = n(rng.uniform(0.0015, 0.006))
            f = rng.uniform(1200, 6500)
            g = bp(white(L + 64), f * 0.7, min(f * 1.4, 20000))[64:] * np.hanning(L)
            place(out, g * rng.uniform(0.1, 0.5) * np.exp(-(t0 - c0) / 0.08), t0)
    return lp(out, 11000)


def friction_creak(sec, fres, rate=60, wobble=0.25):
    """stick-slip creak: irregular pulse train through resonators."""
    N = n(sec)
    t = np.arange(N) / SR
    r = rate * (1 + wobble * np.sin(2 * np.pi * rng.uniform(1.5, 3) * t) + 0.1 * lp(white(N), 20) * 5)
    ph = np.cumsum(r) / SR
    pulses = np.diff(np.floor(ph), prepend=0) * rng.uniform(0.5, 1.0, N)
    y = np.zeros(N)
    for f, q in [(fres, 25), (fres * 2.13, 30), (fres * 3.4, 35)]:
        b, a = signal.iirpeak(f, q, fs=SR)
        y += signal.lfilter(b, a, pulses)
    return y * np.hanning(N) ** 0.5


# ================================================================ BUILD
def build():
    # -- highway traffic bed: loopable 10 s (circular assembly)
    L = n(10.0)
    bed = np.zeros((L, 2))
    base = circ(lp, brown(L), 220) * 0.5 + circ(bp, pink(L), 200, 3000) * 0.25
    bed += pan_st(base, 0.0) * 0.8
    for i in range(26):
        tc = rng.uniform(0, 10)
        heavy = rng.random() < 0.2
        dur = 8.0
        src = truck_source(n(dur)) if heavy else car_source(n(dur), rpm_hz=rng.uniform(55, 95))
        sp = rng.uniform(22, 32) * (1 if rng.random() < 0.5 else -1)
        pb = passby(src, dist=rng.uniform(18, 55), speed=sp) * rng.uniform(0.5, 1.0) * (1.3 if heavy else 1.0)
        pb *= signal.windows.tukey(len(pb), 0.5)[:, None]  # no click where the event starts/ends
        start = n(tc - dur / 2)
        idx = (np.arange(len(pb)) + start) % L
        np.add.at(bed, idx, pb)
    bed = circ(lp, bed, 7000)
    finish("traffic_bed_loop.wav", bed, loop=True, peak_db=-3)
    # muffled variant for the tunnel / kitchen interior
    muff = circ(lp, bed, 450, order=4)
    finish("traffic_bed_muffled_loop.wav", muff, loop=True, peak_db=-3)

    # -- single car pass-by
    N = n(4.0)
    finish("car_passby.wav", passby(car_source(N, 80), dist=5.0, speed=28), fade_out=0.3)
    finish("car_passby_distant.wav", passby(car_source(N, 70), dist=30.0, speed=24), fade_out=0.4)
    # overhead rumble heard inside the tunnel
    over = passby(car_source(N, 75, tyre=1.0, eng=0.7) + 1.5 * lp(brown(N), 80), dist=3.0, speed=22)
    over = tunnel_echo(lp(over, 380, order=4), wet=0.4)
    finish("car_overhead_rumble.wav", over, fade_out=0.4)

    # -- truck pass-by (heavy)
    N = n(5.0)
    finish("truck_passby.wav", passby(truck_source(N), dist=9.0, speed=20), fade_out=0.4)

    # -- drone / air whoosh (2.2 s swell)
    N = n(2.4)
    t = np.arange(N) / SR
    fc = 300 * (1 + 6 * np.sin(np.pi * np.clip(t / 2.4, 0, 1)) ** 2)
    w = tv_bandpass_fast(pink(N), fc, q=1.2)
    e = np.sin(np.pi * np.clip(t / 2.4, 0, 1)) ** 1.6
    w2 = w * e + lp(brown(N), 120) * e * 0.4
    finish("air_whoosh.wav", pan_st(w2, np.linspace(-0.4, 0.4, N)), fade_out=0.1)

    # short soft whoosh (camera push / whip-pan)
    N = n(0.9)
    t = np.arange(N) / SR
    e = np.sin(np.pi * t / 0.9) ** 3
    fc = 400 + 2600 * e
    w = tv_bandpass_fast(pink(N), fc, q=1.5) * e
    finish("soft_whoosh.wav", pan_st(w, np.linspace(-0.6, 0.6, N)), fade_out=0.05)

    # -- time-lapse whoosh stream (~2 s of overlapping streaks)
    N = n(2.2)
    s = np.zeros((N, 2))
    for i in range(11):
        L = n(rng.uniform(0.25, 0.45))
        tt = np.arange(L) / SR
        e = np.sin(np.pi * tt / tt[-1]) ** 2
        fc = rng.uniform(500, 900) * (1 + 3 * e)
        w = tv_bandpass_fast(pink(L), fc, q=1.8, nb=12) * e
        d = 1 if i % 2 else -1
        st = pan_st(w, np.linspace(-0.7 * d, 0.7 * d, L))
        t0 = 0.05 + i * 0.17 + rng.uniform(-0.03, 0.03)
        i0 = n(t0)
        m = min(L, N - i0)
        s[i0:i0 + m] += st[:m] * rng.uniform(0.6, 1.0)
    s += pan_st(lp(brown(N), 150) * 0.15, 0)
    finish("timelapse_whoosh_stream.wav", s * np.sin(np.pi * np.arange(N) / N)[:, None] ** 0.4, fade_out=0.15)

    # -- footsteps
    for v in range(3):
        finish(f"step_wood_{v + 1}.wav", footstep_wood(v), fade_out=0.05)
        finish(f"step_grass_{v + 1}.wav", footstep_grass(v), fade_out=0.05)
        finish(f"step_concrete_tunnel_{v + 1}.wav", tunnel_echo(footstep_concrete(v)), fade_out=0.15)
        finish(f"step_gravel_{v + 1}.wav", footstep_gravel(v), fade_out=0.05)

    # -- paper flick (cheque snap + rustle)
    N = n(0.4)
    t = np.arange(N) / SR
    snap = bp(white(N), 1500, 9000) * np.exp(-t / 0.012)
    crk = bp(white(N), 2000, 8000) * (lp(np.abs(white(N)), 400) * 6) ** 2 * np.exp(-(t - 0.02).clip(0) / 0.08) * 0.25
    body = bp(pink(N), 400, 1800) * np.exp(-t / 0.05) * 0.4
    finish("paper_flick.wav", snap + crk + body, fade_out=0.06)

    # -- fabric rustle (two swishes, head shake)
    N = n(0.8)
    t = np.arange(N) / SR
    e = np.exp(-((t - 0.15) / 0.07) ** 2) + 0.8 * np.exp(-((t - 0.45) / 0.08) ** 2)
    grain = 1 + 0.6 * lp(white(N), 60) * 6
    f = bp(pink(N), 600, 4500) * e * grain
    finish("fabric_rustle.wav", f, fade_out=0.08)

    # -- screen door: creak only (opening) and spring swing + slam
    finish("door_creak.wav", friction_creak(0.55, 480, rate=45) + 0.2 * friction_creak(0.55, 1200, rate=45),
           fade_out=0.08)
    N = n(1.4)
    out = np.zeros(N)
    spring = modal(n(0.6), [310, 655, 1012], [0.25, 0.15, 0.08], [0.5, 0.3, 0.15])
    spring *= 1 + 0.4 * np.sin(2 * np.pi * 9 * np.arange(n(0.6)) / SR)
    place(out, spring * 0.25, 0.0)
    place(out, friction_creak(0.32, 520, rate=55) * 0.5, 0.02)
    sw = bp(pink(n(0.35)), 150, 900) * np.hanning(n(0.35)) * 0.25  # air of the swing
    place(out, sw, 0.05)
    SLAM = 0.40  # slam time inside the file (seconds)
    Ls = n(0.9)
    slam = modal(Ls, [85, 140, 230, 390], [0.09, 0.06, 0.05, 0.03], [1.0, 0.7, 0.5, 0.3]) \
        + lp(white(Ls), 300) * np.exp(-np.arange(Ls) / SR / 0.02) * 2.0 \
        + bp(white(Ls), 1500, 5000) * np.exp(-np.arange(Ls) / SR / 0.03) * 0.25  # mesh rattle
    place(out, slam, SLAM)
    place(out, slam * 0.18, SLAM + 0.11)  # small bounce
    finish("door_spring_slam.wav", out, fade_out=0.15)

    # -- diesel machines
    def diesel(sec, f_fire, rough, lpf, rumble):
        N = n(sec)
        e = engine_tone(N, f_fire, harm=30, rough=rough, tilt=0.7, fluct=0.03)
        e = lp(e, lpf, order=3)
        r = lp(brown(N), 120) * rumble
        exhaust = bp(pink(N), 300, 2500) * 0.12 * (1 + 0.5 * np.sin(2 * np.pi * f_fire * np.arange(N) / SR))
        return e / np.std(e) + r / np.std(r) * rumble + exhaust

    def clank(N, rate, amp=0.5):
        out = np.zeros(N)
        t = 0.05
        while t < N / SR - 0.2:
            L = n(0.18)
            c = modal(L, [880, 1430, 2210, 3170], [0.05, 0.04, 0.03, 0.02], [1, 0.7, 0.5, 0.3], jitter=0.06)
            c += bp(white(L), 600, 3000) * np.exp(-np.arange(L) / SR / 0.01)
            place(out, c * amp * rng.uniform(0.6, 1.0), t)
            t += 1 / rate * rng.uniform(0.85, 1.15)
        return out

    N = n(4.0)
    exc = diesel(4.0, 36, 0.3, 900, 0.8) + clank(N, 3.2, 0.45)
    finish("excavator_idle_clank.wav", pan_st(exc, -0.2), fade_out=0.4)
    # hydraulic hiss + stop (bucket)
    N = n(1.0)
    t = np.arange(N) / SR
    hy = bp(white(N), 1500, 7000) * np.clip(t / 0.05, 0, 1) * np.exp(-((t - 0.25).clip(0)) / 0.06) * 0.25
    whine = np.sin(2 * np.pi * np.cumsum(420 + 60 * t) / SR) * np.clip(t / 0.05, 0, 1) * (t < 0.33) * 0.08
    stop = modal(N, [180, 410, 900], [0.06, 0.04, 0.03], [1, 0.5, 0.3]) * 0.0
    place(stop, modal(n(0.5), [160, 380, 950], [0.08, 0.05, 0.03], [1, 0.5, 0.25]) +
          lp(white(n(0.5)), 250) * np.exp(-np.arange(n(0.5)) / SR / 0.02), 0.32)
    finish("hydraulic_hiss_stop.wav", hy + lp(whine, 2000) + stop * 0.6, fade_out=0.1)
    N = n(4.0)
    dz = diesel(4.0, 27, 0.4, 600, 1.4) + clank(N, 2.4, 0.3)
    finish("bulldozer_rumble.wav", pan_st(dz, 0.15), fade_out=0.4)
    N = n(3.0)
    pav = diesel(3.0, 32, 0.25, 700, 1.0) * 0.6 + hp(pink(N), 1800) * 0.35 + bp(pink(N), 300, 1200) * 0.3
    finish("asphalt_paver.wav", pan_st(pav, 0.0), fade_out=0.4)
    # road roller: vibratory drum thumps (~ two heavy thumps + vibration)
    N = n(1.6)
    rr = np.zeros(N)
    for t0, g in [(0.0, 1.0), (0.42, 0.7)]:
        L = n(0.6)
        th = modal(L, [42, 63, 95], [0.12, 0.08, 0.05], [1, 0.6, 0.3], att=0.006) + lp(white(L), 150) * np.exp(-np.arange(L) / SR / 0.03) * 2
        place(rr, th * g, t0)
    vib = lp(brown(N), 70) * env_adsr(N, 0.05, 0.6) * 0.4
    finish("road_roller_thump.wav", rr + vib, fade_out=0.2)

    # -- spray paint hiss (with short can-tick start)
    N = n(1.3)
    t = np.arange(N) / SR
    e = np.clip(t / 0.03, 0, 1) * np.clip((1.25 - t) / 0.1, 0, 1)
    hs = bp(white(N), 2500, 11000) * e * (1 + 0.1 * lp(white(N), 15) * 5) + bp(pink(N), 800, 2500) * e * 0.15
    finish("spray_paint_hiss.wav", lp(hs, 12000), fade_out=0.08)

    # -- plate chatter (~1.6 s) and cup rattle
    def chatter(sec, freqs, rate, density_env, amp=1.0, decays=(0.03, 0.02, 0.015)):
        N = n(sec)
        out = np.zeros(N)
        t = 0.0
        while t < sec - 0.05:
            d = density_env(t / sec)
            if rng.random() < d:
                L = n(0.09)
                f0 = rng.choice(freqs) * rng.uniform(0.97, 1.03)
                tk = modal(L, [f0, f0 * 1.58, f0 * 2.31], decays, [1, 0.5, 0.3])
                tk += hp(white(L), 3000) * np.exp(-np.arange(L) / SR / 0.002) * 0.4
                place(out, tk * amp * rng.uniform(0.3, 1.0), t)
            t += 1 / rate * rng.uniform(0.5, 1.5)
        return out

    pl = chatter(1.6, [2300, 2750, 3300, 3900, 4600], 55, lambda u: np.sin(np.pi * min(u * 1.15, 1)) ** 0.7)
    pl += lp(brown(len(pl)), 60) * 0.03
    finish("plate_chatter.wav", pan_st(pl, -0.15), fade_out=0.15)
    cu = chatter(0.9, [1500, 1850, 2100], 30, lambda u: np.sin(np.pi * u) ** 0.8, decays=(0.05, 0.03, 0.02))
    finish("cup_rattle.wav", pan_st(cu, 0.2), fade_out=0.12)

    # -- picture frame: creak (nail/wire) and thud on wood
    finish("frame_creak.wav", friction_creak(0.45, 780, rate=35, wobble=0.4) * np.linspace(0.6, 1, n(0.45)),
           fade_out=0.08)
    L = n(0.7)
    th = modal(L, [120, 210, 340, 560, 900], [0.06, 0.05, 0.035, 0.025, 0.015], [1, 0.7, 0.5, 0.3, 0.2]) \
        + lp(white(L), 400) * np.exp(-np.arange(L) / SR / 0.012) * 1.5 \
        + bp(white(L), 2000, 6000) * np.exp(-np.arange(L) / SR / 0.004) * 0.3
    out = np.zeros(n(0.9))
    place(out, th, 0)
    place(out, th * 0.2, 0.085)  # little bounce
    finish("frame_thud.wav", out, fade_out=0.1)

    # -- car engine start + pull away (~4.5 s; catch at ~0.7 s)
    N = n(4.8)
    t = np.arange(N) / SR
    start = np.zeros(N)
    Lc = n(0.75)
    tc = np.arange(Lc) / SR
    crank = (np.sin(2 * np.pi * np.cumsum(180 + 30 * np.sin(2 * np.pi * 7 * tc)) / SR) * 0.25 +
             bp(white(Lc), 300, 2500) * 0.3) * (0.6 + 0.4 * np.sin(2 * np.pi * 7 * tc) ** 2)
    start[:Lc] = lp(crank, 3000) * np.hanning(Lc) ** 0.3
    rpm = np.interp(t, [0, 0.7, 0.9, 1.4, 2.0, 2.6, 2.75, 3.4, 4.8], [0, 0, 70, 45, 45, 95, 70, 100, 110])
    eng = engine_tone(N, np.maximum(rpm, 1), harm=14, rough=0.2)
    eng = lp(eng, 1500) * np.clip((t - 0.68) / 0.05, 0, 1)
    load = np.interp(t, [0, 2.0, 2.6, 4.8], [0.5, 0.5, 1.0, 1.0])
    tyre_n = bp(pink(N), 200, 2500) * np.clip((t - 2.0) / 1.2, 0, 1) * 0.4
    dist = np.interp(t, [0, 2.0, 4.8], [1, 1, 5.0])
    y = (eng * load / np.std(eng[n(1):]) + tyre_n / np.std(tyre_n[n(3):])) / dist + start * 1.5
    y = lp(y, 5000)
    finish("car_start_pull_away.wav", pan_st(y, np.interp(t, [0, 2, 4.8], [0.1, 0.1, 0.5])), fade_out=0.6)

    # -- tyre roll on asphalt (3 s steady, close)
    N = n(3.0)
    tr = bp(pink(N), 120, 1800) + 0.3 * bp(pink(N), 1800, 5000) + 0.5 * lp(brown(N), 90)
    tr *= 1 + 0.08 * np.sin(2 * np.pi * 9 * np.arange(N) / SR)  # wheel rotation
    pebbles = np.zeros(N)
    for _ in range(25):
        L = n(0.004)
        place(pebbles, bp(white(L + 32), 2000, 6000)[32:] * np.hanning(L) * 0.6, rng.uniform(0, 2.9))
    finish("tyre_roll_asphalt.wav", pan_st(tr / np.std(tr) + pebbles * 4, 0.1), fade_in=0.2, fade_out=0.5)

    # -- birdsong ambience (light, 10 s loop-ish)
    N = n(10.0)
    amb = pan_st(circ(lp, pink(N), 600) * 0.05, 0.0)

    def chirp(kind):
        if kind == 0:  # quick up-sweep "tsip"
            L = n(rng.uniform(0.06, 0.11)); tt = np.arange(L) / SR
            f = np.linspace(rng.uniform(3200, 4200), rng.uniform(5200, 6800), L)
        elif kind == 1:  # down-slur "tew"
            L = n(rng.uniform(0.12, 0.2)); tt = np.arange(L) / SR
            f = np.linspace(rng.uniform(3600, 4500), rng.uniform(2200, 2900), L)
        else:  # trill
            L = n(rng.uniform(0.25, 0.5)); tt = np.arange(L) / SR
            f = rng.uniform(3800, 5200) + 900 * np.sin(2 * np.pi * rng.uniform(18, 28) * tt)
        ph = 2 * np.pi * np.cumsum(f) / SR
        y = (np.sin(ph) + 0.12 * np.sin(2 * ph)) * np.hanning(L) ** 1.5
        return y

    tt = 0.3
    while tt < 9.6:
        bird = rng.integers(0, 3)
        p = [-0.6, 0.4, 0.8][bird]
        g = [0.8, 0.5, 0.35][bird]
        phrase = rng.integers(2, 5)
        for k in range(phrase):
            c = chirp(rng.choice([0, 1, 2], p=[0.5, 0.3, 0.2])) * g
            st = pan_st(c, p)
            idx = (n(tt) + np.arange(len(st))) % N  # circular -> seamless loop
            amb[idx] += st
            tt += len(c) / SR + rng.uniform(0.05, 0.15)
        tt += rng.uniform(0.6, 1.8)
    # circular reverb: convolve three tiled copies and keep the middle one
    ir = reverb_ir(1.2, 0.02, 5000)
    tiled = np.concatenate([amb, amb, amb], 0)
    wet = np.stack([signal.fftconvolve(tiled[:, ch], ir[:, ch])[N:2 * N] for ch in range(2)], 1)
    amb = 0.65 * amb + 0.35 * 2.5 * wet
    finish("birdsong_loop.wav", amb, loop=True, peak_db=-3)

    # -- interior room tone (very low, no hiss: low-passed)
    N = n(10.0)
    rt = circ(lp, brown(N), 180, order=3) + 0.3 * circ(bp, pink(N), 100, 400)
    finish("room_tone_loop.wav", pan_st(rt, 0), loop=True, peak_db=-6)


if __name__ == "__main__":
    build()
