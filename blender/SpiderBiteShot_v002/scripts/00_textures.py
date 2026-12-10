"""SpiderBiteShot v002: the MakeHuman stick-figure print painted out of the CC0 tees (no logo but DA KRAS FILMS on screen).
python3 00_textures.py <out_dir>   (method copied from the client-approved EscapeArtist v011 00_textures.py)"""
import sys, os
import numpy as np
from PIL import Image
out_dir = sys.argv[1]
CL = "/root/.config/blender/5.2/extensions/.user/user_default/mpfb/data/clothes"
PRINTS = {"female_casualsuit01": (1605, 565, 245, (1400, 420)), "male_casualsuit02": (1120, 465, 262, (1120, 725))}
for name, (cx, cy, rad, smp) in PRINTS.items():
    im = np.array(Image.open(f"{CL}/{name}/{name}_diffuse.png").convert("RGB")).astype(np.float32) / 255.0
    H, W, _ = im.shape; yy, xx = np.mgrid[0:H, 0:W]
    r, g, b = im[..., 0], im[..., 1], im[..., 2]
    sq = (abs(xx - smp[0]) < 25) & (abs(yy - smp[1]) < 25)
    fab = np.median(im[sq], axis=0)
    lum = 0.3 * r + 0.59 * g + 0.11 * b
    ref = np.median(lum[sq])
    rng = np.random.default_rng(len(name))
    dist = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
    wgt = np.clip((rad + 20 - dist) / 20.0, 0, 1)[..., None]
    sd = float(np.std(lum[sq]) / max(ref, 1e-3))
    grain = 1.0 + min(0.06, sd) * rng.standard_normal((H, W, 1))
    fill = np.clip(fab[None, None] * grain, 0, 1)
    out = im * (1 - wgt) + fill * wgt
    Image.fromarray((out * 255).astype(np.uint8)).save(os.path.join(out_dir, f"tee_{name}_diffuse.png"))
    print("TEX", name)
