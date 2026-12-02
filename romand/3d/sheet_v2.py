"""Contact sheet for the P1 storyboard v2 stills: 3 per row, each still with its shot ID, timecode and the exact VO
line it plays under (from shots/shots.json), plus a one-line staging note.
    python3 sheet_v2.py <stills_dir> <out.jpg> [notes.json]"""
import os, sys, json, textwrap
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
SH = json.load(open(os.path.join(HERE, "..", "shots", "shots.json")))["1"]["rows"]
D, OUT = sys.argv[1], sys.argv[2]
NOTES = json.load(open(sys.argv[3])) if len(sys.argv) > 3 else {}
KIT = os.environ.get("KIT", "")


def font(name, size):
    for p in (os.path.join(KIT, "fonts", name), f"/usr/share/fonts/truetype/dejavu/{'DejaVuSans-Bold.ttf' if 'Bold' in name else 'DejaVuSans.ttf'}"):
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


F_ID = font("Oswald-Bold.ttf", 30); F_VO = font("IBMPlexMono-Regular.ttf", 17); F_N = font("IBMPlexMono-Regular.ttf", 14)
F_T = font("Oswald-Bold.ttf", 34)
TW, TH, TXT, COLS, PAD = 600, 338, 150, 3, 18
rows = [r for r in SH]
nrow = (len(rows) + COLS - 1) // COLS
W = COLS * TW + (COLS + 1) * PAD; H = 80 + nrow * (TH + TXT + PAD) + PAD
sheet = Image.new("RGB", (W, H), (14, 13, 11)); d = ImageDraw.Draw(sheet)
d.text((PAD, 22), "ROMAND  ·  PART 1 STORYBOARD v2  ·  33 stills (960x540)  ·  VO under each frame", font=F_T, fill=(235, 230, 215))
for i, r in enumerate(rows):
    x = PAD + (i % COLS) * (TW + PAD); y = 80 + (i // COLS) * (TH + TXT + PAD)
    p = os.path.join(D, r["id"] + ".png")
    if os.path.exists(p):
        sheet.paste(Image.open(p).convert("RGB").resize((TW, TH), Image.LANCZOS), (x, y))
    else:
        d.rectangle((x, y, x + TW, y + TH), outline=(80, 70, 50))
    m, s = divmod(r["t0"], 60)
    d.text((x, y + TH + 6), r["id"], font=F_ID, fill=(227, 255, 0))
    d.text((x + 110, y + TH + 16), f"{int(m)}:{s:04.1f}  ·  {r['dur']:.1f}s", font=F_N, fill=(150, 146, 136))
    vo = r["vo"].strip().replace("\n", " ") or "(no VO)"
    lines = textwrap.wrap("VO: " + vo, 58)[:3]
    for k, ln in enumerate(lines):
        d.text((x, y + TH + 46 + k * 21), ln, font=F_VO, fill=(235, 230, 215))
    if r["id"] in NOTES:
        d.text((x, y + TH + 46 + len(lines) * 21 + 4), textwrap.shorten(NOTES[r["id"]], 78), font=F_N, fill=(160, 150, 130))
sheet.save(OUT, quality=88)
small = sheet.resize((W // 2, H // 2), Image.LANCZOS); small.save(OUT.replace(".jpg", "_small.jpg"), quality=85)
print("SHEET", OUT, sheet.size)
