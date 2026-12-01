"""GoatOwner v010: the owner's work shirt from the CC0 MakeHuman male_casualsuit03 diffuse.
The pin-striped shirt panels become a rough red work shirt (deep red with mustard pin stripes); the jeans are kept.
python3 00b_owner_shirt.py <out.png>"""
import sys
import numpy as np
from PIL import Image
D = "/root/.config/blender/5.2/extensions/.user/user_default/mpfb/data/clothes/male_casualsuit03/male_casualsuit03_diffuse.png"
im = np.array(Image.open(D).convert("RGB")).astype(np.float32) / 255.0
H, W, _ = im.shape
yy, xx = np.mgrid[0:H, 0:W]
r, g, b = im[..., 0], im[..., 1], im[..., 2]
lum = 0.3 * r + 0.59 * g + 0.11 * b
denim = (b - r > 0.06)
shirt = (~denim) & (yy > 0.24 * H) & (lum > 0.015)
# the upper band holds only the jeans; below it, everything that is not denim is shirt
shirt &= ~((yy < 0.6 * H) & (xx < 0.85 * W) & (yy < 0.58 * H) & denim)
light = shirt & (lum > np.percentile(lum[shirt], 88))
dark = shirt & ~light
out = im.copy()
ref = np.median(lum[dark]) + 1e-4
RED = np.array([0.62, 0.05, 0.04])
out[dark] = np.clip(RED[None] * (0.75 + 0.25 * (lum[dark] / ref))[:, None], 0, 1)
out[light] = np.clip(np.array([0.88, 0.62, 0.20])[None] * (0.8 + 0.2 * lum[light] / np.median(lum[light]))[:, None], 0, 1)
Image.fromarray((out * 255).astype(np.uint8)).save(sys.argv[1])
print("owner shirt", sys.argv[1], int(dark.sum()), int(light.sum()))
