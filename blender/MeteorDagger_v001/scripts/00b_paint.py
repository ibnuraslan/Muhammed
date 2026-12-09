"""MeteorDagger v001: painted tomb textures, drawn from primitives (generic Egyptian-style figures and symbols, no real text).
python3 00b_paint.py <out_dir>"""
import sys, os, random, math
from PIL import Image, ImageDraw, ImageFilter
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
R = random.Random(11)
OCHRE = (214, 160, 52); OCHRE2 = (200, 142, 40); RED = (150, 40, 24); BLUE = (30, 70, 150); GREEN = (30, 120, 90)
BLACK = (25, 18, 14); WHITE = (240, 232, 210); SKIN = (160, 70, 35); GOLD = (232, 180, 60)

def noise_bg(w, h, c1, c2, blobs=900):
    im = Image.new("RGB", (w, h), c1); d = ImageDraw.Draw(im)
    for _ in range(blobs):
        x, y, r = R.randint(0, w), R.randint(0, h), R.randint(6, 40)
        t = R.random() * 0.5; c = tuple(int(c1[i] * (1 - t) + c2[i] * t) for i in range(3))
        d.ellipse((x - r, y - r, x + r, y + r), fill=c)
    return im.filter(ImageFilter.GaussianBlur(10))

def glyph(d, x, y, s, col):
    """one generic symbol made of primitives (not a real sign)"""
    k = R.randint(0, 7); w = max(2, s // 9)
    if k == 0: d.ellipse((x, y, x + s, y + s * 0.8), outline=col, width=w)
    elif k == 1:
        for i in range(3): d.line((x, y + s * (0.2 + 0.3 * i), x + s, y + s * (0.2 + 0.3 * i)), fill=col, width=w)
    elif k == 2: d.polygon([(x, y + s), (x + s * 0.5, y), (x + s, y + s)], outline=col, width=w)
    elif k == 3:   # bird-like
        d.ellipse((x + s * 0.2, y + s * 0.3, x + s * 0.8, y + s * 0.8), fill=col)
        d.ellipse((x + s * 0.55, y + s * 0.1, x + s * 0.85, y + s * 0.4), fill=col)
        d.line((x + s * 0.3, y + s * 0.8, x + s * 0.3, y + s), fill=col, width=w); d.line((x + s * 0.6, y + s * 0.8, x + s * 0.6, y + s), fill=col, width=w)
    elif k == 4:   # eye-like
        d.ellipse((x, y + s * 0.3, x + s, y + s * 0.7), outline=col, width=w); d.ellipse((x + s * 0.4, y + s * 0.38, x + s * 0.6, y + s * 0.62), fill=col)
    elif k == 5:   # wavy water lines
        pts = [(x + s * i / 8, y + s * 0.5 + s * 0.15 * math.sin(i * 1.6)) for i in range(9)]; d.line(pts, fill=col, width=w)
    elif k == 6: d.rectangle((x + s * 0.2, y, x + s * 0.8, y + s), outline=col, width=w)
    else:          # ankh-like loop on a stem (generic)
        d.ellipse((x + s * 0.3, y, x + s * 0.7, y + s * 0.4), outline=col, width=w); d.line((x + s * 0.5, y + s * 0.4, x + s * 0.5, y + s), fill=col, width=w)
        d.line((x + s * 0.15, y + s * 0.5, x + s * 0.85, y + s * 0.5), fill=col, width=w)

def figure(d, x, base, h, facing=1, skin=SKIN, kilt=WHITE, staff=True, seated=False):
    """standing Egyptian-style profile figure built from shapes"""
    u = h / 10.0; f = facing
    def X(v): return x + f * v
    hx, hy = X(0.2 * u), base - 9.1 * u
    d.ellipse((hx - 0.75 * u, hy - 0.8 * u, hx + 0.75 * u, hy + 0.8 * u), fill=skin)                     # head
    d.polygon([(X(-0.9 * u), hy - 0.9 * u), (X(0.7 * u), hy - 1.0 * u), (X(0.5 * u), hy + 1.6 * u), (X(-1.0 * u), hy + 1.6 * u)], fill=BLACK)  # wig
    d.ellipse((X(0.45 * u) - 0.18 * u, hy - 0.15 * u, X(0.45 * u) + 0.18 * u, hy + 0.1 * u), fill=WHITE)  # eye
    d.polygon([(X(-0.9 * u), base - 7.6 * u), (X(1.0 * u), base - 7.6 * u), (X(0.6 * u), base - 4.4 * u), (X(-0.6 * u), base - 4.4 * u)], fill=skin)  # torso
    for i, c in enumerate((BLUE, GREEN, RED)):                                                       # broad collar
        d.arc((X(-1.1 * u) if f > 0 else X(1.1 * u) - 0, base - 8.4 * u + i * 0.3 * u, X(1.1 * u) if f > 0 else X(-1.1 * u), base - 6.4 * u + i * 0.3 * u), 0, 180, fill=c, width=int(0.28 * u))
    d.polygon([(X(-0.8 * u), base - 4.6 * u), (X(0.9 * u), base - 4.6 * u), (X(1.4 * u), base - 2.6 * u), (X(-0.7 * u), base - 2.6 * u)], fill=kilt)  # kilt
    if seated:
        d.rectangle((min(X(-0.8 * u), X(1.6 * u)), base - 2.6 * u, max(X(-0.8 * u), X(1.6 * u)), base - 2.0 * u), fill=BLACK)
        d.line((X(1.4 * u), base - 2.3 * u, X(1.4 * u), base), fill=skin, width=int(0.5 * u))
    else:
        d.line((X(-0.2 * u), base - 2.7 * u, X(-0.6 * u), base), fill=skin, width=int(0.55 * u))       # back leg
        d.line((X(0.5 * u), base - 2.7 * u, X(1.3 * u), base), fill=skin, width=int(0.55 * u))        # front leg (stride)
    d.line((X(0.6 * u), base - 7.2 * u, X(1.9 * u), base - 5.6 * u), fill=skin, width=int(0.5 * u))   # front arm
    d.line((X(-0.5 * u), base - 7.2 * u, X(-0.5 * u), base - 4.6 * u), fill=skin, width=int(0.5 * u))  # back arm
    if staff: d.line((X(2.0 * u), base - 9.5 * u, X(2.0 * u), base), fill=GOLD, width=int(0.22 * u))

def wall(w=2048, h=1024, name="tomb_wall.png"):
    im = noise_bg(w, h, OCHRE, OCHRE2); d = ImageDraw.Draw(im)
    d.rectangle((0, int(h * 0.86), w, h), fill=(120, 30, 18))                     # dado
    d.rectangle((0, int(h * 0.84), w, int(h * 0.86)), fill=BLACK)
    top = int(h * 0.12)                                                           # kheker-style frieze
    d.rectangle((0, 0, w, top), fill=(190, 135, 40))
    for i, x in enumerate(range(0, w, 34)):
        c = (RED, BLUE, GREEN)[i % 3]
        d.rounded_rectangle((x + 4, 6, x + 28, top - 8), radius=10, fill=c); d.ellipse((x + 10, 10, x + 22, 22), fill=GOLD)
    d.rectangle((0, top, w, top + 8), fill=BLACK)
    base = int(h * 0.80); fh = int(h * 0.55)
    x = 90; k = 0
    while x < w - 120:
        if k % 4 == 3:   # a column of symbols between groups
            for j in range(9): glyph(d, x, top + 40 + j * 62, 44, (BLACK, BLUE, RED)[j % 3])
            x += 90
        else:
            figure(d, x, base, fh, facing=1 if k < 6 else -1, skin=SKIN if k % 2 == 0 else (190, 110, 60),
                   kilt=WHITE, staff=(k % 3 == 0), seated=(k % 5 == 4))
            x += int(fh * 0.38)
        k += 1
    d.line((0, base + 4, w, base + 4), fill=BLACK, width=6)
    im.save(os.path.join(out, name)); return im

def ceiling(w=1024, h=1024):
    im = Image.new("RGB", (w, h), (18, 30, 95)); d = ImageDraw.Draw(im)
    for yy in range(0, h, 64):
        for xx in range(0, w, 64):
            cx, cy = xx + 32 + (32 if (yy // 64) % 2 else 0), yy + 32; r1, r2 = 18, 7
            pts = [(cx + (r1 if i % 2 == 0 else r2) * math.sin(i * math.pi / 5), cy - (r1 if i % 2 == 0 else r2) * math.cos(i * math.pi / 5)) for i in range(10)]
            d.polygon(pts, fill=(235, 190, 60))
    im.save(os.path.join(out, "tomb_ceiling.png"))

def relief(w=2048, h=1024):
    """sarcophagus side: rosy quartzite with columns of symbols and a winged figure; colour + height map"""
    col = noise_bg(w, h, (170, 85, 60), (200, 115, 85), 1200); hm = Image.new("L", (w, h), 128)
    dc, dh = ImageDraw.Draw(col), ImageDraw.Draw(hm)
    for x in range(40, w - 40, 70):
        for y in range(60, h - 60, 70):
            st = R.getstate(); glyph(dc, x, y, 48, (95, 40, 28)); R.setstate(st); glyph(dh, x, y, 48, 210)
    # winged figure panels at both ends
    for cx in (220, w - 220):
        for dd, c in ((dc, (40, 90, 140)), (dh, 230)):
            dd.polygon([(cx, 300), (cx - 200, 420), (cx - 180, 470), (cx, 380), (cx + 180, 470), (cx + 200, 420)], fill=c)
            dd.ellipse((cx - 30, 230, cx + 30, 300), fill=c)
    dc.rectangle((0, 0, w, 30), fill=(200, 150, 50)); dc.rectangle((0, h - 30, w, h), fill=(200, 150, 50))
    col.save(os.path.join(out, "sarco_relief.png")); hm.filter(ImageFilter.GaussianBlur(2)).save(os.path.join(out, "sarco_relief_h.png"))

def gallery_art():
    """framed museum pieces: crops of a second painted wall"""
    im = wall(1536, 768, "tomb_wall2.png")
    for i in range(3):
        im.crop((i * 500, 90, i * 500 + 520, 700)).save(os.path.join(out, "art%d.png" % i))

wall(); ceiling(); relief(); gallery_art()
print("PAINT done")
