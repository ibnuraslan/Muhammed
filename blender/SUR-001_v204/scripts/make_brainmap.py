"""Ward/OR monitor 'brain function' graphics (no text): a side-view brain with speech, frontal and motor regions.
python3 make_brainmap.py OUT_DIR -> brain_grey.png, brain_q.png (grey + question mark), brain_l1/l2/l3.png (regions lime, cumulative),
brain_ok.png. Portrait 900x1600 (fits the portrait monitors)."""
import sys, os, math
from PIL import Image, ImageDraw, ImageFilter
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
W, H = 900, 1600
def base():
    im = Image.new('RGB', (W, H), (14, 30, 46)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 90], fill=(24, 60, 92)); d.rectangle([0, H - 80, W, H], fill=(24, 60, 92))
    for i in range(4): d.rounded_rectangle([40 + i * 150, 24, 160 + i * 150, 66], 10, fill=(60, 140, 200))
    # ECG strip at the bottom
    pts = []
    for x in range(40, W - 40, 4):
        ph = (x % 260) / 260.0; y = -110 * math.exp(-((ph - 0.5) * 40) ** 2) + 30 * math.exp(-((ph - 0.62) * 18) ** 2)
        pts.append((x, 1330 + y))
    d.line(pts, fill=(80, 255, 120), width=8)
    return im, d
def brain(d, cols):
    cx, cy = W // 2, 640
    d.ellipse([cx - 360, cy - 250, cx + 360, cy + 250], fill=(150, 156, 162))
    d.ellipse([cx - 90, cy + 150, cx + 260, cy + 330], fill=(140, 146, 152))     # temporal lobe
    d.polygon([(cx - 40, cy + 230), (cx + 30, cy + 230), (cx + 10, cy + 430), (cx - 30, cy + 430)], fill=(130, 136, 142))  # stem
    d.ellipse([cx - 330, cy + 120, cx - 120, cy + 290], fill=(140, 146, 152))   # cerebellum
    regs = [[cx + 130, cy - 210, cx + 350, cy + 80],      # frontal (think)
            [cx + 40, cy + 60, cx + 230, cy + 200],       # speech (talk)
            [cx - 60, cy - 250, cx + 90, cy - 20]]        # motor strip (move)
    for r, c in zip(regs, cols): d.ellipse(r, fill=c)
    for k in range(22):
        a = k / 22 * 2 * math.pi; r = 200
        d.arc([cx + math.cos(a) * r * 1.3 - 70, cy + math.sin(a) * r * 0.9 - 70, cx + math.cos(a) * r * 1.3 + 70, cy + math.sin(a) * r * 0.9 + 70], 10, 280, fill=(110, 116, 122), width=7)
G = (120, 126, 132); L = (170, 255, 70)
im, d = base(); brain(d, [G, G, G]); im.filter(ImageFilter.GaussianBlur(1)).save(os.path.join(out, 'brain_grey.png'))
im, d = base(); brain(d, [G, G, G])
d.ellipse([W // 2 - 120, 1000, W // 2 + 120, 1240], outline=(255, 210, 60), width=14)
d.arc([W // 2 - 50, 1040, W // 2 + 50, 1130], 180, 30, fill=(255, 210, 60), width=16)
d.line([(W // 2 + 40, 1110), (W // 2, 1150), (W // 2, 1175)], fill=(255, 210, 60), width=16)
d.ellipse([W // 2 - 11, 1195, W // 2 + 11, 1217], fill=(255, 210, 60))
im.filter(ImageFilter.GaussianBlur(1)).save(os.path.join(out, 'brain_q.png'))
for n, cols in (('brain_l1', [G, L, G]), ('brain_l2', [L, L, G]), ('brain_l3', [L, L, L])):
    im, d = base(); brain(d, cols)
    if n == 'brain_l3': d.ellipse([W // 2 - 120, 1000, W // 2 + 120, 1240], outline=L, width=14); d.line([(W // 2 - 60, 1120), (W // 2 - 10, 1175), (W // 2 + 70, 1060)], fill=L, width=20)
    im.filter(ImageFilter.GaussianBlur(1)).save(os.path.join(out, n + '.png'))
im, d = base()
for i, col in enumerate(((255, 220, 80), (90, 200, 255))):
    pts = []
    for x in range(40, W - 40, 4):
        ph = (x % 300) / 300.0
        y = -60 * math.sin(ph * 2 * math.pi) * math.exp(-((ph - 0.4) * 3) ** 2) if i == 0 else -40 * math.sin(ph * 2 * math.pi) - 15 * math.sin(ph * 4 * math.pi)
        pts.append((x, 560 + i * 380 + y))
    d.line(pts, fill=col, width=8)
for i, col in enumerate(((80, 255, 120), (255, 220, 80), (90, 200, 255))):
    d.rounded_rectangle([90 + i * 250, 170, 300 + i * 250, 330], 14, outline=col, width=8)
im.filter(ImageFilter.GaussianBlur(1)).save(os.path.join(out, 'vitals_portrait.png'))
