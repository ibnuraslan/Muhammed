"""The county notice sheet (A4 portrait, 1050x1485): python3 make_notice.py OUT.png"""
import sys, os
from PIL import Image, ImageDraw, ImageFont
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'fonts', 'Montserrat-ExtraBold.ttf')
W, H = 1050, 1485
im = Image.new('RGB', (W, H), (250, 248, 240)); d = ImageDraw.Draw(im)
def t(y, s, size, col=(25, 25, 30), x=None):
    f = ImageFont.truetype(F, size); w = d.textlength(s, font=f)
    d.text(((W - w) / 2 if x is None else x, y), s, font=f, fill=col)
d.rectangle((0, 0, W, 230), fill=(205, 30, 35))
t(40, 'NOTICE OF', 78, (255, 255, 255)); t(125, 'VIOLATION', 92, (255, 255, 255))
t(290, 'COUNTY STORMWATER', 46, (30, 70, 150)); t(350, 'CODE ENFORCEMENT', 46, (30, 70, 150))
d.line((80, 440, W - 80, 440), fill=(40, 40, 40), width=5)
t(500, 'STORM DRAIN BLOCKED', 54)
t(580, 'WITH CONCRETE', 54)
d.rectangle((70, 700, W - 70, 900), outline=(205, 30, 35), width=10)
t(735, 'REOPEN', 86, (205, 30, 35)); t(825, 'STORM DRAIN', 54, (205, 30, 35))
t(960, 'OR PAY A FINE OF', 50)
t(1040, '$300 PER DAY', 104, (205, 30, 35))
t(1190, 'FOR EVERY DAY IT REMAINS BLOCKED', 34)
for k in range(6): d.line((110, 1280 + k * 28, W - 110 - (k % 3) * 120, 1280 + k * 28), fill=(170, 170, 170), width=6)
im.save(sys.argv[1]); print('NOTICE', sys.argv[1])
