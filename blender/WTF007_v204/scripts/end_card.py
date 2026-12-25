"""WTF-007 v203 end card (director: the CC-BY credit only on a 2 s end card). python3 end_card.py OUT_DIR -> card_540.png, card_1440.png
Sky-blue gradient (STYLE_ANIMATED backdrop colours), the credit line centred, no other text."""
import sys, os
from PIL import Image, ImageDraw, ImageFont
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
FP = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'fonts', 'Montserrat-ExtraBold.ttf')
TXT = '3d model (cc by): allenbranch'
top, bot = (0x4F, 0xC3, 0xF7), (0xE8, 0xF7, 0xFF)
for W, H in ((540, 960), (1440, 2560)):
    im = Image.new('RGB', (W, H)); d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / (H - 1); d.line([(0, y), (W, y)], fill=tuple(round(a + (b - a) * t) for a, b in zip(top, bot)))
    font = ImageFont.truetype(FP, round(H * 0.024))
    x0, y0, x1, y1 = d.textbbox((0, 0), TXT, font=font)
    d.text(((W - (x1 - x0)) / 2 - x0, H * 0.5 - (y1 - y0) / 2 - y0), TXT, font=font, fill=(20, 40, 60))
    im.save(os.path.join(OUT, f'card_{W}.png')); print(W, 'text width', x1 - x0)
