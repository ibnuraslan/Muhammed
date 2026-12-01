"""AIAsleep v008: generated 2D textures (python3 00_textures.py <pkg_dir>)
- man_tee_diffuse.png: the CC0 MakeHuman male_casualsuit02 diffuse, the long-sleeve tee recoloured burnt orange,
  its MakeHuman chest print painted out and the DA KRAS FILMS logo (white) printed on the chest. Jeans kept.
- icon_*.png: the car's driver-monitor screen icons (no text): neutral open eye (cyan), alarm closed eye (red), ok open eye (green)."""
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
PKG = sys.argv[1]; T = os.path.join(PKG, "assets/tex"); os.makedirs(T, exist_ok=True)
D = "/root/.config/blender/5.2/extensions/.user/user_default/mpfb/data/clothes/male_casualsuit02/male_casualsuit02_diffuse.png"
LOGO = "/home/user/Muhammed/blender/assets/brand/DaKrasFilms_logo_white.png"
im = np.array(Image.open(D).convert("RGB")).astype(np.float32) / 255.0
H, W, _ = im.shape
yy, xx = np.mgrid[0:H, 0:W]
r, g, b = im[..., 0], im[..., 1], im[..., 2]
top = yy < 830                                   # the tee panels (upper part) and the sleeves (right column)
sleeves = (xx > 1450) & (yy > 1150)
region = top | sleeves
blue = region & (b - r > 0.18)
orange = region & (r - b > 0.35)
lum = 0.3 * r + 0.59 * g + 0.11 * b
ref = np.median(lum[blue])
TEE = np.array([0.80, 0.22, 0.03])
out = im.copy()
out[blue] = np.clip(TEE[None] * (lum[blue] / ref)[:, None] ** 1.15, 0, 1)
out[orange] = np.clip(np.array([0.95, 0.90, 0.80])[None] * (lum[orange] / np.median(lum[orange]))[:, None], 0, 1)
# paint out the MakeHuman print (ring + figure) on the front panel
cx, cy, rad = 1148, 352, 175
circ = (xx - cx) ** 2 + (yy - cy) ** 2 < rad ** 2
rng = np.random.default_rng(3)
fab = np.median(out[blue & ~circ & (yy < 700) & (xx > 900) & (xx < 1400)], axis=0)
out[circ] = np.clip(fab[None] * (1 + 0.035 * rng.standard_normal((circ.sum(), 1))), 0, 1)
lg = Image.open(LOGO).convert("RGBA")
lw, lh = lg.size; s = 330 / lw
lg = lg.resize((int(lw * s), int(lh * s)), Image.LANCZOS)
a = np.array(lg).astype(np.float32) / 255.0
x0, y0 = cx - a.shape[1] // 2, cy - 10 - a.shape[0] // 2
reg = out[y0:y0 + a.shape[0], x0:x0 + a.shape[1]]
al = a[..., 3:4]
reg[:] = reg * (1 - al) + np.array([0.98, 0.96, 0.93])[None, None] * al
wm = (xx > 1650) & (yy > 1970)                   # the small makehuman.org credit text in the unused corner
out[wm] = out[(xx > 1500) & (xx < 1640) & (yy > 1990)].mean(0)
Image.fromarray((out * 255).astype(np.uint8)).save(os.path.join(T, "man_tee_diffuse.png"))
print("tee", a.shape, x0, y0)

# ---- screen icons (512x512, dark navy glass background, a glowing icon, no text)
def icon(name, col, closed, bg):
    S = 1024; img = Image.new("RGB", (S, S), bg); d = ImageDraw.Draw(img)
    # subtle radial vignette
    arr = np.array(img).astype(np.float32); Y, X = np.mgrid[0:S, 0:S]; rr = np.hypot(X - S / 2, Y - S / 2) / (S / 2)
    arr *= (1.15 - 0.35 * np.clip(rr, 0, 1))[..., None]; img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(img)
    glow = Image.new("RGB", (S, S), (0, 0, 0)); g = ImageDraw.Draw(glow)
    cx, cy, w, h = S // 2, S // 2, 330, 170
    for dd in (g, d):
        lw_ = 34 if dd is g else 22
        if closed:
            dd.arc((cx - w, cy - h - 40, cx + w, cy + h - 40), 20, 160, fill=col, width=lw_)            # closed lid: a down-curved line
            for k in range(-2, 3):                                                                        # lashes
                ang = np.radians(90 + k * 26); x1 = cx + w * np.cos(ang) * 0.95; y1 = cy - 40 + (h) * np.sin(ang) * 0.95
                dd.line((x1, y1, x1 + 60 * np.cos(ang), y1 + 60 * np.sin(ang)), fill=col, width=lw_ - 6)
        else:
            dd.arc((cx - w, cy - h, cx + w, cy + h + 120), 200, 340, fill=col, width=lw_)              # upper lid
            dd.arc((cx - w, cy - h - 120, cx + w, cy + h), 20, 160, fill=col, width=lw_)               # lower lid
            dd.ellipse((cx - 105, cy - 105, cx + 105, cy + 105), outline=col, width=lw_)                # iris
            dd.ellipse((cx - 42, cy - 42, cx + 42, cy + 42), fill=col)                                 # pupil
    glow = glow.filter(ImageFilter.GaussianBlur(28))
    img = Image.fromarray(np.clip(np.array(img).astype(np.int32) + np.array(glow).astype(np.int32), 0, 255).astype(np.uint8))
    # a thin rounded frame line
    ImageDraw.Draw(img).rounded_rectangle((60, 60, S - 60, S - 60), radius=70, outline=tuple(int(c * 0.55) for c in col), width=8)
    img.resize((512, 512), Image.LANCZOS).save(os.path.join(T, name))
icon("icon_neutral.png", (90, 210, 255), False, (6, 14, 34))
icon("icon_alarm.png", (255, 40, 30), True, (40, 3, 4))
icon("icon_ok.png", (60, 255, 110), False, (4, 28, 12))
print("ICONS_DONE")
