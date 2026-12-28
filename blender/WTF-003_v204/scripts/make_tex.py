"""Monitor graphics for WTF-003 (no text): frontal abdominal radiograph with the clamp (whole / broken in two), ECG strip.
python3 make_tex.py OUT_DIR"""
import sys, os, math
from PIL import Image, ImageDraw, ImageFilter
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
W, H = 540, 960

def radiograph(broken):
    im = Image.new('L', (W, H), 18); d = ImageDraw.Draw(im)
    d.ellipse((40, 60, 500, 980), fill=70)                       # soft torso
    d.ellipse((90, 120, 450, 900), fill=88)
    for i in range(7):                                            # lower ribs
        y = 90 + i * 34
        d.arc((70 - i * 4, y, 270, y + 170), 190, 330, fill=150, width=9)
        d.arc((270, y, 470 + i * 4, y + 170), 210, 350, fill=150, width=9)
    for i in range(9):                                            # lumbar spine
        y = 200 + i * 62
        d.rounded_rectangle((238, y, 302, y + 50), 10, fill=165)
    d.ellipse((90, 700, 260, 930), fill=125); d.ellipse((280, 700, 450, 930), fill=125)   # iliac wings
    for k in range(14):                                           # bowel gas loops (darker)
        cx = 150 + (k * 53) % 240; cy = 420 + (k * 71) % 250
        d.ellipse((cx - 34, cy - 20, cx + 34, cy + 20), outline=55, width=7)
    im = im.filter(ImageFilter.GaussianBlur(6))
    d = ImageDraw.Draw(im)
    # the clamp (pean): two ring handles low-left, shanks crossing at the box lock, jaws up-right; bright white metal
    cx, cy, ang = 330, 560, math.radians(-38)
    def P(x, y):
        return (cx + x * math.cos(ang) - y * math.sin(ang), cy + x * math.sin(ang) + y * math.cos(ang))
    gap = 26 if broken else 0
    # handles + shanks (lower piece)
    for s in (-1, 1):
        r0 = P(s * 26, 120); d.ellipse((r0[0] - 22, r0[1] - 22, r0[0] + 22, r0[1] + 22), outline=255, width=7)
        d.line([P(s * 20, 100), P(0, 0 + gap * 0.0)], fill=255, width=8)
    # jaws (upper piece), displaced when broken
    def Q(x, y):
        return P(x + gap * 0.6, y - gap)
    d.line([Q(-4, -6), Q(-3, -150)], fill=255, width=9); d.line([Q(4, -6), Q(3, -150)], fill=255, width=9)
    d.ellipse((*[v - 9 for v in Q(0, -4)], *[v + 9 for v in Q(0, -4)]), fill=255)
    im = im.filter(ImageFilter.GaussianBlur(1.2))
    rgb = Image.merge('RGB', (im.point(lambda v: int(v * 0.92)), im.point(lambda v: int(v * 0.97)), im))   # cool blue-white film
    rgb.save(os.path.join(OUT, 'xray_broken.png' if broken else 'xray_whole.png'))

radiograph(False); radiograph(True)
print('TEX', OUT)
