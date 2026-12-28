"""contact pages of every preview frame: python3 pages.py FRAMES_DIR OUT_DIR [F0 F1]  (8x6 per page, film frame labels)"""
import sys, os, glob
from PIL import Image, ImageDraw
D, O = sys.argv[1], sys.argv[2]; os.makedirs(O, exist_ok=True)
f0 = int(sys.argv[3]) if len(sys.argv) > 3 else 1; f1 = int(sys.argv[4]) if len(sys.argv) > 4 else 99999
fs = [f for f in sorted(glob.glob(f'{D}/f*.jpg')) if os.path.getsize(f) > 0 and f0 <= int(os.path.basename(f)[1:5]) <= f1]
W, H = 200, 356
for p in range(0, len(fs), 48):
    ch = fs[p:p + 48]; o = Image.new('RGB', (W * 8, H * 6), 'white'); d = ImageDraw.Draw(o)
    for k, f in enumerate(ch):
        x, y = W * (k % 8), H * (k // 8); o.paste(Image.open(f).convert('RGB').resize((W, H)), (x, y))
        d.rectangle((x, y, x + 44, y + 13), fill='black'); d.text((x + 2, y + 1), os.path.basename(f)[1:5], fill='yellow')
    a = os.path.basename(ch[0])[1:5]; b = os.path.basename(ch[-1])[1:5]
    o.save(f'{O}/page_{a}-{b}.jpg', quality=85)
print(len(fs), 'frames')
