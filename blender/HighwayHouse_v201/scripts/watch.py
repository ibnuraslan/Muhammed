import glob, os, sys
from PIL import Image, ImageDraw
a, b, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]; step = int(sys.argv[4]) if len(sys.argv) > 4 else 2
fs = [f for f in sorted(glob.glob('pv/f_*.jpg'), key=lambda f: int(os.path.basename(f)[2:6])) if a <= int(os.path.basename(f)[2:6]) <= b][::step]
ims = []
for f in fs:
    im = Image.open(f).convert('RGB').resize((135, 240)); d = ImageDraw.Draw(im); d.rectangle([0, 0, 34, 11], fill=(0, 0, 0)); d.text((2, 0), os.path.basename(f)[2:6], fill=(255, 255, 0)); ims.append(im)
cols = 20; rows = (len(ims) + cols - 1) // cols; s = Image.new('RGB', (135 * cols, 240 * rows))
for i, im in enumerate(ims): s.paste(im, ((i % cols) * 135, (i // cols) * 240))
s.save(out, quality=85); print(len(fs))
