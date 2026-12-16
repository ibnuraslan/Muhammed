"""Original synthesized whooshes (own work, CC0). usage: synth_whoosh.py <libdir> <rows.jsonl>"""
import sys, os, json, subprocess, hashlib, numpy as np
from scipy.signal import stft, istft
LIB, ROWS = sys.argv[1:3]
SR = 44100
rng = np.random.default_rng(20261216)

def whoosh(dur, f0, f1, f2, bw_oct, peak_pos, attack_curve, release_curve, air=0.0):
    n = int(dur * SR)
    noise = rng.standard_normal(n + 4096)
    f, t, Z = stft(noise, SR, nperseg=1024, noverlap=768)
    tt = np.clip(t / dur, 0, 1)
    # centre frequency: f0 -> f1 at the peak -> f2 at the end (log interpolation)
    fc = np.where(tt < peak_pos, np.exp(np.log(f0) + (np.log(f1) - np.log(f0)) * (tt / peak_pos)),
                  np.exp(np.log(f1) + (np.log(f2) - np.log(f1)) * ((tt - peak_pos) / max(1e-6, 1 - peak_pos))))
    env = np.where(tt < peak_pos, (tt / peak_pos) ** attack_curve, ((1 - tt) / max(1e-6, 1 - peak_pos)) ** release_curve)
    env = np.nan_to_num(env)
    lf = np.log2(np.maximum(f, 1.0))[:, None]
    mask = np.exp(-0.5 * ((lf - np.log2(fc)[None, :]) / bw_oct) ** 2)
    mask += air * np.exp(-0.5 * ((lf - np.log2(np.minimum(fc * 4, 14000))[None, :]) / (bw_oct * 1.5)) ** 2)
    pink = 1 / np.sqrt(np.maximum(f, 20.0))[:, None]
    Z2 = Z * mask * pink * env[None, :]
    _, y = istft(Z2, SR, nperseg=1024, noverlap=768)
    y = y[:n]
    fade = int(0.01 * SR); y[:fade] *= np.linspace(0, 1, fade); y[-fade:] *= np.linspace(1, 0, fade)
    return y / (np.max(np.abs(y)) + 1e-9) * 10 ** (-1 / 20)

PRESETS = [  # name, count, duration range, f0,f1,f2 ranges, bw, peak, attack, release, air
    ('swish-quick', 16, (0.22, 0.45), (500, 900), (1800, 3500), (700, 1200), (0.5, 0.8), (0.55, 0.7), (1.5, 2.5), (1.5, 3.0), (0.0, 0.3)),
    ('swish-soft', 12, (0.4, 0.8), (250, 450), (700, 1300), (250, 500), (0.6, 0.9), (0.45, 0.6), (1.5, 2.0), (1.5, 2.5), (0.0, 0.15)),
    ('camera-move', 16, (1.0, 2.2), (150, 300), (600, 1400), (200, 400), (0.7, 1.0), (0.5, 0.65), (1.6, 2.4), (1.8, 2.6), (0.05, 0.2)),
    ('passby', 12, (0.8, 1.6), (300, 600), (1500, 3000), (250, 500), (0.5, 0.8), (0.45, 0.55), (2.5, 3.5), (2.5, 3.5), (0.1, 0.3)),
    ('transition-airy', 12, (0.6, 1.2), (1500, 2500), (4000, 8000), (1500, 3000), (0.6, 0.9), (0.5, 0.65), (1.5, 2.2), (1.5, 2.5), (0.0, 0.1)),
    ('riser', 8, (1.2, 2.5), (200, 400), (3000, 6000), (3000, 6000), (0.6, 0.9), (0.94, 0.97), (2.0, 3.0), (0.6, 1.0), (0.1, 0.3)),
    ('deep-whoomp', 8, (0.5, 1.0), (80, 140), (250, 450), (80, 140), (0.6, 0.9), (0.35, 0.5), (1.2, 2.0), (1.5, 2.5), (0.0, 0.05)),
]
os.makedirs(os.path.join(LIB, 'whoosh', 'designed'), exist_ok=True)
out = open(ROWS, 'w')
tmp = os.path.join(LIB, '_tmp.wav')
import wave
for name, cnt, dr, a, b, c, bw, pk, at, rl, air in PRESETS:
    for i in range(cnt):
        u = lambda r: rng.uniform(*r)
        d = u(dr)
        y = whoosh(d, u(a), u(b), u(c), u(bw), u(pk), u(at), u(rl), u(air))
        with wave.open(tmp, 'wb') as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes((y * 32767).astype('<i2').tobytes())
        rel = f'whoosh/designed/designed_{name}_{i+1:03d}.mp3'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-c:a', 'libmp3lame', '-q:a', '5', os.path.join(LIB, rel)], check=True)
        fp = hashlib.md5(y.tobytes()).hexdigest()
        tags = ['whoosh', 'swish', 'designed', 'synthesized', 'transition'] + name.split('-')
        out.write(json.dumps(dict(path=rel, cat='whoosh', sub='designed', stem=f'designed_{name}', n=i + 1, tags=sorted(set(tags)),
                                  duration=round(d, 2), fp=fp)) + '\n')
os.remove(tmp)
print('ok')
