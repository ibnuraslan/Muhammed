"""PIL: the generic map texture (map world) and the phone screen states. No real brands or logos."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import random, math, os
OUT = os.path.join(os.path.dirname(__file__), "..", "assets", "ui")
os.makedirs(OUT, exist_ok=True)
F = "/usr/share/fonts/opentype/inter/"
def font(w, s): return ImageFont.truetype(F + {"b": "Inter-Bold.otf", "x": "Inter-ExtraBold.otf", "m": "InterDisplay-Medium.otf"}[w], s)
random.seed(7)
N = 4096
LAND = (244, 214, 160); WATER = (20, 150, 225); ROAD = (255, 255, 255); PARK = (70, 185, 80); BLOCK = (236, 170, 110)
BLOCKS = [(236, 160, 100), (246, 196, 110), (222, 132, 100), (240, 186, 140), (200, 120, 90)]
im = Image.new("RGB", (N, N), LAND); d = ImageDraw.Draw(im)
# city blocks
for i in range(2600):
    x, y = random.randrange(N), random.randrange(N); w, h = random.randrange(30, 120), random.randrange(30, 120)
    d.rectangle([x, y, x + w, y + h], fill=random.choice(BLOCKS))
for i in range(60):
    x, y = random.randrange(N), random.randrange(N); r = random.randrange(60, 220)
    d.ellipse([x - r, y - r * .7, x + r, y + r * .7], fill=PARK)
# road grid (slightly rotated)
for k in range(-20, 60):
    o = k * 140
    d.line([(o, 0), (o - 600, N)], fill=ROAD, width=10 if k % 5 else 22)
    d.line([(0, o), (N, o + 500)], fill=ROAD, width=10 if k % 5 else 22)
# river: band crossing the upper-left area, the bridge (map px) spans it
pts = [(-50, 1300), (500, 1180), (900, 1000), (1300, 760), (1800, 640), (2600, 420), (4200, 300)]
d.line(pts, fill=WATER, width=300, joint="curve")
for p in pts: d.ellipse([p[0] - 150, p[1] - 150, p[0] + 150, p[1] + 150], fill=WATER)
# a coast in the far south-east (where the far city pin is)
d.polygon([(N, 2600), (3500, 3100), (3300, 3600), (3600, N), (N, N)], fill=WATER)
# the bridge: a white road across the river with orange outline
BR = [(820, 1210), (990, 790)]
d.line(BR, fill=(255, 160, 40), width=34); d.line(BR, fill=ROAD, width=20)
im = im.filter(ImageFilter.GaussianBlur(1.2))
im.save(os.path.join(OUT, "map_world.jpg"), quality=92)
print("map ok")
# phone screen states: crop around the bridge
W, H = 1080, 2300
cx, cy, cw = 905, 1000, 620               # map crop centre and width in map px
ch = cw * H / W
crop = im.crop((int(cx - cw / 2), int(cy - ch / 2), int(cx + cw / 2), int(cy + ch / 2))).resize((W, H))
def to_screen(p): return ((p[0] - (cx - cw / 2)) * W / cw, (p[1] - (cy - ch / 2)) * H / ch)
TEAL = (0, 150, 170); ORANGE = (255, 130, 30)
def base(meas=True):
    s = crop.copy(); g = ImageDraw.Draw(s)
    # status bar + search card
    g.rectangle([0, 0, W, 70], fill=(255, 255, 255))
    g.text((40, 14), "9:41", font=font("b", 38), fill=(30, 30, 30))
    g.rounded_rectangle([40, 110, W - 40, 250], 50, fill=(255, 255, 255), outline=(210, 210, 210), width=3)
    g.ellipse([80, 150, 140, 210], outline=TEAL, width=8); g.line([(132, 202), (155, 225)], fill=TEAL, width=9)
    g.text((180, 148), "Measure distance", font=font("m", 54), fill=(70, 70, 70))
    if meas:
        a, b = to_screen(BR[0]), to_screen(BR[1])
        g.line([a, b], fill=ORANGE, width=16)
        for p in (a, b): g.ellipse([p[0] - 28, p[1] - 28, p[0] + 28, p[1] + 28], fill=(255, 255, 255), outline=ORANGE, width=12)
    return s, g
def card(g, value, unit, open_=False, sel=None):
    top = H - 560 if not open_ else H - 1160
    g.rounded_rectangle([30, top, W - 30, H - 40], 60, fill=(255, 255, 255))
    g.rounded_rectangle([W / 2 - 80, top + 24, W / 2 + 80, top + 38], 7, fill=(200, 200, 200))
    g.text((80, top + 80), "Total distance", font=font("m", 50), fill=(110, 110, 110))
    g.text((80, top + 150), value, font=font("x", 150), fill=(20, 20, 20))
    # unit dropdown
    g.rounded_rectangle([80, top + 360, W - 80, top + 470], 30, fill=(235, 248, 250), outline=TEAL, width=5)
    g.text((120, top + 378), unit, font=font("b", 64), fill=TEAL)
    g.polygon([(W - 170, top + 400), (W - 120, top + 400), (W - 145, top + 435)], fill=TEAL)
    if open_:
        for i, u in enumerate(["metres", "feet", "miles", "smoot"]):
            y = top + 500 + i * 140
            if u == sel:
                g.rounded_rectangle([80, y, W - 80, y + 125], 30, fill=TEAL)
                g.text((130, y + 25), u, font=font("x", 70), fill=(255, 255, 255))
                g.text((W - 200, y + 20), "✓", font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 76), fill=(255, 255, 255))
            else:
                g.text((130, y + 25), u, font=font("m", 64), fill=(60, 60, 60))
                g.line([(100, y + 132), (W - 100, y + 132)], fill=(225, 225, 225), width=3)
s, g = base(); card(g, "620.1 m", "metres"); s.save(os.path.join(OUT, "screen_0.png"))
s, g = base(); card(g, "620.1 m", "metres", True, None); s.save(os.path.join(OUT, "screen_1.png"))
s, g = base(); card(g, "620.1 m", "metres", True, "smoot"); s.save(os.path.join(OUT, "screen_2.png"))
s, g = base(); card(g, "364.4", "smoot"); g.text((680, H - 560 + 225), "smoots", font=font("b", 70), fill=TEAL); s.save(os.path.join(OUT, "screen_3.png"))
s, g = base(meas=False); s.save(os.path.join(OUT, "screen_map.png"))
import json; json.dump(dict(cx=cx, cy=cy, cw=cw, ch=ch, N=N, BR=BR), open(os.path.join(OUT, "screen_crop.json"), "w"))
print("screens ok")
