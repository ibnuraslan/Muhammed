"""Prop textures for MimePolice v201 (PIL). Fonts: Montserrat ExtraBold (OFL, repo), Noto Color Emoji (OFL)."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os, sys, random
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
MONT = os.path.join(os.path.dirname(__file__), '..', '..', 'assets', 'fonts', 'Montserrat-ExtraBold.ttf')
EMO = '/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf'
def mont(s): return ImageFont.truetype(MONT, s)
# thumbs-down card (square paddle face)
im = Image.new('RGB', (1024, 1024), (250, 246, 236)); d = ImageDraw.Draw(im)
d.rounded_rectangle((30, 30, 994, 994), 70, outline=(212, 40, 40), width=42)
e = Image.new('RGBA', (160, 160), (0, 0, 0, 0)); ImageDraw.Draw(e).text((10, 10), '\U0001F44E', font=ImageFont.truetype(EMO, 109), embedded_color=True)
e = e.crop(e.getbbox()).resize((640, 640), Image.LANCZOS); im.paste(e, ((1024 - 640) // 2, 150), e)
im.save(os.path.join(OUT, 'card_thumbsdown.png'))
# banknote (generic, no real currency design): green guilloche, big "100"
W, H = 1024, 480
im = Image.new('RGB', (W, H), (120, 170, 110)); d = ImageDraw.Draw(im)
r = random.Random(4)
for i in range(0, W, 6): d.line((i, 0, i + 120, H), fill=(105 + r.randint(0, 12), 160 + r.randint(0, 12), 100), width=2)
d.rectangle((14, 14, W - 14, H - 14), outline=(40, 90, 50), width=10)
d.ellipse((W // 2 - 150, H // 2 - 150, W // 2 + 150, H // 2 + 150), fill=(190, 215, 170), outline=(40, 90, 50), width=8)
d.text((60, 40), '100', font=mont(110), fill=(30, 75, 40)); d.text((W - 260, H - 160), '100', font=mont(110), fill=(30, 75, 40))
d.text((W // 2 - 60, H // 2 - 60), '$', font=mont(120), fill=(40, 90, 50))
im.save(os.path.join(OUT, 'banknote.png'))
# taxi door decal: DA KRAS FILMS (transparent png)
im = Image.new('RGBA', (1400, 360), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
d.rounded_rectangle((10, 10, 1390, 350), 60, fill=(20, 20, 24, 255))
d.text((700, 130), 'DA KRAS', font=mont(150), fill=(255, 210, 40, 255), anchor='mm')
d.text((700, 270), 'FILMS', font=mont(100), fill=(255, 255, 255, 255), anchor='mm')
im.save(os.path.join(OUT, 'decal_dakras.png'))
# v205 taxi door: fictional cab company (client rule: no studio logo in the scene)
im = Image.new('RGBA', (1400, 360), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
d.rounded_rectangle((10, 10, 1390, 350), 60, fill=(20, 20, 24, 255))
d.text((700, 135), 'TAXI SOL', font=mont(150), fill=(255, 210, 40, 255), anchor='mm')
d.text((700, 272), '24 HORAS', font=mont(90), fill=(255, 255, 255, 255), anchor='mm')
im.save(os.path.join(OUT, 'decal_cab.png'))
# taxi checker stripe
im = Image.new('RGB', (512, 64), (20, 20, 20)); d = ImageDraw.Draw(im)
for i in range(0, 512, 32):
    d.rectangle((i, 0, i + 15, 31), fill=(245, 245, 240)); d.rectangle((i + 16, 32, i + 31, 63), fill=(245, 245, 240))
im.save(os.path.join(OUT, 'checker.png'))
# ticket pad cover: "MULTA" (fine) + lines
im = Image.new('RGB', (600, 800), (245, 240, 225)); d = ImageDraw.Draw(im)
d.rectangle((0, 0, 600, 150), fill=(40, 70, 140)); d.text((300, 75), 'MULTA', font=mont(90), fill=(255, 255, 255), anchor='mm')
for y in range(220, 760, 60): d.line((50, y, 550, y), fill=(150, 160, 180), width=4)
d.text((60, 180), 'TRANSITO  Nº 0417', font=mont(36), fill=(40, 70, 140))
im.save(os.path.join(OUT, 'ticketpad.png'))
# chart title
im = Image.new('RGBA', (1600, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
d.text((800, 130), 'TRAFFIC DEATHS', font=mont(170), fill=(255, 255, 255, 255), anchor='mm')
im.save(os.path.join(OUT, 'chart_title.png'))
im = Image.new('RGBA', (800, 140), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
d.text((400, 70), 'reportedly', font=mont(90), fill=(255, 255, 255, 255), anchor='mm')
im.save(os.path.join(OUT, 'chart_reportedly.png'))
print('TEX_OK')
