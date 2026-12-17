#!/usr/bin/env python3
"""Trim the CC0 library clips named in sfx_map.json into sfx/kit/ (git-ignored).

usage: python3 build_kit.py            (run fetch_lib.sh first)

Each kit clip = source[start : start+dur] (+ optional ffmpeg filter "af"), 48 kHz stereo 16-bit,
4 ms fade-in / short fade-out (or "fade_in"/"fade_out" s from the map).  One-shots are peak-normalised to -1 dBFS, beds (loops) are
RMS-normalised to -20 dBFS with 0.5 s fades, so the cue gains in cues.json set the real level.
Writes kit/SYNC.json: the second inside each one-shot that should land on the cue frame.
"""
import json, os, subprocess, sys, wave
import numpy as np

SR = 48000
HERE = os.path.dirname(os.path.abspath(__file__))


def dec(path, start, dur, af=None):
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{start}", "-t", f"{dur}", "-i", path]
    if af:
        cmd += ["-af", af]
    cmd += ["-f", "s16le", "-ac", "2", "-ar", str(SR), "-"]
    raw = subprocess.run(cmd, check=True, capture_output=True).stdout
    return np.frombuffer(raw, np.int16).reshape(-1, 2).astype(np.float64) / 32768


def env10(x):
    k = int(0.01 * SR)
    n = len(x) // k
    return np.sqrt((x[: n * k].max(1).reshape(n, k) ** 2).mean(1))


def write(path, y):
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(y, -1, 1) * 32767).round().astype(np.int16).tobytes())


def main():
    m = json.load(open(os.path.join(HERE, "sfx_map.json")))
    out = os.path.join(HERE, "kit")
    os.makedirs(out, exist_ok=True)
    sync = {}
    for name, s in m.items():
        if name.startswith("_"):
            continue
        src = os.path.join(HERE, "lib_raw", s["src"].replace("/", "_"))
        if not os.path.exists(src):
            sys.exit(f"missing {src}: run fetch_lib.sh")
        x = dec(src, s.get("start", 0), s.get("dur", 30), s.get("af"))
        if s.get("bed"):
            rms = np.sqrt((x ** 2).mean()) + 1e-9
            y = x * (10 ** (-20 / 20) / rms)
            f = int(0.5 * SR)
            y[:f] *= np.linspace(0, 1, f)[:, None]
            y[-f:] *= np.linspace(1, 0, f)[:, None]
            pk = np.abs(y).max()
            if pk > 0.89:
                y *= 0.89 / pk
            write(os.path.join(out, name + ".wav"), y)
            continue
        y = x / max(1e-6, np.abs(x).max()) * 0.89  # -1 dBFS peak
        fi, fo = int(s.get("fade_in", 0.004) * SR), int(s.get("fade_out", min(0.12, len(y) / SR / 4)) * SR)
        y[:fi] *= (np.linspace(0, 1, fi) ** 2)[:, None]
        y[-fo:] *= (np.linspace(1, 0, fo) ** 2)[:, None]
        e = env10(y)
        sp = s.get("sync", 0.0)
        if sp == "peak":
            sp = int(np.argmax(e[:30])) * 0.01
        elif sp == "max":
            sp = int(np.argmax(e)) * 0.01
        sync[name] = round(float(sp), 3)
        write(os.path.join(out, name + ".wav"), y)
    json.dump(sync, open(os.path.join(out, "SYNC.json"), "w"), indent=1, sort_keys=True)
    print(f"kit: {len(m) - 1} clips -> {out}")


if __name__ == "__main__":
    main()
