"""v204: ONE small credit line (client Dec 28): fontsize ~0.008 x H, white @ 55% opacity, soft shadow, ~60 px (at 1920) above the bottom.
Laid over the last 2 s of the final action shot by assemble.sh. python3 endcard.py HEIGHT_KEY(540|1440) OUT.png"""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R, OUT = int(sys.argv[1]), sys.argv[2]
W, H = (540, 960) if R == 540 else (1440, 2560)
FP = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'fonts', 'Montserrat-ExtraBold.ttf')
T = 'SFX: freesound.org (CC0) - Kinoton, SKsemi, kyles, kalisemorrison, fordps3, OwlStorm, suntemple, vacuumfan7072, quatricise, MWsfx'
fs = max(6, round(0.008 * H)); f = ImageFont.truetype(FP, fs)
d0 = ImageDraw.Draw(Image.new('L', (1, 1))); w = d0.textlength(T, font=f)
while w > W * 0.94 and fs > 5: fs -= 1; f = ImageFont.truetype(FP, fs); w = d0.textlength(T, font=f)
y = H - round(60 * H / 1920) - fs
sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).text(((W - w) / 2 + 1, y + 1), T, font=f, fill=(0, 0, 0, 120))
im = Image.alpha_composite(Image.new('RGBA', (W, H), (0, 0, 0, 0)), sh.filter(ImageFilter.GaussianBlur(max(1, fs // 6))))
ImageDraw.Draw(im).text(((W - w) / 2, y), T, font=f, fill=(255, 255, 255, 140))
im.save(OUT); print('CREDIT_LINE', OUT, 'font px', fs)
