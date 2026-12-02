"""Paper textures for illustrative documents: text is an unreadable typed blur (real wording is a post overlay)."""
import os, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tex")
os.makedirs(OUT, exist_ok=True)
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"


def lines(d, x0, y0, x1, n, lh, rng, size=22, col=(40, 38, 35), font=MONO):
    f = ImageFont.truetype(font, size) if os.path.exists(font) else ImageFont.load_default()
    for i in range(n):
        w = rng.randint(int((x1 - x0) * 0.55), x1 - x0)
        s = "".join(rng.choice("abcdefghijklmnopqrstuvwxyz      ") for _ in range(int(w // (size * 0.6))))
        d.text((x0, y0 + i * lh), s, fill=col, font=f)


def paper(name, w, h, blur=1.6, red_margin=False, seed=0, n=18, base=(236, 230, 214)):
    rng = random.Random(seed)
    im = Image.new("RGB", (w, h), base); d = ImageDraw.Draw(im)
    for _ in range(4000):   # fibre speckle
        x, y = rng.randrange(w), rng.randrange(h); c = rng.randint(-12, 6)
        d.point((x, y), fill=tuple(max(0, min(255, b + c)) for b in base))
    lines(d, int(w * 0.14), int(h * 0.12), int(w * 0.88), n, int(h * 0.75 / n), rng, size=max(14, w // 40))
    im = im.filter(ImageFilter.GaussianBlur(blur))
    d = ImageDraw.Draw(im)
    if red_margin:
        d.line([(int(w * 0.1), 0), (int(w * 0.1), h)], fill=(190, 20, 20), width=max(3, w // 200))
    im.save(os.path.join(OUT, name))


def calendar(name="calendar_1988.png", w=1024, h=1400):
    im = Image.new("RGB", (w, h), (232, 226, 210)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w, int(h * 0.42)], fill=(178, 170, 150)); d.polygon([(0, int(h * 0.42)), (w * 0.35, int(h * 0.22)), (w * 0.6, int(h * 0.3)), (w, int(h * 0.18)), (w, int(h * 0.42))], fill=(130, 124, 108))   # picture area (neutral)
    gx0, gy0, cw, ch = 40, int(h * 0.48), (w - 80) // 7, int(h * 0.48) // 6
    for r in range(6):
        for c in range(7):
            d.rectangle([gx0 + c * cw, gy0 + r * ch, gx0 + (c + 1) * cw, gy0 + (r + 1) * ch], outline=(90, 86, 78), width=2)
            k = r * 7 + c - 2
            if 1 <= k <= 31:
                d.text((gx0 + c * cw + 8, gy0 + r * ch + 6), str(k), fill=(60, 56, 50), font=ImageFont.truetype(MONO, 28))
    im = im.filter(ImageFilter.GaussianBlur(0.8)); im.save(os.path.join(OUT, name))
    d = ImageDraw.Draw(im)
    for k in range(1, 19):   # days struck through in pen
        c, r = (k + 2) % 7, (k + 2) // 7
        x0, y0 = gx0 + c * cw + 10, gy0 + r * ch + 12
        d.line([(x0, y0 + ch - 24), (x0 + cw - 20, y0)], fill=(25, 30, 70), width=7)
    im.save(os.path.join(OUT, name.replace(".png", "_struck.png")))


def card(name, w=600, h=900, seed=1, base=(246, 241, 226)):
    rng = random.Random(seed)
    im = Image.new("RGB", (w, h), base); d = ImageDraw.Draw(im)
    d.rectangle([20, 20, w - 20, h - 20], outline=(70, 66, 58), width=4)
    d.rectangle([60, 80, w - 60, int(h * 0.45)], fill=(205, 198, 182)); d.ellipse([w // 2 - 80, 110, w // 2 + 80, int(h * 0.42)], fill=(170, 163, 148))
    lines(d, 60, int(h * 0.52), w - 60, 7, 44, rng, size=24)
    im = im.filter(ImageFilter.GaussianBlur(1.8)); im.save(os.path.join(OUT, name))


if __name__ == "__main__":
    paper("letter.png", 1700, 2200, blur=3.4, red_margin=True, seed=3, n=10)
    paper("notepad.png", 1200, 1600, blur=3.0, seed=5, n=14, base=(238, 232, 190))
    paper("register.png", 2000, 1400, blur=2.8, seed=7, n=20)
    paper("booklet_page.png", 1100, 1500, blur=2.8, seed=9, n=22)
    calendar()
    for i in range(4):
        card(f"clue{i}.png", seed=10 + i)
    print("ok")
