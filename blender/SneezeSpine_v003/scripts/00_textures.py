"""SneezeSpine v001: wardrobe textures from the CC0 MakeHuman assets.
- Nora: female_casualsuit01 (tee + jeans). The MakeHuman stick-figure print is painted out, and the blue tee is
  recoloured to a deep coral (the shading is kept). The jeans are unchanged.
- Surgeon: male_casualsuit02 (tee + trousers). The print is painted out, and the whole atlas is recoloured to scrub green.
python3 00_textures.py <out_dir>"""
import sys, os, colorsys
import numpy as np
from PIL import Image
CL = "/root/.config/blender/5.2/extensions/.user/user_default/mpfb/data/clothes"
out_dir = sys.argv[1]

def paint_print(im, cx, cy, rad, smp, seed):
    H, W, _ = im.shape; yy, xx = np.mgrid[0:H, 0:W]
    r, g, b = im[..., 0], im[..., 1], im[..., 2]
    lum = 0.3 * r + 0.59 * g + 0.11 * b
    sq = (abs(xx - smp[0]) < 25) & (abs(yy - smp[1]) < 25)
    fab = np.median(im[sq], axis=0); ref = np.median(lum[sq])
    rng = np.random.default_rng(seed)
    dist = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
    wgt = np.clip((rad + 20 - dist) / 20.0, 0, 1)[..., None]
    sd = float(np.std(lum[sq]) / max(ref, 1e-3))
    grain = 1.0 + min(0.06, sd) * rng.standard_normal((H, W, 1))
    fill = np.clip(fab[None, None] * grain, 0, 1)
    return im * (1 - wgt) + fill * wgt

def recolour(im, mask, rgb):
    """keep the luminance shading, replace hue and saturation"""
    r, g, b = im[..., 0], im[..., 1], im[..., 2]
    lum = 0.3 * r + 0.59 * g + 0.11 * b
    ref = np.median(lum[mask])
    shade = np.clip(lum / max(ref, 1e-3), 0.5, 1.25) ** 1.2
    out = im.copy()
    out[mask] = np.clip(np.array(rgb)[None] * shade[mask][:, None], 0, 1)
    return out

# ---- Nora's tee
n = "female_casualsuit01"
im = np.array(Image.open(f"{CL}/{n}/{n}_diffuse.png").convert("RGB")).astype(np.float32) / 255.0
im = paint_print(im, 1605, 565, 245, (1400, 420), 12)
H, W, _ = im.shape; yy, xx = np.mgrid[0:H, 0:W]
r, g, b = im[..., 0], im[..., 1], im[..., 2]
tee_zone = (yy < int(0.43 * H)) | ((yy > int(0.58 * H)) & (xx > int(0.745 * W)) & (yy < int(0.86 * H)))   # body + sleeves
blue = tee_zone & (b > r + 0.10) & (b > g)
orange = tee_zone & (r > b + 0.2) & (r > g)
im = recolour(im, blue, (0.86, 0.20, 0.24))           # deep coral
im = recolour(im, orange, (0.98, 0.86, 0.70))         # cream trim
# the copyright line at the bottom of the atlas -> background grey
txt = (yy > int(0.93 * H)) & (xx > int(0.25 * W))
im[txt] = np.median(im[(yy > int(0.90 * H)) & (xx > int(0.9 * W))], axis=0)
Image.fromarray((im * 255).astype(np.uint8)).save(os.path.join(out_dir, "nora_tee_diffuse.png"))
print("TEX nora")

# ---- surgeon scrubs
n = "male_casualsuit02"
im = np.array(Image.open(f"{CL}/{n}/{n}_diffuse.png").convert("RGB")).astype(np.float32) / 255.0
im = paint_print(im, 1120, 465, 262, (1120, 725), 7)
H, W, _ = im.shape; yy, xx = np.mgrid[0:H, 0:W]
r, g, b = im[..., 0], im[..., 1], im[..., 2]
lum = 0.3 * r + 0.59 * g + 0.11 * b
cloth = lum > 0.06
rc = recolour(im, cloth, (0.10, 0.62, 0.52))           # scrub green-teal, the denim grain flattened to cotton
flat = np.array((0.10, 0.62, 0.52))[None, None] * (0.97 + 0.03 * np.random.default_rng(3).standard_normal((H, W, 1)))
im = np.where(cloth[..., None], 0.3 * rc + 0.7 * flat, im)
txt = (yy > int(0.93 * H)) & (xx > int(0.25 * W))
im[txt] = np.median(im[(yy > int(0.90 * H)) & (xx > int(0.9 * W))], axis=0)
Image.fromarray((im * 255).astype(np.uint8)).save(os.path.join(out_dir, "surg_scrubs_diffuse.png"))
print("TEX surgeon")
