import sys, glob, os
from PIL import Image, ImageDraw
D = sys.argv[1]; cols = int(sys.argv[2]) if len(sys.argv) > 2 else 7
fs = sorted(glob.glob(os.path.join(D, 's_*.jpg'))); ims = [Image.open(f) for f in fs]
w, h = ims[0].size; rows = (len(ims) + cols - 1) // cols
S = Image.new('RGB', (w * cols, h * rows), 'black'); d = ImageDraw.Draw(S)
for i, (f, im) in enumerate(zip(fs, ims)):
    x, y = (i % cols) * w, (i // cols) * h; S.paste(im, (x, y)); d.text((x + 4, y + 4), os.path.basename(f)[2:6], fill='yellow')
S.save(os.path.join(D, 'sheet.jpg'), quality=88)
