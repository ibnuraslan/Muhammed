"""python3 pages.py FRAMES_DIR OUT_PREFIX a b [per=50] [cols=10] [w=135]: contact pages of every rendered preview frame in film range a..b"""
import sys, os, glob
from PIL import Image, ImageDraw
d, outp, a, b = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
per = int(sys.argv[5]) if len(sys.argv) > 5 else 50; cols = int(sys.argv[6]) if len(sys.argv) > 6 else 10; w = int(sys.argv[7]) if len(sys.argv) > 7 else 135
fs = [f for f in sorted(glob.glob(d + '/f_*.jpg')) if a <= int(os.path.basename(f)[2:6]) <= b]
h = w * 16 // 9
for p in range(0, len(fs), per):
    chunk = fs[p:p + per]; rows = (len(chunk) + cols - 1) // cols
    S = Image.new('RGB', (cols * w, rows * h)); dr = ImageDraw.Draw(S)
    for i, f in enumerate(chunk):
        x, y = (i % cols) * w, (i // cols) * h; S.paste(Image.open(f).convert('RGB').resize((w, h)), (x, y))
        dr.rectangle([x, y, x + 34, y + 11], fill='black'); dr.text((x + 1, y), os.path.basename(f)[2:6], fill='yellow')
    out = f'{outp}_{int(os.path.basename(chunk[0])[2:6]):04d}.jpg'; S.save(out, quality=85); print(out, len(chunk))
