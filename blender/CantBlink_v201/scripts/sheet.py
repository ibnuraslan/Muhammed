"""python3 sheet.py OUT.jpg COLS img1 img2 ... (labels = file names)"""
import sys
from PIL import Image, ImageDraw
out, cols, fs = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
ims = [Image.open(f).convert('RGB') for f in fs]; w, h = ims[0].size; rows = (len(ims) + cols - 1) // cols
s = Image.new('RGB', (w * cols, h * rows), (0, 0, 0)); d = ImageDraw.Draw(s)
for i, (im, f) in enumerate(zip(ims, fs)):
    x, y = (i % cols) * w, (i // cols) * h; s.paste(im.resize((w, h)), (x, y)); d.text((x + 4, y + 4), f.split('/')[-1][:-4], fill=(255, 255, 0))
s.save(out, quality=88)
