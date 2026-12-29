"""WTF-012 SFX: every cue has its source on screen (LESSONS Dec 16). Retro game sounds and electrode zaps are SYNTHESISED here
(original, no licence); whoosh/cloth/pop clips are the CC0 Freesound files used in ESC-003 (credits in CREDITS.md).
python3 sfx.py CLIP_DIR VO.mp3 OUT.wav  (cue times = VO seconds; the film is built to the VO)"""
import sys, os, subprocess, numpy as np, wave
SR = 48000
CLIPS, VO, OUT = sys.argv[1:4]
END = 36.62   # film 34.62 s + 2 s end card (silence)
rng = np.random.default_rng(3)
def env(n, a=0.004, r=0.05):
    e = np.ones(n); na = int(a * SR); nr = int(r * SR)
    e[:na] = np.linspace(0, 1, na); e[-nr:] *= np.linspace(1, 0, nr); return e
def sq(freqs):
    ph = np.cumsum(2 * np.pi * freqs / SR); return np.sign(np.sin(ph)) * 0.5 + np.sin(ph) * 0.5
def laser(d=0.22):
    n = int(d * SR); f = np.geomspace(1800, 160, n); return sq(f) * env(n, 0.002, 0.08) * np.linspace(1, 0.3, n)
def splat(d=0.35):
    n = int(d * SR); x = rng.standard_normal(n); k = np.exp(-np.linspace(0, 9, n))
    lp = np.convolve(x, np.ones(18) / 18, 'same'); f = np.geomspace(300, 60, n)
    return (lp * 1.6 + 0.6 * np.sin(np.cumsum(2 * np.pi * f / SR))) * k
def spawn(d=0.45):
    n = int(d * SR); seg = n // 3; out = []
    for fq in (520, 780, 1040): out.append(sq(np.full(seg, fq)) * env(seg, 0.002, 0.03))
    return np.concatenate(out) * 0.7
def boot(d=0.9):
    notes = (392, 523, 659, 784); seg = int(d * SR) // 4
    return np.concatenate([sq(np.full(seg, fq)) * env(seg, 0.003, 0.05) for fq in notes]) * 0.6
def step8(d=0.06):
    n = int(d * SR); return rng.standard_normal(n) * np.exp(-np.linspace(0, 12, n)) * 0.5
def zap(d=0.28):
    n = int(d * SR); x = rng.standard_normal(n); crackle = (rng.random(n) < 0.04) * rng.standard_normal(n) * 3
    hp = x - np.convolve(x, np.ones(6) / 6, 'same'); tone = np.sin(2 * np.pi * np.cumsum(np.geomspace(2400, 900, n)) / SR)
    return (hp * 0.5 + crackle * 0.4 + tone * 0.35) * env(n, 0.002, 0.12)
def blip(d=0.08):
    n = int(d * SR); return np.sin(2 * np.pi * 1320 * np.arange(n) / SR) * env(n, 0.002, 0.04) * 0.6
def dec(p):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'], check=True, capture_output=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float64) / 32768
def norm(x): pk = np.abs(x).max(); return x / pk if pk else x
N = int(END * SR) + SR // 2; bus = np.zeros(N)
VOPK = 1.0
def lp(x, n=6): return np.convolve(x, np.ones(n) / n, 'same')   # v202: soften the square-wave synths (4 kHz band)
def put(x, t, g):
    i = int(t * SR); x = norm(x) * g * VOPK; j = min(N, i + len(x)); bus[i:j] += x[:j - i]
G = {'game': 0.25, 'zap': 0.22, 'blip': 0.15, 'whoosh': 0.30, 'cloth': 0.35, 'pop': 0.25}   # v202: bright SFX -6 dB (director, 4 kHz band)   # x VO peak: SFX ~6 dB under the VO
CUES = [  # (time s, sound, gain key) -- source on screen at that moment
 (6.55, boot(), 'game'), (8.80, spawn(), 'game'),                                   # game monitor boots / enemy appears
 (11.65, zap(), 'zap'), (12.05, zap(), 'zap'), (12.45, zap(), 'zap'),              # electrode groups light on the chip (in frame)
 (14.62, blip(), 'blip'), (15.22, blip(), 'blip'), (15.82, blip(), 'blip'),        # culture monitor spikes (in frame behind MAIN)
 (17.64, step8(), 'game'), (17.82, step8(), 'game'), (18.0, step8(), 'game'), (18.18, step8(), 'game'),   # in-game steps
 (18.40, laser(), 'game'), (18.55, splat(), 'game'), (21.98, laser(), 'game'), (22.05, splat(), 'game'),
 (22.56, laser(), 'game'), (22.62, splat(), 'game'),
]
VOPK = np.abs(dec(VO)).max()
cl = {k: dec(os.path.join(CLIPS, k + '.mp3')) for k in ('whoosh', 'cloth', 'pop')}
for t in (2.25, 10.75, 13.05, 19.35, 23.45, 25.95, 27.95, 29.75, 31.55, 34.15): CUES.append((t, cl['whoosh'], 'whoosh'))   # v203 camera moves (inserts are zooms: no whoosh)
for t in (19.6, 22.15, 28.3, 31.4, 33.4, 34.9): CUES.append((t, cl['cloth'], 'cloth'))   # hands up, fist pump, 'never' sweep, CEO raises/lowers the tube, MAIN's gesture   # hands up, fist pump, 'never' sweep, CEO lifts + offers the tube                                                   # hands up, fist pump, CEO wave
for t in (): CUES.append((t, cl['pop'], 'pop'))   # v204: no pops (no numbers, no crosses)
for t, x, g in CUES: put(lp(x) if g in ('game', 'zap', 'blip') else x, t, G[g])
vo = dec(VO); mix = bus.copy(); mix[:min(N, len(vo))] += vo[:N]
mix = mix * (0.447 / np.abs(mix).max())        # v202: peak -7 dBFS
st = np.repeat((mix * 32767).astype(np.int16)[:, None], 2, 1)
with wave.open(OUT, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes())
print('MIX', OUT, len(CUES), 'cues', round(len(mix) / SR, 2), 's')
