"""WorldWalker v001: duck the SFX bed under the VO and write (a) review/sfx_mix.wav (SFX only, ducked, aligned to frame 1)
and (b) the VO+SFX mix for the preview.  python3 -I 07_mix.py sfx_raw.wav vo48.wav sfx_mix.wav vo_sfx.wav"""
import sys, wave
import numpy as np
def rd(p):
    w = wave.open(p); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768; return x, w.getframerate()
sfx, sr = rd(sys.argv[1]); vo, sr2 = rd(sys.argv[2]); assert sr == sr2
n = max(len(sfx), len(vo)); sfx = np.pad(sfx, (0, n - len(sfx))); vo = np.pad(vo, (0, n - len(vo)))
win = int(0.05 * sr); env = np.sqrt(np.convolve(vo ** 2, np.ones(win) / win, mode='same'))
speech = (env > 0.02).astype(np.float32)
sm = int(0.15 * sr); speech = np.convolve(speech, np.ones(sm) / sm, mode='same')
duck = 1.0 - 0.5 * np.clip(speech, 0, 1)          # -6 dB under the words
out = sfx * duck
vpk = np.max(np.abs(vo)); target = vpk * 10 ** (-12 / 20)   # SFX peaks 12 dB under the voice peak
out *= target / (np.max(np.abs(out)) + 1e-9)
def wr(p, x):
    with wave.open(p, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())
wr(sys.argv[3], out); wr(sys.argv[4], vo + out)
print("MIX voice peak dBFS %.1f, SFX peak dBFS %.1f" % (20 * np.log10(vpk), 20 * np.log10(np.max(np.abs(out)) + 1e-9)))
