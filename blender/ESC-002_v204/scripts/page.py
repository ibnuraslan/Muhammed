"""python3 page.py PREV_DIR OUT.jpg A B [cols]  -> contact page of preview frames A..B (odd frames), 135x240 tiles, frame numbers"""
import sys, os
from PIL import Image, ImageDraw
d, out, a, b = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); cols = int(sys.argv[5]) if len(sys.argv) > 5 else 10
fs = [f for f in range(a, b + 1) if f % 2 == 1 and os.path.exists(f'{d}/f_{f:04d}.jpg')]
w, h = 162, 288; rows = (len(fs) + cols - 1) // cols
S = Image.new('RGB', (cols * w, rows * (h + 14)), 'black'); dr = ImageDraw.Draw(S)
for i, f in enumerate(fs):
    im = Image.open(f'{d}/f_{f:04d}.jpg').resize((w, h)); x, y = (i % cols) * w, (i // cols) * (h + 14)
    S.paste(im, (x, y + 14)); dr.text((x + 2, y + 1), str(f), fill=(255, 255, 0))
S.save(out, quality=82); print('PAGE', out, len(fs))
