"""WTF-015 scan-screen graphics (original, no text): stylised axial brain slice.
python3 make_tex.py OUT_DIR -> scan_grey.png (raw scan), scan_found.png (cyan + amber midline tumour + ring), scan_clear.png (after removal)"""
import sys, os, numpy as np
from PIL import Image, ImageFilter
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
W, H = 1056, 640
y, x = np.mgrid[0:H, 0:W].astype(np.float32)
cx, cy = W / 2, H / 2
u = (x - cx) / 230.0; v = (y - cy) / 290.0                   # head ellipse (taller than wide)
r = np.sqrt(u ** 2 + v ** 2)
ang = np.arctan2(v, u)
rng = np.random.default_rng(7)
# gyri: radial + angular ripples
folds = 0.5 + 0.5 * np.sin(ang * 22 + np.sin(r * 9) * 2.0) * np.sin(r * 26 + np.sin(ang * 7) * 1.5)
brain = (r < 0.86).astype(np.float32)
skull = ((r > 0.90) & (r < 0.99)).astype(np.float32)
falx = (np.abs(x - cx) < 3.5) & (r < 0.86)
vent = (((x - cx + 22) / 18) ** 2 + ((y - cy - 10) / 48) ** 2 < 1) | (((x - cx - 22) / 18) ** 2 + ((y - cy - 10) / 48) ** 2 < 1)
img = np.zeros((H, W), np.float32) + 0.06
img += brain * (0.42 + 0.30 * folds)
img += skull * 0.95
img[falx] = 0.85
img[vent] = 0.12
img = np.clip(img, 0, 1)
def save(rgb, name):
    Image.fromarray((np.clip(rgb, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.0)).save(os.path.join(OUT, name))
bg = np.stack([np.full_like(img, 0.03), np.full_like(img, 0.06), np.full_like(img, 0.10)], -1)
grey = bg * (1 - img[..., None]) + np.stack([img] * 3, -1)
save(grey, 'scan_grey.png')
cyan = bg * (1 - img[..., None]) + np.stack([img * 0.45, img * 0.95, img * 1.0], -1)
save(cyan, 'scan_clear.png')
ty = cy - 0.1375 * H; tx = cx                                   # tumour: upper midline (matches TUM in film.py)
d = np.sqrt(((x - tx) / 30) ** 2 + ((y - ty) / 26) ** 2)
blob = np.clip(1.15 - d, 0, 1) ** 0.6
ring = np.exp(-((np.sqrt((x - tx) ** 2 + (y - ty) ** 2) - 52) / 3.2) ** 2)
found = cyan * (1 - blob[..., None]) + blob[..., None] * np.array([1.0, 0.68, 0.12])
found = found * (1 - ring[..., None]) + ring[..., None] * np.array([1.0, 0.85, 0.3])
save(found, 'scan_found.png')
print('TEX', OUT)
