"""PIL textures: ruler face, laptop keyboard, laptop screen UI, array label (logo). python3 textures.py OUTDIR"""
import sys, os
from PIL import Image, ImageDraw, ImageFont
O = sys.argv[1]; os.makedirs(O, exist_ok=True)
FP = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'fonts', 'Montserrat-ExtraBold.ttf')
LOGO = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'brand', 'DaKrasFilms_logo_dark.png')
LOGOW = LOGO.replace('_dark', '_white')
# ruler: 52 cm tall x 4 cm wide, 10 px/mm
W, H = 400, 5200
im = Image.new('RGB', (W, H), (246, 244, 236)); d = ImageDraw.Draw(im); f = ImageFont.truetype(FP, 110)
for mm in range(0, 501):
    y = H - 100 - mm * 10
    L = 150 if mm % 100 == 0 else (110 if mm % 50 == 0 else (75 if mm % 10 == 0 else 38))
    wdt = 7 if mm % 10 == 0 else 4
    d.rectangle([0, y - wdt // 2, L, y + wdt // 2], fill=(25, 25, 30))
    if mm % 100 == 0:
        t = str(mm // 10); bb = d.textbbox((0, 0), t, font=f)
        d.text((W - 30 - (bb[2] - bb[0]), y - (bb[3] - bb[1]) // 2 - bb[1]), t, font=f, fill=(25, 25, 30))
    elif mm % 50 == 0:
        t = str(mm // 10); f2 = ImageFont.truetype(FP, 70); bb = d.textbbox((0, 0), t, font=f2)
        d.text((W - 40 - (bb[2] - bb[0]), y - (bb[3] - bb[1]) // 2 - bb[1]), t, font=f2, fill=(60, 60, 70))
im.save(f'{O}/ruler.png')
# keyboard 1024x700
im = Image.new('RGB', (1024, 700), (38, 40, 46)); d = ImageDraw.Draw(im)
rows = [14, 14, 13, 12, 11]; kw = 66; y = 40
for r, n in enumerate(rows):
    x = 30 + r * 14
    for k in range(n):
        d.rounded_rectangle([x, y, x + kw - 8, y + 74], 10, fill=(20, 21, 25)); x += kw + 2
    y += 84
d.rounded_rectangle([250, y, 770, y + 74], 10, fill=(20, 21, 25))
d.rounded_rectangle([340, 560 - 0, 690, 690], 14, outline=(60, 62, 70), width=4)
im.save(f'{O}/keyboard.png')
# screen UI 1280x800: dark navy, cyan grid of the array, beam column, axis arrows
im = Image.new('RGB', (1280, 800), (10, 24, 40)); d = ImageDraw.Draw(im)
for i in range(17):
    d.line([(120 + i * 40, 560), (120 + i * 40, 720)], fill=(30, 90, 110), width=2)
for j in range(5):
    d.line([(120, 560 + j * 40), (760, 560 + j * 40)], fill=(30, 90, 110), width=2)
for i in range(16):
    d.ellipse([132 + i * 40, 530, 148 + i * 40, 546], fill=(40, 200, 220))
d.rectangle([420, 120, 460, 520], outline=(40, 200, 220), width=3)
for k in range(8): d.line([(400, 160 + k * 48), (480, 160 + k * 48)], fill=(40, 160, 190), width=3)
d.rounded_rectangle([860, 120, 1200, 720], 24, outline=(40, 120, 150), width=4)
cx, cy = 1030, 330
for (dx, dy) in ((0, -1), (0, 1), (-1, 0), (1, 0)):
    x0, y0 = cx + dx * 95, cy + dy * 95
    d.polygon([(x0 + dx * 45 + dy * 0, y0 + dy * 45 + dx * 0), (x0 - dy * 40 - dx * 10, y0 - dx * 40 - dy * 10), (x0 + dy * 40 - dx * 10, y0 + dx * 40 - dy * 10)], fill=(255, 196, 60))
d.ellipse([cx - 36, cy - 36, cx + 36, cy + 36], outline=(255, 196, 60), width=6)
for k in range(4): d.rounded_rectangle([900, 520 + k * 46, 1160 - k * 50, 550 + k * 46], 10, fill=(30, 110 + k * 20, 140))
im.save(f'{O}/screen.png')
# array front label: plain white aluminium with status LEDs (no logo/text: client rule Dec 28)
im = Image.new('RGBA', (1500, 250), (236, 238, 240, 255))
d = ImageDraw.Draw(im)
for k in range(12): d.ellipse([1000 + k * 38, 105, 1024 + k * 38, 129], fill=(60, 220, 230, 255) if k < 9 else (60, 70, 80, 255))
d.rounded_rectangle([60, 95, 420, 140], 12, fill=(200, 205, 210, 255))
im.convert('RGB').save(f'{O}/array_label.png')
lg = Image.open(LOGO).convert('RGBA')
# laptop lid sticker (round-cornered white with logo)
im = Image.new('RGBA', (1100, 500), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
d.rounded_rectangle([0, 0, 1099, 499], 60, fill=(250, 250, 248, 255))
s = 400 / lg.height; lg3 = lg.resize((int(lg.width * s), 400)); im.alpha_composite(lg3, ((1100 - lg3.width) // 2, 50))
im.save(f'{O}/sticker.png')
print('TEX OK')
