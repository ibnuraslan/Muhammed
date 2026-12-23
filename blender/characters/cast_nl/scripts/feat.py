"""Face features from a flat front render (1e-4 model units per px, centre (CY, CZ) at px 500,500).
args: flat.png out.json CY CZ eyeR_box eyeL_box mouth_box brow_rows   (boxes x0,y0,x1,y1 px; eye boxes include a centre row as 5th value)"""
import sys, json, numpy as np
from PIL import Image, ImageDraw
a = sys.argv[1:]
IMG, OUT = a[0], a[1]; CY, CZ = float(a[2]), float(a[3])
eb = {'R': [int(v) for v in a[4].split(',')], 'L': [int(v) for v in a[5].split(',')]}
mb = [int(v) for v in a[6].split(',')]; brow = [int(v) for v in a[7].split(',')]
skin_rb = float(a[8]) if len(a) > 8 else 28
im = np.array(Image.open(IMG).convert('RGB')).astype(int)
r, g, b = im[:, :, 0], im[:, :, 1], im[:, :, 2]; V = im.max(2)
def w(x, row): return (CY + (x - 500) * 1e-4, CZ + (500 - row) * 1e-4)
skin = ((r - b) > skin_rb) & (V > 95)
res = {}
vis = Image.open(IMG).convert('RGB'); d = ImageDraw.Draw(vis)
for side in ('R', 'L'):
    x0, y0, x1, y1, cr = eb[side]
    cols = {}
    for x in range(x0, x1):
        rows = [row for row in range(y0, y1) if not skin[row, x]]
        if not rows: continue
        runs = []; s = rows[0]; p = rows[0]
        for q in rows[1:]:
            if q != p + 1: runs.append((s, p)); s = q
            p = q
        runs.append((s, p))
        best = min(runs, key=lambda t: 0 if t[0] <= cr <= t[1] else min(abs(t[0] - cr), abs(t[1] - cr)))
        if best[1] - best[0] >= 3 and best[0] <= cr + 12 and best[1] >= cr - 12: cols[x] = best
    xs = sorted(cols); spans = []; s = xs[0]; p = xs[0]
    for q in xs[1:]:
        if q != p + 1: spans.append((s, p)); s = q
        p = q
    spans.append((s, p)); sp = max(spans, key=lambda t: t[1] - t[0])
    X = np.arange(sp[0], sp[1] + 1)
    top = np.array([cols[x][0] for x in X], float); bot = np.array([cols[x][1] for x in X], float)
    k = np.ones(7) / 7
    top = np.convolve(np.pad(top, 3, mode='edge'), k, 'valid'); bot = np.convolve(np.pad(bot, 3, mode='edge'), k, 'valid')
    # pinch the corners (taper to the corner point over the last 6% each side)
    n = len(X); ramp = np.minimum(1, np.minimum(np.arange(n), np.arange(n)[::-1]) / max(2, 0.08 * n))
    mid = 0.5 * (top + bot); top = mid + (top - mid) * ramp; bot = mid + (bot - mid) * ramp
    ys = [w(x, 0)[0] for x in X]
    res['eye' + side] = {'y': ys, 'ztop': [w(0, t)[1] for t in top], 'zbot': [w(0, bb)[1] for bb in bot]}
    for x, t, bb in zip(X, top, bot): d.point((x, t), fill=(0, 255, 0)); d.point((x, bb), fill=(0, 255, 0))
    print(side, 'eye px x', sp, 'rows', int(top.min()), int(bot.max()))
lip = []
x0, y0, x1, y1 = mb
for x in range(x0, x1):
    seg = im[y0:y1, x]; vv = seg.max(1); red = seg[:, 0] - seg[:, 2]
    i = int(np.argmin(vv - 0.3 * red)); lip.append((x, y0 + i))
lip = np.array(lip, float)
lip[:, 1] = np.convolve(np.pad(lip[:, 1], 4, mode='edge'), np.ones(9) / 9, 'valid')
for x, row in lip: d.point((x, row), fill=(255, 255, 0))
res['lip'] = [list(w(x, row)) for x, row in lip]
res['brow_z'] = {'R': w(0, brow[0])[1], 'L': w(0, brow[1])[1]}
for s, rr in zip('RL', brow): d.line([(eb[s][0], rr), (eb[s][2], rr)], fill=(255, 0, 255))
json.dump(res, open(OUT, 'w'))
vis.save(OUT.replace('.json', '.png'))
