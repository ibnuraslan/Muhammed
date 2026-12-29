"""contact pages of rendered preview frames: python3 contact.py FRAMES_DIR OUT_PREFIX START END [step]"""
import sys, os
from PIL import Image, ImageDraw
d, out, a, b = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); step = int(sys.argv[5]) if len(sys.argv) > 5 else 2
fs = [f for f in range(a, b + 1, step) if f % 2 == 1 and os.path.exists(f'{d}/f_{f:04d}.png')]
W, H = 135, 240; cols = 10; per = 50
for p in range(0, len(fs), per):
    chunk = fs[p:p + per]; rows = (len(chunk) + cols - 1) // cols
    sh = Image.new('RGB', (W * cols, H * rows))
    for i, f in enumerate(chunk):
        im = Image.open(f'{d}/f_{f:04d}.png').convert('RGB').resize((W, H)); ImageDraw.Draw(im).text((3, 3), str(f), fill=(255, 0, 0))
        sh.paste(im, ((i % cols) * W, (i // cols) * H))
    sh.save(f'{out}_{chunk[0]:04d}.jpg', quality=85); print(f'{out}_{chunk[0]:04d}.jpg')
