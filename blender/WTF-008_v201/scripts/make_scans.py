"""WTF-008 monitor images (portrait 900x1600, shown on the OR boom monitor).  python3 make_scans.py OUT_DIR
A frontal (coronal) abdomen scan: soft body silhouette, spine, ribs, pelvis, bowel gas, the bright 4 cm needle.
scan_d1 / scan_d1_ruler / compare (DAY 1 vs DAY 2, needle lower) / xr_0 / xr_45 / xr_90_found."""
import sys, os, math
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
W, H = 900, 1600
FB = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'
FM = '/usr/share/fonts/opentype/inter/Inter-Medium.otf'
def font(p, s):
    try: return ImageFont.truetype(p, s)
    except Exception: return ImageFont.load_default()
YEL = (255, 214, 40); RED = (255, 70, 60); CYAN = (60, 220, 255); GRN = (70, 230, 120)

def body_panel(w, h, needle, rot=0.0, squeeze=1.0, found=False, glow=True):
    """grey-scale frontal scan of the abdomen. needle = (cx, cy, angle_deg) in 0..1 panel coords (None = hidden)."""
    im = Image.new('L', (w, h), 8); d = ImageDraw.Draw(im)
    cx = w / 2; bw = w * 0.36 * squeeze
    # body silhouette (soft tissue)
    d.rounded_rectangle((cx - bw, h * 0.02, cx + bw, h * 1.05), radius=int(bw * 0.7), fill=78)
    d.rounded_rectangle((cx - bw * 0.9, h * 0.05, cx + bw * 0.9, h * 1.05), radius=int(bw * 0.6), fill=92)
    # bowel gas (dark loops)
    for i in range(14):
        a = i * 2.39996; r = 0.10 + 0.16 * ((i * 37) % 10) / 10
        x = cx + math.cos(a) * bw * r * 2.2 * 0.8; y = h * (0.55 + 0.14 * math.sin(a * 1.3))
        s = w * (0.035 + 0.02 * (i % 3))
        d.ellipse((x - s, y - s * 0.7, x + s, y + s * 0.7), fill=62)
    # ribs
    for i in range(6):
        y = h * (0.06 + i * 0.055)
        for sg in (-1, 1):
            d.arc((cx - bw * 1.05 if sg < 0 else cx - bw * 0.1, y - h * 0.03, cx + bw * 0.1 if sg < 0 else cx + bw * 1.05, y + h * 0.12),
                  200 if sg < 0 else 270, 340 if sg < 0 else 340 + 0, fill=170, width=int(w * 0.018))
    # spine
    for i in range(16):
        y = h * (0.03 + i * 0.058); s = w * (0.05 + i * 0.0015)
        d.rounded_rectangle((cx - s * squeeze, y, cx + s * squeeze, y + h * 0.045), radius=int(s * 0.3), fill=185)
    # pelvis
    for sg in (-1, 1):
        d.ellipse((cx + sg * bw * 0.55 - bw * 0.42, h * 0.80, cx + sg * bw * 0.55 + bw * 0.42, h * 1.10), outline=175, width=int(w * 0.03))
    im = im.filter(ImageFilter.GaussianBlur(w * 0.006))
    rgb = Image.merge('RGB', (im, im.point(lambda v: min(255, int(v * 1.03))), im.point(lambda v: min(255, int(v * 1.10)))))
    if needle:
        nx, ny, na = needle; L = h * 0.085; a = math.radians(na)
        p0 = (nx * w - math.sin(a) * L / 2, ny * h - math.cos(a) * L / 2); p1 = (nx * w + math.sin(a) * L / 2, ny * h + math.cos(a) * L / 2)
        if glow:
            g = Image.new('RGB', (w, h), 0); gd = ImageDraw.Draw(g); gd.line((p0, p1), fill=(255, 240, 150), width=int(w * 0.03))
            rgb = ImageChops.add(rgb, g.filter(ImageFilter.GaussianBlur(w * 0.02)))
        dd = ImageDraw.Draw(rgb); dd.line((p0, p1), fill=(255, 255, 250), width=max(3, int(w * 0.008)))
        e = (p0[0] - math.sin(a) * 2, p0[1] - math.cos(a) * 2); dd.ellipse((e[0] - 4, e[1] - 4, e[0] + 4, e[1] + 4), outline=(255, 255, 250), width=2)
        if found:   # client rule Dec 28: no rings; the needle's own outline glows neon yellow
            g2 = Image.new('RGB', (w, h), 0); ImageDraw.Draw(g2).line((p0, p1), fill=YEL, width=int(w * 0.022))
            rgb = ImageChops.add(rgb, g2.filter(ImageFilter.GaussianBlur(w * 0.006))); dd = ImageDraw.Draw(rgb)
            dd.line((p0, p1), fill=(255, 255, 250), width=max(3, int(w * 0.008)))
    return rgb, (p0, p1) if needle else None

def frame(title, sub=None, accent=CYAN):
    im = Image.new('RGB', (W, H), (10, 18, 28)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 120), fill=(16, 34, 52)); d.rectangle((0, 116, W, 122), fill=accent)
    d.text((40, 28), title, font=font(FB, 58), fill=(235, 245, 255))
    if sub: d.text((W - 40, 44), sub, font=font(FM, 40), fill=accent, anchor='ra')
    return im, d

NEED1 = (0.43, 0.42, 28); NEED2 = (0.47, 0.60, 34)     # day 1 (higher), day 2 (moved further down)

def scan_d1(ruler=False):
    im, d = frame('ABDOMEN  CT', 'DAY 1')
    p, ends = body_panel(820, 1380, NEED1); im.paste(p, (40, 170))
    if ruler:
        (x0, y0), (x1, y1) = ends; x0 += 40; x1 += 40; y0 += 170; y1 += 170
        ox = 70; d.line((x0 + ox, y0, x1 + ox, y1), fill=YEL, width=8)
        for (x, y) in ((x0, y0), (x1, y1)): d.line((x + ox - 22, y, x + ox + 22, y), fill=YEL, width=8)
        d.rounded_rectangle(((x0 + x1) / 2 + ox + 30, (y0 + y1) / 2 - 42, (x0 + x1) / 2 + ox + 250, (y0 + y1) / 2 + 42), radius=18, fill=YEL)
        d.text(((x0 + x1) / 2 + ox + 140, (y0 + y1) / 2), '4 cm', font=font(FB, 60), fill=(20, 20, 20), anchor='mm')
    return im

def compare(arrow=1.0):
    im, d = frame('ABDOMEN  CT', 'DAY 1 / DAY 2', RED)
    for i, (nd, lab) in enumerate(((NEED1, 'DAY 1'), (NEED2, 'DAY 2'))):
        p, ends = body_panel(420, 1100, nd, squeeze=1.0); x = 20 + i * 440; im.paste(p, (x, 230))
        d.rounded_rectangle((x + 110, 150, x + 310, 214), radius=14, fill=(255, 255, 255) if i == 0 else RED)
        d.text((x + 210, 182), lab, font=font(FB, 42), fill=(20, 20, 20) if i == 0 else (255, 255, 255), anchor='mm')
        if i == 0: y1 = 230 + nd[1] * 1100
    # dotted guide from day 1 height across, then the red arrow down to day 2
    yA = 230 + NEED1[1] * 1100; yB = 230 + NEED2[1] * 1100; xB = 460 + NEED2[0] * 420
    for xx in range(int(20 + NEED1[0] * 420 + 30), int(xB), 26): d.line((xx, yA, xx + 12, yA), fill=YEL, width=5)
    if arrow > 0:
        ya = yA + (yB - yA - 40) * arrow; xa = xB + 70
        d.line((xa, yA, xa, ya), fill=RED, width=14); d.polygon(((xa - 30, ya), (xa + 30, ya), (xa, ya + 46)), fill=RED)
    d.text((W / 2, 1420), 'NEEDLE MOVED LOWER', font=font(FB, 56), fill=RED, anchor='mm')
    return im

def xr(angle, found=False):
    im, d = frame('X-RAY', f'{angle}°', YEL if found else CYAN)
    sq = math.cos(math.radians(angle)) * 0.55 + 0.45
    nd = (0.5 + (NEED2[0] - 0.5) * sq, NEED2[1], NEED2[2] * sq + (1 - sq) * 70)
    p, _ = body_panel(820, 1300, nd, squeeze=sq, found=found, glow=found); im.paste(p, (40, 170))
    # (angle dial removed: client rule Dec 28, no circles; the angle reads in the header)
    d.text((60, 1490), 'FOUND: FAT LAYER BESIDE COLON' if found else 'SEARCHING...', font=font(FB, 40), fill=YEL if found else (200, 220, 240), anchor='lm')
    return im

scan_d1().save(f'{OUT}/scan_d1.png'); scan_d1(True).save(f'{OUT}/scan_d1_ruler.png')
compare(0.0).save(f'{OUT}/compare_a0.png'); compare(1.0).save(f'{OUT}/compare_a1.png')
xr(0).save(f'{OUT}/xr_0.png'); xr(45).save(f'{OUT}/xr_45.png'); xr(90).save(f'{OUT}/xr_90.png'); xr(90, True).save(f'{OUT}/xr_90_found.png')
print('SCANS', OUT)
