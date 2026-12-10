"""BulletHitTwice v002: procedural textures (PIL). python3 00_textures.py <out_dir> [illustration.png]
Newspaper 1905 front page + three later clippings, all greeked (grey bars, no readable words) except the big '1905'.
The illustration is an engraving-style filter of a film frame (the exploding oak) when given, else a drawn placeholder."""
import sys, os, random
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter
OUT = sys.argv[1]; ILL = sys.argv[2] if len(sys.argv) > 2 else None
os.makedirs(OUT, exist_ok=True)
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
rnd = random.Random(9)

def engraving(src, w, h, tone=(40, 32, 24)):
    im = Image.open(src).convert("L")
    im = ImageOps.fit(im, (w, h)); im = ImageOps.autocontrast(im, cutoff=2)
    # horizontal hatching: darker = thicker lines (engraving look)
    out = Image.new("L", (w, h), 255); px = im.load(); op = out.load()
    for y in range(h):
        for x in range(w):
            v = px[x, y] / 255.0; period = 5; ph = (y + (x // 40) % 2) % period
            thick = (1 - v) * period * 1.15
            op[x, y] = 0 if ph < thick else 255
    out = out.filter(ImageFilter.SMOOTH)
    return ImageOps.colorize(out, tone, (255, 255, 255)).convert("RGB")

def placeholder(w, h):
    im = Image.new("RGB", (w, h), (238, 232, 214)); d = ImageDraw.Draw(im)
    d.rectangle([0, int(h * 0.72), w, h], fill=(150, 140, 120))
    d.polygon([(w * 0.42, h * 0.72), (w * 0.47, h * 0.30), (w * 0.53, h * 0.30), (w * 0.58, h * 0.72)], fill=(60, 50, 40))
    d.ellipse([w * 0.15, h * 0.02, w * 0.85, h * 0.42], fill=(90, 80, 70))
    d.ellipse([w * 0.36, h * 0.45, w * 0.66, h * 0.75], fill=(30, 25, 20))
    return im

def greek(d, x0, y0, x1, y1, lh=14, th=6, col=(70, 66, 60), para=6):
    y = y0; n = 0
    while y + th <= y1:
        n += 1
        end = x1 if n % para else x0 + (x1 - x0) * rnd.uniform(0.35, 0.8)
        x = x0
        while x < end - 8:                      # words as short bars
            wl = rnd.randint(12, 46); wl = min(wl, int(end - x))
            d.rectangle([x, y, x + wl, y + th], fill=col); x += wl + rnd.randint(6, 9)
        y += lh + (lh if n % para == 0 else 0)

def headline(d, x0, y, x1, h, col=(20, 18, 16)):
    x = x0                                  # words made of letter-sized strokes, so it reads as bold type, not blocks
    while x < x1 - h:
        for _ in range(rnd.randint(3, 8)):
            lw = int(h * rnd.uniform(0.35, 0.7))
            if x + lw > x1: break
            top = y + (int(h * 0.18) if rnd.random() < 0.6 else 0)
            d.rectangle([x, top, x + lw, y + h], fill=col)
            if rnd.random() < 0.5: d.rectangle([x + lw // 3, top, x + 2 * lw // 3, top + h // 3], fill=(236, 226, 198))
            x += lw + max(2, h // 9)
        x += int(h * 0.5)

def paper(w, h, base, ill=None, year=None, mast=True, cols=4, seed=0, tone=(40, 32, 24), red_q=False):
    rnd.seed(seed)
    im = Image.new("RGB", (w, h), base); d = ImageDraw.Draw(im)
    # paper fibre / age blotches
    for _ in range(900):
        x, y = rnd.randrange(w), rnd.randrange(h); r = rnd.randint(1, 3)
        c = tuple(max(0, v - rnd.randint(4, 14)) for v in base); d.ellipse([x, y, x + r, y + r], fill=c)
    m = int(w * 0.05); y = m
    if mast:
        d.rectangle([m, y, w - m, y + 6], fill=(25, 22, 20)); y += 18
        headline(d, m + int(w * 0.18), y, w - m - int(w * 0.18), int(h * 0.04)); y += int(h * 0.04) + 16
        d.rectangle([m, y, w - m, y + 3], fill=(25, 22, 20)); y += 10
        if year:
            f = ImageFont.truetype(SERIF, int(h * 0.05)); tw = d.textlength(year, font=f)
            d.text(((w - tw) / 2, y), year, font=f, fill=(20, 18, 16)); y += int(h * 0.062)
        greek(d, m, y, w - m, y + 10, lh=10, th=4); y += 16
        d.rectangle([m, y, w - m, y + 6], fill=(25, 22, 20)); y += 22
    headline(d, m, y, w - m, int(h * 0.03)); y += int(h * 0.03) + 14
    headline(d, int(m + w * 0.1), y, int(w - m - w * 0.1), int(h * 0.02)); y += int(h * 0.02) + 22
    iw, ih = int(w * 0.62), int(h * 0.36)
    if ill is not None:
        im.paste(ill.resize((iw, ih)), (m, int(y))); d.rectangle([m, y, m + iw, y + ih], outline=(25, 22, 20), width=3)
    cx = m + iw + 18
    greek(d, cx, y, w - m, y + ih, lh=13, th=5)
    y2 = y + ih + 20
    cw = (w - 2 * m - (cols - 1) * 16) / cols
    for i in range(cols):
        x0 = m + i * (cw + 16); greek(d, int(x0), int(y2), int(x0 + cw), h - m, lh=13, th=5)
        if i: d.line([x0 - 8, y2, x0 - 8, h - m], fill=(90, 84, 76), width=1)
    return im

ill = engraving(ILL, 640, 520) if ILL and os.path.exists(ILL) else placeholder(640, 520)
paper(1400, 2000, (236, 226, 198), ill, year="1905", seed=1).save(os.path.join(OUT, "news_1905.png"))
# later retellings: a 1930s clipping (yellowed), a 1960s magazine page (white, colour tint), a modern printout
ill2 = ImageOps.colorize(ImageOps.grayscale(ill), (30, 30, 60), (245, 240, 230)).convert("RGB")
paper(900, 1200, (228, 212, 168), ill, year=None, mast=False, cols=2, seed=2).save(os.path.join(OUT, "clip_1930.png"))
paper(900, 1200, (245, 242, 236), ill2, year=None, mast=False, cols=2, seed=3).save(os.path.join(OUT, "clip_1960.png"))
m = paper(900, 1200, (252, 252, 252), ill.convert("RGB"), year=None, mast=False, cols=2, seed=4)
ImageDraw.Draw(m).rectangle([0, 0, 900, 70], fill=(30, 110, 200)); m.save(os.path.join(OUT, "clip_modern.png"))
paper(900, 1200, (232, 220, 186), placeholder(400, 320), year=None, mast=False, cols=3, seed=5).save(os.path.join(OUT, "clip_misc.png"))
print("TEX_OK", OUT)
