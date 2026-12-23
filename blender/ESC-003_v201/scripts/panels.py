"""Sticker-panel textures (white border, clean flat-illustration look): python3 panels.py OUTDIR
phone_panel.png   : his garden-level window with the phone on the sill, label STREET LEVEL
dive_panel.png    : cross-section 0-75 m: boat at the surface, amber column, depth ticks, his window + phone at the bottom
swimmer.png       : a small masked-diver icon (MAIN: dark hair, mustard tee) for the dive animation
phone_icon.png    : phone icon with a glow ring"""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
FP = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'fonts', 'Montserrat-ExtraBold.ttf')
def font(px): return ImageFont.truetype(FP, px)
WHITE = (255, 255, 255, 255); INK = (24, 30, 38, 255); AMBER = (248, 205, 80, 255); AMBER_D = (226, 160, 40, 255)
TEAL = (30, 190, 210, 255); BROWN = (138, 78, 54, 255); BROWN_D = (104, 56, 38, 255); MUSTARD = (201, 150, 30, 255)

def rounded(im, r, border=26, col=WHITE):
    w, h = im.size
    base = Image.new('RGBA', (w + 2 * border, h + 2 * border), (0, 0, 0, 0))
    m = Image.new('L', base.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, base.size[0] - 1, base.size[1] - 1), r + border, fill=255)
    bg = Image.new('RGBA', base.size, col); base.paste(bg, (0, 0), m)
    mi = Image.new('L', im.size, 0); ImageDraw.Draw(mi).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=255)
    base.paste(im, (border, border), mi)
    return base

def phone(d, x, y, s, glow=False):
    w, h = 0.48 * s, s
    if glow:
        d.rounded_rectangle((x - w / 2 - 18, y - h / 2 - 18, x + w / 2 + 18, y + h / 2 + 18), 30, outline=(56, 232, 240, 255), width=10)
    d.rounded_rectangle((x - w / 2, y - h / 2, x + w / 2, y + h / 2), 0.1 * s, fill=(28, 30, 36, 255))
    d.rounded_rectangle((x - w / 2 + 0.05 * s, y - h / 2 + 0.06 * s, x + w / 2 - 0.05 * s, y + h / 2 - 0.06 * s), 0.06 * s, fill=(70, 170, 255, 255))
    d.ellipse((x - 0.03 * s, y - h / 2 + 0.015 * s, x + 0.03 * s, y - h / 2 + 0.045 * s), fill=(10, 10, 12, 255))

# ---- phone panel (1000x760)
W, H = 1000, 760
im = Image.new('RGBA', (W, H), (120, 200, 255, 255)); d = ImageDraw.Draw(im)
d.rectangle((0, 0, W, H), fill=BROWN)
for yy in range(0, H, 46):                      # brick courses
    off = 0 if (yy // 46) % 2 else 60
    for xx in range(-60 + off, W, 120): d.rectangle((xx + 4, yy + 4, xx + 116, yy + 42), fill=(150, 88, 62, 255))
d.rectangle((150, 90, 850, 560), fill=(236, 230, 216, 255))            # window frame
d.rectangle((185, 125, 815, 525), fill=(46, 82, 118, 255))              # glass
d.rectangle((492, 125, 508, 525), fill=(236, 230, 216, 255)); d.rectangle((185, 318, 815, 332), fill=(236, 230, 216, 255))
for k in range(4): d.line((220 + k * 150, 140, 300 + k * 150, 300), fill=(90, 130, 170, 255), width=10)   # glass glints
d.rectangle((120, 560, 880, 600), fill=(220, 214, 200, 255))            # sill
phone(d, 500, 470, 170, glow=True)
d.rectangle((0, 640, W, H), fill=(70, 74, 82, 255))                     # pavement
f = font(66); t = 'STREET LEVEL'; tw = d.textlength(t, font=f)
d.rounded_rectangle(((W - tw) / 2 - 30, 620, (W + tw) / 2 + 30, 720), 24, fill=INK)
d.text(((W - tw) / 2, 632), t, font=f, fill=WHITE)
rounded(im, 40).save(os.path.join(OUT, 'phone_panel.png'))

# ---- dive panel (700x1500): sky strip, boat, amber column 0-75 m with ticks, building stack, window + phone at the bottom
W, H = 700, 1500
im = Image.new('RGBA', (W, H), (130, 210, 255, 255)); d = ImageDraw.Draw(im)
TOP, BOT = 170, 1380                      # surface y, street y
for yy in range(TOP, BOT):                # amber gradient, deeper = richer
    t = (yy - TOP) / (BOT - TOP)
    c = tuple(int(AMBER[i] * (1 - t) + AMBER_D[i] * t) for i in range(3)) + (255,)
    d.line((0, yy, W, yy), fill=c)
for k in range(9):                        # faint swell lines
    d.arc((40 + k * 70, TOP - 10, 110 + k * 70, TOP + 10), 0, 180, fill=(255, 236, 160, 255), width=4)
# the building column he swims along (brownstone + windows), left side
d.rectangle((60, BOT - 260, 330, BOT), fill=BROWN)
for r in range(3):
    for c in range(2): d.rectangle((90 + c * 120, BOT - 240 + r * 80, 180 + c * 120, BOT - 185 + r * 80), fill=(46, 82, 118, 255))
d.rectangle((0, BOT, W, H), fill=(70, 74, 82, 255))
# his garden window + phone at the very bottom right of the building
d.rectangle((210, BOT - 90, 320, BOT - 10), fill=(236, 230, 216, 255)); d.rectangle((220, BOT - 82, 310, BOT - 18), fill=(46, 82, 118, 255))
# depth scale (right side): 0 m at the surface, 75 m at the street
fs = font(34)
for m in range(0, 76, 5):
    y = TOP + (BOT - TOP) * m / 75; big = m % 25 == 0
    d.line((W - 60 if big else W - 40, y, W - 10, y), fill=INK, width=6 if big else 3)
    if big: d.text((W - 150 - (20 if m >= 10 else 0), y - 20), f'{m} m', font=fs, fill=INK)
# dotted path line (down the middle)
for y in range(TOP + 40, BOT - 60, 36): d.ellipse((440, y, 452, y + 12), fill=WHITE)
# boat at the surface
d.polygon([(330, TOP - 40), (560, TOP - 40), (530, TOP + 6), (360, TOP + 6)], fill=(244, 244, 242, 255))
d.rectangle((345, TOP - 30, 545, TOP - 18), fill=(30, 170, 190, 255))
f2 = font(44)
d.rounded_rectangle((40, 40, 372, 110), 20, fill=INK); d.text((62, 50), '75 m DOWN', font=f2, fill=WHITE)
rounded(im, 40).save(os.path.join(OUT, 'dive_panel.png'))

# ---- swimmer icon (masked diver, head down), 300x420
im = Image.new('RGBA', (300, 420), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
d.rounded_rectangle((100, 120, 200, 300), 40, fill=MUSTARD)               # tee torso
d.rounded_rectangle((108, 290, 192, 400), 30, fill=(238, 232, 214, 255))   # chinos
d.ellipse((95, 20, 205, 130), fill=(222, 170, 130, 255))                   # head
d.chord((95, 14, 205, 110), 180, 360, fill=(40, 30, 26, 255))              # hair
d.rounded_rectangle((105, 62, 195, 96), 14, fill=(56, 232, 240, 255), outline=INK, width=5)   # mask
d.rounded_rectangle((132, 104, 168, 114), 4, fill=(40, 30, 26, 255))       # moustache
d.rounded_rectangle((40, 130, 100, 160), 14, fill=(222, 170, 130, 255)); d.rounded_rectangle((200, 130, 260, 160), 14, fill=(222, 170, 130, 255))
im = im.rotate(180, expand=False)                                          # head down (swimming down)
im.save(os.path.join(OUT, 'swimmer.png'))
im.rotate(180).save(os.path.join(OUT, 'swimmer_up.png'))
# ---- phone icon 260x400
im = Image.new('RGBA', (260, 400), (0, 0, 0, 0)); d = ImageDraw.Draw(im); phone(d, 130, 200, 300, glow=True)
im.save(os.path.join(OUT, 'phone_icon.png'))
# ---- pill backing (rounded, white border, dark ink fill)
im = Image.new('RGBA', (1200, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
d.rounded_rectangle((0, 0, 1199, 299), 150, fill=WHITE); d.rounded_rectangle((16, 16, 1183, 283), 134, fill=(22, 34, 48, 255))
im.save(os.path.join(OUT, 'pill.png'))
print('PANELS', OUT)
