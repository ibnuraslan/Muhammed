"""VenomMan v001 textures (from the CC0 MakeHuman garments).
1. man_tee_diffuse.png: male_casualsuit06's white tee recoloured a deep red (shading kept), the MakeHuman prints removed,
   the white DA KRAS FILMS logo printed on the chest; the jeans are kept.
2. res_top_diffuse.png: female_casualsuit01's blue tee recoloured scrub teal, the stick-figure print painted out; the
   jeans recoloured deep navy (scrub trousers).
python3 00_textures.py <out_dir>"""
import sys, os
import numpy as np
from PIL import Image
CL = "/root/.config/blender/5.2/extensions/.user/user_default/mpfb/data/clothes"
FRONT_X = 0.17
LOGO = "/home/user/Muhammed/blender/assets/brand/DaKrasFilms_logo_white.png"
out_dir = sys.argv[1]; os.makedirs(out_dir, exist_ok=True)

# ---------------------------------------------------------------- the man's red tee with the logo
im = np.array(Image.open(f"{CL}/male_casualsuit06/male_casualsuit06_diffuse.png").convert("RGB")).astype(np.float32) / 255.0
H, W, _ = im.shape
yy, xx = np.mgrid[0:H, 0:W]
r, g, b = im[..., 0], im[..., 1], im[..., 2]
lum = 0.3 * r + 0.59 * g + 0.11 * b
top = yy < int(0.43 * H)
sat = im.max(-1) - im.min(-1)
white = top & (sat < 0.10) & (lum > 0.55)
prints = top & ~white & (lum > 0.08)
ref = np.median(lum[white])
RED = np.array([0.74, 0.07, 0.06])
out = im.copy()
shade = np.clip(lum / ref, 0.55, 1.15) ** 1.4
out[white] = np.clip(RED[None] * shade[white][:, None], 0, 1)
rng = np.random.default_rng(13)
out[prints] = np.clip(RED[None] * (0.97 + 0.03 * rng.standard_normal((prints.sum(), 1))), 0, 1)
for x0, x1, y0, y1 in ((0.40, 0.66, 0.09, 0.23), (0.17, 0.33, 0.10, 0.18), (0.70, 0.78, 0.14, 0.19)):
    bx = (xx > x0 * W) & (xx < x1 * W) & (yy > y0 * H) & (yy < y1 * H)
    out[bx] = np.clip(RED[None] * (np.median(shade[white]) + 0.01 * rng.standard_normal((bx.sum(), 1))), 0, 1)
txt = (yy > int(0.93 * H)) & (xx > int(0.8 * W))
out[txt] = np.median(im[(yy > int(0.9 * H)) & (xx > int(0.8 * W)) & (lum > 0.7)], axis=0)
# the logo on the chest (front panel), upright as the MakeHuman print was
lg = Image.open(LOGO).convert("RGBA")
lw = int(0.145 * W); lh = int(lw * lg.size[1] / lg.size[0])
lg = lg.resize((lw, lh), Image.LANCZOS)
la = np.array(lg).astype(np.float32) / 255.0
a = la[..., 3:4]
for cx, cy in ((int(0.53 * W), int(0.17 * H)), (int(FRONT_X * W), int(0.175 * H))):     # back panel, front panel
    x0, y0 = cx - lw // 2, cy - lh // 2
    out[y0:y0 + lh, x0:x0 + lw] = out[y0:y0 + lh, x0:x0 + lw] * (1 - a) + la[..., :3] * 0.95 * a
Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8)).save(os.path.join(out_dir, "man_tee_diffuse.png"))
print("TEX man tee + logo at", (x0 / W, y0 / H, (x0 + lw) / W, (y0 + lh) / H))

# ---------------------------------------------------------------- the researcher's scrub top
im = np.array(Image.open(f"{CL}/female_casualsuit01/female_casualsuit01_diffuse.png").convert("RGB")).astype(np.float32) / 255.0
H, W, _ = im.shape
yy, xx = np.mgrid[0:H, 0:W]
r, g, b = im[..., 0], im[..., 1], im[..., 2]
lum = 0.3 * r + 0.59 * g + 0.11 * b
cx, cy, rad = 1605, 565, 245
dist = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
sq = (abs(xx - 1400) < 25) & (abs(yy - 420) < 25)
fab = np.median(im[sq], axis=0); ref = np.median(lum[sq])
wgt = np.clip((rad + 20 - dist) / 20.0, 0, 1)[..., None]
grain = 1.0 + 0.03 * rng.standard_normal((H, W, 1))
im = im * (1 - wgt) + np.clip(fab[None, None] * grain, 0, 1) * wgt
lum = 0.3 * im[..., 0] + 0.59 * im[..., 1] + 0.11 * im[..., 2]
blue = (im[..., 2] > im[..., 0] + 0.10)
topm = yy < int(0.45 * H)
TEAL = np.array([0.05, 0.55, 0.52]); NAVY = np.array([0.06, 0.09, 0.22])
sh = np.clip(lum / max(ref, 1e-3), 0.5, 1.3)
out = im.copy()
m1 = topm & blue
out[m1] = np.clip(TEAL[None] * sh[m1][:, None], 0, 1)
orange = topm & (im[..., 0] > im[..., 2] + 0.15)
out[orange] = np.clip(TEAL[None] * 0.8, 0, 1)
low = ~topm & ~((yy > int(0.95 * H)) & (xx > int(0.8 * W)))
out[low] = np.clip(NAVY[None] * (0.6 + 0.8 * lum[low][:, None]), 0, 1)
Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8)).save(os.path.join(out_dir, "res_top_diffuse.png"))
print("TEX researcher scrubs")
