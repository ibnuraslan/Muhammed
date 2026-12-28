import sys, glob, os
from PIL import Image, ImageDraw, ImageFont
D, OUT = sys.argv[1], sys.argv[2]; cols = int(sys.argv[3]) if len(sys.argv) > 3 else 8
fs = sorted(glob.glob(os.path.join(D, 'f*.jpg')))
if not fs: sys.exit()
w, h = Image.open(fs[0]).size; rows = (len(fs) + cols - 1) // cols
S = Image.new('RGB', (cols * w, rows * h), (30, 30, 30)); d = ImageDraw.Draw(S)
for i, f in enumerate(fs):
    im = Image.open(f); x, y = (i % cols) * w, (i // cols) * h; S.paste(im, (x, y))
    d.rectangle([x, y, x + 62, y + 16], fill=(0, 0, 0)); d.text((x + 3, y + 2), os.path.basename(f)[1:6], fill=(255, 255, 0))
S.save(OUT, quality=85); print(OUT, len(fs))
