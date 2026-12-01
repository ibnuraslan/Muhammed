"""EscapeArtist v011: the prisoner's T-shirt texture from the CC0 MakeHuman male_casualsuit06 diffuse.
The white T-shirt panels are recoloured to a deep prison orange (shading kept) and the MakeHuman prints are removed.
The jeans are kept. python3 00_textures.py <out_dir>"""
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
OR = np.array([0.95, 0.26, 0.02])
out = im.copy()
shade = np.clip(lum / ref, 0.55, 1.15) ** 1.4
out[white] = np.clip(OR[None] * shade[white][:, None], 0, 1)
# prints: flat orange fabric with a little noise (no text, no logo)
rng = np.random.default_rng(34)
out[prints] = np.clip(OR[None] * (0.97 + 0.03 * rng.standard_normal((prints.sum(), 1))), 0, 1)
# the print areas as boxes (front chest + the small back print): smooth fabric shade only
for x0, x1, y0, y1 in ((0.40, 0.66, 0.09, 0.23), (0.17, 0.33, 0.10, 0.18), (0.70, 0.78, 0.14, 0.19)):
    bx = (xx > x0 * W) & (xx < x1 * W) & (yy > y0 * H) & (yy < y1 * H)
    out[bx] = np.clip(OR[None] * (np.median(shade[white]) + 0.01 * rng.standard_normal((bx.sum(), 1))), 0, 1)
# the bottom-right copyright text -> background grey of the atlas
txt = (yy > int(0.93 * H)) & (xx > int(0.8 * W))
out[txt] = np.median(im[(yy > int(0.9 * H)) & (xx > int(0.8 * W)) & (lum > 0.7)], axis=0)
Image.fromarray((out * 255).astype(np.uint8)).save(os.path.join(out_dir, "pris_tee_diffuse.png"))
print("TEX OK")

# ---- the protesters' tees: the MakeHuman stick-figure print (orange figure in a grey ring) painted out with the plain
# shirt fabric (median shirt colour + light grain), so no logo but DA KRAS FILMS appears anywhere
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
