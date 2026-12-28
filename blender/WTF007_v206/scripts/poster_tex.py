"""WTF-007 v206: neutral medical poster (no text, no logo; client Dec 28) for the clinic wall panel and the wall screen.
python3 poster_tex.py TEX_DIR -> med_poster.png (portrait), med_screen.png (landscape). A clean eye cross-section illustration."""
import sys, os, math
from PIL import Image, ImageDraw
T = sys.argv[1].rstrip('/') + '/'; os.makedirs(T, exist_ok=True)
def eye(d, cx, cy, R):
    d.ellipse([cx - R * 1.05, cy - R * 1.05, cx + R * 1.05, cy + R * 1.05], fill=(232, 96, 96))            # choroid (red)
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=(250, 248, 244), outline=(200, 190, 180), width=4)     # sclera
    d.ellipse([cx - R * 0.93, cy - R * 0.93, cx + R * 0.93, cy + R * 0.93], fill=(255, 214, 160))            # retina (warm)
    d.ellipse([cx - R * 0.86, cy - R * 0.86, cx + R * 0.86, cy + R * 0.86], fill=(222, 244, 252))            # vitreous
    d.pieslice([cx - R * 1.32, cy - R * 0.55, cx - R * 0.42, cy + R * 0.55], 100, 260, fill=(200, 236, 250), outline=(120, 190, 220), width=4)  # cornea
    d.rectangle([cx - R * 0.83, cy - R * 0.42, cx - R * 0.74, cy - R * 0.14], fill=(70, 140, 200))             # iris
    d.rectangle([cx - R * 0.83, cy + R * 0.14, cx - R * 0.74, cy + R * 0.42], fill=(70, 140, 200))
    d.ellipse([cx - R * 0.78, cy - R * 0.30, cx - R * 0.52, cy + R * 0.30], fill=(250, 236, 170), outline=(200, 180, 110), width=3)  # lens
    d.polygon([(cx + R * 0.9, cy - R * 0.12), (cx + R * 1.6, cy - R * 0.18), (cx + R * 1.6, cy + R * 0.18), (cx + R * 0.9, cy + R * 0.12)], fill=(240, 200, 90))  # optic nerve
    for k in range(7):                                                                                         # vessels
        a = math.radians(-70 + k * 23); d.line([(cx + R * 0.86 * math.cos(a), cy + R * 0.86 * math.sin(a)), (cx + R * 0.95, cy)], fill=(214, 80, 80), width=3)
for name, (W, H) in (('med_poster.png', (960, 1440)), ('med_screen.png', (1600, 960))):
    im = Image.new('RGB', (W, H), (246, 250, 252)); d = ImageDraw.Draw(im)
    d.rectangle([24, 24, W - 24, H - 24], outline=(120, 200, 210), width=10)
    eye(d, W * 0.48, H * 0.46, min(W, H) * 0.27)
    for k in range(5):                                                                                         # label bars (no letters)
        y = H * 0.80 + k * 22; d.rounded_rectangle([W * 0.15, y, W * (0.85 - 0.08 * (k % 3)), y + 10], 5, fill=(170, 200, 210))
    im.save(T + name)
print('POSTER_DONE')
