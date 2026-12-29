"""X-ray + endoscope-view monitor images (PIL). python3 xray.py TEXDIR"""
import os, sys, math, random
TX = sys.argv[1]
os.makedirs(TX, exist_ok=True)
def make_xray():
    from PIL import Image, ImageDraw, ImageFilter
    W, H = 540, 960
    def base():
        im = Image.new('RGB', (W, H), (18, 92, 112)); d = ImageDraw.Draw(im)
        for y in range(H):
            t = y / H; d.line([(0, y), (W, y)], fill=(int(20 + 12 * t), int(96 + 20 * t), int(118 + 18 * t)))
        g = Image.new('L', (W, H), 0); dg = ImageDraw.Draw(g)
        dg.ellipse((60, 120, 480, 1100), fill=70)                        # torso soft tissue
        dg.rectangle((250, 0, 290, H), fill=150)                         # spine
        for k in range(18): dg.rectangle((244, 20 + k * 52, 296, 58 + k * 52), fill=205)
        for k in range(7):                                               # ribs
            y0 = 110 + k * 46
            dg.arc((90 - k * 4, y0 - 40, 270, y0 + 120), 190, 300, fill=200, width=12)
            dg.arc((270, y0 - 40, 450 + k * 4, y0 + 120), 240, 350, fill=200, width=12)
        dg.ellipse((110, 760, 250, 960), outline=190, width=18); dg.ellipse((290, 760, 430, 960), outline=190, width=18)   # pelvis rims
        g = g.filter(ImageFilter.GaussianBlur(5))
        im = Image.composite(Image.new('RGB', (W, H), (226, 246, 250)), im, g.point(lambda v: int(v * 0.85)))
        return im
    def keys_layer(glow):
        k = Image.new('L', (W, H), 0); dk = ImageDraw.Draw(k); r = random.Random(3)
        cx, cy = 330, 470
        for i in range(32):
            x = cx + r.gauss(0, 34); y = cy + r.gauss(0, 30); a = r.uniform(0, math.pi)
            if i < 30:
                L_ = r.uniform(46, 60); dx, dy = math.cos(a) * L_, math.sin(a) * L_
                dk.line([(x, y), (x + dx, y + dy)], fill=255, width=9)
                dk.ellipse((x - 11, y - 11, x + 11, y + 11), fill=255)
                for t in (0.45, 0.6, 0.75): dk.line([(x + dx * t, y + dy * t), (x + dx * t - dy * 0.12, y + dy * t + dx * 0.12)], fill=255, width=5)
            else:
                dk.ellipse((x - 16, y - 16, x + 16, y + 16), fill=255)
        if glow: k = Image.composite(Image.new('L', (W, H), 255), k.filter(ImageFilter.GaussianBlur(10)).point(lambda v: min(255, v * 2)), k)
        return k
    b = base(); b.save(os.path.join(TX, 'xray_empty.png'))
    k = keys_layer(True); im = Image.composite(Image.new('RGB', (W, H), (255, 255, 255)), b, k); im.save(os.path.join(TX, 'xray_keys.png'))
    # client rule Dec 28: no circle -> the mass's own outline glows yellow (edge of the dilated key mask)
    from PIL import ImageChops
    km = keys_layer(False); dil = km.filter(ImageFilter.MaxFilter(13)); edge = ImageChops.subtract(dil, km.filter(ImageFilter.MaxFilter(3)))
    glow = edge.filter(ImageFilter.GaussianBlur(4)).point(lambda v: min(255, v * 2))
    im2 = Image.composite(Image.new('RGB', (W, H), (255, 226, 58)), im, glow); im2.save(os.path.join(TX, 'xray_glow.png'))
    # endoscope view: pink lining + keys (for the tower monitor)
    e = Image.new('RGB', (W, H), (196, 74, 86)); de = ImageDraw.Draw(e)
    for i in range(14): de.arc((-200 + i * 20, 80 + i * 30, 740 - i * 20, 1200 - i * 30), 200, 340, fill=(226, 120, 128), width=10)
    e = e.filter(ImageFilter.GaussianBlur(3)); de = ImageDraw.Draw(e); r = random.Random(9)
    for i in range(14):
        x = 270 + r.gauss(0, 120); y = 600 + r.gauss(0, 120); a = r.uniform(0, math.pi); L_ = r.uniform(110, 160)
        col = (238, 190, 70) if i % 3 == 0 else (215, 222, 230)
        de.line([(x, y), (x + math.cos(a) * L_, y + math.sin(a) * L_)], fill=col, width=20); de.ellipse((x - 26, y - 26, x + 26, y + 26), fill=col)
        de.ellipse((x - 8, y - 8, x + 8, y + 8), fill=(196, 74, 86))
    vg = Image.new('L', (W, H), 0); ImageDraw.Draw(vg).ellipse((-60, 60, W + 60, H - 60), fill=255); vg = vg.filter(ImageFilter.GaussianBlur(40))
    e = Image.composite(e, Image.new('RGB', (W, H), (20, 26, 34)), vg); e.save(os.path.join(TX, 'scope_view.png'))
make_xray()
