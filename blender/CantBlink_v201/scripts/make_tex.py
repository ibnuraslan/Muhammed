"""CantBlink v201: PIL-made textures (eye chart with Landolt rings, notice-board papers, vitals screen).  python3 make_tex.py OUT_TEX_DIR"""
import sys, os, math, random
rnd = random.Random(25)
TEX = sys.argv[1].rstrip('/') + '/'; os.makedirs(TEX, exist_ok=True)
def make_images():
    from PIL import Image, ImageDraw, ImageFilter
    # eye chart (Landolt rings, no letters)
    W, H = 600, 900; im = Image.new('RGB', (W, H), (250, 250, 247)); d = ImageDraw.Draw(im)
    y = 60; sizes = [110, 80, 60, 46, 34, 26, 20, 15]
    for k, s in enumerate(sizes):
        n = k + 1; gap = W / (n + 1)
        for i in range(n):
            cx = gap * (i + 1); r = s / 2
            d.ellipse([cx - r, y, cx + r, y + s], outline=(20, 20, 20), width=max(2, s // 5))
            ang = rnd.choice([0, 90, 180, 270]); gx = cx + math.cos(math.radians(ang)) * r * 0.9; gy = y + r - math.sin(math.radians(ang)) * r * 0.9
            d.rectangle([gx - s / 10, gy - s / 10, gx + s / 10, gy + s / 10], fill=(250, 250, 247))
        y += s + 30
        d.line([(30, y - 14), (W - 30, y - 14)], fill=(200, 60, 60) if k == 5 else (230, 230, 230), width=2)
    im.save(TEX + 'eyechart.png')
    # notice board papers
    for i, col in enumerate([(255, 214, 102), (255, 140, 160), (120, 210, 255), (180, 240, 140), (255, 255, 255), (255, 170, 90)]):
        im = Image.new('RGB', (200, 260), col); d = ImageDraw.Draw(im)
        for k in range(7): d.rectangle([18, 30 + k * 30, 30 + rnd.randint(90, 160), 40 + k * 30], fill=tuple(max(0, c - 70) for c in col))
        if i % 2 == 0: d.ellipse([60, 170, 140, 250], fill=tuple(max(0, c - 110) for c in col))
        im.save(TEX + f'paper{i}.png')
    # vitals monitor screen
    im = Image.new('RGB', (640, 400), (6, 16, 22)); d = ImageDraw.Draw(im)
    for row, col in enumerate([(70, 255, 120), (80, 200, 255), (255, 210, 70)]):
        y0 = 70 + row * 110; pts = []
        for x in range(20, 470, 3):
            t = x / 40.0
            v = math.sin(t * 2.4) * 10 if row else (40 if (x % 120) in range(60, 66) else (-12 if (x % 120) in range(66, 70) else 0))
            pts.append((x, y0 - v))
        d.line(pts, fill=col, width=4)
        d.rectangle([500, y0 - 30, 620, y0 + 20], outline=col, width=3)
        d.rectangle([515, y0 - 15, 515 + 30 + row * 20, y0 + 5], fill=col)
    im.save(TEX + 'vitals.png')



make_images()


def make_ui():
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'fonts', 'Montserrat-ExtraBold.ttf')
    def rr(d, box, r, fill, outline=None, width=1): d.rounded_rectangle(box, r, fill=fill, outline=outline, width=width)
    def heart(d, cx, cy, s, fill):
        d.ellipse([cx - s, cy - s * 0.6, cx, cy + s * 0.3], fill=fill); d.ellipse([cx, cy - s * 0.6, cx + s, cy + s * 0.3], fill=fill)
        d.polygon([(cx - s * 0.98, cy), (cx + s * 0.98, cy), (cx, cy + s * 1.05)], fill=fill)
    # social post card (generic app, no brand): 2 states. Screen 1600x1000 (laptop 16:10)
    for state in ('compose', 'posted'):
        W, H = 1600, 1000; im = Image.new('RGB', (W, H), (232, 246, 248)); d = ImageDraw.Draw(im)
        rr(d, [0, 0, W, 90], 0, (44, 211, 217))
        for k in range(3): rr(d, [40 + k * 70, 30, 80 + k * 70, 60], 10, (255, 255, 255))
        rr(d, [330, 130, 1270, 960], 36, (255, 255, 255))
        d.ellipse([370, 165, 460, 255], fill=(255, 140, 120))          # avatar
        rr(d, [480, 180, 760, 205], 10, (60, 70, 80)); rr(d, [480, 220, 640, 238], 8, (170, 180, 188))
        # photo panel: warm gradient + a big stylised eye icon (her story)
        ph = Image.new('RGB', (860, 430), (255, 200, 170)); pd = ImageDraw.Draw(ph)
        for y in range(430): pd.line([(0, y), (860, y)], fill=(255 - y // 8, 196 - y // 10, 170 + y // 12))
        pd.ellipse([300, 120, 560, 310], fill=(255, 255, 255)); pd.ellipse([385, 150, 475, 280], fill=(130, 80, 40)); pd.ellipse([410, 185, 450, 245], fill=(20, 20, 20))
        pd.arc([280, 60, 580, 200], 200, 340, fill=(80, 50, 30), width=18)
        im.paste(ph, (370, 280))
        for k, w in enumerate([780, 700, 520]): rr(d, [370, 735 + k * 34, 370 + w, 755 + k * 34], 10, (190, 198, 205))
        if state == 'compose':
            rr(d, [1020, 870, 1230, 935], 32, (182, 255, 58))      # Share button (lime, the highlighted target)
            for k in range(3): rr(d, [1060 + k * 40, 893, 1085 + k * 40, 912], 8, (40, 80, 20))
            rr(d, [370, 880, 600, 925], 20, (230, 236, 240))
        else:
            heart(d, 400, 895, 22, (255, 70, 110)); rr(d, [440, 885, 520, 905], 8, (255, 70, 110))
            rr(d, [570, 878, 640, 912], 14, (120, 205, 240)); rr(d, [660, 885, 740, 905], 8, (120, 205, 240))
        im.save(TEX + f'post_{state}.png')
    # desk-monitor version for MAIN (16:9) with a big heart button
    W, H = 1600, 900; im = Image.new('RGB', (W, H), (236, 244, 248)); d = ImageDraw.Draw(im)
    rr(d, [0, 0, W, 80], 0, (44, 211, 217)); post = Image.open(TEX + 'post_posted.png').crop((330, 130, 1270, 960)).resize((700, 618))
    im.paste(post, (450, 150)); d = ImageDraw.Draw(im)
    rr(d, [1200, 690, 1330, 760], 35, (255, 255, 255), (255, 70, 110), 6); heart(d, 1265, 722, 24, (255, 70, 110))
    im.save(TEX + 'post_desk.png')
    # keyboard (dark keys on silver)
    W, H = 1200, 520; im = Image.new('RGB', (W, H), (200, 205, 210)); d = ImageDraw.Draw(im)
    for r_ in range(5):
        n = 14 if r_ < 4 else 9
        for k in range(n):
            x0 = 30 + k * 81 + (r_ % 2) * 20; y0 = 20 + r_ * 66
            w = 70 if not (r_ == 4 and k == 4) else 300
            if r_ == 4 and k > 4: x0 += 230
            rr(d, [x0, y0, x0 + w, y0 + 56], 8, (34, 36, 40))
    rr(d, [400, 360, 800, 505], 14, (185, 190, 196), (160, 165, 170), 3)   # trackpad
    im.save(TEX + 'keyboard.png')
    # comment bubble face (grey bars, a tiny heart)
    for i in range(4):
        im = Image.new('RGB', (512, 256), (255, 255, 255)); d = ImageDraw.Draw(im)
        d.ellipse([20, 70, 120, 170], fill=[(255, 150, 120), (120, 200, 255), (180, 230, 120), (255, 200, 90)][i])
        for k, w in enumerate([300 - i * 30, 230 + i * 20]): rr(d, [145, 85 + k * 50, 145 + w, 115 + k * 50], 14, (150, 160, 170))
        heart(d, 455, 200, 20, (255, 70, 110)); im.save(TEX + f'bubble{i}.png')
    # logo sticker (white rounded sticker with the dark logo)
    logo = Image.open(os.path.join(os.path.dirname(FONT), '..', 'brand', 'DaKrasFilms_logo_dark.png')).convert('RGBA')
    S = 800; st = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(st)
    d.rounded_rectangle([10, 10, S - 10, S - 10], 120, fill=(255, 255, 255, 255))
    lw = int(S * 0.8); lh = int(logo.height * lw / logo.width); lg = logo.resize((lw, lh))
    st.alpha_composite(lg, ((S - lw) // 2, (S - lh) // 2)); st.save(TEX + 'sticker.png')
    # whisper bubble (pink, three dots, no letters)
    im = Image.new('RGBA', (512, 320), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([10, 10, 500, 250], 110, fill=(255, 95, 176, 255)); d.polygon([(120, 240), (90, 310), (200, 245)], fill=(255, 95, 176, 255))
    for k in range(3): d.ellipse([150 + k * 80, 105, 200 + k * 80, 155], fill=(255, 255, 255, 255))
    im.save(TEX + 'whisper.png')


make_ui()


def make_kids():
    """flat teal silhouette kids (no faces) with a white rim: k{n}_{a|b}.png (a/b = two gesture frames)."""
    from PIL import Image, ImageDraw, ImageFilter
    def kid(path, h, arm, mouth, hair, lean):
        S = 4; W_, H_ = 560 * S, 900 * S; m = Image.new('L', (W_, H_), 0); d = ImageDraw.Draw(m)
        cx = 200 * S + lean * S; top = 900 * S - h * 10 * S
        u = h * 10 * S / 100.0
        def L(p, q, w): d.line([p, q], fill=255, width=int(w)); d.ellipse([q[0] - w / 2, q[1] - w / 2, q[0] + w / 2, q[1] + w / 2], fill=255); d.ellipse([p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2], fill=255)
        hd = (cx, top + 9 * u); d.ellipse([hd[0] - 8 * u, hd[1] - 9 * u, hd[0] + 8 * u, hd[1] + 9 * u], fill=255)
        if hair: d.ellipse([hd[0] - 9 * u, hd[1] - 10.5 * u, hd[0] + 8 * u, hd[1] + 1 * u], fill=255); d.ellipse([hd[0] - 10 * u, hd[1] - 4 * u, hd[0] - 2 * u, hd[1] + 14 * u], fill=255)
        d.polygon([(hd[0] + 6 * u, hd[1] - 1 * u), (hd[0] + 9.5 * u, hd[1] + 2 * u), (hd[0] + 6 * u, hd[1] + 4 * u)], fill=255)   # nose
        sh = (cx - 1 * u, top + 21 * u); hip = (cx - 2 * u, top + 55 * u)
        d.rounded_rectangle([sh[0] - 9 * u, sh[1], sh[0] + 8 * u, hip[1] + 4 * u], int(6 * u), fill=255)
        d.ellipse([sh[0] - 15 * u, sh[1] + 2 * u, sh[0] - 3 * u, sh[1] + 30 * u], fill=255)          # backpack
        L((hip[0] - 3 * u, hip[1]), (hip[0] - 5 * u, 900 * S - 4 * u), 7 * u); L((hip[0] + 3 * u, hip[1]), (hip[0] + 6 * u, 900 * S - 4 * u), 7 * u)
        d.ellipse([hip[0] - 9 * u, 900 * S - 8 * u, hip[0] + 2 * u, 900 * S], fill=255); d.ellipse([hip[0] + 1 * u, 900 * S - 8 * u, hip[0] + 13 * u, 900 * S], fill=255)
        el = (sh[0] + 6 * u, sh[1] + 16 * u)
        if arm == 'point':
            L((sh[0] + 2 * u, sh[1] + 4 * u), (sh[0] + 20 * u, sh[1] + 6 * u), 5.5 * u); L((sh[0] + 20 * u, sh[1] + 6 * u), (sh[0] + 34 * u, sh[1] + 3 * u), 4.5 * u)
        elif arm == 'mouth':
            L((sh[0] + 2 * u, sh[1] + 4 * u), el, 5.5 * u); L(el, (hd[0] + 8 * u, hd[1] + 7 * u), 4.5 * u)
        else:
            L((sh[0] + 1 * u, sh[1] + 4 * u), (sh[0] + 4 * u, sh[1] + 20 * u), 5.5 * u); L((sh[0] + 4 * u, sh[1] + 20 * u), (sh[0] + 7 * u, sh[1] + 33 * u), 4.5 * u)
        m = m.resize((560, 900), Image.LANCZOS)
        rim = m.filter(ImageFilter.MaxFilter(9))
        im = Image.new("RGBA", (560, 900), (0, 0, 0, 0))
        im.paste((255, 255, 255, 255), (0, 0), rim); im.paste((24, 104, 116, 255), (0, 0), m)
        im.save(path)
    specs = [(78, 'point', 'mouth', True, 0), (84, 'point', 'down', False, 10), (74, 'mouth', 'point', True, -5), (88, 'down', 'point', False, 0)]
    for i, (h, a1, a2, hair, lean) in enumerate(specs):
        kid(TEX + f'kid{i}_a.png', h, a1, None, hair, lean); kid(TEX + f'kid{i}_b.png', h, a2, None, hair, lean)


make_kids()
