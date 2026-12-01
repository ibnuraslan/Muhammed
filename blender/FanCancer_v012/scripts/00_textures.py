"""FanCancer v012 stage 0: every image the film needs, made from the CC0 MakeHuman garment diffuses (recoloured, prints
removed) plus our own graphics. python3 00_textures.py <out_dir>
- wardrobe: fan_tee (yellow tee, blue jeans), man_jacket (royal-blue staff jacket), player_blue / player_red (jerseys,
  black pants), doctor_scrubs (teal top and trousers), spec_orange / spec_purple / spec_magenta (spectators)
- board_logo: the DA KRAS FILMS logo on a deep-blue dasher-board ad panel; board_art1..3: abstract colour panels (no text)
- phone_note: her note in big BLURRED letters (unreadable), phone_post: his post (a portrait icon + blurred lines)
- cheque: a big presentation cheque, the amount "$10,000" and a signature line, no names or brands"""
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
D = "/root/.config/blender/5.2/extensions/.user/user_default/mpfb/data/clothes/"
LOGO_W = "/home/user/Muhammed/blender/assets/brand/DaKrasFilms_logo_white.png"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
rng = np.random.default_rng(30)

def load(n):
    return np.array(Image.open(D + n + "/" + n + "_diffuse.png").convert("RGB")).astype(np.float32) / 255.0
def save(a, name):
    Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(os.path.join(OUT, name + ".png")); print("tex", name)
def lumof(im): return 0.3 * im[..., 0] + 0.59 * im[..., 1] + 0.11 * im[..., 2]
def recol(out, mask, col, lum, gamma=1.15):
    ref = np.median(lum[mask]); out[mask] = np.clip(np.array(col)[None] * (lum[mask] / ref)[:, None] ** gamma, 0, 1)
def flat_disc(out, mask_shirt, cx, cy, rad):
    H, W, _ = out.shape; yy, xx = np.mgrid[0:H, 0:W]
    circ = (xx - cx) ** 2 + (yy - cy) ** 2 < rad ** 2
    fab = np.median(out[mask_shirt & ~circ], axis=0)
    out[circ] = np.clip(fab[None] * (1 + 0.035 * rng.standard_normal((circ.sum(), 1))), 0, 1)

def tee_suit(n, shirt_col, trim_col, pants_col=None, print_c=None, light_bg=False):
    """MakeHuman casualsuit with a blue tee (01/02/04): tee -> shirt_col, orange trims -> trim_col, jeans -> pants_col"""
    im = load(n); H, W, _ = im.shape; yy, xx = np.mgrid[0:H, 0:W]
    r, g, b = im[..., 0], im[..., 1], im[..., 2]; lum = lumof(im)
    jeans_zone = (yy > 0.40 * H) & (xx < 0.74 * W) if not n.startswith("female") else (yy > 0.40 * H) & (xx < 0.715 * W) & (yy < 0.98 * H)
    blue = (b - g > 0.17) & (b - r > 0.3) & ~jeans_zone
    orange = (r - b > 0.45) & ~jeans_zone
    out = im.copy()
    recol(out, blue, shirt_col, lum); recol(out, orange, trim_col, lum, gamma=0.6)
    if print_c: flat_disc(out, blue, *print_c)
    if pants_col is not None:
        jeans = jeans_zone & ((b > r) | (lumof(im) > 0.25)) & ~((r > 0.75) & (g > 0.75) & (b > 0.75) & light_bg)
        recol(out, jeans, pants_col, lum, gamma=1.0)
    return out

# --- the fan: vivid yellow tee with red trims, blue jeans kept
save(tee_suit("female_casualsuit01", (0.98, 0.74, 0.03), (0.75, 0.05, 0.04), print_c=(1622, 500, 178), light_bg=True), "fan_tee")
# --- the doctor: teal scrubs (top and trousers)
save(tee_suit("female_casualsuit01", (0.02, 0.48, 0.47), (0.02, 0.40, 0.40), pants_col=(0.02, 0.42, 0.42), print_c=(1622, 500, 178), light_bg=True), "doctor_scrubs")
# --- the players: long-sleeve jerseys (male_casualsuit02), white trims, black pants
save(tee_suit("male_casualsuit02", (0.03, 0.16, 0.78), (0.95, 0.95, 0.95), pants_col=(0.035, 0.035, 0.045), print_c=(1149, 350, 150)), "player_blue")
save(tee_suit("male_casualsuit02", (0.80, 0.04, 0.05), (0.95, 0.95, 0.95), pants_col=(0.035, 0.035, 0.045), print_c=(1149, 350, 150)), "player_red")
# --- spectators
save(tee_suit("male_casualsuit04", (1.0, 0.36, 0.02), (0.05, 0.05, 0.3), print_c=(1145, 345, 150)), "spec_orange")
save(tee_suit("male_casualsuit02", (0.38, 0.06, 0.62), (1.0, 0.8, 0.1), print_c=(1149, 350, 150)), "spec_purple")
save(tee_suit("female_casualsuit01", (0.85, 0.05, 0.45), (1.0, 1.0, 1.0), print_c=(1622, 500, 178), light_bg=True), "spec_magenta")

# --- the man: royal-blue staff jacket (male_casualsuit05: grey-green jacket panels), the striped shirt and jeans kept
im = load("male_casualsuit05"); H, W, _ = im.shape; yy, xx = np.mgrid[0:H, 0:W]; lum = lumof(im)
sat = im.max(-1) - im.min(-1)
jeans_zone = (yy > 0.55 * H) & (xx < 0.50 * W)
jacket = (sat < 0.10) & (lum > 0.10) & ~jeans_zone
out = im.copy(); recol(out, jacket, (0.04, 0.16, 0.72), lum, gamma=1.0)
save(out, "man_jacket")

# --- dasher-board ad panels: the logo (white on deep blue), and abstract colour panels with no text
def panel(w, h, bg):
    return Image.new("RGB", (w, h), tuple(int(c * 255) for c in bg))
p = panel(2048, 512, (0.02, 0.10, 0.42)); d = ImageDraw.Draw(p)
d.rectangle([0, 0, 2047, 30], fill=(250, 200, 20)); d.rectangle([0, 481, 2047, 511], fill=(250, 200, 20))
lg = Image.open(LOGO_W).convert("RGBA"); s = 400 / lg.size[1]; lg = lg.resize((int(lg.size[0] * s), 400), Image.LANCZOS)
p.paste(lg, ((2048 - lg.size[0]) // 2, 56), lg); p.save(os.path.join(OUT, "board_logo.png")); print("tex board_logo")
for i, (bg, shapes) in enumerate((((0.85, 0.05, 0.08), [(0.98, 0.78, 0.05), (1, 1, 1)]),
                                  ((0.02, 0.45, 0.30), [(1, 1, 1), (0.98, 0.55, 0.05)]),
                                  ((0.45, 0.06, 0.55), [(0.1, 0.8, 0.95), (1, 1, 1)]))):
    p = panel(2048, 512, bg); d = ImageDraw.Draw(p)
    for k in range(5):
        x0 = 120 + k * 380; c = tuple(int(255 * v) for v in shapes[k % 2])
        if i == 0: d.ellipse([x0, 130, x0 + 250, 380], fill=c)
        elif i == 1: d.polygon([(x0, 400), (x0 + 140, 110), (x0 + 280, 400)], fill=c)
        else: d.rounded_rectangle([x0, 150, x0 + 260, 360], 40, fill=c)
    p.save(os.path.join(OUT, "board_art%d.png" % (i + 1))); print("tex board_art%d" % (i + 1))

# --- phone screens (portrait 540x1170): big letters, then BLURRED so nothing can be read
def blurry_text(img, lines, y0, size, fill, blur):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay); f = ImageFont.truetype(FONT, size)
    y = y0
    for ln in lines:
        w = d.textlength(ln, font=f); d.text(((img.size[0] - w) / 2, y), ln, font=f, fill=fill); y += int(size * 1.25)
    lay = lay.filter(ImageFilter.GaussianBlur(blur)); img.paste(lay, (0, 0), lay)
sc_ = Image.new("RGB", (540, 1170), (255, 255, 255)); d = ImageDraw.Draw(sc_)
d.rectangle([0, 0, 539, 70], fill=(25, 25, 35))
blurry_text(sc_, ["XXXX XXX", "XXXXX XX", "XXX XXXX", "XXXXXX!"], 250, 92, (10, 10, 20, 255), 15)
sc_.save(os.path.join(OUT, "phone_note.png")); print("tex phone_note")
sc_ = Image.new("RGB", (540, 1170), (238, 242, 250)); d = ImageDraw.Draw(sc_)
d.rectangle([0, 0, 539, 70], fill=(25, 25, 35)); d.rectangle([0, 70, 539, 170], fill=(30, 110, 230))
d.rounded_rectangle([40, 210, 500, 690], 28, fill=(255, 255, 255))
d.ellipse([170, 250, 370, 450], fill=(250, 196, 30)); d.ellipse([228, 290, 312, 374], fill=(120, 70, 40))
d.pieslice([195, 380, 345, 560], 180, 360, fill=(120, 70, 40))
d.ellipse([214, 276, 326, 330], fill=(60, 35, 20))
blurry_text(sc_, ["XXXXX XXX", "XXX XXXXX"], 740, 66, (20, 25, 40, 255), 12)
for k in range(4):
    d.rounded_rectangle([60, 920 + k * 52, 480 - 60 * (k % 2), 948 + k * 52], 12, fill=(200, 208, 224))
d.rectangle([0, 1100, 539, 1169], fill=(255, 255, 255))
for k, c in enumerate(((235, 40, 70), (30, 110, 230), (40, 170, 90))):
    d.ellipse([90 + k * 150, 1112, 136 + k * 150, 1158], fill=c)
sc_.save(os.path.join(OUT, "phone_post.png")); print("tex phone_post")

# --- the cheque (2:1): pale blue-green security pattern, border, big amount, signature line
W_, H_ = 2048, 1024
ch = Image.new("RGB", (W_, H_), (236, 246, 240)); d = ImageDraw.Draw(ch)
for k in range(-H_, W_, 26):
    d.line([(k, 0), (k + H_, H_)], fill=(214, 236, 228), width=8)
d.rectangle([28, 28, W_ - 29, H_ - 29], outline=(20, 110, 90), width=22)
d.rectangle([70, 70, W_ - 71, 200], fill=(20, 110, 90))
d.rounded_rectangle([1180, 330, 1960, 560], 30, fill=(255, 255, 255), outline=(20, 110, 90), width=10)
f = ImageFont.truetype(FONT, 170); w = d.textlength("$10,000", font=f); d.text((1570 - w / 2, 355), "$10,000", font=f, fill=(12, 40, 120))
for k in range(3):
    d.line([(110, 380 + k * 120), (1080, 380 + k * 120)], fill=(120, 150, 140), width=8)
d.line([(1180, 820), (1960, 820)], fill=(30, 40, 60), width=8)
d.line([(1260, 800), (1330, 740), (1390, 805), (1450, 735), (1520, 800), (1600, 760)], fill=(20, 40, 140), width=10)
ch.save(os.path.join(OUT, "cheque.png")); print("tex cheque")
