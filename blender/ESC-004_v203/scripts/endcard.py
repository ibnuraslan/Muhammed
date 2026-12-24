"""v202 end card (director review Dec 24): a clean 2 s card after the action, with the logo and the CC-BY credit line.
python3 endcard.py OUT.png [W H]"""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT = sys.argv[1]; W, H = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (1080, 1920)
HERE = os.path.dirname(os.path.abspath(__file__))
FP = os.path.join(HERE, '..', '..', 'assets', 'fonts', 'Montserrat-ExtraBold.ttf')
LOGO = os.path.join(HERE, '..', '..', 'assets', 'brand', 'DaKrasFilms_logo_white.png')
im = Image.new('RGB', (W, H))
top, bot = (22, 75, 143), (8, 30, 66)                                  # the sign's deep blue, darker at the bottom
dr = ImageDraw.Draw(im)
for y in range(H):
    t = y / (H - 1); dr.line([(0, y), (W, y)], fill=tuple(round(a + (b - a) * t) for a, b in zip(top, bot)))
lg = Image.open(LOGO).convert('RGBA'); lw = round(W * 0.70); lg = lg.resize((lw, round(lg.height * lw / lg.width)), Image.LANCZOS)
im.paste(lg, ((W - lw) // 2, round(H * 0.45) - lg.height // 2), lg)
k = H / 1920.0
f1 = ImageFont.truetype(FP, round(44 * k)); f2 = ImageFont.truetype(FP, round(25 * k))
def centred(txt, font, y, fill):
    x0, y0, x1, y1 = dr.textbbox((0, 0), txt, font=font); dr.text(((W - (x1 - x0)) / 2 - x0, y - y0), txt, font=font, fill=fill)

CREDIT = ['3D models CC BY 4.0 (Sketchfab): tediuminteractive,', 'FDU_oficial, IvanPetrov, Danil Mishatkin, ElectroNick.',
          'Earth texture: Solar System Scope (CC BY 4.0).', 'Textures: Poly Haven (CC0). Sounds: Freesound (CC0).']
for i, line in enumerate(CREDIT): centred(line, f2, H * 0.80 + i * 40 * k, (205, 220, 240))
im.save(OUT); print('ENDCARD', OUT, W, H)
