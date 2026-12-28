"""CC-BY credit line overlay PNGs (client rule: 5 s only, end-10 s .. end-5 s, small, centred under the captions).
python3 credit_overlay.py OUT_DIR"""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
FP = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'fonts', 'Montserrat-ExtraBold.ttf')
TXT = '3d model (cc by): hilman mauludin'
for W, H in ((540, 960), (1440, 2560)):            # client rule Dec 28: ONE small line, ~0.008*H, white @ 55 %, soft shadow, ~60 px (at 1920) from the bottom
    k = H / 1920.0; font = ImageFont.truetype(FP, max(8, round(H * 0.008)))
    x0, y0, x1, y1 = ImageDraw.Draw(Image.new('L', (1, 1))).textbbox((0, 0), TXT, font=font)
    x = (W - (x1 - x0)) / 2 - x0; y = H - 60 * k - (y1 - y0) - y0
    sh = Image.new('L', (W, H), 0); ImageDraw.Draw(sh).text((x + k, y + 2 * k), TXT, font=font, fill=150)
    sh = sh.filter(ImageFilter.GaussianBlur(max(1, 2 * k)))
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); im.putalpha(sh)
    ImageDraw.Draw(im).text((x, y), TXT, font=font, fill=(255, 255, 255, 140))
    im.save(os.path.join(OUT, f'credit_{W}.png')); print(W, 'font px', max(8, round(H * 0.008)), 'text width', x1 - x0)
