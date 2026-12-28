"""NL-K grade numbers (COMPETITOR_DEEP_ANALYSIS §0/§10) for a folder of frames or an mp4.
python3 grade_metrics.py DIR_or_MP4 [every_n]  -> luma mean, p2, p98, SD, clipped, crushed, colourfulness, HSV S/V, per frame + pooled"""
import sys, os, glob, subprocess, numpy as np
from PIL import Image
src = sys.argv[1]; step = int(sys.argv[2]) if len(sys.argv) > 2 else 1
if os.path.isdir(src):
    files = sorted(glob.glob(src + '/*.jpg') + glob.glob(src + '/*.png'))[::step]
    frames = ((f, np.asarray(Image.open(f).convert('RGB').resize((360, 640))).astype(np.float32)) for f in files)
else:
    tmp = '/tmp/claude-0/gm_frames'; os.makedirs(tmp, exist_ok=True)
    for f in glob.glob(tmp + '/*.png'): os.remove(f)
    subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-vf', f'select=not(mod(n\\,{step})),scale=360:640', '-vsync', 'vfr', tmp + '/g_%05d.png'], check=True)
    files = sorted(glob.glob(tmp + '/*.png'))
    frames = ((f, np.asarray(Image.open(f).convert('RGB')).astype(np.float32)) for f in files)
rows = []
for f, im in frames:
    im = im[: int(im.shape[0] * 0.74)]          # above the caption band
    R, G, B = im[..., 0], im[..., 1], im[..., 2]
    Y = 0.2126 * R + 0.7152 * G + 0.0722 * B
    rg = R - G; yb = 0.5 * (R + G) - B
    cf = np.sqrt(rg.std() ** 2 + yb.std() ** 2) + 0.3 * np.sqrt(rg.mean() ** 2 + yb.mean() ** 2)
    mx = im.max(-1); mn = im.min(-1); S = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1), 0)
    rows.append((os.path.basename(f), Y.mean(), np.percentile(Y, 2), np.percentile(Y, 98), Y.std(), (Y > 250).mean() * 100, (Y < 8).mean() * 100, cf, S.mean(), mx.mean() / 255))
A = np.array([r[1:] for r in rows])
if '-v' in sys.argv:
    for r in rows: print('%-14s luma %5.1f p2 %5.1f p98 %5.1f SD %4.1f clip %4.2f%% crush %4.2f%% colf %4.1f S %.2f V %.2f' % r)
m = np.median(A, 0)
print('POOLED(median of %d) luma %.1f [90-120] | p2 %.1f [8-25] | p98 %.1f [195-220] | SD %.1f [>=48] | clip %.2f%% [<0.6] | crush %.2f%% | colourfulness %.1f [38-70] | S %.2f [0.30-0.48] | V %.2f [0.42-0.58]' % (len(rows), *m))
print('MEAN luma %.1f p2 %.1f SD %.1f colf %.1f' % (A[:, 0].mean(), A[:, 1].mean(), A[:, 3].mean(), A[:, 6].mean()))
