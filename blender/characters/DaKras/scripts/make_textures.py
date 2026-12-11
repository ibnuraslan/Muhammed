"""DaKras textures, step 1 (system python3 + PIL + numpy; no Blender needed).
    python3 make_textures.py <mpfb_data_dir> <brand_dir> <out_dir>

Makes, from the CC0 MakeHuman assets and the studio's own logo:
  DaKras_suit_diffuse.png  male_casualsuit06 recoloured: clean white tee (MakeHuman logos removed),
                           red trousers (denim and the back brand patch removed)
  DaKras_suit_normal.png   the suit normal map with the old logo/patch areas flattened
  DaKras_shoes_diffuse.png shoes05 as plain white sneakers (alpha kept)
  DaKras_print.png         "DA KRAS FILMS" chest print = the brand logo, recoloured red, alpha kept
No other brands or text anywhere (PRODUCTION_RULES, logo placement)."""
import sys, os
import numpy as np
from PIL import Image, ImageFilter

MP, BRAND, OUT = sys.argv[1:4]
os.makedirs(OUT, exist_ok=True)
SUIT = os.path.join(MP, "clothes/male_casualsuit06")
RED_TROUSERS = np.array([168, 16, 22], np.float32)      # saturated studio red (sRGB), ~#C41C1E
PRINT_RED = (205, 22, 28)                               # the reference's red print
TEE_WHITE = 238.0

def blur(a, r):
    """Gaussian blur of a float array (0..255) through an 8-bit L image."""
    return np.asarray(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "L").filter(ImageFilter.GaussianBlur(r)), np.float32)

# ------------------------------------------------------------------ suit diffuse
src = np.asarray(Image.open(os.path.join(SUIT, "male_casualsuit06_diffuse.png")).convert("RGB"), np.float32)
H, W, _ = src.shape
lum = src @ np.array([0.299, 0.587, 0.114], np.float32)
mx, mn = src.max(2), src.min(2)
sat = (mx - mn) / np.maximum(mx, 1)
yy = np.arange(H)[:, None] / H                          # 0 = top of the image (v = 1)
shirt = (yy < 0.43)                                     # the tee islands fill the top 43 %
pants = ~shirt
# trouser islands = blue denim (+ the warm patch inside it); the tee band is used whole (its cloth is near the bg grey)
denim = pants & ((src[..., 2] > src[..., 0] + 8) | (src[..., 0] > src[..., 2] + 10))
denim = np.asarray(Image.fromarray((denim * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5))) > 0
bg = pants & ~denim                                     # outside the trouser islands (incl. the corner credit text)

# tee: anything coloured or dark (the logos) is an "ink" pixel; fill it from a large blur of the clean cloth
ink = shirt & ((sat > 0.12) | (lum < 150)) & ~bg
ink_img = Image.fromarray((ink * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(9))
ink = np.asarray(ink_img) > 0
clean = np.where(ink[..., None], np.nan, src)
lum_clean = np.where(ink, np.nan, lum)
# a flat clean white: the AO and normal maps carry the folds (STYLE_ANIMATED: clean solid colours)
tee = np.full(lum.shape, TEE_WHITE, np.float32)
out = src.copy()
for c in range(3):
    out[..., c] = np.where(shirt, np.clip(tee, 0, 255), out[..., c])

# trousers: denim luminance -> red cloth, contrast reduced; the brand patch (warm, saturated leather) is filled
dl = np.where(pants & ~bg, lum, np.nan)
m_, s_ = np.nanmean(dl), np.nanstd(dl)
patch = pants & ~bg & (src[..., 0] > src[..., 2] + 10)  # brown leather label / orange stitches (denim is blue)
patch = np.asarray(Image.fromarray((patch * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(7))) > 0
dl2 = np.where(patch | np.isnan(dl), m_, dl).astype(np.float32)
dl2 = blur(dl2, 1.2)
# keep only fine detail (seams, stitching, weave): the large stone-wash fades are removed with a high-pass
hp = dl2 - blur(dl2, 18)
shade = 1.0 + 0.16 * np.clip(hp / max(np.std(hp[pants & ~bg]), 1), -2.5, 2.5)
for c in range(3):
    out[..., c] = np.where(pants, np.clip(RED_TROUSERS[c] * shade, 0, 255), out[..., c])
out[bg] = (200, 200, 200)                               # flat grey outside the islands (drops the corner credit text)
Image.fromarray(out.astype(np.uint8)).save(os.path.join(OUT, "DaKras_suit_diffuse.png"))
print("SUIT tee ink px", int(ink.sum()), "patch px", int(patch.sum()))

# normal map: flatten the old logo/patch areas so no embossed ghost of them is left
nm = np.asarray(Image.open(os.path.join(SUIT, "male_casualsuit06_normal.png")).convert("RGB"), np.float32)
if nm.shape[:2] != (H, W):
    ink_n = np.asarray(Image.fromarray((ink * 255).astype(np.uint8)).resize(nm.shape[1::-1])) > 0
    patch_n = np.asarray(Image.fromarray((patch * 255).astype(np.uint8)).resize(nm.shape[1::-1])) > 0
else:
    ink_n, patch_n = ink, patch
nm[ink_n | patch_n] = (128, 128, 255)
Image.fromarray(nm.astype(np.uint8)).save(os.path.join(OUT, "DaKras_suit_normal.png"))

# ------------------------------------------------------------------ shoes: plain white sneakers
sh = Image.open(os.path.join(MP, "clothes/shoes05/shoes05_diffuse.png")).convert("RGBA")
a = np.asarray(sh, np.float32)
l = a[..., :3] @ np.array([0.299, 0.587, 0.114], np.float32)
lo, hi = np.percentile(l[a[..., 3] > 0], [5, 95])
w = 170 + 80 * np.clip((l - lo) / max(hi - lo, 1), 0, 1)          # near-white with soft shading
a[..., 0] = a[..., 1] = a[..., 2] = w
Image.fromarray(a.astype(np.uint8), "RGBA").save(os.path.join(OUT, "DaKras_shoes_diffuse.png"))

# ------------------------------------------------------------------ chest print from the brand logo
lg = Image.open(os.path.join(BRAND, "DaKrasFilms_logo_dark.png")).convert("RGBA")
la = np.asarray(lg, np.float32)
alpha = la[..., 3]
pr = np.zeros_like(la)
pr[..., 0], pr[..., 1], pr[..., 2] = PRINT_RED
pr[..., 3] = alpha
pad = 24                                                       # transparent margin so CLIP edges stay clean
img = Image.fromarray(pr.astype(np.uint8), "RGBA")
canvas = Image.new("RGBA", (img.width + 2 * pad, img.height + 2 * pad), (*PRINT_RED, 0))
canvas.paste(img, (pad, pad))
canvas.save(os.path.join(OUT, "DaKras_print.png"))
print("PRINT", canvas.size)
print("TEXTURES_DONE", OUT)
