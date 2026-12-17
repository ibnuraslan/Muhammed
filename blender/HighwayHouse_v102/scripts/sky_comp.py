"""Composite RGBA frames over the client sky gradient (exact world-shader math). Recolour by editing the hex values.
python3 sky_comp.py FRAMES_DIR CAMSKY.json OUT_DIR [F0 F1]"""
import sys, json, os, math, numpy as np
from PIL import Image
FR, CJ, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
f0 = int(sys.argv[4]) if len(sys.argv) > 4 else 1; f1 = int(sys.argv[5]) if len(sys.argv) > 5 else 2574
DAY_H, DAY_T, NIGHT_H, NIGHT_T = 'B8D8E0', '2CD3D9', '506A72', '115F66'   # client ref Dec 17: pale aqua behind subject/horizon -> turquoise top & edges; night = darker same hues
def lin(h): c = np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]); return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
def enc(c): c = np.clip(c, 0, 1); return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)
dh, dt, nh, nt = map(lin, (DAY_H, DAY_T, NIGHT_H, NIGHT_T))
C = json.load(open(CJ)); W, H, SW = C['W'], C['H'], C['sensor']
os.makedirs(OUT, exist_ok=True)
xs = ((np.arange(W) + 0.5) / W - 0.5) * SW * W / H; ys = ((np.arange(H) + 0.5) / H - 0.5) * SW
SX, SY = np.meshgrid(xs, ys[::-1])               # row 0 = top of image
winY = np.tile(((np.arange(H)[::-1] + 0.5) / H)[:, None], (1, W))
winX = np.tile(((np.arange(W) + 0.5) / W)[None, :], (H, 1))
RAD = np.clip((np.sqrt(((winX - 0.5) / 0.5) ** 2 + ((winY - 0.42) / 0.58) ** 2) - 0.22) / 0.55, 0, 1)   # radial: pale centre -> turquoise edges
def rot(e):
    x, y, z = e; cx, sx_, cy, sy_, cz, sz = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z)
    Rx = np.array([[1, 0, 0], [0, cx, -sx_], [0, sx_, cx]]); Ry = np.array([[cy, 0, sy_], [0, 1, 0], [-sy_, 0, cy]]); Rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return Rz @ Ry @ Rx
for f in range(f0, f1 + 1):
    src = f'{FR}/f_{f:04d}.png'; dst = f'{OUT}/f_{f:04d}.jpg'
    if not os.path.exists(src) or (os.path.exists(dst) and os.path.getmtime(dst) > os.path.getmtime(src)): continue
    loc, e, lens, n = C['frames'][str(f)]
    R = rot(e); d = np.stack([SX, SY, -np.full_like(SX, lens)], -1) @ R.T
    dz = d[..., 2] / np.linalg.norm(d, axis=-1)
    t = np.maximum(np.clip(dz / 0.32, 0, 1), RAD)[..., None]
    day = dh + (dt - dh) * t; nig = nh + (nt - nh) * t; sky = enc(day + (nig - day) * n)
    im = np.asarray(Image.open(src).convert('RGBA')).astype(np.float32) / 255
    a = im[..., 3:4]; out = im[..., :3] * a + sky * (1 - a)
    Image.fromarray((out * 255 + 0.5).astype(np.uint8)).save(dst, quality=94)
print('SKYCOMP_DONE', f0, f1)
