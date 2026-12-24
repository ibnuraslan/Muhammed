"""v202: the CC-BY credit moves off the picture onto a 2 s end card (director review).
python3 endcard.py OUTDIR -> OUTDIR/endcard_{540,1440}.png"""
import sys, os
from PIL import Image, ImageDraw, ImageFont
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "fonts")
LINES = ["3D models (CC BY, Sketchfab)", "", "dilan  ·  Gohar.Munir  ·  iyaroslavm", "Arcaino1013  ·  AK STUDIO  ·  KaramellGlass",
         "Ted Mebratu  ·  Rivaldragon", "Kuutti Siitonen  ·  quedlin  ·  Jan Koorteman"]
for W, H in ((540, 960), (1440, 2560)):
    k = H / 960.0
    im = Image.new("RGB", (W, H), (14, 24, 30)); d = ImageDraw.Draw(im)
    fb = ImageFont.truetype(os.path.join(FD, "Montserrat-ExtraBold.ttf"), round(19 * k))
    fr = ImageFont.truetype(os.path.join(FD, "Montserrat-ExtraBold.ttf"), round(15 * k))
    y = H * 0.40
    for i, t in enumerate(LINES):
        f = fb if i == 0 else fr
        if t:
            x0, y0, x1, y1 = d.textbbox((0, 0), t, font=f); assert x1 - x0 < 0.92 * W, (W, t)
            d.text(((W - (x1 - x0)) / 2 - x0, y - y0), t, font=f, fill=(240, 240, 236) if i == 0 else (200, 210, 214))
        y += (30 if i == 0 else 26) * k
    im.save(os.path.join(OUT, f"endcard_{W}.png"))
print("ENDCARD", OUT)
