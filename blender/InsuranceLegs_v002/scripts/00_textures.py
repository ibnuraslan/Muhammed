"""InsuranceLegs v002: painted textures (no real brands, no portraits). python3 00_textures.py <out_dir>"""
import sys, os, math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
F = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def font(s): return ImageFont.truetype(F, s)
random.seed(14)

# banknote: plain green note, "$" pictogram in an oval, guilloche bands; no text, no portrait
W, H = 1024, 436
im = Image.new("RGB", (W, H), (178, 214, 160)); d = ImageDraw.Draw(im)
for i in range(0, W, 6): d.line([(i, 0), (i + 40, H)], fill=(160, 200, 142), width=2)
d.rectangle([14, 14, W - 15, H - 15], outline=(40, 110, 60), width=10)
d.rectangle([34, 34, W - 35, H - 35], outline=(70, 140, 80), width=4)
for cx in (190, W - 190):
    d.ellipse([cx - 120, 70, cx + 120, H - 70], fill=(120, 175, 110), outline=(40, 110, 60), width=8)
    d.text((cx, H // 2), "$", font=font(190), fill=(30, 95, 50), anchor="mm")
d.ellipse([W // 2 - 90, H // 2 - 90, W // 2 + 90, H // 2 + 90], outline=(40, 110, 60), width=10)
for a in range(0, 360, 15):
    x = W // 2 + 70 * math.cos(math.radians(a)); y = H // 2 + 70 * math.sin(math.radians(a))
    d.line([(W // 2, H // 2), (x, y)], fill=(70, 140, 80), width=4)
im.save(os.path.join(OUT, "banknote.png"))

# cheque: pale blue, "$7,000" big, blank signature lines (the only words on screen besides FRAUD)
W, H = 1400, 600
im = Image.new("RGB", (W, H), (214, 232, 246)); d = ImageDraw.Draw(im)
for y in range(0, H, 14): d.line([(0, y), (W, y)], fill=(204, 224, 242), width=3)
d.rectangle([12, 12, W - 13, H - 13], outline=(60, 100, 160), width=10)
d.rounded_rectangle([760, 150, 1340, 330], radius=24, fill=(250, 252, 255), outline=(40, 70, 130), width=8)
d.text((1050, 240), "$7,000", font=font(140), fill=(20, 30, 70), anchor="mm")
for y in (420, 500): d.line([(80, y), (680, y)], fill=(70, 100, 150), width=6)
d.line([(820, 500), (1320, 500)], fill=(70, 100, 150), width=6)
d.rectangle([80, 90, 420, 130], fill=(170, 195, 225))
im.save(os.path.join(OUT, "cheque.png"))

# FRAUD stamp mark (RGBA): red, slightly broken ink, tilted
W, H = 1000, 400
im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
d.rounded_rectangle([20, 20, W - 21, H - 21], radius=30, outline=(220, 20, 30, 255), width=26)
d.text((W // 2, H // 2 + 6), "FRAUD", font=font(240), fill=(220, 20, 30, 255), anchor="mm")
px = im.load()
for _ in range(9000):
    x, y = random.randrange(W), random.randrange(H)
    if px[x, y][3]: px[x, y] = (220, 20, 30, random.choice((0, 60, 120)))
im = im.rotate(-8, expand=True, resample=Image.BICUBIC)
im.save(os.path.join(OUT, "fraud_stamp.png"))

# leg scans for the lightbox: two leg silhouettes, identical blue frost bands (pictures only)
W, H = 1000, 800
im = Image.new("RGB", (W, H), (235, 244, 252)); d = ImageDraw.Draw(im)
def leg(cx):
    pts = [(cx - 70, 40), (cx + 70, 40), (cx + 58, 330), (cx + 44, 400), (cx + 52, 620), (cx + 40, 700), (cx + 120, 745), (cx + 120, 775),
           (cx - 50, 775), (cx - 46, 700), (cx - 52, 620), (cx - 44, 400), (cx - 58, 330)]
    return pts
for cx in (330, 670):
    d.polygon(leg(cx), fill=(150, 170, 190), outline=(90, 110, 140))
    d.ellipse([cx - 40, 360, cx + 40, 420], outline=(110, 130, 160), width=6)   # knee
for cx in (330, 670):     # identical frost band from y=470 down
    mask = Image.new("L", (W, H), 0); ImageDraw.Draw(mask).polygon(leg(cx), fill=255)
    band = Image.new("L", (W, H), 0); ImageDraw.Draw(band).rectangle([0, 470, W, H], fill=255)
    from PIL import ImageChops
    m = ImageChops.multiply(mask, band)
    blue = Image.new("RGB", (W, H), (40, 120, 255)); im.paste(blue, (0, 0), m)
d = ImageDraw.Draw(im)
d.rectangle([4, 4, W - 5, H - 5], outline=(40, 60, 90), width=8)
im.save(os.path.join(OUT, "leg_scans.png"))

# thermometer dial: white face, tick marks, blue frost zone at the bottom-left, red at the top-right. No numbers.
S = 1024
im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = S // 2
d.ellipse([8, 8, S - 9, S - 9], fill=(250, 250, 246, 255), outline=(30, 30, 40, 255), width=16)
# dial sweep: 225 deg (bottom-left, cold) clockwise to -45 deg (bottom-right, hot); PIL angles are clockwise from +x
d.arc([90, 90, S - 91, S - 91], 135, 195, fill=(30, 110, 240, 255), width=70)     # frost zone
d.arc([90, 90, S - 91, S - 91], 195, 255, fill=(120, 190, 250, 255), width=70)
d.arc([90, 90, S - 91, S - 91], 255, 345, fill=(250, 200, 60, 255), width=70)
d.arc([90, 90, S - 91, S - 91], 345, 405, fill=(235, 60, 40, 255), width=70)
for k in range(0, 271, 9):
    a = math.radians(135 + k); r0 = 330 if k % 45 else 300
    d.line([(c + r0 * math.cos(a), c + r0 * math.sin(a)), (c + 380 * math.cos(a), c + 380 * math.sin(a))], fill=(30, 30, 40, 255), width=10 if k % 45 == 0 else 5)
# snowflake pictogram in the frost zone, sun pictogram in the hot zone
sx, sy = c - 190, c + 120
for a in range(0, 180, 60):
    r = math.radians(a); d.line([(sx - 60 * math.cos(r), sy - 60 * math.sin(r)), (sx + 60 * math.cos(r), sy + 60 * math.sin(r))], fill=(30, 110, 240, 255), width=14)
ux, uy = c + 190, c + 120
d.ellipse([ux - 32, uy - 32, ux + 32, uy + 32], fill=(240, 150, 30, 255))
for a in range(0, 360, 45):
    r = math.radians(a); d.line([(ux + 44 * math.cos(r), uy + 44 * math.sin(r)), (ux + 66 * math.cos(r), uy + 66 * math.sin(r))], fill=(240, 150, 30, 255), width=10)
im.save(os.path.join(OUT, "thermo_dial.png"))

# wall clock face: ticks only
im = Image.new("RGB", (S, S), (250, 248, 240)); d = ImageDraw.Draw(im)
for k in range(60):
    a = math.radians(k * 6); r0 = 400 if k % 5 else 350
    d.line([(c + r0 * math.cos(a), c + r0 * math.sin(a)), (c + 460 * math.cos(a), c + 460 * math.sin(a))], fill=(25, 25, 30), width=26 if k % 5 == 0 else 8)
im.save(os.path.join(OUT, "clock_face.png"))
print("TEXTURES", sorted(os.listdir(OUT)))

# Dr. Hale's scrubs from the CC0 MakeHuman male_casualsuit06 diffuse (white tee + jeans): the whole garment recoloured to
# teal scrubs with its shading kept, and the MakeHuman prints and the copyright text painted out (EscapeArtist v011 method)
import numpy as np
D = "/root/.config/blender/5.2/extensions/.user/user_default/mpfb/data/clothes/male_casualsuit06/male_casualsuit06_diffuse.png"
im = np.array(Image.open(D).convert("RGB")).astype(np.float32) / 255.0
H, W, _ = im.shape
yy, xx = np.mgrid[0:H, 0:W]
lum = 0.3 * im[..., 0] + 0.59 * im[..., 1] + 0.11 * im[..., 2]
top = yy < int(0.43 * H)
sat = im.max(-1) - im.min(-1)
white = top & (sat < 0.10) & (lum > 0.55)
TEAL = np.array([0.10, 0.62, 0.60])
out = im.copy()
ref_t = np.median(lum[white])
shade_t = np.clip(lum / ref_t, 0.55, 1.15) ** 1.4
cloth = lum > 0.04
out[top & cloth] = np.clip(TEAL[None] * shade_t[top & cloth][:, None], 0, 1)
for x0, x1, y0, y1 in ((0.40, 0.66, 0.09, 0.23), (0.17, 0.33, 0.10, 0.18), (0.70, 0.78, 0.14, 0.19)):
    bx = (xx > x0 * W) & (xx < x1 * W) & (yy > y0 * H) & (yy < y1 * H)
    out[bx] = np.clip(TEAL[None] * np.median(shade_t[white]), 0, 1)
bot = (~top) & cloth
ref_b = np.median(lum[bot])
out[bot] = np.clip(TEAL[None] * 0.85 * (np.clip(lum[bot] / ref_b, 0.5, 1.3) ** 0.5)[:, None], 0, 1)
txt = (yy > int(0.93 * H)) & (xx > int(0.8 * W))
out[txt] = np.median(im[(yy > int(0.9 * H)) & (xx > int(0.8 * W)) & (lum > 0.7)], axis=0)
Image.fromarray((out * 255).astype(np.uint8)).save(os.path.join(OUT, "doc_scrubs_diffuse.png"))
print("SCRUBS OK")
