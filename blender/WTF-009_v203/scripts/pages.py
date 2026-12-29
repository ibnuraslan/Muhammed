"""pages.py FRAMES_DIR OUT_PREFIX [per=60] [cols=12] -> contact pages of every frame (labelled with the film frame)"""
import sys, glob, os
from PIL import Image, ImageDraw
D, O = sys.argv[1], sys.argv[2]; per = int(sys.argv[3]) if len(sys.argv) > 3 else 60; cols = int(sys.argv[4]) if len(sys.argv) > 4 else 12
fs = sorted(glob.glob(os.path.join(D, 'f_*.jpg')))
w, h = 135, 240
for p in range(0, len(fs), per):
    ch = fs[p:p + per]; rows = (len(ch) + cols - 1) // cols
    S = Image.new('RGB', (w * cols, h * rows)); d = ImageDraw.Draw(S)
    for i, f in enumerate(ch):
        x, y = (i % cols) * w, (i // cols) * h; S.paste(Image.open(f).resize((w, h)), (x, y)); d.text((x + 3, y + 3), os.path.basename(f)[2:6], fill='yellow')
    S.save('%s_%02d.jpg' % (O, p // per), quality=85); print('%s_%02d.jpg' % (O, p // per), os.path.basename(ch[0]), os.path.basename(ch[-1]))
