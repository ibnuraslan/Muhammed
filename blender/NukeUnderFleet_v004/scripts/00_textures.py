"""NukeUnderFleet v004: Sailor2's plain white T-shirt from the CC0 MakeHuman male_casualsuit06 diffuse, with the
MakeHuman prints painted out (same method as the approved EscapeArtist v011). python3 00_textures.py <out_dir>"""
import sys, os
import numpy as np
from PIL import Image
D = "/root/.config/blender/5.2/extensions/.user/user_default/mpfb/data/clothes/male_casualsuit06/male_casualsuit06_diffuse.png"
out_dir = sys.argv[1]
im = np.array(Image.open(D).convert("RGB")).astype(np.float32) / 255.0
H, W, _ = im.shape
yy, xx = np.mgrid[0:H, 0:W]
r, g, b = im[..., 0], im[..., 1], im[..., 2]
lum = 0.3 * r + 0.59 * g + 0.11 * b
top = yy < int(0.43 * H)
sat = im.max(-1) - im.min(-1)
white = top & (sat < 0.10) & (lum > 0.55)
prints = top & ~white & (lum > 0.08)
ref = np.median(lum[white])
WH = np.median(im[white], axis=0)
out = im.copy()
shade = np.clip(lum / ref, 0.6, 1.1)
rng = np.random.default_rng(46)
out[prints] = np.clip(WH[None] * (0.97 + 0.02 * rng.standard_normal((prints.sum(), 1))), 0, 1)
for x0, x1, y0, y1 in ((0.40, 0.66, 0.09, 0.23), (0.17, 0.33, 0.10, 0.18), (0.70, 0.78, 0.14, 0.19)):
    bx = (xx > x0 * W) & (xx < x1 * W) & (yy > y0 * H) & (yy < y1 * H)
    out[bx] = np.clip(WH[None] * (1.0 + 0.01 * rng.standard_normal((bx.sum(), 1))), 0, 1)
txt = (yy > int(0.93 * H)) & (xx > int(0.8 * W))
out[txt] = np.median(im[(yy > int(0.9 * H)) & (xx > int(0.8 * W)) & (lum > 0.7)], axis=0)
Image.fromarray((out * 255).astype(np.uint8)).save(os.path.join(out_dir, "sailor_tee_diffuse.png"))
print("TEX OK")
