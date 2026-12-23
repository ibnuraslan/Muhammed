"""Cheque texture (PIL). python3 make_cheque.py OUT.png  (2048x900, fictional payer, no real names)"""
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import random
out = sys.argv[1]; font = sys.argv[2]
W, H = 2048, 900
im = Image.new('RGB', (W, H), (238, 236, 224))
d = ImageDraw.Draw(im)
rnd = random.Random(3)
for i in range(0, W, 6):     # guilloche-like pale pattern
    d.line([(i, 0), (i + 300, H)], fill=(226, 232, 222), width=1)
for y in range(40, H, 46): d.line([(0, y), (W, y + 30)], fill=(230, 228, 214), width=1)
d.rectangle([20, 20, W - 20, H - 20], outline=(70, 110, 96), width=8)
F = lambda s: ImageFont.truetype(font, s)
d.text((70, 60), 'RIVERSIDE ROAD DEVELOPMENT CO.', font=F(64), fill=(40, 70, 62))
d.text((1560, 70), 'No. 004417', font=F(46), fill=(60, 60, 60))
d.text((70, 250), 'PAY TO THE', font=F(40), fill=(60, 60, 60)); d.text((70, 300), 'ORDER OF', font=F(40), fill=(60, 60, 60))
d.line([(320, 340), (1450, 340)], fill=(80, 80, 80), width=4)
d.text((340, 262), 'the homeowner', font=F(64), fill=(20, 30, 80))
d.rectangle([1500, 230, W - 70, 380], outline=(40, 70, 62), width=6, fill=(250, 250, 240))
d.text((1530, 250), '$200,000', font=F(110), fill=(20, 30, 80))
d.text((70, 440), 'TWO HUNDRED THOUSAND AND 00/100', font=F(58), fill=(20, 30, 80))
d.line([(70, 520), (1650, 520)], fill=(80, 80, 80), width=4); d.text((1680, 470), 'DOLLARS', font=F(46), fill=(60, 60, 60))
d.text((70, 640), 'FOR: relocation', font=F(48), fill=(60, 60, 60))
d.line([(1200, 760), (1950, 760)], fill=(80, 80, 80), width=4)
pts = [(1230 + i * 14, 720 + 25 * ((i * 7919) % 5 - 2) // 2) for i in range(48)]
d.line(pts, fill=(20, 30, 90), width=6)
d.text((70, 800), '|:0417 2280|: 1036 55107 ||', font=F(42), fill=(40, 40, 40))
im = im.filter(ImageFilter.GaussianBlur(0.6))
im.save(out)
