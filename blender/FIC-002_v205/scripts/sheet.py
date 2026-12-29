"""python3 sheet.py DIR OUT.jpg [cols] : tile f*.jpg with frame labels"""
import sys, glob, os
from PIL import Image, ImageDraw
d, out = sys.argv[1], sys.argv[2]; cols = int(sys.argv[3]) if len(sys.argv) > 3 else 8
fs = [f for f in sorted(glob.glob(os.path.join(d, 'f*.jpg'))) if os.path.getsize(f) > 0]
im0 = Image.open(fs[0]); w, h = im0.size
TW = int(sys.argv[4]) if len(sys.argv) > 4 else w
if TW != w: h = int(h * TW / w); w = TW
S = Image.new('RGB', (cols * w, ((len(fs) + cols - 1) // cols) * h), 'black'); D = ImageDraw.Draw(S)
for i, f in enumerate(fs):
    x, y = (i % cols) * w, (i // cols) * h; S.paste(Image.open(f).resize((w, h)), (x, y)); D.text((x + 4, y + 4), os.path.basename(f)[1:5], fill='yellow')
S.save(out, quality=85); print(out, S.size)
