"""contact sheet with frame labels: python3 sheet.py OUTDIR sheet.jpg cols [first last]"""
import sys, glob, os
from PIL import Image, ImageDraw
d, outp, cols = sys.argv[1], sys.argv[2], int(sys.argv[3])
fs = sorted(glob.glob(d + '/f_*.jpg'))
if len(sys.argv) > 5:
    a, b = int(sys.argv[4]), int(sys.argv[5]); fs = [f for f in fs if a <= int(os.path.basename(f)[2:6]) <= b]
im0 = Image.open(fs[0]); w, h = im0.size
rows = (len(fs) + cols - 1) // cols
S = Image.new('RGB', (cols * w, rows * h), 'black'); D = ImageDraw.Draw(S)
for i, f in enumerate(fs):
    x, y = (i % cols) * w, (i // cols) * h; S.paste(Image.open(f), (x, y)); D.text((x + 3, y + 2), os.path.basename(f)[2:6], fill=(255, 255, 0))
S.save(outp, quality=85); print(outp, len(fs))
