"""Contact sheet of the beyond-the-wall review stills: python3 contact_sheet.py -> ../review/sets/contact_sheet.jpg"""
import os, sys, importlib.util
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); REV = os.path.join(os.path.dirname(HERE), "review", "sets")
spec = importlib.util.spec_from_file_location("sl", os.path.join(os.path.dirname(HERE), "01_Preproduction", "shotlist.py"))
sl = importlib.util.module_from_spec(spec); so = sys.stdout; sys.stdout = open(os.devnull, "w"); spec.loader.exec_module(sl); sys.stdout = so
shots = [s for s in sl.SHOTS if s["scene"] >= 4]
W, H, C = 480, 270, 4
rows = (len(shots) + C - 1) // C
sheet = Image.new("RGB", (W * C, (H + 22) * rows), (18, 18, 20)); d = ImageDraw.Draw(sheet)
try:
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
except Exception:
    font = ImageFont.load_default()
for k, s in enumerate(shots):
    x, y = (k % C) * W, (k // C) * (H + 22)
    for ext in ("jpg", "png"):
        p = os.path.join(REV, f"shot_{s['id']}.{ext}")
        if os.path.exists(p):
            sheet.paste(Image.open(p).convert("RGB").resize((W, H)), (x, y)); break
    d.text((x + 6, y + H + 3), f"{s['id']}  Sc{s['scene']:02d}  {s['size']}  {s['lens_mm']}mm  {s['subject'][:34]}", fill=(220, 220, 220), font=font)
sheet.save(os.path.join(REV, "contact_sheet.jpg"), quality=88)
print("wrote", os.path.join(REV, "contact_sheet.jpg"))
