"""CC-BY credit line (client + MASTER_CHECKLIST, Dec 28 2026): ONE small line, font ≈ 0.008×H, white at 55 % opacity, soft shadow,
~60 px above the bottom edge at 1920 tall (0.03125×H). Laid over the LAST 2 s of the film only. No logo card, no end card.
python3 credit_line.py OUT_DIR   -> credit_540.png, credit_1080.png, credit_1440.png (transparent, full frame)"""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
FP = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'fonts', 'Montserrat-ExtraBold.ttf')
TXT = '3d models (cc by): rynnytry, kuutti siitonen, silver shield, lo\u00efc'
for W, H in ((540, 960), (1080, 1920), (1440, 2560)):
    font = ImageFont.truetype(FP, max(8, round(H * 0.008)))
    x0, y0, x1, y1 = ImageDraw.Draw(Image.new('L', (1, 1))).textbbox((0, 0), TXT, font=font)
    x = (W - (x1 - x0)) / 2 - x0; y = H - H * 0.03125 - (y1 - y0) - y0
    k = H / 1920.0
    sh = Image.new('L', (W, H), 0); ImageDraw.Draw(sh).text((x + k, y + 1.5 * k), TXT, font=font, fill=110)
    sh = sh.filter(ImageFilter.GaussianBlur(max(0.8, 1.5 * k)))
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); im.putalpha(sh)
    ImageDraw.Draw(im).text((x, y), TXT, font=font, fill=(255, 255, 255, 140))     # white @ 55 %
    im.save(os.path.join(OUT, f'credit_{W}.png')); print(W, 'font', font.size, 'px, text width', x1 - x0, 'px, baseline area y', round(y))
