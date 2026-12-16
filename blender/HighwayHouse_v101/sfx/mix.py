#!/usr/bin/env python3
"""C32 SFX cue mixer.

usage:
  python3 mix.py cues.json out.wav [total_seconds=42.4]
  python3 mix.py cues.json out.wav 42.4 --vo VO.mp3 [--vo_db 0] [--duck_db 4]

Output: stereo, 48 kHz, 16-bit WAV of exactly total_seconds, soft-limited to -1 dBFS.

cues.json is either a list of cues or {"fps":60, "kit":"kit", "cues":[...]}.
Frames are 60 fps, 1-based: t = (frame - 1) / 60.  Kit paths are relative to cues.json.

One-shot cue:
  {"sound": "car_passby.wav", "frame": 120, "gain_db": -12,
   "sync": 2.0,        # optional: second INSIDE the file that lands on `frame` (default 0)
   "dur": null,        # optional: play only this many seconds of the file (from file start)
   "fade_out": 0.1,    # optional: fade at the end of dur (s)
   "after": 175,       # optional: mute everything before this frame (hard cut in)
   "until": 434,       # optional: mute everything from this frame on (hard cut out)
   "lowpass": 2500,    # optional: low-pass Hz (e.g. heard through a window)
   "pan": 0.0}         # optional: -1 left .. +1 right
Loop bed:
  {"sound": "traffic_bed_loop.wav", "loop": true, "start": 40, "end": 174, "gain_db": -23,
   "gain_end_db": -20, # optional linear-in-dB ramp across the bed
   "fade_in": 1.5, "fade_out": 0.05, "lowpass": null, "pan": 0.0}
Any other keys (e.g. "note") are ignored.
"""
import json, os, subprocess, sys
import numpy as np
from scipy import signal
from scipy.io import wavfile
from scipy.ndimage import maximum_filter1d, uniform_filter1d

SR = 48000
FPS = 60


def frame_to_sample(f, fps=FPS):
    return int(round((f - 1) / fps * SR))


def load_wav(path, cache={}):
    if path in cache:
        return cache[path]
    sr, x = wavfile.read(path)
    if x.dtype == np.int16:
        x = x.astype(np.float64) / 32768
    elif x.dtype == np.int32:
        x = x.astype(np.float64) / 2147483648
    else:
        x = x.astype(np.float64)
    if x.ndim == 1:
        x = np.stack([x, x], 1)
    x = x[:, :2]
    if sr != SR:
        g = np.gcd(sr, SR)
        x = signal.resample_poly(x, SR // g, sr // g, axis=0)
    cache[path] = x
    return x


def fade(x, fi, fo):
    N = len(x)
    fi, fo = min(int(fi * SR), N // 2), min(int(fo * SR), N // 2)
    if fi > 0:
        x[:fi] *= (np.sin(np.linspace(0, np.pi / 2, fi)) ** 2)[:, None]
    if fo > 0:
        x[-fo:] *= (np.cos(np.linspace(0, np.pi / 2, fo)) ** 2)[:, None]
    return x


def apply_pan(x, p):
    if not p:
        return x
    th = (p + 1) * np.pi / 4
    m = x.mean(1)
    side = x[:, 0] - x[:, 1]
    # keep stereo image, tilt balance with equal-power law
    return np.stack([m * np.cos(th) * np.sqrt(2) + side / 2 * (1 - abs(p)),
                     m * np.sin(th) * np.sqrt(2) - side / 2 * (1 - abs(p))], 1)


def gate(buf_len, after, until, fps):
    """multiplicative window for after/until with 20 ms ramps."""
    w = np.ones(buf_len)
    r = int(0.02 * SR)
    if after is not None:
        a = frame_to_sample(after, fps)
        w[:max(a, 0)] = 0
        seg = w[a:a + r]
        seg *= np.linspace(0, 1, len(seg))
    if until is not None:
        u = frame_to_sample(until, fps)
        w[max(u, 0):] = 0
        lo = max(u - r, 0)
        w[lo:u] *= np.linspace(1, 0, u - lo)
    return w


def render(cues, kit_dir, total_s, fps=FPS):
    N = int(round(total_s * SR))
    bus = np.zeros((N, 2))
    for i, c in enumerate(cues):
        path = os.path.join(kit_dir, c["sound"])
        src = load_wav(path)
        g = 10 ** (c.get("gain_db", 0) / 20)
        if c.get("loop"):
            s0, s1 = frame_to_sample(c["start"], fps), frame_to_sample(c["end"], fps)
            L = max(s1 - s0, 0)
            reps = int(np.ceil(L / len(src))) + 1
            # random-ish but deterministic offset so repeated beds don't phase-align
            off = (i * 7919 * 13) % len(src)
            x = np.tile(src, (reps + 1, 1))[off:off + L].copy()
            if c.get("gain_end_db") is not None:
                gdb = np.linspace(c.get("gain_db", 0), c["gain_end_db"], L)
                x *= (10 ** (gdb / 20))[:, None]
            else:
                x *= g
            x = fade(x, c.get("fade_in", 0.05), c.get("fade_out", 0.1))
            start = s0
        else:
            x = src.copy()
            if c.get("dur"):
                x = x[: int(c["dur"] * SR)]
            x = fade(x, 0.0, c.get("fade_out") or 0.0) if c.get("dur") or c.get("fade_out") else x
            x *= g
            start = frame_to_sample(c["frame"], fps) - int(round(c.get("sync", 0) * SR))
        if c.get("lowpass"):
            sos = signal.butter(2, c["lowpass"], fs=SR, output="sos")
            x = signal.sosfilt(sos, x, axis=0)
        x = apply_pan(x, c.get("pan", 0))
        a, b = max(start, 0), min(start + len(x), N)
        if b <= a:
            continue
        seg = x[a - start:b - start]
        if c.get("after") is not None or c.get("until") is not None:
            w = gate(N, c.get("after"), c.get("until"), fps)[a:b]
            seg = seg * w[:, None]
        bus[a:b] += seg
    return bus


def soft_limit(x, ceiling_db=-1.0, look_ms=3.0, release_ms=80.0):
    """look-ahead peak limiter + tanh safety, never exceeds the ceiling."""
    ceil = 10 ** (ceiling_db / 20)
    peak = np.abs(x).max(1)
    k = max(int(look_ms * SR / 1000), 1)
    env = maximum_filter1d(peak, size=2 * k + 1)
    gain = np.minimum(1.0, ceil / np.maximum(env, 1e-9))
    # smooth: hold minima, then release (one-pole, computed on a 1 ms grid)
    gain = -maximum_filter1d(-gain, size=2 * k + 1)
    step = SR // 1000
    gd = gain[: len(gain) // step * step].reshape(-1, step).min(1)
    if len(gain) % step:
        gd = np.append(gd, gain[len(gd) * step:].min())
    rel = np.exp(-1.0 / release_ms)
    sm = np.empty_like(gd)
    cur = 1.0
    for i, v in enumerate(gd):
        cur = v if v < cur else v + (cur - v) * rel
        sm[i] = cur
    smooth = np.repeat(sm, step)[: len(gain)]
    smooth = uniform_filter1d(smooth, size=k)
    smooth = np.minimum(smooth, gain)
    y = x * smooth[:, None]
    # safety knee: anything above 0.9*ceil gets tanh-squashed into the ceiling
    t = 0.9 * ceil
    a = np.abs(y)
    over = a > t
    y[over] = np.sign(y[over]) * (t + (ceil - t) * np.tanh((a[over] - t) / (ceil - t)))
    return y


def decode(path):
    """decode any audio file to 48 kHz stereo float; mono is duplicated at the same
    sample level (ffmpeg's own -ac 2 upmix would drop it by 3 dB)."""
    ch = int(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries",
                             "stream=channels", "-of", "csv=p=0", path],
                            check=True, stdout=subprocess.PIPE, text=True).stdout.strip() or 2)
    ch = 1 if ch == 1 else 2
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", str(ch), "-ar", str(SR), "-"],
                         check=True, stdout=subprocess.PIPE).stdout
    x = np.frombuffer(raw, dtype=np.float32).reshape(-1, ch).astype(np.float64)
    return np.repeat(x, 2, axis=1) if ch == 1 else x


def duck_curve(vo, N, duck_db=4.0, thresh_db=-32.0, attack_ms=40, release_ms=350):
    """gain curve (linear) for SFX: -duck_db while the VO is speaking."""
    step = SR // 1000  # 1 ms grid
    m = np.abs(vo).max(1)
    m = np.pad(m, (0, max(N - len(m), 0)))[:N]
    M = len(m) // step
    rms = np.sqrt(np.maximum(uniform_filter1d((m[: M * step] ** 2).reshape(M, step).mean(1), size=30), 0))
    ref = np.percentile(rms[rms > 0], 99) if (rms > 0).any() else 1
    db = 20 * np.log10(rms / ref + 1e-9)
    speech = np.clip((db - thresh_db) / 6.0, 0, 1)  # soft knee over 6 dB
    a, r = np.exp(-1 / attack_ms), np.exp(-1 / release_ms)
    out = np.empty(M)
    cur = 0.0
    for i, v in enumerate(speech):
        cur = v + (cur - v) * (a if v > cur else r)
        out[i] = cur
    g = 10 ** (-duck_db * out / 20)
    g = np.repeat(g, step)
    return np.pad(g, (0, N - len(g)), constant_values=g[-1] if len(g) else 1)[:N]


def write(path, x):
    wavfile.write(path, SR, (np.clip(x, -1, 1) * 32767).round().astype(np.int16))


def main(argv):
    args, opts, i = [], {}, 0
    while i < len(argv):
        if argv[i].startswith("--"):
            opts[argv[i][2:]] = argv[i + 1]
            i += 2
        else:
            args.append(argv[i])
            i += 1
    if len(args) < 2:
        sys.exit(__doc__)
    cue_path, out = args[0], args[1]
    total = float(args[2]) if len(args) > 2 else 42.4
    data = json.load(open(cue_path))
    if isinstance(data, dict):
        fps, kit, cues = data.get("fps", FPS), data.get("kit", "kit"), data["cues"]
    else:
        fps, kit, cues = FPS, "kit", data
    kit_dir = os.path.join(os.path.dirname(os.path.abspath(cue_path)), kit)
    sfx = render(cues, kit_dir, total, fps)
    N = len(sfx)
    if "vo" in opts:
        vo = decode(opts["vo"])
        vo = np.pad(vo, ((0, max(N - len(vo), 0)), (0, 0)))[:N] * 10 ** (float(opts.get("vo_db", 0)) / 20)
        g = duck_curve(vo, N, float(opts.get("duck_db", 4)))
        mix = vo + soft_limit(sfx) * g[:, None]
    else:
        mix = sfx
    mix = soft_limit(mix)
    write(out, mix)
    print(f"wrote {out}: {N / SR:.3f} s, {len(cues)} cues, peak {20 * np.log10(np.abs(mix).max() + 1e-12):.2f} dBFS")


if __name__ == "__main__":
    main(sys.argv[1:])
