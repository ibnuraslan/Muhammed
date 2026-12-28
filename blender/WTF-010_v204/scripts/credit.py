"""Credit line (client rule, Dec 28): ONE small line, fontsize ~0.008*H, white @ 55% opacity, soft shadow, ~60 px (at 1920) above the bottom.
Laid over the last 2 s of the final shot by assemble.sh. python3 credit.py OUT_DIR -> credit_540.png, credit_1440.png"""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); FP = os.path.join(HERE, '..', '..', 'assets', 'fonts', 'Montserrat-ExtraBold.ttf')
LINE = "3D models: Poly Haven (CC0)  ·  Sound effects: Freesound (CC0)"
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
for W, H in ((540, 960), (1440, 2560)):
    f = ImageFont.truetype(FP, max(7, round(H * 0.008))); im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im); bx = dr.textbbox((0, 0), LINE, font=f); tw, th = bx[2] - bx[0], bx[3] - bx[1]
    x = (W - tw) / 2 - bx[0]; y = H - round(60 * H / 1920) - th - bx[1]
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).text((x + H / 1920, y + 2 * H / 1920), LINE, font=f, fill=(0, 0, 0, 120))
    sh = sh.filter(ImageFilter.GaussianBlur(max(1, H / 960)))
    im = Image.alpha_composite(sh, im); ImageDraw.Draw(im).text((x, y), LINE, font=f, fill=(255, 255, 255, 140))
    im.save(os.path.join(out, f'credit_{W}.png'))
print('CREDIT', out)
