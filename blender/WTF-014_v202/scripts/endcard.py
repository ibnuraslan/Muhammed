"""2 s credit end card overlay (transparent PNG). python3 endcard.py HEIGHT_KEY(540|1440) OUT.png
Small, centred, lower third; a soft dark band so it reads over the moving final shot. Credits on the end card only (director rule)."""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R, OUT = int(sys.argv[1]), sys.argv[2]
W, H = (540, 960) if R == 540 else (1440, 2560); k = H / 960.0
FP = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'fonts', 'Montserrat-ExtraBold.ttf')
lines = [('CREDITS', 15), ('Sound effects: freesound.org (CC0)', 11), ('Kinoton  ·  SKsemi  ·  kyles  ·  kalisemorrison', 10),
         ('fordps3  ·  OwlStorm  ·  suntemple  ·  vacuumfan7072', 10), ('quatricise  ·  MWsfx', 10),
         ('Characters, sets and graphics: Da Kras Films', 11)]
im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
y0 = int(H * 0.60); bh = int(H * 0.19)
band = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(band).rounded_rectangle([int(W * 0.06), y0, int(W * 0.94), y0 + bh], int(16 * k), fill=(4, 30, 38, 170))
im = Image.alpha_composite(im, band.filter(ImageFilter.GaussianBlur(2 * k))); d = ImageDraw.Draw(im)
y = y0 + int(14 * k)
for t, s in lines:
    f = ImageFont.truetype(FP, int(s * k)); w = d.textlength(t, font=f)
    d.text(((W - w) / 2, y), t, font=f, fill=(255, 255, 255, 255) if s != 15 else (182, 255, 59, 255))
    y += int((s + 9) * k)
im.save(OUT); print('ENDCARD', OUT)
