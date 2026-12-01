"""WaterTubes v007: garment textures (python3, PIL + numpy).
Hero: MakeHuman CC0 male_casualsuit05 (jacket + shirt + jeans): the grey-green jacket recoloured a deep mustard yellow.
Neighbour: CC0 female_casualsuit01 (T-shirt + jeans): the blue tee recoloured coral red, its chest graphic painted out.
python3 00_textures.py <out_dir>"""
import sys, os
import numpy as np
from PIL import Image, ImageFilter
D = "/root/.config/blender/5.2/extensions/.user/user_default/mpfb/data/clothes"
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)

def hsv(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    mx = a.max(-1); mn = a.min(-1); s = np.where(mx > 1e-4, (mx - mn) / np.maximum(mx, 1e-4), 0)
    return s, mx

# ---- hero jacket
im = np.asarray(Image.open(f"{D}/male_casualsuit05/male_casualsuit05_diffuse.png").convert("RGB")).astype(np.float32) / 255
s, v = hsv(im)
H, W = im.shape[:2]
yy = np.arange(H)[:, None] / H
jacket = (s < 0.30) & (v > 0.10) & (v < 0.58)
sat_blur = np.asarray(Image.fromarray((s * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(5))).astype(np.float32) / 255
jacket &= sat_blur < 0.16                                            # not the red-striped shirt panels
jacket &= ~((yy > 0.55) & (np.arange(W)[None, :] / W < 0.62))      # never the jeans panels (bottom-left)
lum = im.mean(-1, keepdims=True)
gain = lum / max(1e-4, float(np.median(lum[jacket])))
mustard = np.array([0.86, 0.55, 0.05], np.float32)
m = jacket[..., None].astype(np.float32)
m = np.asarray(Image.fromarray((m[..., 0] * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32)[..., None] / 255
out = im * (1 - m) + np.clip(mustard * gain, 0, 1) * m
Image.fromarray((out * 255).astype(np.uint8)).save(f"{OUT}/hero_jacket_diffuse.png")

# ---- neighbour tee
im = np.asarray(Image.open(f"{D}/female_casualsuit01/female_casualsuit01_diffuse.png").convert("RGB")).astype(np.float32) / 255
H, W = im.shape[:2]
s, v = hsv(im)
b = im[..., 2]; r = im[..., 0]
xx = np.arange(W)[None, :] / W; yy = np.arange(H)[:, None] / H
tee = ((yy < 0.44) | ((xx > 0.72) & (yy > 0.60))) & (s > 0.15)   # tee panels + sleeves (not the grey background)
# recolour the blue tee (and its orange trims) to coral red, keep the shading
lum = im.mean(-1, keepdims=True)
coral = np.array([0.88, 0.18, 0.14], np.float32)
g = lum / max(1e-4, float(np.median(lum[tee & (yy < 0.40)])))
# paint out the chest graphic: flat fabric tone (the normal map keeps the knit) with a soft edge
cx, cy, rad = 0.80, 0.255, 0.105
logo = (((xx - cx) ** 2 + (yy - cy) ** 2) < rad ** 2).astype(np.uint8) * 255
mk = np.asarray(Image.fromarray(logo).filter(ImageFilter.GaussianBlur(5))).astype(np.float32)[..., None] / 255
rng = np.random.default_rng(3)
g = g * (1 - mk) + (1.0 + 0.03 * rng.standard_normal(g.shape).astype(np.float32)) * mk
m = tee[..., None].astype(np.float32)
m = np.maximum(m, mk)
out = im * (1 - m) + np.clip(coral * g, 0, 1) * m
Image.fromarray((out * 255).astype(np.uint8)).save(f"{OUT}/neighbour_tee_diffuse.png")
print("ok")
