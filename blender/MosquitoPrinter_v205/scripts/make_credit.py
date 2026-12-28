"""v205 (client rule Dec 28): the CC-BY credit = ONE small line, font ≈ 0.008×H, white @ 55 % opacity, soft shadow, ~60 px above the
bottom edge, over the last 2 s of the final action shot. Drawn once as a full-frame 1080×1920 RGBA PNG (textures/credit_line.png);
credit.py composites it in the .blend (scaled to the render size), so RenderStreet renders it and the preview shows the same pixels.
python3 make_credit.py"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1080, 1920
TEXT = "3D models: Sketchfab artists, CC BY 4.0 (full list in the description) · textures + SFX: Poly Haven, Freesound (CC0)"
# the 13 CC-BY authors do not fit in one 15 px line (1487 px); they are listed in CREDITS.md for the description
FP = os.path.join(HERE, '..', '..', 'assets', 'fonts', 'Montserrat-ExtraBold.ttf')
px = round(0.008 * H)                       # 15 px
font = ImageFont.truetype(FP, px)
d0 = ImageDraw.Draw(Image.new('L', (1, 1))); x0, y0, x1, y1 = d0.textbbox((0, 0), TEXT, font=font)
tw, th = x1 - x0, y1 - y0
assert tw <= W - 40, f'credit line too wide: {tw}px'
x = (W - tw) // 2 - x0; y = H - 60 - th - y0          # text bottom 60 px above the frame bottom
sh = Image.new('L', (W, H), 0); ImageDraw.Draw(sh).text((x, y + 1), TEXT, font=font, fill=255); sh = sh.filter(ImageFilter.GaussianBlur(1.6))
tx = Image.new('L', (W, H), 0); ImageDraw.Draw(tx).text((x, y), TEXT, font=font, fill=255)
im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
im.putalpha(sh.point(lambda v: int(v * 0.45)))          # soft shadow, 45 %
white = Image.new('RGBA', (W, H), (255, 255, 255, 0)); white.putalpha(tx.point(lambda v: int(v * 0.55))); im.alpha_composite(white)
out = os.path.join(HERE, '..', 'textures', 'credit_line.png'); im.save(out)
print('CREDIT', out, 'font', px, 'px, width', tw, 'px, text height', th, 'px, bottom gap 60 px')
