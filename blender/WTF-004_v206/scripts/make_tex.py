"""Calendar pages (4 months) for the bedroom wall: python3 make_tex.py OUTDIR"""
import sys, os
from PIL import Image, ImageDraw, ImageFont
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
FB = os.path.join(os.path.dirname(__file__), '..', '..', 'assets', 'fonts', 'Montserrat-ExtraBold.ttf')
cols = ['#E8473C', '#F2A229', '#2DA8D8', '#47B36B']
for i, (m, c) in enumerate(zip(['MAY', 'JUNE', 'JULY', 'AUGUST'], cols)):
    W, H = 600, 840
    im = Image.new('RGB', (W, H), '#FBF8F1'); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 200], fill=c)
    f = ImageFont.truetype(FB, 120 if len(m) < 6 else 96); tw = d.textlength(m, font=f)
    d.text(((W - tw) / 2, 30), m, font=f, fill='white')
    fs = ImageFont.truetype(FB, 40)
    for r in range(5):
        for k in range(7):
            n = r * 7 + k + 1
            if n > 31: continue
            x, y = 30 + k * 80, 240 + r * 115
            d.rectangle([x, y, x + 70, y + 100], outline='#C9C2B4', width=3)
            d.text((x + 10, y + 8), str(n), font=fs, fill='#3A3A3A')
    # big red X marks on passed days
    for n in range(1, 32):
        r, k = divmod(n - 1, 7); x, y = 30 + k * 80, 240 + r * 115
        d.line([x + 12, y + 55, x + 58, y + 95], fill='#D63A2F', width=7); d.line([x + 58, y + 55, x + 12, y + 95], fill='#D63A2F', width=7)
    for x in range(60, W, 80):
        d.ellipse([x - 10, 205, x + 10, 225], fill='#555555')
    im.save(f'{out}/cal_{i}.png')
# 3 mm label
im = Image.new('RGBA', (512, 200), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
f = ImageFont.truetype(FB, 150); tw = d.textlength('3 mm', font=f)
d.text(((512 - tw) / 2, 5), '3 mm', font=f, fill=(255, 255, 255, 255), stroke_width=10, stroke_fill=(20, 20, 20, 255))
im.save(f'{out}/label_3mm.png')
print('TEX_DONE')
