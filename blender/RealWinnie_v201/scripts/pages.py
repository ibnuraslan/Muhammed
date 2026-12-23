import sys, glob, os
from PIL import Image, ImageDraw
d, out, a, b = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); W = int(sys.argv[5]) if len(sys.argv) > 5 else 135
fs = [f for f in sorted(glob.glob(d + '/f_*.jpg')) if a <= int(os.path.basename(f)[2:6]) <= b]
cols = 10; H = int(W * 16 / 9); rows = (len(fs) + cols - 1) // cols
S = Image.new('RGB', (W * cols, (H + 12) * rows), 'black'); D = ImageDraw.Draw(S)
for k, f in enumerate(fs):
    im = Image.open(f).resize((W, H)); x, y = (k % cols) * W, (k // cols) * (H + 12)
    S.paste(im, (x, y + 12)); D.text((x + 2, y), os.path.basename(f)[2:6], fill=(255, 255, 0))
S.save(out, quality=85); print(len(fs))
