"""Storyboard post: each 960x540 still -> 1920x1080 frame with its post overlay laid on (the overlay is post only; the
plate itself never carries text), then a captioned contact sheet and a PDF (6 frames per page).
    RAW=<dir of P#-xx.png stills> python3 sb_post.py <part>   -> tristate/review/p<part>/"""
import os, sys, json, textwrap
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "graphics"))
import ov as OV

PART = int(sys.argv[1]); RAW = os.environ["RAW"]
OUT = os.path.join(ROOT, "review", f"p{PART}"); os.makedirs(os.path.join(OUT, "frames"), exist_ok=True)
ROWS = json.load(open(os.path.join(ROOT, "shots", "shots.json")))[str(PART)]["rows"]
MONO = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 15)
MONOB = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", 22)
HEAD = OV.F("inter", 30)


def fmt(s):
    return f"{int(s // 60)}:{s % 60:04.1f}"


def frame(r):
    p = os.path.join(RAW, r["id"] + ".png")
    if r["kind"] == "2D" or not os.path.exists(p):
        plate = Image.new("RGB", (1920, 1080), (0, 0, 0))
        if r["kind"] != "2D":
            ImageDraw.Draw(plate).text((960, 540), f"{r['id']} NOT RENDERED", font=HEAD, fill=(200, 60, 60), anchor="mm")
    else:
        plate = Image.open(p).convert("RGB").resize((1920, 1080), Image.LANCZOS)
    return OV.apply(plate, r["ov"]) if r["ov"] else plate


def main():
    frames = []
    for r in ROWS:
        im = frame(r); fp = os.path.join(OUT, "frames", r["id"] + ".jpg"); im.save(fp, quality=88); frames.append((r, im))
    # contact sheet: 4 columns, thumb 480x270 + caption block
    tw, th, cap, gap, cols = 480, 270, 150, 12, 4
    rows_n = (len(frames) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * (tw + gap) + gap, 70 + rows_n * (th + cap + gap)), (14, 14, 13))
    d = ImageDraw.Draw(sheet)
    d.text((gap, 20), f"TRI-STATE · PART {PART} STORYBOARD · stills (960x540 preview, 12 spp, OIDN) · overlays are post layers",
           font=HEAD, fill=(235, 232, 222))
    for i, (r, im) in enumerate(frames):
        x = gap + (i % cols) * (tw + gap); y = 70 + (i // cols) * (th + cap + gap)
        sheet.paste(im.resize((tw, th), Image.LANCZOS), (x, y))
        d.text((x, y + th + 6), f"{r['id']}", font=MONOB, fill=(227, 255, 0))
        d.text((x + 110, y + th + 10), f"{fmt(r['t0'])} · {r['dur']:.1f}s · {r['set']}/{r['kind']}", font=MONO, fill=(170, 168, 160))
        lines = textwrap.wrap("VO: " + (r["vo"] or "(no VO)"), 58)[:2] + textwrap.wrap("CAM: " + r["cam"], 58)[:1] + \
            textwrap.wrap("ACT: " + r["act"], 58)[:3]
        for k, ln in enumerate(lines):
            d.text((x, y + th + 34 + k * 18), ln, font=MONO, fill=(210, 207, 198) if k < 2 else (150, 148, 140))
    sheet.save(os.path.join(OUT, "contact_sheet.jpg"), quality=86)
    sm = sheet.resize((sheet.width // 2, sheet.height // 2), Image.LANCZOS); sm.save(os.path.join(OUT, "contact_sheet_small.jpg"), quality=82)
    # PDF: 6 per page (2x3), captions
    pages = []; per = 6
    for k in range(0, len(frames), per):
        pg = Image.new("RGB", (1754, 1240), (255, 255, 255)); dp = ImageDraw.Draw(pg)
        dp.text((40, 24), f"Tri-State · Part {PART} storyboard · page {k // per + 1}", font=HEAD, fill=(20, 20, 20))
        for j, (r, im) in enumerate(frames[k:k + per]):
            x = 40 + (j % 2) * 850; y = 80 + (j // 2) * 385
            pg.paste(im.resize((480, 270), Image.LANCZOS), (x, y))
            dp.text((x + 495, y), r["id"], font=MONOB, fill=(0, 0, 0))
            dp.text((x + 495, y + 30), f"{fmt(r['t0'])}  {r['dur']:.1f}s  {r['set']}/{r['kind']}", font=MONO, fill=(80, 80, 80))
            txt = textwrap.wrap("VO: " + (r["vo"] or "(no VO)"), 34)[:4] + textwrap.wrap("CAM: " + r["cam"], 34)[:2] + \
                textwrap.wrap("ACT: " + r["act"], 34)[:5] + (textwrap.wrap("OVL: " + r["ov"], 34)[:2] if r["ov"] else []) + \
                textwrap.wrap("SFX: " + r["sfx"], 34)[:1]
            for q, ln in enumerate(txt):
                dp.text((x + 495, y + 56 + q * 18), ln, font=MONO, fill=(30, 30, 30))
        pages.append(pg)
    pages[0].save(os.path.join(OUT, "storyboard.pdf"), save_all=True, append_images=pages[1:], resolution=150)
    print("POST", OUT, len(frames), "frames")


if __name__ == "__main__":
    main()
