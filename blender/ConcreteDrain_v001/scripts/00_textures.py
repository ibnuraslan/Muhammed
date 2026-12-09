"""C22: the MakeHuman T-shirt prints painted out (copied from EscapeArtist_v011/scripts/00_textures.py). python3 00_textures.py <out_dir>"""
import sys, os
import numpy as np
from PIL import Image
out_dir = sys.argv[1]
CL = "/root/.config/blender/5.2/extensions/.user/user_default/mpfb/data/clothes"
PRINTS = {"female_casualsuit02": (1605, 565, 245, (1400, 420)), "female_casualsuit01": (1605, 565, 245, (1400, 420)),
          "male_casualsuit02": (1120, 465, 262, (1120, 725)), "male_casualsuit04": (1120, 465, 262, (1120, 725))}
for name, (cx, cy, rad, smp) in PRINTS.items():
    im = np.array(Image.open(f"{CL}/{name}/{name}_diffuse.png").convert("RGB")).astype(np.float32) / 255.0
    H, W, _ = im.shape; yy, xx = np.mgrid[0:H, 0:W]
    r, g, b = im[..., 0], im[..., 1], im[..., 2]
    circ = (xx - cx) ** 2 + (yy - cy) ** 2 < rad ** 2
    ring = ((xx - cx) ** 2 + (yy - cy) ** 2 < (rad * 1.5) ** 2) & ~circ
    blue = (b > r + 0.12) & (b > g)
    sq = (abs(xx - smp[0]) < 25) & (abs(yy - smp[1]) < 25)
    fab = np.median(im[sq], axis=0)
    lum = 0.3 * r + 0.59 * g + 0.11 * b
    ref = np.median(lum[sq])
    out = im.copy()
    rng = np.random.default_rng(len(name))
    # the whole print disc becomes plain fabric (median shirt colour with a fine grain matched to the knit),
    # feathered over 20 px into the surrounding shirt
    dist = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
    wgt = np.clip((rad + 20 - dist) / 20.0, 0, 1)[..., None]
    sd = float(np.std(lum[sq]) / max(ref, 1e-3))
    grain = 1.0 + min(0.06, sd) * rng.standard_normal((H, W, 1))
    fill = np.clip(fab[None, None] * grain, 0, 1)
    out = out * (1 - wgt) + fill * wgt
    nb = wgt[..., 0] > 0
    Image.fromarray((out * 255).astype(np.uint8)).save(os.path.join(out_dir, f"prot_{name}_diffuse.png"))
    print("TEX", name, "painted", int(nb.sum()), "px")
