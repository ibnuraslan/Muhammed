"""WTF-011 textures (PIL, no readable text): 3 generic game screens, the crayon family drawing, a 3-month wall calendar grid,
the electricity bill (bolt + rising bars), the phone call screen."""
import os, random, math
from PIL import Image, ImageDraw
O = os.environ.get('FM_TEX', '/home/user/work/tex'); os.makedirs(O, exist_ok=True); R = random.Random(3)
def game(i):
    W, H = 640, 400; im = Image.new('RGB', (W, H)); d = ImageDraw.Draw(im)
    top, bot = [((60, 170, 255), (150, 230, 255)), ((255, 120, 60), (255, 210, 120)), ((40, 30, 120), (200, 80, 200))][i]
    for y in range(H):
        t = y / H; d.line([(0, y), (W, y)], fill=tuple(int(top[k] + (bot[k] - top[k]) * t) for k in range(3)))
    if i == 0:   # platformer: hills, blocks, hero
        for k in range(5): d.ellipse([k * 160 - 80, 250, k * 160 + 140, 470], fill=(70, 200, 90))
        d.rectangle([0, 330, W, H], fill=(150, 90, 40)); d.rectangle([0, 322, W, 334], fill=(80, 210, 80))
        for k in range(4): d.rectangle([220 + k * 44, 190, 258 + k * 44, 228], fill=(255, 200, 60), outline=(150, 90, 20), width=4)
        d.rectangle([110, 270, 150, 322], fill=(230, 50, 60)); d.ellipse([112, 240, 148, 276], fill=(255, 210, 170))
        for k in range(6): d.ellipse([300 + k * 50, 100 + 10 * math.sin(k), 330 + k * 50, 130], fill=(255, 230, 80))
    elif i == 1:  # racer: road, car, palms
        d.polygon([(260, 180), (380, 180), (W, H), (0, H)], fill=(70, 70, 80))
        for k in range(6): y = 200 + k * 36; d.rectangle([316 - k * 3, y, 324 + k * 3, y + 18], fill=(255, 255, 255))
        d.rectangle([250, 300, 390, 360], fill=(40, 120, 255)); d.rectangle([270, 280, 370, 310], fill=(120, 200, 255))
        d.ellipse([360, 60, 460, 160], fill=(255, 240, 150))
    else:         # space shooter: stars, ship, aliens, lasers
        for k in range(120): x, y = R.randrange(W), R.randrange(H); d.point((x, y), fill=(255, 255, 255))
        d.polygon([(320, 300), (290, 360), (350, 360)], fill=(80, 240, 255))
        for k in range(5): d.ellipse([120 + k * 90, 80, 170 + k * 90, 120], fill=(130, 255, 90))
        for k in range(3): d.rectangle([318, 180 + k * 40, 322, 200 + k * 40], fill=(255, 80, 80))
    d.rectangle([20, 16, 200, 36], fill=(255, 255, 255)); d.rectangle([24, 20, 24 + 60 + 40 * i, 32], fill=(255, 80, 90))
    im.save(f'{O}/screen{i}.png')
for i in range(3): game(i)
# crayon family drawing: dad, mom, little girl, house, sun (no words)
im = Image.new('RGB', (600, 800), (252, 250, 240)); d = ImageDraw.Draw(im)
def wob(pts, col, w=9):
    q = [(x + R.uniform(-3, 3), y + R.uniform(-3, 3)) for x, y in pts]; d.line(q, fill=col, width=w, joint='curve')
d.ellipse([450, 40, 560, 150], outline=(255, 200, 0), width=10)
for k in range(8): a = k * math.pi / 4; wob([(505 + 70 * math.cos(a), 95 + 70 * math.sin(a)), (505 + 95 * math.cos(a), 95 + 95 * math.sin(a))], (255, 190, 0), 7)
def person(cx, top, h, col, dress=False, hair=None):
    r = h * 0.12; d.ellipse([cx - r, top, cx + r, top + 2 * r], outline=(40, 40, 40), width=7)
    d.arc([cx - r * 0.5, top + r * 0.6, cx + r * 0.5, top + r * 1.5], 20, 160, fill=(220, 40, 40), width=5)
    if hair: wob([(cx - r, top + r), (cx - r * 1.2, top + r * 2.6)], hair, 10); wob([(cx + r, top + r), (cx + r * 1.2, top + r * 2.6)], hair, 10)
    b0 = top + 2 * r; b1 = top + h * 0.62
    if dress: d.polygon([(cx, b0), (cx - h * 0.18, b1), (cx + h * 0.18, b1)], outline=col, fill=None, width=9)
    else: d.rectangle([cx - h * 0.11, b0, cx + h * 0.11, b1], outline=col, width=9)
    wob([(cx - h * 0.1, b0 + 20), (cx - h * 0.3, b0 + h * 0.18)], (40, 40, 40), 7); wob([(cx + h * 0.1, b0 + 20), (cx + h * 0.3, b0 + h * 0.18)], (40, 40, 40), 7)
    wob([(cx - h * 0.06, b1), (cx - h * 0.1, top + h)], (40, 40, 40), 7); wob([(cx + h * 0.06, b1), (cx + h * 0.1, top + h)], (40, 40, 40), 7)
person(150, 300, 420, (40, 90, 220)); person(330, 320, 400, (230, 60, 150), True, (120, 70, 30)); person(480, 470, 250, (255, 120, 190), True, (240, 190, 60))
wob([(20, 740), (580, 740)], (70, 190, 60), 14)
im.save(f'{O}/drawing.png')
# calendar: 3 month grids side by side (colour headers, no words), the X marks are separate keyed objects
im = Image.new('RGB', (1200, 520), (255, 255, 255)); d = ImageDraw.Draw(im)
for m, col in enumerate([(255, 110, 90), (90, 170, 255), (120, 200, 90)]):
    x0 = 20 + m * 395; d.rectangle([x0, 20, x0 + 370, 90], fill=col)
    for r in range(5):
        for c in range(7): d.rectangle([x0 + c * 52 + 4, 110 + r * 78, x0 + c * 52 + 50, 110 + r * 78 + 70], outline=(170, 170, 170), width=3)
im.save(f'{O}/calendar.png')
# electricity bill: bolt icon, rising bar chart, big red total bar (no digits/words)
im = Image.new('RGB', (420, 600), (250, 250, 247)); d = ImageDraw.Draw(im)
d.rectangle([0, 0, 420, 90], fill=(255, 200, 40)); d.polygon([(200, 10), (160, 52), (198, 52), (180, 84), (240, 38), (204, 38), (222, 10)], fill=(40, 40, 40))
for k, h in enumerate([60, 70, 65, 150, 240, 330]):
    d.rectangle([40 + k * 58, 470 - h, 84 + k * 58, 470], fill=(120, 170, 220) if k < 3 else (235, 60, 50))
d.line([(30, 472), (390, 472)], fill=(60, 60, 60), width=4)
for k in range(4): d.rectangle([40, 500 + k * 22, 300 - k * 40, 510 + k * 22], fill=(190, 190, 190))
d.rectangle([300, 520, 390, 580], fill=(235, 60, 50))
im.save(f'{O}/bill.png')
# phone call screen: green call bubble + handset glyph + pulsing rings
im = Image.new('RGB', (360, 720), (20, 30, 50)); d = ImageDraw.Draw(im)
for k in range(3): d.ellipse([180 - 60 - k * 30, 300 - 60 - k * 30, 180 + 60 + k * 30, 300 + 60 + k * 30], outline=(60, 220, 120), width=6)
d.ellipse([130, 250, 230, 350], fill=(60, 220, 120)); d.rounded_rectangle([155, 275, 205, 325], 18, fill=(255, 255, 255))
d.ellipse([140, 560, 220, 640], fill=(235, 60, 60))
im.save(f'{O}/phone.png')
from PIL import Image as _I, ImageDraw as _D
_im = _I.new('L', (1200, 520), 255); _d = _D.Draw(_im); n_ = 0
for mth in range(3):
    x0 = 20 + mth * 395
    for r in range(5):
        for c in range(7):
            if n_ >= 88: break
            cx, cy = x0 + c * 52 + 27, 110 + r * 78 + 35; v = int(n_ * 2.6)
            _d.line([(cx - 16, cy - 22), (cx + 16, cy + 22)], fill=v, width=7); _d.line([(cx + 16, cy - 22), (cx - 16, cy + 22)], fill=v, width=7)
            n_ += 1
_im.save(os.path.join(O, 'calendar_x.png'))
print('TEX_DONE')
