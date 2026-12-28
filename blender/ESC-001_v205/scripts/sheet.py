"""python3 sheet.py DIR OUT.jpg [cols]  -> contact sheet with frame numbers"""
import sys, os, glob
from PIL import Image, ImageDraw
d, out = sys.argv[1], sys.argv[2]; cols = int(sys.argv[3]) if len(sys.argv) > 3 else 8
fs = sorted(glob.glob(os.path.join(d, 'f_*.jpg')))
ims = [Image.open(f) for f in fs]; w, h = ims[0].size
S = Image.new('RGB', (w * cols, h * ((len(ims) + cols - 1) // cols)), 'white')
for i, (f, im) in enumerate(zip(fs, ims)):
    dr = ImageDraw.Draw(im); dr.rectangle([0, 0, 52, 14], fill='black'); dr.text((3, 2), os.path.basename(f)[2:6], fill='yellow')
    S.paste(im, ((i % cols) * w, (i // cols) * h))
S.save(out, quality=88); print(out, len(ims))
