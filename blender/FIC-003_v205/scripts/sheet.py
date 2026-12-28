"""contact sheet of rendered frames with frame labels. python3 sheet.py OUT.jpg COLS img1 img2 ..."""
import sys, os
from PIL import Image, ImageDraw
out, cols, fs = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
ims = [Image.open(f).convert('RGB') for f in fs]; w, h = ims[0].size
rows = (len(ims) + cols - 1) // cols; o = Image.new('RGB', (w * cols, h * rows), 'white'); d = ImageDraw.Draw(o)
for k, (im, f) in enumerate(zip(ims, fs)):
    x, y = w * (k % cols), h * (k // cols); o.paste(im, (x, y)); d.rectangle((x, y, x + 60, y + 16), fill='black'); d.text((x + 3, y + 2), os.path.basename(f).split('.')[0], fill='yellow')
o.save(out, quality=88)
