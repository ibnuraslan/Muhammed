#!/usr/bin/env python3
"""QC for the final mix.
usage: python3 check_mix.py MIX.wav MIX.mp3 build/stem_vo.wav build/stem_sfx.wav [VO.words.json]

Prints: exact length of the WAV and the decoded MP3 (must be 2574/60 = 42.9 s), ffmpeg ebur128
integrated loudness + true peak of both, and the VO-over-SFX margin: K-weighted (BS.1770)
400 ms windows where the VO is speaking (window centre inside a word of
VO.words.json and VO window within 12 dB of the median speech level, else VO within 20 dB
of its loudest window); the SFX bus must sit >= 4 dB under the VO in each.
Exit code 1 if a check fails.
"""
import re, subprocess, sys
import numpy as np
from scipy import signal
from scipy.io import wavfile

SR = 48000
NS = 2059200


def ebur(path):
    e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", "ebur128=peak=true",
                        "-f", "null", "-"], capture_output=True, text=True).stderr
    s = e[e.rfind("Summary:"):]
    return float(re.search(r"I:\s+(-?[\d.]+) LUFS", s).group(1)), float(re.search(r"Peak:\s+(-?[\d.]+) dBFS", s).group(1))


def nsamples(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True).stdout
    return len(raw) // 2


def kweight(x):
    # BS.1770 K-weighting at 48 kHz
    b1, a1 = [1.53512485958697, -2.69169618940638, 1.19839281085285], [1.0, -1.69065929318241, 0.73248077421585]
    b2, a2 = [1.0, -2.0, 1.0], [1.0, -1.99004745483398, 0.99007225036621]
    return signal.lfilter(b2, a2, signal.lfilter(b1, a1, x, axis=0), axis=0)


def win_db(x, w=int(0.4 * SR), hop=int(0.1 * SR)):
    p = (kweight(x) ** 2).sum(1)
    c = np.concatenate([[0], np.cumsum(p)])
    idx = np.arange(0, len(p) - w, hop)
    return 10 * np.log10((c[idx + w] - c[idx]) / w + 1e-12), idx


def rd(p):
    sr, x = wavfile.read(p)
    return x.astype(np.float64) / 32768


ok = True
mix_wav, mix_mp3, vo, sfx = sys.argv[1:5]
for p in (mix_wav, mix_mp3):
    n = nsamples(p)
    I, tp = ebur(p)
    good = abs(n - NS) <= (0 if p.endswith(".wav") else 48) and tp <= -1.0 and abs(I + 14) <= 1.0
    ok &= good
    print(f"{p.split('/')[-1]}: {n} samples = {n / SR:.4f} s, I {I:.1f} LUFS, true peak {tp:.1f} dBTP  {'OK' if good else 'FAIL'}")
dv, idx = win_db(rd(vo))
ds, _ = win_db(rd(sfx))
if len(sys.argv) > 5:
    import json
    words = json.load(open(sys.argv[5]))
    mid = (idx + int(0.2 * SR)) / SR
    speech = np.zeros(len(mid), bool)
    for a, b, _ in words:
        speech |= (mid >= a + 0.05) & (mid <= b - 0.05)
    speech &= dv >= np.median(dv[speech]) - 12   # audible speech, not pauses inside a word span
else:
    speech = dv > dv.max() - 20
m = dv[speech] - ds[speech]
worst = np.argsort(m)[:5]
print(f"VO-over-SFX margin in {speech.sum()} speech windows: min {m.min():.1f} dB, 5th pct {np.percentile(m, 5):.1f} dB, "
      f"median {np.median(m):.1f} dB  {'OK' if m.min() >= 4 else 'FAIL'}")
print("  tightest windows (frame: margin):", ", ".join(
    f"f{1 + round(idx[speech][i] / SR * 60)}: {m[i]:.1f}" for i in worst))
ok &= m.min() >= 4
sys.exit(0 if ok else 1)
