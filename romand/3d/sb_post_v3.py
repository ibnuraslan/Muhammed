"""Romand P1 storyboard v3 (the user's corrections): kit overlays on the key frames, contact sheet + PDF.
    KIT=<kit_v1> V3=<dir of v3 renders> OLD=<dir of the approved v1 renders> python3 sb_post_v3.py
Shots the corrections did not touch (P1-26, P1-31, P1-33) keep their v1 frame. P1-13 is cut (P1-12 runs on over its
line); P1-21/22/23 are merged into one scene (P1-21). PHOTO RULE: a photo box only ever holds a real photograph. Until
the licensed photos arrive, every box holds a plain labelled slot (never a 3D render)."""
import os, sys, json, textwrap
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
KIT = os.environ["KIT"]; V3 = os.environ["V3"]; OLD = os.environ["OLD"]
PHOTOS = os.environ.get("PHOTOS", os.path.join(ROOT, "photos"))
sys.path.insert(0, KIT)
import seldom_kit as K
OUT = os.path.join(ROOT, "review", "p1_v3"); FR = os.path.join(OUT, "frames"); os.makedirs(FR, exist_ok=True)
ROWS = json.load(open(os.path.join(ROOT, "shots", "shots.json")))["1"]["rows"]
W, H = 1920, 1080
CUT = {"P1-13": "P1-12", "P1-22": "P1-21", "P1-23": "P1-21"}       # cut/merged shot -> the shot that carries its line
KEEP_V1 = set()

NOTES = {
    "P1-01": "Natural forest (real fir + bare-tree scans, ferns, logs); the 405 stops on the gravel road.",
    "P1-02": "Low among the trees: no slab, the car's light on the road through the trunks.",
    "P1-03": "Inside the car, readable: he turns to her and talks.",
    "P1-04": "Through the windscreen: both in their seats, he gestures to her.",
    "P1-05": "From the back seat: driver and passenger, the road ahead in the headlights.",
    "P1-06": "Both seen through the side glass, dome light on.",
    "P1-07": "He stays in the car: one hand on the wheel, the other open toward her.",
    "P1-08": "In the car: the red cord coiled in his lap, a strand in his hand.",
    "P1-09": "Closer on his hand and the red cord (no face).",
    "P1-10": "The attack in the car: he leans over her, the cord taut in his hands; she turns away, pushing his arm. Cord off her neck, no face close-up.",
    "P1-11": "By the open door: he sprays the tear gas at her, she recoils.",
    "P1-12": "In the headlights: she pleads, he holds the cord. Runs on over P1-13's line (P1-13 cut). Chantal card.",
    "P1-14": "The café: the two of them seated naturally at a small table.",
    "P1-15": "Her apartment, seated at the table: the money (#E3FF00) between them.",
    "P1-16": "Romand by the car, his real doctor's bag set down at his side; Chantal in the passenger seat. No text.",
    "P1-17": "The car pulls away down the forest road.",
    "P1-18": "Paris at night: the 405 pulls up at her building. PARIS place card (real photo slot).",
    "P1-19": "At her door (Paris apartment building, no orange blocks): he raises a hand: keep quiet.",
    "P1-20": "The Prévessin house in snow at night, real detail; Florence outside under the porch light.",
    "P1-21": "MERGED P1-21+22+23: the family home and the parents' home in the snow, every window dark; Romand walks to his car.",
    "P1-24": "Title slot: plate only (no placeholder title).",
    "P1-25": "Disclaimer (discretion) over the forest road plate, lightly dimmed.",
    "P1-26": "Sunday lunch in the parents' garden: Romand at the head of the table, talking. Romand card: real photo slot.",
    "P1-27": "Family link board: real photo slots.",
    "P1-28": "A modern glass-and-concrete institutional building, a row of flags (no logos); Romand walks past with his briefcase.",
    "P1-29": "His study: the empty diploma frame lit on the wall behind him. No text.",
    "P1-30": "In their living room the elderly man holds out the envelope of savings; Romand reaches for it, his wife on the sofa.",
    "P1-31": "January 1993: Romand alone in the snow before the house, porch light on. JANUARY 1993 stamp.",
    "P1-32": "1975: young Romand unpacking in his student room; the timeline runs over it.",
    "P1-33": "The Lyon faculty courtyard, students crossing, young Romand with his satchel. LYON card: real photo slot.",
}


def plate(sid):
    for d in ((OLD,) if sid in KEEP_V1 else (V3,)):
        p = os.path.join(d, sid + ".png")
        if os.path.exists(p):
            return Image.open(p).convert("RGB").resize((W, H), Image.LANCZOS)
    return None


def photo(key, size=(600, 740)):
    """A real photo from romand/photos/<key>.jpg if supplied; otherwise a plain labelled slot."""
    for ext in (".jpg", ".jpeg", ".png"):
        p = os.path.join(PHOTOS, key + ext)
        if os.path.exists(p):
            return Image.open(p).convert("L").convert("RGB")
    im = Image.new("RGB", size, (38, 37, 34)); d = ImageDraw.Draw(im)
    f = ImageFont.truetype(os.path.join(KIT, "fonts", "IBMPlexMono-Regular.ttf"), max(18, size[0] // 18))
    d.multiline_text((size[0] // 2, size[1] // 2), "REAL PHOTO\nTO COME", font=f, fill=(150, 146, 136), anchor="mm", align="center", spacing=10)
    return im


def overlays():
    fam_cards = [dict(photo=photo("romand"), name="JEAN-CLAUDE ROMAND", role="\"WHO RESEARCHER\"", pos=(0.5, 0.06), t=0.4),
                 dict(photo=photo("florence"), name="FLORENCE", role="WIFE", pos=(0.2, 0.40)),
                 dict(photo=photo("children"), name="CAROLINE & ANTOINE", role="CHILDREN", pos=(0.5, 0.40)),
                 dict(photo=photo("parents"), name="AIME & ANNE-MARIE", role="PARENTS", pos=(0.8, 0.40))]
    fam_links = [(0, 1, 1.0, "WIFE"), (0, 2, 2.0, "CHILDREN"), (0, 3, 3.0, "PARENTS")]
    return {
        "P1-12": [("person", dict(photo=photo("chantal"), name="CHANTAL", role="PARIS"), 2.2)],
        "P1-18": [("place", dict(photo=photo("paris", (840, 472)), name="PARIS", country="FRANCE", coords="48.8566° N  2.3522° E"), 2.6)],
        "P1-25": [("disclaimer", dict(discretion=True), 6.0)],
        "P1-26": [("person", dict(photo=photo("romand"), name="JEAN-CLAUDE ROMAND", role="\"WHO RESEARCHER\""), 2.2)],
        "P1-27": [("linkboard", dict(cards=fam_cards, links=fam_links), 6.2)],
        "P1-31": [("datestamp", dict(top="JANUARY", big="1993"), 1.8)],
        "P1-32": [("timeline", dict(events=(("1975", "", "LYON"), ("1980", "", "MARRIAGE"), ("1988", "", "THE MONEY"),
                                            ("JAN 1993", "", "THE MURDERS")), now=0), 4.0)],
        "P1-33": [("place", dict(photo=photo("lyon", (840, 472)), name="LYON", country="FRANCE", coords="45.7640° N  4.8357° E"), 2.6)],
    }


PLATE_FROM = {"P1-27": "P1-26"}
BRIGHT = {"P1-25": "P1-24"}          # the disclaimer sits over a brighter, lightly dimmed plate      # 2D cards sit over a dimmed 3D frame, never black


def rows():
    """Board rows: cut shots fold their VO and duration into the shot that carries them."""
    out, by = [], {}
    for r in ROWS:
        if r["id"] in CUT:
            host = by[CUT[r["id"]]]
            host["vo"] = (host["vo"].rstrip() + " " + r["vo"].strip()).strip(); host["dur"] = round(host["dur"] + r["dur"], 2)
            host.setdefault("merged", []).append(r["id"])
            continue
        rr = dict(r); out.append(rr); by[rr["id"]] = rr
    return out


def build():
    ov = overlays(); done = []
    for r in rows():
        sid = r["id"]
        src = BRIGHT.get(sid, PLATE_FROM.get(sid, sid))
        bg = plate(src)
        if bg is None:
            print("MISSING plate", sid); continue
        if sid in PLATE_FROM:
            from PIL import ImageFilter, ImageEnhance
            bg = ImageEnhance.Brightness(bg.filter(ImageFilter.GaussianBlur(10))).enhance(0.45)
        for (tpl, params, t) in ov.get(sid, []):
            fr = K.TEMPLATES[tpl](t, **params)
            if sid in BRIGHT and getattr(fr, "bg", None):
                fr.bg = dict(fr.bg, dim=min(fr.bg.get("dim", 0), 0.55), blur=min(fr.bg.get("blur", 0), 6))
            bg = K.composite(bg, fr)
        bg.save(os.path.join(FR, sid + ".jpg"), quality=90); done.append(r)
    return done


def fnt(name, size):
    return ImageFont.truetype(os.path.join(KIT, "fonts", name), size)


def card(r, tw=600):
    th = tw * 9 // 16; cap = 170
    c = Image.new("RGB", (tw, th + cap), (14, 13, 11)); d = ImageDraw.Draw(c)
    c.paste(Image.open(os.path.join(FR, r["id"] + ".jpg")).resize((tw, th), Image.LANCZOS), (0, 0))
    m, s = divmod(r["t0"], 60)
    tag = r["id"] + ("  (+" + ", ".join(r["merged"]) + ")" if r.get("merged") else "")
    d.text((0, th + 6), tag, font=fnt("Oswald-Bold.ttf", 28), fill=(227, 255, 0))
    d.text((tw - 4, th + 16), f"{int(m)}:{s:04.1f} · {r['dur']:.1f}s", font=fnt("IBMPlexMono-Regular.ttf", 14), fill=(150, 146, 136), anchor="ra")
    vo = r["vo"].strip().replace("\n", " ") or "(no VO)"
    y = th + 46
    for ln in textwrap.wrap("VO: " + vo, 56)[:3]:
        d.text((0, y), ln, font=fnt("IBMPlexMono-Regular.ttf", 17), fill=(235, 230, 215)); y += 21
    for ln in textwrap.wrap(NOTES.get(r["id"], ""), 72)[:2]:
        d.text((0, y + 2), ln, font=fnt("IBMPlexMono-Regular.ttf", 13), fill=(165, 155, 132)); y += 17
    return c


def sheets(done):
    cards = [card(r) for r in done]
    cols, pad = 3, 18
    cw, ch = cards[0].size
    def page(cs, title):
        n = (len(cs) + cols - 1) // cols
        P = Image.new("RGB", (cols * cw + (cols + 1) * pad, 84 + n * (ch + pad) + pad), (14, 13, 11)); d = ImageDraw.Draw(P)
        d.text((pad, 24), title, font=fnt("Oswald-Bold.ttf", 34), fill=(235, 230, 215))
        for i, c in enumerate(cs):
            P.paste(c, (pad + (i % cols) * (cw + pad), 84 + (i // cols) * (ch + pad)))
        return P
    title = "ROMAND · PART 1 STORYBOARD v3 (user corrections) · %d frames · VO under each frame" % len(cards)
    full = page(cards, title)
    full.save(os.path.join(OUT, "contact_sheet.jpg"), quality=88)
    full.resize((full.width // 2, full.height // 2), Image.LANCZOS).save(os.path.join(OUT, "contact_sheet_small.jpg"), quality=85)
    pages = [page(cards[i:i + 6], title + f" · p{i // 6 + 1}") for i in range(0, len(cards), 6)]
    pages[0].save(os.path.join(OUT, "storyboard.pdf"), save_all=True, append_images=pages[1:], resolution=110)
    print("SHEET", len(cards), "frames ->", OUT)


if __name__ == "__main__":
    sheets(build())
