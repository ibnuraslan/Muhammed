"""JungleSoldier v001: texture prep (python3 + PIL). Uniform recolours (luminance -> olive / khaki, folds kept),
the leaflet (no readable text), the crate stencil logo."""
import os, random
from PIL import Image, ImageDraw, ImageFilter, ImageOps, ImageChops
HERE = os.path.dirname(os.path.abspath(__file__)); T = os.path.join(os.path.dirname(HERE), "assets/tex")
D = "/root/.config/blender/5.2/extensions/.user/user_default/mpfb/data/clothes"
def recolour(src, col, out, lo=0.35, hi=1.25, blotch=0.0, seed=1):
    im = Image.open(src).convert("RGBA"); a = im.split()[3]
    g = ImageOps.autocontrast(im.convert("L"), cutoff=1)
    px = g.load(); w, h = g.size
    rgb = Image.new("RGB", (w, h)); rp = rgb.load()
    for y in range(h):
        for x in range(w):
            v = lo + (hi - lo) * px[x, y] / 255.0
            rp[x, y] = tuple(max(0, min(255, int(c * v))) for c in col)
    if blotch:
        random.seed(seed); m = Image.new("L", (w, h), 0); d = ImageDraw.Draw(m)
        for _ in range(int(140 * blotch)):
            x, y, r = random.randint(0, w), random.randint(0, h), random.randint(6, 40)
            d.ellipse((x - r, y - r, x + r, y + r), fill=random.randint(40, 120))
        m = m.filter(ImageFilter.GaussianBlur(9))
        dark = Image.eval(rgb, lambda c: int(c * 0.62))
        rgb = Image.composite(dark, rgb, m)
    rgb.putalpha(a); rgb.save(out)
recolour(f"{D}/male_casualsuit01/male_casualsuit01_diffuse.png", (92, 118, 52), f"{T}/soldier_uniform_diffuse.png")
recolour(f"{D}/male_casualsuit01/male_casualsuit01_diffuse.png", (128, 132, 86), f"{T}/soldier_uniform_old_diffuse.png", lo=0.45, hi=1.2, blotch=1.0)
recolour(f"{D}/male_casualsuit05/male_casualsuit05_diffuse.png", (176, 140, 80), f"{T}/commander_uniform_diffuse.png", lo=0.4, hi=1.2)
# leaflet: cream paper, red band, a printed picture block, grey line blocks (no letters)
W, H = 512, 720; L = Image.new("RGB", (W, H), (246, 238, 214)); d = ImageDraw.Draw(L)
d.rectangle((0, 0, W, 90), fill=(200, 24, 30)); d.rectangle((0, 90, W, 104), fill=(250, 250, 250)); d.rectangle((0, 104, W, 118), fill=(30, 60, 150))
d.rectangle((40, 150, W - 40, 400), fill=(70, 66, 60)); d.rectangle((52, 162, W - 52, 388), fill=(150, 142, 128))
random.seed(5)
for i in range(14):
    x0 = 52 + random.randint(0, 260); d.ellipse((x0, 250 + random.randint(0, 70), x0 + 40, 330 + random.randint(0, 50)), fill=(90, 84, 76))
for row in range(9):
    y = 430 + row * 30; x = 40
    while x < W - 60:
        ln = random.randint(20, 70); d.rectangle((x, y, min(W - 40, x + ln), y + 10), fill=(60, 56, 52)); x += ln + 12
L = L.filter(ImageFilter.GaussianBlur(0.6)); L.save(f"{T}/leaflet.png")
# crate stencil: the white logo on olive-drab planks (logo crisp)
logo = Image.open("/home/user/Muhammed/blender/assets/brand/DaKrasFilms_logo_white.png").convert("RGBA")
C = Image.new("RGBA", (1024, 640), (64, 82, 40, 255)); dc = ImageDraw.Draw(C)
for i in range(1, 5): dc.line((0, i * 128, 1024, i * 128), fill=(44, 58, 28, 255), width=5)
lg = logo.resize((860, int(860 * logo.size[1] / logo.size[0])), Image.LANCZOS)
C.alpha_composite(lg, ((1024 - lg.size[0]) // 2, (640 - lg.size[1]) // 2)); C.convert("RGB").save(f"{T}/crate_logo.png")
print("TEX done")
