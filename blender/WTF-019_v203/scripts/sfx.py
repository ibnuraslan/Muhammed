"""WTF-019 SFX: every cue has its source on screen at that moment (LESSONS Dec 16): bubbles, the charging orca's whoosh, the ram,
the surface break, the juvenile's blow, the breach exit and re-entry splashes. CC0 Freesound clips in ../sfx (credits in CREDITS.md).
No bed, no hiss, no decorative sounds. Mix peak -6 dBFS, SFX about 6 dB under the VO.
python3 sfx.py SFX_DIR VO.mp3 OUT.wav   (cue times = VO seconds; the film is built to the VO)"""
import sys, os, subprocess, numpy as np, wave
SR = 48000
CLIPS, VO, OUT = sys.argv[1:4]
END = 30.92
def dec(p):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'], check=True, capture_output=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float64) / 32768
def norm(x): pk = np.abs(x).max(); return x / pk if pk else x
def fade(x, a=0.005, r=0.25):
    x = x.copy(); na = int(a * SR); nr = min(len(x), int(r * SR)); x[:na] *= np.linspace(0, 1, na); x[-nr:] *= np.linspace(1, 0, nr); return x
def lowpass(x, k=9): return np.convolve(x, np.ones(k) / k, 'same')       # muffled = underwater
N = int(END * SR); bus = np.zeros(N)
vo = dec(VO); VOPK = np.abs(vo).max()
cl = {k: dec(os.path.join(CLIPS, k + '.mp3')) for k in ('whoosh_pass', 'swish', 'bubbles', 'impact', 'splash_big', 'splash', 'splash2', 'prop_whoosh')}
def put(name, t, g, dur=None, uw=False):
    x = cl[name]
    if dur: x = x[:int(dur * SR)]
    if uw: x = lowpass(x)
    x = fade(norm(x)) * g * VOPK; i = int(t * SR); j = min(N, i + len(x)); bus[i:j] += x[:j - i]
CUES = [  # (s, clip, gain x VO peak, dur, underwater)
 (0.00, 'bubbles', 0.32, 1.6, True), (0.02, 'impact', 0.22, 0.6, True),        # jaws clamp the tail, bubble burst (frame 1)
 (1.35, 'bubbles', 0.22, 1.0, True),                                         # the yank
 (5.70, 'prop_whoosh', 0.30, None, True),                                    # charger sweeping toward the camera
 (7.60, 'swish', 0.22, None, False),                                         # camera whip to the side
 (8.78, 'bubbles', 0.30, 1.4, True),                                         # jaws release the fish
 (10.05, 'whoosh_pass', 0.36, None, True),                                   # charger's final dash
 (10.93, 'impact', 0.62, 2.2, True), (10.98, 'bubbles', 0.36, 2.5, True),    # SLAM, the fish bursts
 (12.15, 'swish', 0.16, None, True),                                         # the cloud flies past the camera
 (17.22, 'swish', 0.15, None, True), (18.42, 'swish', 0.15, None, True),     # juvenile snaps at pieces
 (19.05, 'bubbles', 0.18, 1.0, True),
 (20.22, 'splash', 0.34, None, False),                                       # camera breaks the surface
 (23.00, 'splash2', 0.30, 1.2, False),                                       # juvenile surfaces and blows
 (26.72, 'splash', 0.48, None, False),                                       # breach: exits the water
 (27.93, 'splash_big', 0.58, None, False),                                   # breach: re-entry
]
for t, n, g, d, u in CUES: put(n, t, g, d, u)
mix = bus.copy(); mix[:min(N, len(vo))] += vo[:N]
mix = mix * (0.47 / np.abs(mix).max())         # peak -6.6 dBFS (director rule: <= -6 dB, strictly under)
st = np.repeat((mix * 32767).astype(np.int16)[:, None], 2, 1)
with wave.open(OUT, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes())
print('MIX', OUT, len(CUES), 'cues', round(len(mix) / SR, 2), 's')
