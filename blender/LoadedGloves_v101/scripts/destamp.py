"""Remove the 'Frame NNNN' render stamp (bottom-left box) from 540x960 preview frames that were rendered with it,
by mirroring the strip just above the box. python3 destamp.py frames_dir [list of frame files to skip]"""
import sys, os
from PIL import Image, ImageOps
d = sys.argv[1]
X1, Y0, Y1 = 118, 935, 960
for f in sorted(os.listdir(d)):
    if not f.endswith('.jpg'): continue
    p = os.path.join(d, f); im = Image.open(p).convert('RGB')
    w, h = im.size
    strip = im.crop((0, Y0 - (Y1 - Y0), X1, Y0))
    im.paste(ImageOps.flip(strip), (0, Y0))
    im.save(p, quality=95)
print('DESTAMPED', d)
