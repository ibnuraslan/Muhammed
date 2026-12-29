"""WTF-014: 2D screen graphics (teal hologram style, amber/coral accents) as RGBA PNGs, drawn 2x and downsampled.
python3 gen_screens.py OUTDIR   (no readable text anywhere: the scale bar uses tick marks only)"""
import sys, os, math
from PIL import Image, ImageDraw, ImageFilter
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
W, H = 1200, 1600; S = 2; OX, OY = -200, 200   # portrait screen; drawing coords below are the old 1600x1200 layout, shifted
CY = (70, 235, 240); AMB = (255, 176, 40); COR = (255, 110, 100); ROSE = (255, 120, 170); LIME = (182, 255, 59); IV = (255, 240, 215)

def canvas(): return Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0))
def save(im, name, glow=True):
    im = im.resize((W, H), Image.LANCZOS)
    if glow:
        g = im.filter(ImageFilter.GaussianBlur(14)); out = Image.alpha_composite(g, im)
    else: out = im
    out.save(os.path.join(OUT, name + '.png'))
def P(x, y): return ((x + OX) * S, (y + OY) * S)
def ell(d, cx, cy, rx, ry, fill=None, outline=None, w=4):
    d.ellipse([P(cx - rx, cy - ry), P(cx + rx, cy + ry)], fill=fill, outline=outline, width=w * S)
def line(d, pts, col, w=6):
    d.line([P(*p) for p in pts], fill=col, width=w * S, joint='curve')
    for p in (pts[0], pts[-1]): ell(d, p[0], p[1], w / 2, w / 2, fill=col)

# background: deep teal with grid, corner brackets, scan ring
im = Image.new('RGBA', (W * S, H * S), (16, 92, 108, 255)); d = ImageDraw.Draw(im)
for x in range(0, W, 80): d.line([(x * S, 0), (x * S, H * S)], fill=(40, 130, 148, 255), width=S)
for y in range(0, H, 80): d.line([(0, y * S), (W * S, y * S)], fill=(40, 130, 148, 255), width=S)
for cx, cy, sx, sy in ((60, 60, 1, 1), (W - 60, 60, -1, 1), (60, H - 60, 1, -1), (W - 60, H - 60, -1, -1)):
    line(d, [(cx - OX, cy + sy * 90 - OY), (cx - OX, cy - OY), (cx + sx * 90 - OX, cy - OY)], CY + (255,), 6)
for i in range(6): d.rectangle([P(1250, 0 + i * 34), P(1250 + 40 + (i * 37) % 120, 16 + i * 34)], fill=CY + (150,))
save(im, 'g_bg', glow=False)

# G1 boy silhouette (front), translucent cyan fill + bright outline, faint ribs and pelvis
def body(d, ox, oy, s):
    fill = CY + (45,); ol = CY + (255,)
    ell(d, ox, oy - 360 * s, 70 * s, 82 * s, fill=fill, outline=ol, w=5)
    d.rounded_rectangle([P(ox - 26 * s, oy - 285 * s), P(ox + 26 * s, oy - 250 * s)], 10, fill=fill)
    d.rounded_rectangle([P(ox - 120 * s, oy - 260 * s), P(ox + 120 * s, oy + 80 * s)], 70 * S, fill=fill, outline=ol, width=5 * S)
    for sx in (-1, 1):
        d.polygon([P(ox + sx * 112 * s, oy - 240 * s), P(ox + sx * 175 * s, oy + 40 * s), P(ox + sx * 140 * s, oy + 52 * s), P(ox + sx * 100 * s, oy - 150 * s)], fill=fill, outline=ol)
        d.polygon([P(ox + sx * 15 * s, oy + 70 * s), P(ox + sx * 105 * s, oy + 70 * s), P(ox + sx * 90 * s, oy + 420 * s), P(ox + sx * 30 * s, oy + 420 * s)], fill=fill, outline=ol)
    for k in range(5):
        y = oy - 210 * s + k * 30 * s
        for sx in (-1, 1): d.arc([P(ox + (sx * 95 - 95) * s / 2 + (0 if sx < 0 else 0), y), P(ox + (sx * 95 + 95) * s / 2, y + 40 * s)], 200 if sx < 0 else -20, 340 if sx < 0 else 160, fill=CY + (110,), width=3 * S)
im = canvas(); d = ImageDraw.Draw(im); body(d, 800, 640, 1.25); save(im, 'g1_body')
# G1 the second skeleton: a small curled amber skeleton in the abdomen
im = canvas(); d = ImageDraw.Draw(im); cx, cy = 800, 650
pts = [(cx + 55 * math.cos(a), cy + 45 * math.sin(a)) for a in [math.radians(t) for t in range(200, 470, 22)]]
for p in pts: ell(d, p[0], p[1], 9, 9, fill=AMB + (255,))
ell(d, pts[0][0] - 14, pts[0][1] - 24, 26, 24, outline=AMB + (255,), fill=AMB + (90,), w=5)
line(d, [(cx - 20, cy - 10), (cx - 45, cy + 25), (cx - 20, cy + 45)], AMB + (255,), 6)
line(d, [(cx + 15, cy + 5), (cx + 40, cy + 30), (cx + 15, cy + 55)], AMB + (255,), 6)
line(d, [(cx - 5, cy + 50), (cx + 30, cy + 70)], AMB + (255,), 6)
save(im, 'g1_skel')

# G2 abdomen zoom: torso outline + coral intestine loops, mass (amber oval), scale bar (ticks only)
im = canvas(); d = ImageDraw.Draw(im)
d.rounded_rectangle([P(330, 80), P(1270, 1150)], 260 * S, outline=CY + (255,), fill=CY + (30,), width=6 * S)
def loop(cx, cy, rx, ry, n):
    pts = []
    for i in range(n * 24 + 1):
        t = i / (n * 24) * 2 * math.pi * n
        pts.append((cx + rx * math.sin(t / n) + 26 * math.sin(t * 3), cy + ry * math.cos(t / n) * 0.9 + 22 * math.cos(t * 2)))
    line(d, pts, COR + (235,), 26); line(d, pts, (255, 170, 160, 255), 8)
loop(760, 720, 230, 210, 3)
d.arc([P(470, 330), P(1110, 1060)], 190, 350, fill=COR + (220,), width=30 * S)
save(im, 'g2_gut')
im = canvas(); d = ImageDraw.Draw(im); ell(d, 800, 600, 110, 72, fill=AMB + (220,), outline=(255, 220, 140, 255), w=6)
line(d, [(745, 600), (775, 585), (805, 600), (835, 585)], IV + (255,), 6); ell(d, 760, 625, 10, 8, fill=IV + (255,)); ell(d, 840, 620, 12, 9, fill=IV + (255,))
save(im, 'g2_mass')
im = canvas(); d = ImageDraw.Draw(im)
d.line([P(560, 600), P(1040, 600)], fill=LIME + (255,), width=8 * S)
for i in range(15):
    x = 560 + i * (480 / 14); h = 40 if i in (0, 7, 14) else 20
    d.line([P(x, 600 - h), P(x, 600 + h)], fill=LIME + (255,), width=5 * S)
save(im, 'g2_bar')

# G3 womb (rose) + two bean twins
im = canvas(); d = ImageDraw.Draw(im)
ell(d, 800, 620, 380, 340, fill=ROSE + (60,), outline=ROSE + (255,), w=10)
d.polygon([P(740, 960), P(860, 960), P(830, 1140), P(770, 1140)], fill=ROSE + (60,), outline=ROSE + (255,))
save(im, 'g3_womb')
def bean(name, col, r):
    im = canvas(); d = ImageDraw.Draw(im); c = 800, 600
    ell(d, c[0], c[1] - r * 0.55, r * 0.55, r * 0.5, fill=col + (230,), outline=(255, 255, 255, 255), w=5)
    ell(d, c[0] + r * 0.15, c[1] + r * 0.25, r * 0.75, r * 0.62, fill=col + (230,), outline=(255, 255, 255, 255), w=5)
    save(im, name)
bean('g3_beanA', (255, 190, 140), 150); bean('g3_beanB', AMB, 80)

# G4 DNA helix + tumour blob
im = canvas(); d = ImageDraw.Draw(im)
for i in range(0, 900, 6):
    y = 150 + i; a = i / 900 * 4 * math.pi
    x1 = 800 + 170 * math.sin(a); x2 = 800 - 170 * math.sin(a)
    ell(d, x1, y, 11, 11, fill=CY + (255,)); ell(d, x2, y, 11, 11, fill=AMB + (255,))
    if i % 60 == 0: d.line([P(x1, y), P(x2, y)], fill=(220, 255, 255, 200), width=5 * S)
save(im, 'g4_dna')
im = canvas(); d = ImageDraw.Draw(im)
pts = [(800 + (210 + 40 * math.sin(5 * t) + 25 * math.cos(3 * t)) * math.cos(t), 600 + (190 + 30 * math.sin(4 * t + 1)) * math.sin(t)) for t in [i / 120 * 2 * math.pi for i in range(121)]]
d.polygon([P(*p) for p in pts], fill=AMB + (225,), outline=(255, 225, 150, 255))
line(d, pts, (255, 225, 150, 255), 8)
for k in range(9): ell(d, 800 + 120 * math.cos(k * 0.7), 600 + 90 * math.sin(k * 1.3), 14, 14, fill=(255, 210, 120, 255))
save(im, 'g4_tumor')

# G5 icons: tooth, hair strand, limb, skeleton
def icon(name, draw):   # v205: no circle border (client: no rings); the icon itself, bigger, glows along its own edge on its word
    im = canvas(); d = ImageDraw.Draw(im); draw(d); save(im, name)
icon('g5_tooth', lambda d: (d.polygon([P(735, 520), P(865, 520), P(875, 600), P(845, 700), P(815, 640), P(785, 640), P(755, 700), P(725, 600)], fill=IV + (255,))))
icon('g5_hair', lambda d: [line(d, [(740 + k * 22 + 30 * math.sin(t / 8 + k), 500 + t * 10) for t in range(21)], (255, 205, 140, 255), 9) for k in range(6)])
icon('g5_limb', lambda d: (line(d, [(720, 690), (790, 600), (850, 540)], IV + (255,), 30), ell(d, 865, 520, 32, 30, fill=IV + (255,))))
def skel(d):
    ell(d, 800, 500, 34, 34, fill=IV + (255,)); line(d, [(800, 535), (800, 650)], IV + (255,), 12)
    for k in range(4): line(d, [(760, 560 + k * 20), (840, 560 + k * 20)], IV + (255,), 7)
    line(d, [(800, 650), (765, 720)], IV + (255,), 10); line(d, [(800, 650), (835, 720)], IV + (255,), 10)
    line(d, [(770, 555), (735, 630)], IV + (255,), 9); line(d, [(830, 555), (865, 630)], IV + (255,), 9)
icon('g5_skel', skel)

# highlight ring (lime)
im = canvas(); d = ImageDraw.Draw(im); ell(d, 800, 600, 400, 400, outline=LIME + (255,), w=22); save(im, 'g_ring')
print('SCREENS', sorted(os.listdir(OUT)))

# v204: neon OUTLINE highlights (client Dec 28: no rings). For each highlight target, an edge-glow image of its own silhouette.
from PIL import ImageChops
def outline(name, col=(200, 255, 120)):
    a = Image.open(os.path.join(OUT, name + '.png')).split()[3].point(lambda v: 255 if v > 60 else 0)
    big = a.filter(ImageFilter.MaxFilter(13)); edge = ImageChops.subtract(big, a.filter(ImageFilter.MinFilter(3)))
    glow = edge.filter(ImageFilter.GaussianBlur(5)); edge = ImageChops.lighter(edge, glow)
    im = Image.new('RGBA', a.size, col + (0,)); im.putalpha(edge); im.save(os.path.join(OUT, name + '_hl.png'))
for n in ('g1_skel', 'g3_womb', 'g3_beanA', 'g3_beanB', 'g4_tumor', 'g5_tooth', 'g5_hair', 'g5_limb', 'g5_skel'):
    outline(n)
print('OUTLINES done')
