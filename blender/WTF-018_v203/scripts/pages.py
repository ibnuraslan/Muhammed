"""Contact pages of rendered preview frames: python3 pages.py FRAMES_DIR OUT_PREFIX FIRST LAST [STEP=1] -> 60 thumbs/page (180x320)"""
import sys, glob, os
from PIL import Image, ImageDraw
d, pre, a, b = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); st = int(sys.argv[5]) if len(sys.argv) > 5 else 1
fs = [f for f in sorted(glob.glob(d + '/f_*.jpg')) if a <= int(os.path.basename(f)[2:6]) <= b][::st]
w, h, cols = 180, 320, 15
for p in range(0, len(fs), 60):
    ch = fs[p:p + 60]; rows = (len(ch) + cols - 1) // cols
    S = Image.new('RGB', (cols * w, rows * (h + 12)), 'white'); D = ImageDraw.Draw(S)
    for i, f in enumerate(ch):
        x, y = (i % cols) * w, (i // cols) * (h + 12); S.paste(Image.open(f).resize((w, h)), (x, y + 12)); D.text((x + 2, y), os.path.basename(f)[2:6], fill='black')
    out = f'{pre}_{p // 60}.jpg'; S.save(out, quality=85); print(out, os.path.basename(ch[0]), os.path.basename(ch[-1]))
