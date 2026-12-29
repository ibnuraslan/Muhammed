"""FIC-003 2D textures (PIL). python3 photo_post.py TEXDIR FONTDIR
- photo_missing_{1,2,3}.jpg: vintage prints (warm fade, soft vignette, white border) of YOUNG / OLDER / SECOND
- family_photo_stamped.jpg: the family photo with an orange film date stamp "JUL 15" (bottom right)
- cuff_jul14.png: wrist display "EVA 3" / "JUL 14" (cyan on dark)
- tv_news.png: 1997 news broadcast frame (4:3) + ticker.png strip
- tag_{1979,1986,1992}.png: red MISSING tags"""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageOps
TD, FD = sys.argv[1], sys.argv[2]
MONT = os.path.join(FD, 'Montserrat-ExtraBold.ttf')
MONO = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf'
if not os.path.exists(MONO): MONO = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
def F(p, s): return ImageFont.truetype(p, s)

def vintage(src, out, warmth=1.0, fade=0.25):
    im = Image.open(src).convert('RGB')
    im = ImageEnhance.Color(im).enhance(0.75)
    r, g, b = im.split()
    r = r.point(lambda v: min(255, int(v * (1.0 + 0.08 * warmth) + 10 * warmth)))
    b = b.point(lambda v: int(v * (1.0 - 0.12 * warmth)))
    im = Image.merge('RGB', (r, g, b))
    im = Image.blend(im, Image.new('RGB', im.size, (236, 222, 196)), fade)
    w, h = im.size
    vig = Image.new('L', (w, h), 0); dv = ImageDraw.Draw(vig); dv.ellipse((-w * 0.25, -h * 0.2, w * 1.25, h * 1.2), fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(w * 0.12))
    im = Image.composite(im, Image.new('RGB', im.size, (120, 100, 80)), vig)
    border = int(w * 0.06)
    im = ImageOps.expand(im, border=border, fill=(244, 240, 230))
    im.save(out, quality=92)

vintage(f'{TD}/portrait_young.png', f'{TD}/photo_missing_1.jpg', 1.3, 0.14)
vintage(f'{TD}/portrait_older.png', f'{TD}/photo_missing_2.jpg', 1.0, 0.10)
vintage(f'{TD}/portrait_second.png', f'{TD}/photo_missing_3.jpg', 0.7, 0.06)

# family photo + date stamp
im = Image.open(f'{TD}/family_photo.png').convert('RGB'); w, h = im.size
d = ImageDraw.Draw(im); f = F(MONO, int(h * 0.085)); txt = "JUL 15"
x0, y0, x1, y1 = d.textbbox((0, 0), txt, font=f)
x = w - (x1 - x0) - int(w * 0.05); y = h - (y1 - y0) - int(h * 0.07)
glow = Image.new('L', im.size, 0); ImageDraw.Draw(glow).text((x, y), txt, font=f, fill=255)
glow = glow.filter(ImageFilter.GaussianBlur(6))
im = Image.composite(Image.new('RGB', im.size, (255, 120, 30)), im, glow.point(lambda v: int(v * 0.55)))
d = ImageDraw.Draw(im); d.text((x, y), txt, font=f, fill=(255, 150, 40))
im = ImageOps.expand(im, border=int(w * 0.035), fill=(250, 248, 242))
im.save(f'{TD}/family_photo_stamped.jpg', quality=93)

# cuff display (2:1)
W, H = 512, 256
im = Image.new('RGB', (W, H), (8, 18, 26)); d = ImageDraw.Draw(im)
d.rounded_rectangle((6, 6, W - 6, H - 6), radius=18, outline=(40, 200, 220), width=4)
d.text((28, 18), "EVA 3", font=F(MONT, 58), fill=(120, 240, 255))
d.text((28, 100), "JUL 14", font=F(MONO, 112), fill=(170, 255, 255))
d.text((330, 32), "O2 98%", font=F(MONO, 34), fill=(90, 210, 150))
im.save(f'{TD}/cuff_jul14.png')

# TV news (4:3, 1997)
W, H = 800, 600
im = Image.new('RGB', (W, H), (18, 40, 92)); d = ImageDraw.Draw(im)
for yy in range(H):
    c = int(30 + 50 * yy / H); d.line((0, yy, W, yy), fill=(14, 30 + c // 3, 70 + c))
# studio backdrop shapes + anchor (OLDER portrait)
d.rectangle((0, 0, W, 90), fill=(170, 20, 30)); d.text((26, 16), "CHANNEL 7  NEWS", font=F(MONT, 48), fill=(255, 255, 255))
try:
    for k, nm in enumerate(('young', 'older', 'second')):
        an = Image.open(f'{TD}/portrait_{nm}.png').convert('RGB').crop((90, 40, 510, 520)).resize((112, 128))
        im.paste(an, (40 + k * 124, 190)); ImageDraw.Draw(im).rectangle((40 + k * 124, 190, 152 + k * 124, 318), outline=(255, 255, 255), width=3)
except Exception:
    pass
d.rectangle((420, 150, 760, 380), fill=(230, 236, 246)); d.text((440, 170), "BREAKING", font=F(MONT, 44), fill=(170, 20, 30))
d.text((440, 230), "NEIGHBOURS", font=F(MONT, 40), fill=(20, 30, 60)); d.text((440, 280), "STILL", font=F(MONT, 40), fill=(20, 30, 60))
d.text((440, 330), "MISSING", font=F(MONT, 40), fill=(20, 30, 60))
d.rectangle((0, 438, W, 540), fill=(250, 250, 250)); d.rectangle((0, 438, 22, 540), fill=(170, 20, 30))
d.text((40, 446), "MARCH 14", font=F(MONT, 40), fill=(20, 30, 60))
d.text((40, 488), "LIVE", font=F(MONT, 34), fill=(170, 20, 30))
d.text((330, 436), "1997", font=F(MONT, 96), fill=(170, 20, 30))
d.rectangle((0, 540, W, H), fill=(10, 14, 30))
im.save(f'{TD}/tv_news.png')
# ticker strip (loops horizontally)
tk = Image.new('RGB', (2400, 60), (10, 14, 30)); d = ImageDraw.Draw(tk)
d.text((10, 8), "  SEARCH CONTINUES FOR MISSING NEIGHBOURS  •  WEATHER: CLEAR SKIES  •  MARCH 14 1997  •  SEARCH CONTINUES FOR MISSING NEIGHBOURS  •  ", font=F(MONT, 36), fill=(255, 220, 80))
tk.save(f'{TD}/ticker.png')

# MISSING tags
for yr in ('1979', '1986', '1992'):
    im = Image.new('RGBA', (600, 220), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, 596, 216), radius=22, fill=(214, 28, 36, 255), outline=(255, 255, 255, 255), width=8)
    d.text((40, 22), "MISSING", font=F(MONT, 92), fill=(255, 255, 255, 255))
    d.text((40, 120), yr, font=F(MONT, 78), fill=(255, 236, 180, 255))
    im.save(f'{TD}/tag_{yr}.png')
print('POST DONE')
