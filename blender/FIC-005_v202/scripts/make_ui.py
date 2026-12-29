"""FIC-005: generate the in-scene text textures (labels, newspaper, day screen, phone UI, name stitch, banner).
python3 make_ui.py OUTDIR"""
import sys, os, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, '..', '..', 'assets', 'fonts', 'Montserrat-ExtraBold.ttf')
BRAND = os.path.join(HERE, '..', '..', 'assets', 'brand')
def fnt(s): return ImageFont.truetype(FONT, s)
def ctext(d, W, y, txt, f, fill):
    w = d.textlength(txt, font=f); d.text(((W - w) / 2, y), txt, font=f, fill=fill)

def label(name, lines, bg=(250, 246, 236), fg=(30, 30, 34), accent=None, size=(1200, 600)):
    im = Image.new('RGB', size, bg); d = ImageDraw.Draw(im); W, H = size
    if accent: d.rectangle([0, 0, W, 28], fill=accent); d.rectangle([0, H - 28, W, H], fill=accent)
    tot = sum(s for _, s, _ in lines) + 30 * (len(lines) - 1); y = (H - tot) / 2
    for txt, s, col in lines:
        ctext(d, W, y, txt, fnt(s), col or fg); y += s + 30
    im.save(os.path.join(OUT, name))

label('lab_phone.png', [('MOBILE PHONE', 92, None), ('YEAR 2041', 140, (200, 30, 40))])
label('lab_news.png', [('NEWSPAPER', 92, None), ('YEAR 2037', 140, (200, 30, 40))])
label('lab_trophy.png', [('CHAMPIONSHIP TROPHY', 84, None), ('YEAR 2034', 140, (200, 30, 40))])
label('lab_lock.png', [('DO NOT OPEN', 150, (255, 255, 255)), ('UNTIL THURSDAY', 118, (255, 214, 60))], bg=(178, 20, 28), size=(1400, 700))
label('lab_blank.png', [('- - - - - -', 120, (70, 120, 110)), ('', 10, None)], bg=(34, 44, 46), size=(1400, 700), accent=(60, 90, 86))
label('lab_acq.png', [('EXHIBIT', 160, (120, 255, 170)), ('ACQUIRED', 160, (120, 255, 170))], bg=(10, 16, 14), size=(1400, 700))
label('lab_reserved.png', [('', 10, None)], bg=(12, 14, 18), size=(1400, 700))
# day screens (wall info screen): TUESDAY / WEDNESDAY / THURSDAY
for dname in ('TUESDAY', 'WEDNESDAY', 'THURSDAY'):
    im = Image.new('RGB', (1600, 900), (12, 40, 70)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 1600, 150], fill=(0, 150, 190)); ctext(d, 1600, 30, 'TODAY', fnt(90), (255, 255, 255))
    ctext(d, 1600, 330, dname, fnt(230 if len(dname) < 9 else 190), (255, 255, 255))
    im.save(os.path.join(OUT, f'day_{dname.lower()}.png'))
# phone 2041 screen
im = Image.new('RGB', (600, 1300), (4, 10, 30)); d = ImageDraw.Draw(im)
for r in range(560, 0, -8):
    c = int(30 + 120 * (1 - r / 560)); d.ellipse([300 - r, 560 - r, 300 + r, 560 + r], fill=(0, c // 2 + 20, c + 40))
ctext(d, 600, 430, '2041', fnt(200), (230, 250, 255)); ctext(d, 600, 680, '09:41', fnt(80), (160, 230, 255))
for i in range(4):
    for j in range(3): d.rounded_rectangle([90 + j * 150, 880 + i * 0 + 0, 190 + j * 150, 980], 26, fill=(40 + 60 * j, 120, 220 - 40 * j))
im.save(os.path.join(OUT, 'phone_screen.png'))
# newspaper (headline readable, body text as grey lines)
random.seed(4)
im = Image.new('RGB', (1400, 1900), (238, 232, 216)); d = ImageDraw.Draw(im)
ctext(d, 1400, 50, 'THE WORLD HERALD', fnt(120), (25, 25, 25)); d.rectangle([60, 210, 1340, 218], fill=(25, 25, 25))
ctext(d, 1400, 232, 'MONDAY, MARCH 3, 2037', fnt(48), (60, 60, 60)); d.rectangle([60, 300, 1340, 304], fill=(25, 25, 25))
ctext(d, 1400, 370, 'WAR DECLARED', fnt(150), (150, 18, 22))
d.rectangle([80, 640, 760, 1120], fill=(150, 150, 150)); d.rectangle([100, 660, 740, 1100], fill=(110, 115, 120))
for k in range(6):
    x0 = 100 + random.randint(0, 500); d.polygon([(x0, 1100), (x0 + 80, 900 - k * 20), (x0 + 160, 1100)], fill=(80, 82, 86))
for col in range(2):
    for ln in range(30):
        x0 = 800 + col * 280 if ln < 15 else 80 + col * 640; y0 = 640 + ln * 34 if ln < 15 else 1160 + (ln - 15) * 44
        if ln >= 15 and col == 1: x0 = 720
        w = random.randint(180, 240) if ln < 15 else random.randint(480, 600)
        d.rectangle([x0, y0, x0 + w, y0 + 12], fill=(120, 116, 108))
im.save(os.path.join(OUT, 'newspaper.png'))
# trophy plaque
label('plaque.png', [('CHAMPIONS', 120, (60, 40, 10)), ('2034', 150, (60, 40, 10))], bg=(212, 170, 70), size=(1000, 500))
# name stitch (embroidery look): red thread letters with a darker outline, transparent background
im = Image.new('RGBA', (1000, 420), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
f = fnt(300); w = d.textlength('LEO', font=f)
for dx in range(-7, 8):
    for dy in range(-7, 8):
        if dx * dx + dy * dy <= 49: d.text(((1000 - w) / 2 + dx, 30 + dy), 'LEO', font=f, fill=(90, 8, 12, 255))
d.text(((1000 - w) / 2, 30), 'LEO', font=f, fill=(196, 22, 30, 255))
# thread stripes
px = im.load()
for y in range(420):
    for x in range(1000):
        r, g, b, a = px[x, y]
        if a and (x + y) % 9 < 3: px[x, y] = (int(r * 0.82), int(g * 0.82), int(b * 0.82), a)
im.save(os.path.join(OUT, 'stitch_leo.png'))
# staff badge
im = Image.new('RGB', (600, 900), (255, 255, 255)); d = ImageDraw.Draw(im)
d.rectangle([0, 0, 600, 220], fill=(0, 140, 180)); ctext(d, 600, 70, 'STAFF', fnt(110), (255, 255, 255))
d.ellipse([170, 280, 430, 540], fill=(201, 150, 30)); ctext(d, 600, 600, 'LEO', fnt(170), (30, 30, 34))
im.save(os.path.join(OUT, 'badge.png'))
# museum banner (client Dec 28: no studio logo or title anywhere): a fictional museum name
im = Image.new('RGBA', (1000, 3000), (150, 16, 30, 255)); d = ImageDraw.Draw(im)
d.rectangle([40, 40, 960, 2960], outline=(230, 180, 70, 255), width=14)
for k, w_ in enumerate(('MUSEUM', 'OF', 'TOMORROW')):
    f_ = fnt(150 if w_ != 'OF' else 110); tw_ = d.textlength(w_, font=f_); d.text(((1000 - tw_) / 2, 1080 + k * 230), w_, font=f_, fill=(250, 236, 200, 255))
im.convert('RGB').save(os.path.join(OUT, 'banner_logo.png'))
# future posters for the walls (no text)
for k, (c1, c2) in enumerate([((20, 40, 110), (255, 120, 60)), ((60, 10, 80), (0, 220, 230)), ((10, 70, 60), (250, 220, 80))]):
    im = Image.new('RGB', (800, 1100), c1); d = ImageDraw.Draw(im)
    for r in range(380, 0, -6):
        t = r / 380; d.ellipse([400 - r, 420 - r, 400 + r, 420 + r], fill=tuple(int(c2[i] * (1 - t) + c1[i] * t) for i in range(3)))
    random.seed(k)
    for i in range(14):
        x = random.randint(0, 760); h = random.randint(200, 620); w = random.randint(40, 110)
        d.rectangle([x, 1100 - h, x + w, 1100], fill=tuple(max(0, c - 10) for c in c1))
        for wy in range(1100 - h + 20, 1100, 40):
            d.rectangle([x + 10, wy, x + w - 10, wy + 10], fill=tuple(min(255, c + 60) for c in c2))
    im.save(os.path.join(OUT, f'poster_{k}.png'))
print('UI_DONE')
# folded tee (top view): mustard, collar band, folded sleeves, LEO stitch, one clean red patch lower left
def tee_top(name, stain=True):
    W, H = 1000, 800; im = Image.new('RGBA', (W, H), (201, 150, 30, 255)); d = ImageDraw.Draw(im)
    for x in range(0, W, 6): d.line([(x, 0), (x, H)], fill=(192, 142, 27, 255))      # knit
    d.rectangle([0, 0, 120, H], fill=(186, 136, 24, 255)); d.rectangle([W - 120, 0, W, H], fill=(186, 136, 24, 255))   # folded sleeve edges
    d.line([(120, 0), (120, H)], fill=(160, 115, 18, 255), width=6); d.line([(W - 120, 0), (W - 120, H)], fill=(160, 115, 18, 255), width=6)
    d.chord([340, -170, 660, 170], 0, 180, fill=(176, 128, 22, 255)); d.chord([372, -130, 628, 120], 0, 180, fill=(150, 108, 16, 255))
    st = Image.open(os.path.join(OUT, 'stitch_leo.png')).resize((300, 126)); im.alpha_composite(st, (560, 220))
    if stain:
        bl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); db = ImageDraw.Draw(bl)
        random.seed(11)
        db.ellipse([220, 470, 470, 690], fill=(168, 14, 22, 255))
        for k in range(9):
            cx, cy, r = random.randint(230, 470), random.randint(470, 690), random.randint(25, 70); db.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(168, 14, 22, 255))
        bl = bl.filter(ImageFilter.GaussianBlur(3)); im.alpha_composite(bl)
    im.convert('RGB').save(os.path.join(OUT, name))
tee_top('tee_fold.png'); tee_top('tee_fold_clean.png', stain=False)
# chest decal for the worn tee: stitch at the top, blood patch (separate image, faded in by the film) at the bottom; UV u = his-left offset, v = height
W, H = 400, 1060
dec = Image.new('RGBA', (W, H), (0, 0, 0, 0)); st = Image.open(os.path.join(OUT, 'stitch_leo.png')).resize((240, 101))
dec.alpha_composite(st, (110, 190)); dec.save(os.path.join(OUT, 'decal_stitch.png'))
bl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); db = ImageDraw.Draw(bl); random.seed(11)
db.ellipse([90, 720, 330, 960], fill=(168, 14, 22, 255))
for k in range(9):
    cx, cy, r = random.randint(110, 310), random.randint(740, 950), random.randint(25, 60); db.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(168, 14, 22, 255))
bl.filter(ImageFilter.GaussianBlur(3)).save(os.path.join(OUT, 'decal_blood.png'))
# holo ring for the phone
im = Image.new('RGBA', (600, 600), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
for r, w in ((280, 10), (230, 4), (180, 14), (120, 3)): d.ellipse([300 - r, 300 - r, 300 + r, 300 + r], outline=(80, 230, 255, 255), width=w)
for a in range(0, 360, 30):
    import math as _m; d.line([(300 + 190 * _m.cos(_m.radians(a)), 300 + 190 * _m.sin(_m.radians(a))), (300 + 270 * _m.cos(_m.radians(a)), 300 + 270 * _m.sin(_m.radians(a)))], fill=(80, 230, 255, 200), width=3)
im.save(os.path.join(OUT, 'holo.png'))
print('UI2_DONE')
