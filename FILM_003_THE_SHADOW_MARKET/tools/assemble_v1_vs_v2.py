"""Assemble review/panels_v2/*.png into review/characters_v1_vs_v2.png."""
import os, json
from PIL import Image, ImageDraw, ImageFont
R = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "review")
P = os.path.join(R, "panels_v2"); dims = json.load(open(os.path.join(P, "dims.json")))
try: F = ImageFont.truetype("DejaVuSans-Bold.ttf", 18)
except OSError: F = ImageFont.load_default()
COLS = [("v1_front", "v1 front"), ("v1_face", "v1 face"), ("v2_front", "v2 front"), ("v2_face", "v2 face"), ("v2_34", "v2 3/4")]
LH = 30; GAP = 6; rows = []
for n in ["elias", "mara", "merchant", "officer"]:
    ims = [Image.open(os.path.join(P, f"{n}_{k}.png")).convert("RGB") for k, _ in COLS]
    w = sum(i.width for i in ims) + GAP * (len(ims) - 1)
    row = Image.new("RGB", (w, 480 + LH), (25, 25, 25)); d = ImageDraw.Draw(row); x = 0
    for im, (k, lab) in zip(ims, COLS):
        row.paste(im, (x, LH)); col = (255, 210, 120) if k.startswith("v2") else (200, 200, 200)
        d.text((x + 6, 6), f"{n.upper()} - {lab}", fill=col, font=F); x += im.width + GAP
    rows.append(row)
lu = Image.open(os.path.join(P, "lineup_v2.png")).convert("RGB")
W = max(max(r.width for r in rows), lu.width)
sheet = Image.new("RGB", (W, sum(r.height + GAP for r in rows) + lu.height + LH), (25, 25, 25)); y = 0
for r in rows: sheet.paste(r, (0, y)); y += r.height + GAP
d = ImageDraw.Draw(sheet)
d.text((6, y + 6), "v2 LINE-UP at target heights, L->R: " + "   ".join(f"{k} {v:.2f}m" for k, v in dims["lineup_target_heights"].items()), fill=(255, 210, 120), font=F)
sheet.paste(lu, (0, y + LH)); sheet.save(os.path.join(R, "characters_v1_vs_v2.png")); print(sheet.size)
