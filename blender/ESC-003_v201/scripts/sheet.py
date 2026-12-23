"""python3 sheet.py DIR OUT.jpg [cols] [cellw] [from] [to] : contact sheet of f_*.jpg with frame numbers"""
import sys, glob, os
from PIL import Image, ImageDraw
d, out = sys.argv[1], sys.argv[2]; cols = int(sys.argv[3]) if len(sys.argv) > 3 else 10; cw = int(sys.argv[4]) if len(sys.argv) > 4 else 160
lo = int(sys.argv[5]) if len(sys.argv) > 5 else 0; hi = int(sys.argv[6]) if len(sys.argv) > 6 else 99999
fs = [f for f in sorted(glob.glob(d + '/f_*.jpg') + glob.glob(d + '/f_*.png')) if lo <= int(os.path.basename(f)[2:6]) <= hi]
ch = cw * 16 // 9; rows = (len(fs) + cols - 1) // cols
S = Image.new('RGB', (cols * cw, rows * (ch + 14)), 'white'); dr = ImageDraw.Draw(S)
for i, f in enumerate(fs):
    x, y = (i % cols) * cw, (i // cols) * (ch + 14)
    S.paste(Image.open(f).convert('RGB').resize((cw, ch)), (x, y)); dr.text((x + 3, y + ch + 1), os.path.basename(f)[2:6], fill='black')
S.save(out, quality=85); print(out, len(fs))
