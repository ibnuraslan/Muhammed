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


def kitchen_calendar(name="calendar_1988_kitchen.png", w=1100, h=1700, struck=18):
    """A 1988 bank/feed-store style wall calendar: a picture page (Florida citrus grove landscape painted in
    flat colour, no real artwork copied), a month grid, days struck through in pen, a hanging hole."""
    rng = random.Random(4)
    im = Image.new("RGB", (w, h), (240, 234, 220)); d = ImageDraw.Draw(im)
    ph = int(h * 0.48)
    # picture: sky gradient, sun, grove rows in perspective, sandy road
    for y in range(ph):
        t = y / ph
        d.line([(0, y), (w, y)], fill=(int(120 + 110 * t), int(160 + 70 * t), int(205 - 40 * t)))
    d.ellipse([w * 0.68, ph * 0.12, w * 0.8, ph * 0.12 + w * 0.12], fill=(250, 226, 150))
    hz = int(ph * 0.5)
    d.rectangle([0, hz, w, ph], fill=(150, 170, 90))
    for r in range(9):
        y = hz + int((ph - hz) * (r / 9) ** 1.6)
        sz = 6 + r * 7
        for c in range(0, w + sz, int(sz * 2.2)):
            x = c + (r % 2) * sz
            d.ellipse([x - sz, y - sz * 0.8, x + sz, y + sz * 0.6], fill=(40 + r * 4, 90 + r * 5, 40))
            if r > 3:
                for _ in range(3):
                    fx, fy = x + rng.randint(-sz // 2, sz // 2), y + rng.randint(-sz // 2, 0)
                    d.ellipse([fx - 3, fy - 3, fx + 3, fy + 3], fill=(240, 140, 30))
    d.polygon([(w * 0.47, ph), (w * 0.53, ph), (w * 0.505, hz), (w * 0.495, hz)], fill=(215, 195, 150))
    d.rectangle([0, 0, w - 1, ph], outline=(60, 55, 45), width=6)
    d.ellipse([w // 2 - 14, 18, w // 2 + 14, 46], fill=(40, 36, 30))
    # header band
    F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 64)
    d.rectangle([0, ph + 8, w, ph + 110], fill=(170, 40, 30) if False else (60, 70, 95))
    d.text((w - 250, ph + 22), "1988", font=F, fill=(240, 234, 220))
    gx0, gy0, cw, ch = 30, ph + 140, (w - 60) // 7, (h - ph - 170) // 6
    f2 = ImageFont.truetype(MONO, 34)
    for r in range(6):
        for c in range(7):
            d.rectangle([gx0 + c * cw, gy0 + r * ch, gx0 + (c + 1) * cw, gy0 + (r + 1) * ch], outline=(90, 86, 78), width=2)
            k = r * 7 + c - 5
            if 1 <= k <= 31:
                d.text((gx0 + c * cw + 10, gy0 + r * ch + 6), str(k), fill=(50, 46, 40), font=f2)
                if k <= struck:
                    x0, y0 = gx0 + c * cw + 12, gy0 + r * ch + 14
                    d.line([(x0, y0 + ch - 30), (x0 + cw - 24, y0)], fill=(20, 26, 70), width=8)
    im = im.filter(ImageFilter.GaussianBlur(0.6)); im.save(os.path.join(OUT, name))


def xray(name="xray_chest.png", w=600, h=760, seed=2):
    """Generic chest radiograph look (no real patient image): dark field, spine, rib arcs, lung fields."""
    rng = random.Random(seed)
    im = Image.new("L", (w, h), 18); d = ImageDraw.Draw(im)
    d.ellipse([60, 80, w // 2 - 20, h - 120], fill=40); d.ellipse([w // 2 + 20, 80, w - 60, h - 120], fill=40)
    d.rectangle([w // 2 - 22, 40, w // 2 + 22, h - 40], fill=150)
    for i in range(10):
        y = 120 + i * 52
        for sg in (-1, 1):
            x0 = w // 2 + sg * 25
            box_ = [x0 - (220 if sg < 0 else 0), y - 30, x0 + (0 if sg < 0 else 220), y + 60]
            d.arc(box_, 180 if sg < 0 else 270, 270 if sg < 0 else 360, fill=120, width=10)
    d.ellipse([w // 2 - 20, h - 250, w // 2 + 150, h - 120], fill=95)   # heart shadow
    d.line([(60, 70), (w // 2 - 30, 40)], fill=130, width=14); d.line([(w - 60, 70), (w // 2 + 30, 40)], fill=130, width=14)
    im = im.filter(ImageFilter.GaussianBlur(6)).convert("RGB"); im.save(os.path.join(OUT, name))


def answer_sheet(name="answer_sheet.png", w=1400, h=1800, seed=21):
    """Generic multiple-choice answer sheet: blurred header lines, then numbered rows of five bubbles, some pencilled."""
    rng = random.Random(seed)
    base = (240, 238, 228)
    im = Image.new("RGB", (w, h), base); d = ImageDraw.Draw(im)
    lines(d, int(w * 0.1), int(h * 0.05), int(w * 0.8), 3, 50, rng, size=30)
    ink = (120, 140, 150); fill = (45, 45, 50)
    for col in range(2):
        for r in range(25):
            y = int(h * 0.2) + r * 58; x0 = int(w * 0.1) + col * int(w * 0.45)
            d.rectangle([x0, y + 10, x0 + 40, y + 26], fill=(150, 160, 165))       # row number (unreadable block)
            pick = rng.randrange(5)
            for k in range(5):
                cx = x0 + 90 + k * 95; cy = y + 18
                d.ellipse([cx - 20, cy - 13, cx + 20, cy + 13], outline=ink, width=3,
                          fill=fill if k == pick and rng.random() < 0.85 else None)
    im = im.filter(ImageFilter.GaussianBlur(1.2))
    im.save(os.path.join(OUT, name))


if __name__ == "__main__":
    xray()
    kitchen_calendar()
    paper("letter.png", 1700, 2200, blur=3.4, red_margin=True, seed=3, n=10)
    paper("notepad.png", 1200, 1600, blur=3.0, seed=5, n=14, base=(238, 232, 190))
    paper("register.png", 2000, 1400, blur=2.8, seed=7, n=20)
    paper("booklet_page.png", 1100, 1500, blur=2.8, seed=9, n=22)
    calendar()
    for i in range(4):
        card(f"clue{i}.png", seed=10 + i)
    print("ok")
