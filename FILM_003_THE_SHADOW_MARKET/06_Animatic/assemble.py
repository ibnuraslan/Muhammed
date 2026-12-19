"""Caption burn-in + transitions + ffmpeg -> review/animatic_v1.mp4, and the contact sheet.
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
W, Hh = 640, 360
BAR = 30


def font(sz):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/dejavu/DejaVuSans.ttf"):
        if os.path.exists(p):
            return ImageFont.truetype(p, sz)
    return ImageFont.load_default()


F1, F2 = font(13), font(12)


def caption(im, s):
    im = im.convert("RGB")
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    d.rectangle((0, Hh - BAR, W, Hh), fill=(0, 0, 0, 190))
    im = Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB")
    d = ImageDraw.Draw(im)
    head = "%s  %s  %s %dmm  %s" % (s["id"], s["size"], s["angle"], s["lens_mm"], s["move"])
    d.text((8, Hh - BAR + 8), head, font=F1, fill=(255, 210, 120))
    if s["dialogue"]:
        dl = s["dialogue"]
        if len(dl) > 52:
            dl = dl[:50] + "…"
        d.text((210, Hh - BAR + 8), "\u201c" + dl.replace('"', "") + "\u201d", font=F2, fill=(255, 255, 255))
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
    d.text((W // 2, Hh // 2 + 20), "animatic v1 \u2014 picture only, greybox layout", font=font(13), fill=(200, 200, 200), anchor="mm")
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
    out = os.path.join(REVIEW, "animatic_v1.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "12", "-i", os.path.join(SEQ, "%05d.png"),
                    "-r", "24", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "22", "-preset", "medium",
                    "-movflags", "+faststart", out], check=True)
    print("frames", n[0], "duration %.1f s" % (n[0] / 12), "missing", missing)
    contact()


def contact(cols=7, tw=320, th=180):
    rows = (len(SHOTS) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw, rows * (th + 18) + 40), (12, 12, 14))
    d = ImageDraw.Draw(sheet)
    d.text((10, 10), "VEYR \u2014 The Shadow Market \u00b7 animatic v1 \u00b7 one frame per shot (60%)", font=font(18),
           fill=(255, 200, 110))
    for i, s in enumerate(SHOTS):
        fr = sorted(glob.glob(os.path.join(REN, s["id"], "*.png")))
        x, y = (i % cols) * tw, 40 + (i // cols) * (th + 18)
        if fr:
            im = Image.open(fr[min(len(fr) - 1, int(len(fr) * 0.6))]).convert("RGB").resize((tw - 4, th - 4))
            sheet.paste(im, (x + 2, y + 2))
        lab = "%s %s %.1fs  %s" % (s["id"], s["size"], s["seconds"], s["subject"][:26])
        d.text((x + 4, y + th), lab, font=font(11), fill=(220, 220, 220))
    sheet.save(os.path.join(REVIEW, "animatic_v1_contact.png"))


if __name__ == "__main__":
    if "--contact" in sys.argv:
        contact()
    else:
        main()
