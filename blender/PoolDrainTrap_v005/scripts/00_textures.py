"""PoolDrainTrap v005: garment textures from the CC0 MakeHuman diffuse maps (shading kept, prints removed).
python3 00_textures.py <out_dir>
  boy_suit      female_casualsuit02 -> cyan rash-guard top (orange trims kept as accents), red-orange swim shorts
  guard_suit    female_casualsuit02 -> lifeguard red tee, navy shorts
  mom_suit      female_casualsuit01 -> magenta tee with a larger, clean DA KRAS FILMS logo (white) on the chest, jeans kept
  dad_suit      male_casualsuit04   -> teal tee (print removed), jeans kept
  medic_suit    male_casualsuit01   -> navy shirt and trousers"""
import sys, os
import numpy as np
from PIL import Image
CL = "/root/.config/blender/5.2/extensions/.user/user_default/mpfb/data/clothes"
LOGO_W = "/home/user/Muhammed/blender/assets/brand/DaKrasFilms_logo_white.png"
out_dir = sys.argv[1]; os.makedirs(out_dir, exist_ok=True)
def load(n): return np.array(Image.open(f"{CL}/{n}/{n}_diffuse.png").convert("RGB")).astype(np.float32) / 255.0
def save(a, n): Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(os.path.join(out_dir, n + ".png")); print("TEX", n)
def lum(a): return 0.3 * a[..., 0] + 0.59 * a[..., 1] + 0.11 * a[..., 2]
def recolor(a, mask, col, flat=0.6):
    L = lum(a); ref = np.median(L[mask]); sh = np.clip(L / max(ref, 1e-3), 0.5, 1.3)
    sh = 1 + (sh - 1) * (1 - flat)          # flatten washes / fades (clean animated look)
    out = a.copy(); out[mask] = np.clip(np.array(col)[None] * sh[mask][:, None], 0, 1); return out
def paint_disc(a, cx, cy, rad, col, rng):
    H, W, _ = a.shape; yy, xx = np.mgrid[0:H, 0:W]
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2); w = np.clip((rad + 20 - d) / 20.0, 0, 1)[..., None]
    fill = np.clip(np.array(col)[None, None] * (1 + 0.02 * rng.standard_normal((H, W, 1))), 0, 1)
    return a * (1 - w) + fill * w
def regions(a, sleeves=True):
    H, W, _ = a.shape; yy, xx = np.mgrid[0:H, 0:W]
    sat = a.max(-1) - a.min(-1)
    bg = (sat < 0.07) & (lum(a) > 0.6)
    top = (yy < 0.47 * H) | ((xx > 0.72 * W) & (yy > 0.55 * H) & (yy < 0.92 * H))
    orange = (a[..., 0] > a[..., 2] + 0.25)
    tee = top & ~bg & ~orange
    trim = top & orange
    bottom = ~top & ~bg & ~((yy > 0.95 * H) & (xx > 0.75 * W))
    return tee, trim, bottom
rng = np.random.default_rng(10)
# ---- female_casualsuit02 (tee + denim shorts): print at (1605, 565) r 245 on the 2048 map
for name, tee_c, trim_c, bot_c in (("boy_suit", (0.02, 0.55, 0.85), (1.0, 0.45, 0.05), (0.95, 0.22, 0.05)),
                                   ("guard_suit", (0.85, 0.05, 0.04), (0.95, 0.95, 0.95), (0.04, 0.07, 0.25))):
    a = load("female_casualsuit02"); tee, trim, bot = regions(a)
    a = paint_disc(a, 1605, 565, 250, np.median(a[tee], axis=0), rng)
    tee, trim, bot = regions(a)
    a = recolor(a, tee, tee_c, 0.7); a = recolor(a, trim, trim_c, 0.7); a = recolor(a, bot, bot_c, 0.85)
    save(a, name)
# ---- mom: female_casualsuit01, magenta tee + our logo, larger (director: keep it, readable >= 1.5 s in the ending)
a = load("female_casualsuit01"); tee, trim, bot = regions(a)
a = paint_disc(a, 1605, 565, 250, np.median(a[tee], axis=0), rng)
tee, trim, bot = regions(a)
a = recolor(a, tee, (0.80, 0.05, 0.45), 0.7); a = recolor(a, trim, (1.0, 0.85, 0.2), 0.7)
if os.environ.get("MOM_LOGO", "1") == "1":
  lg = Image.open(LOGO_W).convert("RGBA")
  H, W, _ = a.shape
  lw = int(os.environ.get("MOM_LOGO_W", "420")); lh = int(lg.size[1] * lw / lg.size[0])
  lg = lg.resize((lw, lh), Image.LANCZOS).rotate(-90, expand=True)   # the chest panel's UV runs sideways (print orientation)
  la = np.array(lg).astype(np.float32) / 255.0
  cx, cy = int(os.environ.get("MOM_LOGO_CX", "1605")), int(os.environ.get("MOM_LOGO_CY", "485")); h2, w2 = la.shape[0] // 2, la.shape[1] // 2
  sub = a[cy - h2:cy - h2 + la.shape[0], cx - w2:cx - w2 + la.shape[1]]
  al = la[..., 3:4]; sub[:] = sub * (1 - al) + la[..., :3] * al
save(a, "mom_suit")
# ---- dad: male_casualsuit04 (tee + jeans), print at (1120, 465) r 262
a = load("male_casualsuit04"); H, W, _ = a.shape; yy, xx = np.mgrid[0:H, 0:W]
blue = (a[..., 2] > a[..., 0] + 0.15) & (yy < 0.42 * H) & (a.max(-1) - a.min(-1) > 0.15)
a = paint_disc(a, 1120, 465, 270, np.median(a[blue], axis=0), rng)
blue = (a[..., 2] > a[..., 0] + 0.15) & (yy < 0.42 * H) & (a.max(-1) - a.min(-1) > 0.15)
blue |= (xx > 0.66 * W) & (yy < 0.42 * H) & (a[..., 2] > a[..., 0])
orange = (a[..., 0] > a[..., 2] + 0.25) & (yy < 0.42 * H)
a = recolor(a, blue, (0.02, 0.50, 0.42), 0.7); a = recolor(a, orange, (0.95, 0.85, 0.2), 0.7)
save(a, "dad_suit")
# ---- medic: male_casualsuit01 -> navy, flattened
a = load("male_casualsuit01"); sat = a.max(-1) - a.min(-1)
m = (sat > 0.04) | (lum(a) < 0.5)
a = recolor(a, m, (0.05, 0.08, 0.22), 0.8)
save(a, "medic_suit")

# ---- the ambulance livery (Sketchfab "Shvan '92 Ambulance", CC-BY): keep the red stripes, remove every word, number
# and emblem (letters inside the red blocks are filled by a morphological closing of the red mask)
from PIL import ImageFilter
if len(sys.argv) > 2:
    src = sys.argv[2]
    a = np.array(Image.open(src).convert("RGB")).astype(np.float32) / 255.0
    red = (a[..., 0] > 0.55) & (a[..., 1] < 0.35) & (a[..., 2] < 0.35)
    m = Image.fromarray((red * 255).astype(np.uint8))
    m = m.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.MinFilter(15))
    red2 = np.array(m) > 127
    out = np.ones_like(a) * np.array([0.93, 0.93, 0.92])[None, None]
    out[red2] = np.array([0.80, 0.04, 0.04])
    save(out, "amb_livery")
