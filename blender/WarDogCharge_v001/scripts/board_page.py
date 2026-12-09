"""python3 board_page.py dir out.jpg cols  -> tiles b_*.jpg with frame labels"""
import sys, glob, os
from PIL import Image, ImageDraw
d, out, cols = sys.argv[1], sys.argv[2], int(sys.argv[3])
fs = sorted(glob.glob(os.path.join(d, "b_*.jpg")))
rows = (len(fs) + cols - 1) // cols
S = Image.new("RGB", (cols * 270, rows * 480), "black")
for i, f in enumerate(fs):
    im = Image.open(f).convert("RGB"); S.paste(im, ((i % cols) * 270, (i // cols) * 480))
    ImageDraw.Draw(S).rectangle(((i % cols) * 270, (i // cols) * 480, (i % cols) * 270 + 60, (i // cols) * 480 + 16), fill=(0, 0, 0))
    ImageDraw.Draw(S).text(((i % cols) * 270 + 3, (i // cols) * 480 + 2), "f" + os.path.basename(f)[2:6].lstrip("0"), fill=(255, 255, 0))
S.save(out, quality=85); print(out)
