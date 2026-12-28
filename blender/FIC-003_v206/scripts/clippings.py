"""Newspaper clippings with a 'MISSING' headline, tucked into the photo frames (director v206: replaces the flat red
floating tags).  python3 clippings.py OUT_DIR -> clip_1979.png, clip_1986.png, clip_1992.png"""
import sys, os, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
FP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "fonts", "Montserrat-ExtraBold.ttf")
for yr in (1979, 1986, 1992):
    rnd = random.Random(yr); W, H = 360, 460
    im = Image.new("RGB", (W, H), (226, 219, 198)); d = ImageDraw.Draw(im)
    for _ in range(9000):                                            # newsprint grain
        x, y = rnd.randrange(W), rnd.randrange(H); g = rnd.randrange(190, 235); d.point((x, y), fill=(g, g - 6, g - 22))
    d.text((W / 2, 20), "THE DAILY COURIER", font=ImageFont.truetype(FP, 18), fill=(60, 56, 50), anchor="mt")
    d.line((16, 46, W - 16, 46), fill=(70, 66, 60), width=2)
    d.text((W / 2, 56), "MISSING", font=ImageFont.truetype(FP, 66), fill=(22, 20, 18), anchor="mt")
    d.text((W / 2, 128), f"LAST SEEN {yr}", font=ImageFont.truetype(FP, 24), fill=(35, 32, 28), anchor="mt")
    d.rectangle((24, 168, 150, 300), fill=(120, 114, 104)); d.rectangle((30, 174, 144, 294), fill=(160, 152, 138))  # photo box
    for c in (0, 1):                                                 # columns of 'text'
        x0 = 162 if c == 0 else 24; y0 = 170 if c == 0 else 312; x1 = W - 24
        for k in range(9 if c == 0 else 10):
            y = y0 + k * 13; L = x1 - x0 - (rnd.randrange(0, 60) if k % 4 == 3 else 0)
            d.line((x0, y, x0 + L, y), fill=(90, 86, 78), width=4)
    im = im.filter(ImageFilter.GaussianBlur(0.6))
    mask = Image.new("L", (W, H), 255); md = ImageDraw.Draw(mask)        # torn bottom edge
    pts = [(0, H)] + [(x, H - rnd.randrange(0, 14)) for x in range(0, W + 1, 12)] + [(W, H)]; md.polygon(pts, fill=0)
    im.putalpha(mask); im.save(os.path.join(OUT, f"clip_{yr}.png")); print("CLIP", yr)
