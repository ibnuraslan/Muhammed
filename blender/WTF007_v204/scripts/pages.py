"""python3 pages.py FRAMES_DIR OUT.jpg F0 F1 [cols]  -> contact page of rendered preview frames in [F0, F1] with frame numbers"""
import sys, glob
from PIL import Image, ImageDraw
d, out, f0, f1 = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); cols = int(sys.argv[5]) if len(sys.argv) > 5 else 20
fs = [f for f in sorted(glob.glob(d + '/f_*.jpg')) if f0 <= int(f[-8:-4]) <= f1]
W, H = 135, 240; rows = max(1, (len(fs) + cols - 1) // cols)
s = Image.new('RGB', (W * cols, H * rows)); dr = ImageDraw.Draw(s)
for i, f in enumerate(fs):
    x, y = (i % cols) * W, (i // cols) * H; s.paste(Image.open(f).resize((W, H)), (x, y)); dr.text((x + 3, y + 3), f[-8:-4], fill=(255, 255, 0))
s.save(out, quality=85); print(len(fs), 'frames')
