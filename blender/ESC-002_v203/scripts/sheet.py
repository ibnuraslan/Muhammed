"""python3 sheet.py DIR OUT.jpg [cols]  -> contact sheet of DIR/f_*.jpg with frame numbers"""
import sys, glob, os
from PIL import Image, ImageDraw
fs = sorted(glob.glob(os.path.join(sys.argv[1], 'f_*.jpg'))); cols = int(sys.argv[3]) if len(sys.argv) > 3 else 10
ims = [Image.open(f) for f in fs]; w, h = ims[0].size; rows = (len(ims) + cols - 1) // cols
S = Image.new('RGB', (cols * w, rows * (h + 16)), 'black'); d = ImageDraw.Draw(S)
for i, (f, im) in enumerate(zip(fs, ims)):
    x, y = (i % cols) * w, (i // cols) * (h + 16); S.paste(im, (x, y + 16)); d.text((x + 3, y + 2), os.path.basename(f)[2:6], fill=(255, 255, 0))
S.save(sys.argv[2], quality=85); print('SHEET', sys.argv[2], len(ims))
