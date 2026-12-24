"""Contact pages of every preview frame: python3 pages.py FRAMES_DIR OUT_PREFIX [first_film_frame] [last]"""
import sys, glob, os
from PIL import Image, ImageDraw
d, out = sys.argv[1], sys.argv[2]; a = int(sys.argv[3]) if len(sys.argv) > 3 else 0; b = int(sys.argv[4]) if len(sys.argv) > 4 else 99999
fs = [f for f in sorted(glob.glob(d + '/f_*.jpg')) if a <= int(f[-8:-4]) <= b]
W, H, C, R = 180, 320, 10, 5
for p in range(0, len(fs), C * R):
    im = Image.new('RGB', (C * W, R * H), 'black'); dr = ImageDraw.Draw(im)
    for i, f in enumerate(fs[p:p + C * R]):
        x, y = (i % C) * W, (i // C) * H; im.paste(Image.open(f).resize((W, H)), (x, y)); dr.text((x + 4, y + 4), f[-8:-4], fill='yellow')
    im.save(f'{out}_{p // (C * R):02d}.jpg', quality=85); print(f'{out}_{p // (C * R):02d}.jpg')
