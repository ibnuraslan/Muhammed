import sys, glob, os
from PIL import Image, ImageDraw
d = sys.argv[1]; out = sys.argv[2]; cols = int(sys.argv[3]) if len(sys.argv) > 3 else 10
fs = sorted(glob.glob(d + '/t_*.jpg') + glob.glob(d + '/f_*.jpg'))
ims = [Image.open(f) for f in fs]; w, h = ims[0].size
rows = (len(ims) + cols - 1) // cols
S = Image.new('RGB', (w * cols, (h + 14) * rows), 'black'); D = ImageDraw.Draw(S)
for k, (f, im) in enumerate(zip(fs, ims)):
    x, y = (k % cols) * w, (k // cols) * (h + 14); S.paste(im, (x, y + 14)); D.text((x + 2, y + 1), os.path.basename(f)[2:6], fill=(255, 255, 0))
S.save(out, quality=88)
