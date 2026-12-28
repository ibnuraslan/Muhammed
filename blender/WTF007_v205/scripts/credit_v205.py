"""WTF-007 v205 CC-BY credit line (client, Dec 28): ONE small line, fontsize ~0.008*H, white at 55% opacity, soft shadow,
~60 px above the bottom edge at 1920 (scaled), laid over the last 2 s of the final shot. python3 credit_v205.py OUT_DIR"""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
FP = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'fonts', 'Montserrat-ExtraBold.ttf')
TXT = '3d model (cc by): allenbranch'
for W, H in ((540, 960), (1440, 2560)):
    k = H / 1920.0; font = ImageFont.truetype(FP, max(7, round(H * 0.008)))
    x0, y0, x1, y1 = ImageDraw.Draw(Image.new('L', (1, 1))).textbbox((0, 0), TXT, font=font)
    x = (W - (x1 - x0)) / 2 - x0; y = H - 60 * k - (y1 - y0) - y0
    sh = Image.new('L', (W, H), 0); ImageDraw.Draw(sh).text((x + 1 * k, y + 2 * k), TXT, font=font, fill=150)
    sh = sh.filter(ImageFilter.GaussianBlur(max(1, 2 * k)))
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); im.putalpha(sh)
    ImageDraw.Draw(im).text((x, y), TXT, font=font, fill=(255, 255, 255, 140))   # 55 % opacity
    im.save(os.path.join(OUT, f'credit_{W}.png')); print(W, 'font px', font.size, 'width', x1 - x0, 'baseline y', round(y))
