"""python3 sheet.py DIR OUT.jpg [cols]: contact sheet of DIR/*.jpg with frame numbers"""
import sys, glob, os
from PIL import Image, ImageDraw
fs = sorted(glob.glob(sys.argv[1] + '/*.jpg')); cols = int(sys.argv[3]) if len(sys.argv) > 3 else 8
im0 = Image.open(fs[0]); w, h = im0.size; rows = (len(fs) + cols - 1) // cols
S = Image.new('RGB', (cols * w, rows * h), 'black'); d = ImageDraw.Draw(S)
for i, f in enumerate(fs):
    x, y = (i % cols) * w, (i // cols) * h; S.paste(Image.open(f).convert('RGB'), (x, y))
    d.rectangle([x, y, x + 46, y + 14], fill='black'); d.text((x + 2, y + 1), os.path.basename(f)[2:6], fill='yellow')
S.save(sys.argv[2], quality=88); print('SHEET', sys.argv[2], len(fs))
