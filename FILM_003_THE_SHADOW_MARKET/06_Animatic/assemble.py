"""Caption burn-in + transitions + ffmpeg -> review/animatic_v2.mp4, and the contact sheet.
python3 FILM_003_THE_SHADOW_MARKET/06_Animatic/assemble.py"""
import os, sys, glob, shutil, subprocess
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FILM = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(FILM, "01_Preproduction"))
from shotlist_v2 import SHOTS

REN = os.path.join(HERE, "renders")
SEQ = os.path.join(REN, "_seq")
REVIEW = os.path.join(FILM, "review")
W, Hh = 854, 480
BAR = 30
import numpy as np
from PIL import ImageFilter
_RNG = np.random.default_rng(5)


def grade(im):
    """film finish: bloom on highlights, gentle S-curve, warm/cool split, vignette, grain."""
    im = im.convert("RGB")
    if im.size != (W, Hh):
        im = im.resize((W, Hh), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32) / 255.0
    lum = a @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    hi = np.clip((lum - 0.55) / 0.45, 0, 1)[..., None] * a
    hi_im = Image.fromarray((hi * 255).astype(np.uint8))
    b1 = np.asarray(hi_im.filter(ImageFilter.GaussianBlur(6))).astype(np.float32) / 255
    b2 = np.asarray(hi_im.filter(ImageFilter.GaussianBlur(28))).astype(np.float32) / 255
    a = a + 0.35 * b1 + 0.45 * b2
    a = np.clip(a, 0, 1)
    a = a * a * (3 - 2 * a) * 0.35 + a * 0.65                    # S-curve
    lum = (a @ np.array([0.2126, 0.7152, 0.0722], np.float32))[..., None]
    a = lum + (a - lum) * 1.12                                    # saturation
    a = a + (1 - lum) * np.array([-0.004, 0.002, 0.018]) * (1 - lum)   # cool shadows
    yy, xx = np.mgrid[0:Hh, 0:W]
    r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - Hh / 2) / (Hh / 2)) ** 2)
    a = a * (1 - 0.38 * np.clip(r - 0.55, 0, 1) ** 1.5)[..., None]
    a = a + _RNG.normal(0, 0.012, (Hh, W, 1))
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))


def font(sz):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/dejavu/DejaVuSans.ttf"):
        if os.path.exists(p):
            return ImageFont.truetype(p, sz)
    return ImageFont.load_default()


F1, F2 = font(13), font(11)


def caption(im, s):
    """minimal slate: shot id only, small, top-left - the picture carries the story."""
    im = grade(im)
    d = ImageDraw.Draw(im)
    d.text((10, 8), s["id"], font=F2, fill=(200, 200, 200))
    return im


def solid(c):
    return Image.new("RGB", (W, Hh), c)


def main():
    shutil.rmtree(SEQ, ignore_errors=True); os.makedirs(SEQ)
    n = [0]

    def put(im):
        n[0] += 1
        im.save(os.path.join(SEQ, "%05d.png" % n[0]), compress_level=1)

    # 1 s title card
    t = solid((0, 0, 0)); d = ImageDraw.Draw(t)
    d.text((W // 2, Hh // 2 - 12), "VEYR \u2014 THE SHADOW MARKET", font=font(26), fill=(255, 200, 110), anchor="mm")
    d.text((W // 2, Hh // 2 + 20), "animatic v2 \u2014 picture only", font=font(13), fill=(200, 200, 200), anchor="mm")
    for _ in range(12):
        put(t)
    missing = []
    for s in SHOTS:
        fr = sorted(glob.glob(os.path.join(REN, s["id"], "*.png")))
        if not fr:
            missing.append(s["id"])
            fr = []
            ph = solid((40, 0, 0)); ImageDraw.Draw(ph).text((W // 2, Hh // 2), "MISSING " + s["id"], font=font(24),
                                                            fill=(255, 255, 255), anchor="mm")
            for _ in range(max(1, round(s["seconds"] * 12))):
                put(caption(ph, s))
            continue
        for f in fr:
            put(caption(Image.open(f), s))
        if s["transition"] == "flash":
            put(solid((255, 255, 255))); put(solid((255, 255, 255)))
        elif s["transition"] == "smash-to-black":
            for _ in range(24 if s is SHOTS[-1] else 6):
                put(solid((0, 0, 0)))
    os.makedirs(REVIEW, exist_ok=True)
    out = os.path.join(REVIEW, "animatic_v2.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "12", "-i", os.path.join(SEQ, "%05d.png"),
                    "-r", "24", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "medium",
                    "-movflags", "+faststart", out], check=True)
    print("frames", n[0], "duration %.1f s" % (n[0] / 12), "missing", missing)
    contact()


def contact(cols=7, tw=320, th=180):
    rows = (len(SHOTS) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw, rows * (th + 18) + 40), (12, 12, 14))
    d = ImageDraw.Draw(sheet)
    d.text((10, 10), "VEYR \u2014 The Shadow Market \u00b7 animatic v2 \u00b7 one frame per shot (60%)", font=font(18),
           fill=(255, 200, 110))
    for i, s in enumerate(SHOTS):
        fr = sorted(glob.glob(os.path.join(REN, s["id"], "*.png")))
        x, y = (i % cols) * tw, 40 + (i // cols) * (th + 18)
        if fr:
            im = grade(Image.open(fr[min(len(fr) - 1, int(len(fr) * 0.6))])).resize((tw - 4, th - 4))
            sheet.paste(im, (x + 2, y + 2))
        lab = "%s %s %.1fs  %s" % (s["id"], s["size"], s["seconds"], s["subject"][:26])
        d.text((x + 4, y + th), lab, font=font(11), fill=(220, 220, 220))
    sheet.save(os.path.join(REVIEW, "animatic_v2_contact.png"))


if __name__ == "__main__":
    if "--contact" in sys.argv:
        contact()
    else:
        main()
