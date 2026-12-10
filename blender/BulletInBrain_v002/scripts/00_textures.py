"""Period garments: repaint the MakeHuman CC0 garment textures (python3 00_textures.py <out_dir>).
casualsuit05 -> 1860s Union-style sack coat (dark blue wool), off-white wool shirt, sky-blue kersey trousers (no insignia)
casualsuit03 -> 1890s: muted striped shirt, dark brown wool trousers (the old man)
casualsuit01 -> field surgeon: cream linen shirt, charcoal trousers
The MakeHuman watermark corner is painted out."""
import sys, os, numpy as np
from PIL import Image, ImageFilter
D = os.path.expanduser("~/.config/blender/5.2/extensions/.user/user_default/mpfb/data/clothes")
out = sys.argv[1]
def load(n):
    im = Image.open(f"{D}/{n}/{n}_diffuse.png").convert("RGBA"); a = np.asarray(im).astype(np.float32) / 255.0
    return a
def lum(c): return 0.299 * c[..., 0] + 0.587 * c[..., 1] + 0.114 * c[..., 2]
def paint(a, mask, rgb, contrast=0.8):
    L = lum(a[..., :3]); m = L[mask].mean() if mask.any() else 0.5
    k = np.clip(1.0 + contrast * (L - m) / max(m, 1e-3), 0.35, 1.6)
    for i in range(3): a[..., i] = np.where(mask, np.clip(rgb[i] * k, 0, 1), a[..., i])
def save(a, name):
    h, w = a.shape[:2]; a[:int(h * 0.04), int(w * 0.80):, :3] = 0.0 if a[5, 5, 0] < 0.2 else a[5, 5, :3]
    Image.fromarray((a * 255).astype(np.uint8)).save(os.path.join(out, name)); print("TEX", name)
def classes(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]; L = lum(a[..., :3])
    blue = (b > r + 0.10) & (b > g + 0.02) & (L > 0.12)                  # denim
    red = (r > g + 0.15) & (r > b + 0.08)                                  # red stripes
    return blue, red, L
# 05: soldier
a = load("male_casualsuit05"); blue, red, L = classes(a); h, w = L.shape
yy, xx = np.mgrid[0:h, 0:w]
cloth = (a[..., 3] > 0.5) & (L > 0.04)
grey = cloth & ~blue & ~red & (np.abs(a[..., 0] - a[..., 1]) < 0.08)
# the striped shirt pieces: columns of stripe pieces = red or dark pixels near red ones
from PIL import ImageFilter
redI = Image.fromarray((red * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(25))
shirt = cloth & (np.asarray(redI) > 0) & ~blue
paint(a, grey & ~shirt, (0.05, 0.08, 0.30), 0.9)
paint(a, shirt, (0.80, 0.78, 0.70), 0.35)
from PIL import ImageFilter as IF
sm = np.asarray(Image.fromarray((a[..., :3] * 255).astype(np.uint8)).filter(IF.GaussianBlur(6))).astype(np.float32) / 255
blue = blue | ((yy > h * 0.55) & (xx < w * 0.48) & (a[..., 3] > 0.5) & (L > 0.03))   # the whole trouser pieces (no worn holes)
sm = np.asarray(Image.fromarray((a[..., :3] * 255).astype(np.uint8)).filter(IF.GaussianBlur(10))).astype(np.float32) / 255
a[..., :3] = np.where(blue[..., None], sm, a[..., :3])
rng = np.random.default_rng(5); wool = 1.0 + 0.05 * np.asarray(Image.fromarray((rng.random((h, w)) * 255).astype(np.uint8)).filter(IF.GaussianBlur(1.2))).astype(np.float32) / 255
for i, c in enumerate((0.42, 0.56, 0.76)): a[..., i] = np.where(blue, c * wool, a[..., i])      # flat sky-blue kersey, no seams or fading
save(a, "sol_uniform_diffuse.png")
# 03: old man
a = load("male_casualsuit03"); blue, red, L = classes(a); h, w = L.shape; yy, xx = np.mgrid[0:h, 0:w]
blue = blue | ((yy < h * 0.50) & (xx > w * 0.08) & (xx < w * 0.78) & ~red & (L > 0.03) & (a[..., 2] > a[..., 0]))
sm = np.asarray(Image.fromarray((a[..., :3] * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6))).astype(np.float32) / 255
a[..., :3] = np.where(blue[..., None], sm, a[..., :3])
rng = np.random.default_rng(6); wool = 1.0 + 0.05 * np.asarray(Image.fromarray((rng.random((h, w)) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32) / 255
for i, c in enumerate((0.26, 0.16, 0.09)): a[..., i] = np.where(blue, c * wool, a[..., i])
r_ = red; a[..., 0] = np.where(r_, a[..., 0] * 0.75, a[..., 0]); a[..., 2] = np.where(r_, a[..., 2] * 0.9, a[..., 2])
save(a, "old_clothes_diffuse.png")
# 01: doctor 1
a = load("male_casualsuit01"); L = lum(a[..., :3]); h, w = L.shape
yy, xx = np.mgrid[0:h, 0:w]
jeans = (xx > w * 0.42) & (xx < w * 0.83)
cloth_ = (a[..., 2] > a[..., 0] - 0.02) & (L > 0.05)
paint(a, cloth_, (0.30, 0.19, 0.10), 0.45)          # one brown wool suit (shirt and trousers), leather kept
save(a, "doc1_clothes_diffuse.png")
