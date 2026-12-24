"""Controller screen images (outside Blender; Blender's Python has no PIL). python3 gen_screens.py ASSETS_DIR"""
import os, sys
AS = sys.argv[1]; PH = os.path.join(AS, 'ph')
FONT_P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'fonts', 'Montserrat-ExtraBold.ttf')
SCR_DIR = os.path.join(AS, 'screens'); os.makedirs(SCR_DIR, exist_ok=True)
from PIL import Image as PImg, ImageDraw as PDraw, ImageFont as PFont, ImageFilter as PFilt
def screen_img(name, kind, val=None):
    W, H = 640, 400
    if kind == 'feed':
        src = PImg.open(os.path.join(PH, 'rubble', 'textures', 'rubble_diff_1k.jpg')).convert('RGB').resize((W, int(W * 1.0)))
        im = src.crop((0, 100, W, 100 + H)).filter(PFilt.GaussianBlur(1.2))
        d = PDraw.Draw(im); cx, cy = W // 2, H // 2
        d.ellipse((cx - 40, cy - 40, cx + 40, cy + 40), outline=(60, 255, 140), width=4)
        d.line((cx - 60, cy, cx - 46, cy), fill=(60, 255, 140), width=4); d.line((cx + 46, cy, cx + 60, cy), fill=(60, 255, 140), width=4)
        d.line((cx, cy - 60, cx, cy - 46), fill=(60, 255, 140), width=4); d.line((cx, cy + 46, cx, cy + 60), fill=(60, 255, 140), width=4)
    else:
        im = PImg.new('RGB', (W, H), (10, 30, 40)); d = PDraw.Draw(im)
        f = PFont.truetype(FONT_P, 220); t = f'{val}%'
        x0, y0, x1, y1 = d.textbbox((0, 0), t, font=f); d.text(((W - (x1 - x0)) / 2 - x0, (H - (y1 - y0)) / 2 - y0), t, font=f, fill=(70, 255, 150))
        d.rectangle((40, H - 40, 40 + int((W - 80) * val / 100), H - 24), fill=(70, 255, 150))
    p = os.path.join(SCR_DIR, name + '.png'); im.save(p); return p

for name, kind, val in (('feed', 'feed', None), ('p80', 'pct', 80), ('p88', 'pct', 88), ('p95', 'pct', 95)): print(screen_img(name, kind, val))
