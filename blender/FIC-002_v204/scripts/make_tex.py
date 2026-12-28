"""FIC-002 generated textures (PIL): menu cover with the restaurant name (THE LAST COURSE), blank menu page, receipt (restaurant-name header, items,
FINAL MEAL CONFIRMED footer), party banner, price sticker, ward tray label.  python3 make_tex.py OUT_DIR"""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
BR = '/home/user/Muhammed/blender/assets/brand/'
MONO = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
MONOB = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf'
SANSB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
SERB = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
def F(p, s): return ImageFont.truetype(p, s)
def logo(col, w):
    L = Image.open(BR + 'DaKrasFilms_logo_white.png').convert('RGBA')
    a = L.split()[3]; c = Image.new('RGBA', L.size, col); c.putalpha(a)
    h = int(L.size[1] * w / L.size[0]); return c.resize((w, h), Image.LANCZOS)
# menu cover: teal leather, gold double border, gold logo
W, H = 1024, 1400
im = Image.new('RGB', (W, H), (18, 92, 96)); d = ImageDraw.Draw(im)
import random; R = random.Random(3)
for i in range(9000):
    x, y = R.randrange(W), R.randrange(H); v = R.randint(-10, 10); p = im.getpixel((x, y))
    d.point((x, y), (max(0, p[0] + v), max(0, p[1] + v), max(0, p[2] + v)))
im = im.filter(ImageFilter.GaussianBlur(1.2)); d = ImageDraw.Draw(im)
gold = (226, 182, 84)
d.rectangle((50, 50, W - 50, H - 50), outline=gold, width=10); d.rectangle((80, 80, W - 80, H - 80), outline=gold, width=4)
# director audit: no studio logo in scene -> the fictional restaurant's own name (THE LAST COURSE)
for t, fs, yy in (('THE', 110, 420), ('LAST', 200, 545), ('COURSE', 150, 770)):
    ft_ = F(SERB, fs); w_ = d.textlength(t, font=ft_); d.text(((W - w_) / 2, yy), t, fill=gold, font=ft_)
d.line((W / 2 - 200, 970, W / 2 + 200, 970), fill=gold, width=5)
ft_ = F(SERB, 46); t = 'RESTAURANT'; w_ = d.textlength(t, font=ft_); d.text(((W - w_) / 2, 1000), t, fill=gold, font=ft_)
im.save(os.path.join(OUT, 'menu_cover.png'))
# blank page: cream paper, thin gold frame, nothing written
im = Image.new('RGB', (W, H), (250, 246, 236)); d = ImageDraw.Draw(im)
d.rectangle((60, 60, W - 60, H - 60), outline=(214, 180, 110), width=5)
im.save(os.path.join(OUT, 'menu_page.png'))
# receipt: 600 x 1800 thermal paper (UV v=1 at the top)
W, H = 640, 1300
im = Image.new('RGB', (W, H), (252, 252, 248)); d = ImageDraw.Draw(im)
for t, fs, yy in (('THE LAST COURSE', 48, 85), ('RESTAURANT', 32, 160)):
    ft_ = F(SERB, fs); w_ = d.textlength(t, font=ft_); d.text(((W - w_) / 2, yy), t, fill=(20, 20, 20), font=ft_)
d.text(((W - d.textlength('* * *', font=F(MONO, 30))) / 2, 225), '* * *', fill=(20, 20, 20), font=F(MONO, 30))
f = F(MONO, 34); fb = F(MONOB, 38); y = 330
def line(t, font=f, yy=None, center=True):
    global y
    w = d.textlength(t, font=font); d.text(((W - w) / 2 if center else 50, y), t, fill=(25, 25, 25), font=font); y += font.size + 22
line('TABLE 1   GUEST 2'); line('-' * 26)
y += 20
d.text((50, y), '1 x BIRTHDAY CAKE', fill=(25, 25, 25), font=f); d.text((470, y), '4.99', fill=(25, 25, 25), font=f); y += 70
line('-' * 26); d.text((50, y), 'TOTAL', fill=(25, 25, 25), font=fb); d.text((470, y), '4.99', fill=(25, 25, 25), font=fb); y += 80
line('PAID IN FULL'); line('-' * 26); y += 40
for k in range(9):           # faint barcode
    pass
x = 110
for k in range(60):
    w_ = R.choice((3, 5, 8)); d.rectangle((x, y, x + w_, y + 110), fill=(30, 30, 30)); x += w_ + R.choice((4, 6, 9))
    if x > W - 110: break
y += 190
FOOT_Y = y
ft = F(SANSB, 52)
for t in ('FINAL MEAL', 'CONFIRMED'):
    w = d.textlength(t, font=ft); d.text(((W - w) / 2, y), t, fill=(150, 10, 10), font=ft); y += 74
print('receipt footer y', FOOT_Y, y, 'of', H)
im.save(os.path.join(OUT, 'receipt.png'))
# receipt back side (blank thermal paper with faint print-through)
im2 = ImageOps.mirror(im).point(lambda v: 252 - (252 - v) * 0.06)
im2.save(os.path.join(OUT, 'receipt_back.png'))
# banner HAPPY BIRTHDAY DAD on 3 colours of bunting background
W, H = 2400, 420
im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
cols = [(255, 92, 120), (255, 200, 40), (60, 190, 230), (130, 220, 90), (190, 110, 240)]
txt = 'HAPPY BIRTHDAY DAD'; ft = F(SANSB, 200); n = len(txt); cw = W / n
for i, ch in enumerate(txt):
    if ch == ' ': continue
    x0 = i * cw; c = cols[i % len(cols)]
    d.polygon([(x0 + 6, 20), (x0 + cw - 6, 20), (x0 + cw / 2, H - 10)], fill=c + (255,))
    w = d.textlength(ch, font=ft); d.text((x0 + (cw - w) / 2, 30), ch, fill=(255, 255, 255, 255), font=ft, stroke_width=6, stroke_fill=(40, 40, 60, 255))
im.save(os.path.join(OUT, 'banner.png'))
# price sticker
im = Image.new('RGB', (400, 220), (255, 140, 20)); d = ImageDraw.Draw(im)
d.rounded_rectangle((8, 8, 392, 212), 30, outline=(255, 255, 255), width=8)
ft = F(SANSB, 120); w = d.textlength('$4.99', font=ft); d.text(((400 - w) / 2, 35), '$4.99', fill=(255, 255, 255), font=ft)
im.save(os.path.join(OUT, 'sticker.png'))
# ward tray label
im = Image.new('RGB', (500, 160), (235, 240, 245)); d = ImageDraw.Draw(im)
ft = F(SANSB, 90); w = d.textlength('WARD 4', font=ft); d.text(((500 - w) / 2, 25), 'WARD 4', fill=(40, 70, 120), font=ft)
im.save(os.path.join(OUT, 'ward.png'))
print('TEX_OK')
