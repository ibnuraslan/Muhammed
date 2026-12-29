"""pages.py FRAMES_DIR OUT_PREFIX STEP [from] [to]: contact pages of the rendered preview frames (film frame burned in), 50 per page (10x5), 162x288 each."""
import sys, glob, os
from PIL import Image, ImageDraw
d, pre, step = sys.argv[1], sys.argv[2], int(sys.argv[3]); a = int(sys.argv[4]) if len(sys.argv) > 4 else 0; b = int(sys.argv[5]) if len(sys.argv) > 5 else 99999
fs = sorted(f for f in glob.glob(d + '/f*.jpg') if a <= int(os.path.basename(f)[1:5]) <= b)[::step]
W, H = 162, 288
for p in range(0, len(fs), 50):
    S = Image.new('RGB', (10 * W, 5 * H)); D = ImageDraw.Draw(S)
    for i, f in enumerate(fs[p:p + 50]):
        try: im = Image.open(f).resize((W, H))
        except Exception: continue
        x, y = (i % 10) * W, (i // 10) * H; S.paste(im, (x, y))
        D.rectangle([x, y, x + 34, y + 12], fill=(0, 0, 0)); D.text((x + 2, y), os.path.basename(f)[1:5], fill=(255, 255, 0))
    S.save(f'{pre}_{p // 50:02d}.jpg', quality=82); print(f'{pre}_{p // 50:02d}.jpg', os.path.basename(fs[p]), os.path.basename(fs[min(p + 49, len(fs) - 1)]))
