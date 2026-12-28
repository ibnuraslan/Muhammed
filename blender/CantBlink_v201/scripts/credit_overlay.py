"""CC-BY credit line overlay PNGs (client rule, Dec 28: ONE small line, fontsize ~0.008 x H, white at 55 %, soft shadow,
~60 px above the bottom at 1920 high, over the LAST 2 s of the final shot only; no end card).
python3 credit_overlay.py OUT_DIR"""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
FP = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'fonts', 'Montserrat-ExtraBold.ttf')
TXT = '3d models (cc by): chenchanchong, house doctor, bralunit, hilman mauludin'
for W, H in ((540, 960), (1440, 2560)):
    k = H / 960.0; font = ImageFont.truetype(FP, max(7, round(H * 0.008)))
    x0, y0, x1, y1 = ImageDraw.Draw(Image.new('L', (1, 1))).textbbox((0, 0), TXT, font=font)
    x = (W - (x1 - x0)) / 2 - x0; y = H - H * (60 / 1920) - (y1 - y0) - y0
    sh = Image.new('L', (W, H), 0); ImageDraw.Draw(sh).text((x + 0.5 * k, y + k), TXT, font=font, fill=120)
    sh = sh.filter(ImageFilter.GaussianBlur(1.5 * k))
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); im.putalpha(sh)
    ImageDraw.Draw(im).text((x, y), TXT, font=font, fill=(255, 255, 255, 140))  # 55 %
    im.save(os.path.join(OUT, f'credit_{W}.png')); print(W, 'text width', x1 - x0)
