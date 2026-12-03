"""Tri-State post overlays (never burned into renders). Templates follow brand_overlays/user_overlay_mockups.pdf:
  date      small month line over a big bold year, white, beside the subject
  tag       section tag, bottom-left, white serif
  person    white-bordered photo box + name (serif) + small role line. REAL photos only: photo=None leaves the slot
            EMPTY and labelled "PHOTO NEEDED" (listed for the hub). Never a 3D render, never an AI image.
  place     landscape box + place name + region line (photo=None -> empty labelled slot, or omitted with box=False)
  phrase    short quoted phrase, Seldom yellow serif, over a blurred + dimmed plate
  label     small white pointer label (explainers)
  number    big number + unit line, centred, over a dimmed plate
  map       map labels are drawn on the 3D map plate (labels list) - here only the pin caption
  list      stacked short lines (charges), yellow
  disclaimer two-part card (fills the frame; plate is black)
  outro     official Seldom logo end card (brand/seldom_logo.png)
Each template returns (rgba Image 1920x1080, bg dict(blur px, dim 0..1))."""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
FD = os.path.join(HERE, "fonts")
W, H = 1920, 1080
YEL = (227, 255, 0)
WHITE = (245, 242, 235)


def F(name, size):
    p = {"slab": os.path.join(FD, "RobotoSlab-Bold.ttf"), "slabx": os.path.join(FD, "RobotoSlab-ExtraBold.ttf"),
         "serif": os.path.join(FD, "SourceSerif4Regular.ttf"), "serifb": os.path.join(FD, "SourceSerif4SemiBold.ttf"),
         "serifi": os.path.join(FD, "SourceSerif4Italic.ttf"), "zilla": os.path.join(FD, "ZillaSlab-Bold.ttf"),
         "inter": os.path.join(FD, "Inter-Bold.otf"), "intr": os.path.join(FD, "Inter-Regular.otf")}[name]
    if not os.path.exists(p):
        p = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
    return ImageFont.truetype(p, size)


def _new():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def _shadow(im, r=6, a=160):
    al = im.split()[3].filter(ImageFilter.GaussianBlur(r)).point(lambda v: v * a // 255)
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sh.putalpha(al)
    return Image.alpha_composite(sh, im)


def _ctext(d, xy, text, font, fill, anchor="mm"):
    d.text(xy, text, font=font, fill=fill, anchor=anchor)


def date(day="", year="", x=None, y=None, **_):
    im = _new(); d = ImageDraw.Draw(im)
    x = x or 560; y = y or 600
    if day:
        _ctext(d, (x, y - 62), day.upper(), F("serif", 40), WHITE)
    _ctext(d, (x, y), str(year), F("inter", 96), WHITE)
    return _shadow(im), {}


def tag(text="", **_):
    im = _new(); d = ImageDraw.Draw(im)
    d.text((70, H - 70), text.upper(), font=F("serif", 38), fill=WHITE, anchor="ls")
    return _shadow(im), {}


def _photo_box(im, x, y, w, h, photo=None, empty_label="PHOTO NEEDED"):
    d = ImageDraw.Draw(im)
    b = 14
    d.rectangle([x - b, y - b, x + w + b, y + h + b], fill=(255, 255, 255, 255))
    if photo and os.path.exists(photo):
        ph = Image.open(photo).convert("RGB")
        r = max(w / ph.width, h / ph.height); ph = ph.resize((int(ph.width * r) + 1, int(ph.height * r) + 1))
        ox, oy = (ph.width - w) // 2, (ph.height - h) // 4
        im.paste(ph.crop((ox, oy, ox + w, oy + h)), (x, y))
    else:
        d.rectangle([x, y, x + w, y + h], fill=(28, 28, 26, 255))
        for k in range(0, w + h, 26):     # hatched = clearly an empty slot, never mistaken for a picture
            d.line([(x + max(0, k - h), y + min(h, k)), (x + min(w, k), y + max(0, k - w))], fill=(45, 45, 42, 255), width=2)
        _ctext(d, (x + w / 2, y + h / 2), empty_label, F("inter", 22), (200, 200, 190, 255))


def person(photo=None, name="", role="", x=None, y=None, **_):
    im = _new(); w, h = 240, 290
    x = x or 1330; y = y or 330
    _photo_box(im, x, y, w, h, photo)
    d = ImageDraw.Draw(im)
    _ctext(d, (x + w / 2, y + h + 44), name, F("serif", 40), WHITE)
    if role:
        _ctext(d, (x + w / 2, y + h + 82), role, F("serif", 22), (220, 216, 205))
    return _shadow(im), {}


def place(name="", sub="", photo=None, box=False, **_):
    im = _new(); d = ImageDraw.Draw(im)
    x, y = 1480, 690
    if box:
        _photo_box(im, x, y, 330, 210, photo, "PLACE PHOTO NEEDED")
    _ctext(d, (x + 330, y + 260), name, F("serif", 46), WHITE, anchor="rm")
    if sub:
        _ctext(d, (x + 330, y + 300), sub, F("serif", 24), (220, 216, 205), anchor="rm")
    return _shadow(im), {}


def phrase(text="", **_):
    im = _new(); d = ImageDraw.Draw(im)
    _ctext(d, (W / 2, H / 2), f"“{text}”", F("zilla", 84), YEL)
    return _shadow(im, 10, 200), dict(dim=0.35)          # plate stays sharp (hub: no defocus behind phrases)


def label(text="", x=None, y=None, **_):
    im = _new(); d = ImageDraw.Draw(im)
    x = x or W / 2; y = y or 150
    _ctext(d, (x, y), text.upper(), F("inter", 40), WHITE)
    return _shadow(im), {}


def number(value="", unit="", **_):
    im = _new(); d = ImageDraw.Draw(im)
    _ctext(d, (W / 2, H / 2 - 20), value, F("inter", 190), YEL)
    if unit:
        _ctext(d, (W / 2, H / 2 + 110), unit.upper(), F("serif", 44), WHITE)
    return _shadow(im, 12, 220), dict(dim=0.45, blur=4)


def list_(items=(), **_):
    im = _new(); d = ImageDraw.Draw(im)
    y0 = H / 2 - (len(items) - 1) * 40
    for i, t in enumerate(items):
        _ctext(d, (W / 2, y0 + i * 80), t.upper(), F("inter", 54), YEL)
    return _shadow(im, 10, 220), dict(dim=0.5, blur=6)


def map_(pin="", show=(), **_):
    im = _new(); d = ImageDraw.Draw(im)
    _ctext(d, (W / 2, H - 120), pin, F("inter", 46), YEL)
    return _shadow(im), {}


def disclaimer(**_):
    """Two-part card: part 1 (first half) about the real case, part 2 about the reconstruction."""
    im = Image.new("RGBA", (W, H), (8, 8, 8, 255)); d = ImageDraw.Draw(im)
    _ctext(d, (W / 2, 250), "BEFORE YOU WATCH", F("inter", 34), (200, 196, 185))
    d.line([(W / 2 - 160, 290), (W / 2 + 160, 290)], fill=(120, 118, 110), width=2)
    p1 = ["This film is about a real case and real people who died.",
          "Their families are still living with what happened.",
          "No human remains are shown."]
    p2 = ["Scenes are reconstructed in 3D from public records,",
          "court documents and news reports. Figures are not likenesses.",
          "Some details are simplified."]
    for i, t in enumerate(p1):
        _ctext(d, (W / 2, 390 + i * 56), t, F("serif", 40), WHITE)
    d.line([(W / 2 - 60, 590), (W / 2 + 60, 590)], fill=YEL, width=3)
    for i, t in enumerate(p2):
        _ctext(d, (W / 2, 670 + i * 56), t, F("serif", 36), (215, 212, 202))
    return im, dict(card=True)


def outro(**_):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    lp = os.path.join(ROOT, "brand", "seldom_logo.png")
    if os.path.exists(lp):
        lg = Image.open(lp).convert("RGBA"); r = 520 / lg.width; lg = lg.resize((520, int(lg.height * r)))
        im.alpha_composite(lg, ((W - lg.width) // 2, (H - lg.height) // 2))
    return im, dict(card=True)


TEMPLATES = dict(date=date, tag=tag, person=person, place=place, phrase=phrase, label=label, number=number,
                 list=list_, map=map_, disclaimer=disclaimer, outro=outro)


def parse(ov):
    """'phrase(text="x")' -> ('phrase', {'text': 'x'})"""
    if not ov:
        return None
    name, rest = ov.split("(", 1)
    import ast
    call = ast.parse("f(" + rest, mode="eval").body
    kw = {k.arg: ast.literal_eval(k.value) for k in call.keywords}
    return name.strip(), kw


def apply(plate, ov):
    """Composite one overlay spec onto a 1920x1080 RGB plate (blur/dim the plate as the template asks)."""
    p = parse(ov)
    if not p:
        return plate
    name, kw = p
    fr, bg = TEMPLATES[name](**kw)
    if bg.get("card"):
        return fr.convert("RGB")
    base = plate.convert("RGBA")
    if bg.get("blur"):
        base = base.filter(ImageFilter.GaussianBlur(bg["blur"]))
    if bg.get("dim"):
        base = Image.blend(base, Image.new("RGBA", base.size, (0, 0, 0, 255)), bg["dim"])
    return Image.alpha_composite(base, fr).convert("RGB")
