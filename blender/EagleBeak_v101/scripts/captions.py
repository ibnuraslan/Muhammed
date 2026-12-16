"""Burn the script text as captions onto preview frames (in place).  python3 captions.py PREVIEW_DIR
Frames are f_NNNN.jpg (film frame numbers). Caption band at ~62% of the height (plan: 55–72%)."""
import sys, glob, os, re
from PIL import Image, ImageDraw, ImageFont
# VO-timed (C21_VO.words.json): frame = 1 + round(seconds * 60)
ROWS = [(1, 170, "A bullet shattered the front of an eagle's upper beak,"),
        (170, 249, "leaving her unable to eat properly"),
        (249, 425, "because food kept slipping out of her mouth."),
        (425, 578, "So rescuers first made a mold of what remained,"),
        (578, 764, "giving them the exact shape they needed to rebuild."),
        (764, 865, "They designed the missing section,"),
        (865, 965, "3D printed a replacement,"),
        (965, 1160, "and attached a small metal pin to the damaged beak."),
        (1160, 1262, "The new piece was then slid into place"),
        (1262, 1389, "and secured with dental glue."),
        (1389, 1549, "And after losing the part of her beak she needed most,"),
        (1549, 1736, "she was finally able to eat normally again.")]
d = sys.argv[1]
fp = next((p for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf") if os.path.exists(p)), None)
for p in sorted(glob.glob(os.path.join(d, "f_*.jpg"))):
    f = int(re.findall(r"f_(\d+)", p)[0])
    txt = next((t for a, b, t in ROWS if a <= f < b), None)
    if not txt: continue
    im = Image.open(p).convert("RGB"); W, H = im.size; dr = ImageDraw.Draw(im)
    font = ImageFont.truetype(fp, int(W * 0.052)) if fp else ImageFont.load_default()
    words = txt.split(); lines = []; cur = ""
    for w in words:
        t = (cur + " " + w).strip()
        if dr.textlength(t, font=font) > W * 0.86 and cur: lines.append(cur); cur = w
        else: cur = t
    lines.append(cur)
    y = int(H * 0.62)
    for ln in lines:
        tw = dr.textlength(ln, font=font); x = (W - tw) / 2
        dr.text((x, y), ln, font=font, fill=(255, 255, 255), stroke_width=max(2, W // 180), stroke_fill=(0, 0, 0))
        y += int(font.size * 1.25)
    im.save(p, quality=90)
print("captions done")
