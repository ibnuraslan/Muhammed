"""Contact pages of EVERY rendered preview frame (watch protocol): 50 frames per page, 10x5, film frame + seconds burned in.
python3 contact_pages.py FRAMES_DIR OUT_DIR [first_film_frame] [last_film_frame]"""
import sys, os, glob
from PIL import Image, ImageDraw
d, out = sys.argv[1], sys.argv[2]; a = int(sys.argv[3]) if len(sys.argv) > 3 else 0; b = int(sys.argv[4]) if len(sys.argv) > 4 else 10 ** 9
fs = [f for f in sorted(glob.glob(os.path.join(d, 'f_*.jpg'))) if a <= int(os.path.basename(f)[2:6]) <= b]
os.makedirs(out, exist_ok=True); W, H = 162, 288
for p in range(0, len(fs), 50):
    S = Image.new('RGB', (10 * W, 5 * H), 'black')
    for i, f in enumerate(fs[p:p + 50]):
        fr = int(os.path.basename(f)[2:6]); im = Image.open(f).convert('RGB').resize((W, H))
        ImageDraw.Draw(im).text((3, 3), f'{fr} {(fr - 1) / 60:.2f}s', fill=(255, 255, 0)); S.paste(im, ((i % 10) * W, (i // 10) * H))
    name = os.path.join(out, f'page_{int(os.path.basename(fs[p])[2:6]):04d}.jpg'); S.save(name, quality=80); print(name)
