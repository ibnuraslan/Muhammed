"""Contact sheet for make_expressions.py (system python + Pillow).
Usage: python3 contact_sheet.py out.png name render_dir KEY1 KEY2 ...  (expects <name>_<KEY>_{front,34}.png)"""
import os, sys
from PIL import Image, ImageDraw, ImageFont

out, name, rdir, keys = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]
views = [v for v in ("front", "34") if os.path.exists(os.path.join(rdir, f"{name}_{keys[-1]}_{v}.png"))]
tiles = [[Image.open(os.path.join(rdir, f"{name}_{k}_{v}.png")).convert("RGB") for k in keys] for v in views]
T = tiles[0][0].width
lab = 70
W, H = T * len(keys), (T + lab) * len(views)
sheet = Image.new("RGB", (W, H), (20, 24, 30))
d = ImageDraw.Draw(sheet)
try:
    f = ImageFont.truetype("DejaVuSans-Bold.ttf", 44)
except OSError:
    f = ImageFont.load_default()
for r, row in enumerate(tiles):
    for c, im in enumerate(row):
        x, y = c * T, r * (T + lab)
        d.text((x + 24, y + 12), f"{keys[c]}  ({'front' if views[r] == 'front' else '3/4'})", fill=(240, 240, 240), font=f)
        sheet.paste(im, (x, y + lab))
sheet.save(out)
small = sheet.resize((W // 3, H // 3), Image.LANCZOS)
small.save(out.replace(".png", "_small.jpg"), quality=90)
print("sheet", out, sheet.size)
