"""WorldWalker v001: garment recolours from the CC0 MakeHuman diffuse atlases (shading kept, every MakeHuman print removed).
python3 00_textures.py <out_dir>"""
import sys, os
import numpy as np
from PIL import Image
CL = "/root/.config/blender/5.2/extensions/.user/user_default/mpfb/data/clothes"
out_dir = sys.argv[1]
def load(n): return np.array(Image.open(f"{CL}/{n}/{n}_diffuse.png").convert("RGB")).astype(np.float32) / 255.0
def lum(im): return 0.3 * im[..., 0] + 0.59 * im[..., 1] + 0.11 * im[..., 2]
def recol(im, mask, col, gamma=1.2, lo=0.5, hi=1.25):
    L = lum(im); ref = np.median(L[mask]) if mask.any() else 0.5
    sh = np.clip(L / max(ref, 1e-3), lo, hi) ** gamma
    out = im.copy(); out[mask] = np.clip(np.array(col)[None] * sh[mask][:, None], 0, 1); return out
def save(im, name): Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8)).save(os.path.join(out_dir, name)); print("TEX", name)
rng = np.random.default_rng(20)

# A: male_casualsuit02 (long-sleeve tee + jeans) -> teal-green trail shirt, sand trousers. Print + orange trims painted out.
im = load("male_casualsuit02"); H, W, _ = im.shape; yy, xx = np.mgrid[0:H, 0:W]
top = (yy < int(0.47 * H)) | (xx > int(0.765 * W)); bg = (abs(im[..., 0] - im[0, 0, 0]) < 0.04) & (abs(im[..., 2] - im[0, 0, 2]) < 0.04)
# the whole top half is shirt fabric: flatten prints/trims to the median shirt shade with a fine grain
shirt = top
L = lum(im); ref = np.median(L[shirt & bg])
flat = np.clip(ref * (1 + 0.035 * rng.standard_normal((H, W))), 0, 1)
im2 = im.copy(); im2[shirt] = np.stack([flat] * 3, -1)[shirt]
out = recol(im2, shirt, (0.02, 0.36, 0.33), gamma=1.0)
out = recol(out, ~top, (0.55, 0.42, 0.24))
txt = (yy > int(0.92 * H)) & (xx > int(0.75 * W)); out[txt] = out[int(0.6 * H), int(0.9 * W)]
save(out, "walkA_suit_diffuse.png")

# B: male_casualsuit05 (jacket + striped shirt + jeans) -> orange-red expedition jacket, charcoal trousers, plain dark-red shirt
im = load("male_casualsuit05"); H, W, _ = im.shape; yy, xx = np.mgrid[0:H, 0:W]
r, g, b = im[..., 0], im[..., 1], im[..., 2]; L = lum(im)
bgm = L < 0.03
jeans = (b > r + 0.06) & ~bgm
stripe = (r > g + 0.08) & ~bgm & ~jeans
jacket = ~bgm & ~jeans & ~stripe
out = recol(im, jacket, (0.95, 0.30, 0.04), gamma=1.0, lo=0.6)
out = recol(out, jeans, (0.13, 0.14, 0.16))
out[stripe] = np.clip(np.array((0.45, 0.04, 0.05))[None] * (0.95 + 0.05 * rng.standard_normal((stripe.sum(), 1))), 0, 1)
txt = (yy < int(0.06 * H)) & (xx > int(0.75 * W)); out[txt] = 0.0
save(out, "walkB_suit_diffuse.png")

# C: male_casualsuit06 (white tee + jeans) -> deep mustard-yellow tee (the EscapeArtist v011 method), jeans kept
im = load("male_casualsuit06"); H, W, _ = im.shape; yy, xx = np.mgrid[0:H, 0:W]
L = lum(im); sat = im.max(-1) - im.min(-1)
top = yy < int(0.43 * H)
white = top & (sat < 0.10) & (L > 0.55); prints = top & ~white & (L > 0.08)
ref = np.median(L[white]); MU = np.array([0.92, 0.62, 0.05])
out = im.copy(); shade = np.clip(L / ref, 0.55, 1.15) ** 1.4
out[white] = np.clip(MU[None] * shade[white][:, None], 0, 1)
out[prints] = np.clip(MU[None] * (0.97 + 0.03 * rng.standard_normal((prints.sum(), 1))), 0, 1)
for x0, x1, y0, y1 in ((0.40, 0.66, 0.09, 0.23), (0.17, 0.33, 0.10, 0.18), (0.70, 0.78, 0.14, 0.19)):
    bx = (xx > x0 * W) & (xx < x1 * W) & (yy > y0 * H) & (yy < y1 * H)
    out[bx] = np.clip(MU[None] * (np.median(shade[white]) + 0.01 * rng.standard_normal((bx.sum(), 1))), 0, 1)
txt = (yy > int(0.93 * H)) & (xx > int(0.8 * W))
out[txt] = np.median(im[(yy > int(0.9 * H)) & (xx > int(0.8 * W)) & (L > 0.7)], axis=0)
save(out, "walkC_suit_diffuse.png")

# Guards: male_worksuit01 (overalls + white tee) -> olive uniform
im = load("male_worksuit01"); H, W, _ = im.shape
L = lum(im); bgm = L < 0.03
out = recol(im, ~bgm, (0.20, 0.27, 0.12), gamma=1.0, lo=0.55)
save(out, "guard_suit_diffuse.png")
