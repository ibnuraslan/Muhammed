"""Assemble review/panels/*.png into review/characters_v1.png with labels."""
import os, json
from PIL import Image, ImageDraw, ImageFont
R = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "review")
P = os.path.join(R, "panels"); dims = json.load(open(os.path.join(P, "dims.json")))
try: F = ImageFont.truetype("DejaVuSans-Bold.ttf", 22)
except OSError: F = ImageFont.load_default()
rows = []
for n in ["elias", "mara", "merchant", "officer"]:
    ims = [Image.open(os.path.join(P, f"{n}_{v}.png")).convert("RGB") for v in ["front", "34", "side", "face"]]
    w = sum(i.width for i in ims); row = Image.new("RGB", (w, 480 + 34), (30, 30, 30)); x = 0; d = ImageDraw.Draw(row)
    for i, lab in zip(ims, ["front", "3/4", "side", "face"]):
        row.paste(i, (x, 34)); d.text((x + 8, 6), f"{n.upper()} {lab}" + (f" {dims[n]['height']:.2f}m raw" if lab == "front" else ""), fill="white", font=F); x += i.width
    rows.append(row)
lu = Image.open(os.path.join(P, "lineup.png")).convert("RGB")
W = max(max(r.width for r in rows), lu.width)
sheet = Image.new("RGB", (W, sum(r.height for r in rows) + lu.height + 34), (30, 30, 30)); y = 0
for r in rows: sheet.paste(r, (0, y)); y += r.height
d = ImageDraw.Draw(sheet)
d.text((8, y + 6), "LINE-UP (scaled to brief targets, L->R; raw Tripo = 1.00m each): " + "  ".join(f"{k} {v:.2f}m" for k, v in dims["lineup_target_heights"].items()), fill="white", font=F)
sheet.paste(lu, (0, y + 34)); sheet.save(os.path.join(R, "characters_v1.png")); print(sheet.size)
