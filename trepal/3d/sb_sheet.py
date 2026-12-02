"""Storyboard sheets for one part: frames/P#-xx.jpg (plate 960x540, no burned-in text), contact_sheet.jpg (all shots
with captions), storyboard.pdf (6 per page). Overlays are listed in the captions only (they are added in post).
    python3 sb_sheet.py 1 <raw plates dir>"""
import os, sys, json, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); TR = os.path.dirname(HERE)
FONTS = os.path.join(TR, "fonts")
PART = int(sys.argv[1]); RAW = sys.argv[2]
OUT = os.path.join(TR, "review", f"p{PART}"); os.makedirs(os.path.join(OUT, "frames"), exist_ok=True)
D = json.load(open(os.path.join(TR, "shots", "shots.json")))[str(PART)]
YEL = (227, 255, 0)


def F(size, w="Medium"):
    p = os.path.join(FONTS, f"Oswald-{w}.ttf")
    return ImageFont.truetype(p, size)


def M(size):
    for p in ("/usr/share/fonts/opentype/inter/Inter-Regular.otf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        if os.path.exists(p):
            return ImageFont.truetype(p, size)


def fmt(s):
    return f"{int(s // 60)}:{s % 60:04.1f}"


def disclaimer_mock(prev):
    """Mock of the post-only two-part disclaimer card over the blurred previous plate (not rendered into 3D)."""
    base = Image.open(prev).convert("RGB").filter(ImageFilter.GaussianBlur(14)) if prev and os.path.exists(prev) else Image.new("RGB", (960, 540), (12, 10, 6))
    base = Image.blend(base, Image.new("RGB", base.size, (0, 0, 0)), 0.55)
    d = ImageDraw.Draw(base)
    for i, (hd, tx) in enumerate((("1 / 2", "Based on court records, official reports and contemporary reporting. Scenes are 3D reconstructions; the figures are not likenesses."),
                                   ("2 / 2", "The poisoning itself was never witnessed. Nothing in this film shows who put the poison in the bottles."))):
        y = 150 + i * 150
        d.rectangle([150, y, 810, y + 120], outline=(200, 196, 180), width=1)
        d.text((170, y + 12), hd, font=F(22), fill=YEL)
        for k, ln in enumerate(textwrap.wrap(tx, 64)):
            d.text((170, y + 46 + k * 24), ln, font=M(18), fill=(230, 226, 214))
    d.text((150, 470), "POST OVERLAY MOCK (CapCut), not burned into the render", font=M(14), fill=(150, 146, 136))
    return base


def photo_slot(r):
    """Empty, labelled real-photo slot (never a render, never a generated likeness)."""
    import re
    nm = re.search(r'photo\("([^"]+)"', r["ov"]); nm = nm.group(1) if nm else "?"
    im = Image.new("RGB", (960, 540), (14, 14, 16)); d = ImageDraw.Draw(im)
    d.rectangle([330, 90, 630, 450], outline=(200, 196, 180), width=2)
    d.text((345, 250), "REAL PHOTO SLOT", font=F(30), fill=(200, 196, 180))
    d.text((345, 290), nm.upper(), font=F(24), fill=YEL)
    d.text((345, 330), "empty until a usable photo", font=M(16), fill=(150, 146, 136))
    d.text((345, 352), "is sourced and cleared", font=M(16), fill=(150, 146, 136))
    return im


def outro_mock():
    im = Image.new("RGB", (960, 540), (6, 6, 6))
    lg = os.path.join(TR, "..", "brand", "seldom_logo.png")
    if os.path.exists(lg):
        L = Image.open(lg).convert("RGBA"); L.thumbnail((360, 200)); im.paste(L, ((960 - L.width) // 2, (540 - L.height) // 2), L)
    ImageDraw.Draw(im).text((300, 470), "OUTRO: official Seldom logo (post)", font=M(14), fill=(150, 146, 136))
    return im


def plates():
    out = []; prev = None
    for r in D["rows"]:
        p = os.path.join(RAW, r["id"] + ".png")
        if os.path.exists(p):
            im = Image.open(p).convert("RGB")
        elif "disclaimer" in r["ov"]:
            im = disclaimer_mock(prev)
        elif r["kind"] == "PHO":
            im = photo_slot(r)
        elif "outro" in r["ov"]:
            im = outro_mock()
        else:
            im = Image.new("RGB", (960, 540), (40, 0, 0)); ImageDraw.Draw(im).text((20, 20), "MISSING " + r["id"], fill=(255, 255, 255))
        im.save(os.path.join(OUT, "frames", r["id"] + ".jpg"), quality=90)
        out.append((r, im)); prev = p if os.path.exists(p) else prev
    return out


def card(r, im, tw=640):
    th = int(tw * 9 / 16); cap = 232
    c = Image.new("RGB", (tw, th + cap), (18, 18, 18)); c.paste(im.resize((tw, th), Image.LANCZOS), (0, 0))
    d = ImageDraw.Draw(c)
    cuts = f"  · {len(r['cuts'])} cuts" if len(r.get("cuts", [])) > 1 else ""
    d.text((10, th + 6), f"{r['id']}   {fmt(r['t0'])}  ({r['dur']:.1f}s){cuts}   {r['set']}/{r['kind']}", font=F(20), fill=YEL)
    y = th + 34
    vo = ("VO: " + r["vo"]) if r["vo"] else "(no VO)"
    for ln in textwrap.wrap(vo, 86)[:3]:
        d.text((10, y), ln, font=M(13), fill=(235, 235, 235)); y += 17
    cam = " / ".join(c_["cam"] for c_ in r.get("cuts", [])) or r["cam"]
    for ln in textwrap.wrap("CAM: " + cam, 86)[:2]:
        d.text((10, y), ln, font=M(13), fill=(170, 200, 255)); y += 17
    for ln in textwrap.wrap("ACT: " + r["act"], 86)[:4]:
        d.text((10, y), ln, font=M(13), fill=(200, 200, 200)); y += 17
    if r["ov"]:
        for ln in textwrap.wrap("POST: " + r["ov"], 86)[:2]:
            d.text((10, y), ln, font=M(13), fill=(227, 230, 120)); y += 17
    if r["sfx"]:
        d.text((10, y), ("SFX: " + r["sfx"])[:92], font=M(13), fill=(150, 150, 150))
    return c


def sheets(done):
    cards = [card(r, im) for r, im in done]
    cw, ch = cards[0].size; cols = 4; gap = 12
    rows = (len(cards) + cols - 1) // cols
    S = Image.new("RGB", (cols * (cw + gap) + gap, rows * (ch + gap) + gap + 60), (8, 8, 8))
    d = ImageDraw.Draw(S)
    d.text((gap, 14), f"TREPAL · PART {PART}: {D['title'].upper()} · STORYBOARD v1 · {len(cards)} shots · {fmt(D['total'])} est. "
                      f"(stills 960x540, 16 spp, OIDN; overlays are post-only and listed in captions)", font=F(30), fill=(235, 235, 235))
    for i, c in enumerate(cards):
        S.paste(c, (gap + (i % cols) * (cw + gap), 60 + gap + (i // cols) * (ch + gap)))
    S.save(os.path.join(OUT, "contact_sheet.jpg"), quality=86)
    sm = S.copy(); sm.thumbnail((2400, 99999)); sm.save(os.path.join(OUT, "contact_sheet_small.jpg"), quality=82)
    pages = []
    for k in range(0, len(cards), 6):
        pg = Image.new("RGB", (2 * (cw + gap) + gap, 3 * (ch + gap) + gap + 50), (8, 8, 8))
        ImageDraw.Draw(pg).text((gap, 12), f"TREPAL P{PART} storyboard v1 · page {k // 6 + 1}", font=F(26), fill=(235, 235, 235))
        for i, c in enumerate(cards[k:k + 6]):
            pg.paste(c, (gap + (i % 2) * (cw + gap), 50 + gap + (i // 2) * (ch + gap)))
        pages.append(pg)
    pages[0].save(os.path.join(OUT, "storyboard.pdf"), save_all=True, append_images=pages[1:], resolution=110)


if __name__ == "__main__":
    sheets(plates())
    print("ok", OUT)
