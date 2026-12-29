"""v205 credit line (MASTER_CHECKLIST, Dec 28): ONE small line, font ~0.008xH, white @55%, soft shadow, ~60 px (at 1920) above the bottom,
laid over the last 2 s of the final shot. python3 credit_line.py OUT_DIR -> credit_540.png, credit_1440.png"""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
FP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "fonts", "Montserrat-ExtraBold.ttf")
TXT = "3D assets: Poly Haven (CC0)  |  SFX: CC0"
for W, H in ((540, 960), (1440, 2560)):
    font = ImageFont.truetype(FP, max(8, round(H * 0.008))); k = H / 1920
    d0 = ImageDraw.Draw(Image.new("L", (1, 1))); x0, y0, x1, y1 = d0.textbbox((0, 0), TXT, font=font)
    x = (W - (x1 - x0)) / 2 - x0; y = H - 60 * k - (y1 - y0) - y0
    sh = Image.new("L", (W, H), 0); ImageDraw.Draw(sh).text((x + k, y + 2 * k), TXT, font=font, fill=150)
    sh = sh.filter(ImageFilter.GaussianBlur(2 * k))
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); im.putalpha(sh.point(lambda v: int(v * 0.6)))
    ImageDraw.Draw(im).text((x, y), TXT, font=font, fill=(255, 255, 255, 140))
    im.save(os.path.join(OUT, f"credit_{W}.png"))
print("CREDIT_LINE", OUT)
